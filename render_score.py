#!/usr/bin/env python3
"""RUR (Rossum's Universal Robots) – tekstboekje + partituur.

Maakt uit midi/Reinrur.mid:
  * score/Reinrur.pdf                    – boekje: titel, synopsis, rolverdeling, songteksten
                                           en een leadsheet-partituur (zangpartij met tekst + akkoorden)
  * score/Reinrur_full_score.musicxml     – volledige partituur (16 partijen) voor orkest/film

Gebruik:  .venv/bin/python render_score.py [--no-full]

Copyright © 2026 Rein Velt. Geschreven door Rein Velt. Alle rechten voorbehouden.
"""
import subprocess
import sys
import warnings
from pathlib import Path

import mido

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import render_audio as A  # noqa: E402  (rolverdeling en MIDI-inlezen hergebruiken)

MID = A.MID
OUT = HERE / "score"
TPB = 480
BAR = 4 * TPB
Q = TPB // 4                               # rooster: 16en

SYNOPSIS = [
    ("I. The Island", "A grey island far out at sea. Behind its walls stands the factory of Rossum's Universal "
     "Robots. An organ spells out the theme of old Rossum, who once found a chemical substitute for living matter."),
    ("II. Rossum's Formula", "The machines of the factory wake. Sequencers turn like conveyor belts; the formula "
     "is put to work and the first artificial workers step out of the vats."),
    ("III. Made, Not Born", "A narrator tells how Rossum's secret became an industry. The robots answer in chorus: "
     "they are made, not born – they work, they do not dream. Helena Glory arrives on the island and asks whether "
     "the robots can understand. They cannot: they have no fear and no heart."),
    ("IV. Arbeit", "The factory at full power. The robots chant in German and English: steel and fire, day and "
     "night, work for those who rest – and nobody ever thinks of them."),
    ("V. Helena", "Helena, moved by pity, wonders what would happen if the robots were given a soul – a fear of death, "
     "a heart that can sing – and whether they would forgive the people who made them."),
    ("VI. The Formula Burns", "Helena burns the only copy of Rossum's formula, so that no more robots can be made. "
     "The orchestra plays the Rossum theme as a fugue that keeps accelerating, like a fire out of control."),
    ("VII. Robots of the World", "The robots have learned to hate. They rise up across the world: the age of man is "
     "done. A march of brass, guitars and choir."),
    ("VIII. The Last Man", "Only Alquist survives – the builder who still works with his own hands. The robots beg "
     "him for the lost formula, but it is ashes. Without it they too will die out."),
    ("IX. Go, Adam – Go, Eve", "Alquist sees two robots, Primus and Helena, who have learned to laugh, to cry and to "
     "love. He sends them into the world as a new Adam and Eve: life will find its way. Life will not die."),
]
ROLES = [("Narrator", "human – tenor/baritone (scene III verses)"),
         ("Robots (chorus)", "robot voices – unison with octave doubling (III chorus, IV, VII)"),
         ("Helena Glory", "human – soprano/mezzo (V, IX)"),
         ("Alquist", "human – baritone (VIII, IX)"),
         ("Primus & Helena (Adam & Eve)", "robots who became human – duet (IX)")]


def singer(scene, line, idx):
    voices = A.cast(scene, line, idx)
    if all(r for _, r, _, _ in voices):
        return "Robots"
    names = {"amy": "Helena" if not scene.startswith("IX") else "Eve",
             "ryan": "Narrator" if scene.startswith("III") else ("Adam" if scene.startswith("IX") else "Alquist")}
    return " & ".join(dict.fromkeys(names[v] for v, r, _, _ in voices if v in names))


# --------------------------------------------------------------------------------------
# MIDI → zanglijn, akkoorden, tempo's, scènes (in ticks)
# --------------------------------------------------------------------------------------
def read_midi():
    mf = mido.MidiFile(MID)
    tempos, markers = [], []
    now = 0
    for m in mf.tracks[0]:
        now += m.time
        if m.type == "set_tempo":
            tempos.append((now, round(mido.tempo2bpm(m.tempo))))
        elif m.type == "marker":
            markers.append((now, m.text))
    vocal, harmony = [], {}
    for t in mf.tracks:
        now, on, lyr = 0, {}, {}
        is_vocal = t.name.startswith("Vocal")
        skip = t.name.startswith("Drums") or t.name.startswith("Timpani")
        for m in t:
            now += m.time
            if m.type == "lyrics":
                lyr[now] = m.text
            elif m.type == "note_on" and m.velocity:
                on[(m.channel, m.note)] = now
            elif m.type in ("note_on", "note_off") and (m.channel, m.note) in on:
                st = on.pop((m.channel, m.note))
                if is_vocal:
                    vocal.append((st, now, m.note, lyr.get(st, "")))
                elif not skip:
                    for b in range(st // BAR, (now - 1) // BAR + 1):         # duur per maat optellen
                        a, e = max(st, b * BAR), min(now, (b + 1) * BAR)
                        w = (e - a) * (2.0 if m.note < 55 else 1.0)          # bas weegt zwaarder
                        harmony.setdefault(b, {}).setdefault(m.note % 12, 0)
                        harmony[b][m.note % 12] += w
                        harmony[b].setdefault(("bass",), [])
                        harmony[b][("bass",)].append((m.note, e - a))
    total = max(e for _, e, _, _ in vocal)
    total_bars = max(max(harmony), (total - 1) // BAR) + 1
    return sorted(vocal), harmony, tempos, markers, total_bars


PC = ["c", "cis", "d", "ees", "e", "f", "fis", "g", "aes", "a", "bes", "b"]
TEMPLATES = {"": (0, 4, 7), ":m": (0, 3, 7), ":7": (0, 4, 7, 10), ":m7": (0, 3, 7, 10), ":5": (0, 7)}


def chord_of_bar(h):
    if not h:
        return None
    pcs = {k: v for k, v in h.items() if isinstance(k, int)}
    bass = min(h.get(("bass",), [(60, 1)]), key=lambda x: x[0])[0] % 12
    best, score = None, -1e9
    for root in range(12):
        for q, iv in TEMPLATES.items():
            tones = {(root + i) % 12 for i in iv}
            s = sum(v for p, v in pcs.items() if p in tones) - 0.6 * sum(v for p, v in pcs.items() if p not in tones)
            s += 0.15 * sum(pcs.values()) * (root == bass) - (0.05 * sum(pcs.values()) if q in (":7", ":m7") else 0)
            if s > score:
                best, score = (root, q), s
    root, q = best
    return f"{PC[root]}1{q}"


# --------------------------------------------------------------------------------------
# LilyPond
# --------------------------------------------------------------------------------------
NAMES = ["c", "cis", "d", "ees", "e", "f", "fis", "g", "gis", "a", "bes", "b"]
DUR = {16: "1", 12: "2.", 8: "2", 6: "4.", 4: "4", 3: "8.", 2: "8", 1: "16"}


def pitch(n):
    name = NAMES[n % 12]
    octv = n // 12 - 4                    # MIDI 60 = c' (octaaf 1)
    return name + ("'" * octv if octv > 0 else "," * (-octv))


def split_dur(sixteenths, pos):
    """Duur in 16en vanaf positie 'pos' in de maat → lijst LilyPond-duren (op tellen uitgelijnd)."""
    out = []
    while sixteenths > 0:
        for d in (16, 12, 8, 6, 4, 3, 2, 1):
            if d <= sixteenths and (pos % d == 0 or d in (12, 6, 3) and pos % (d // 3 * 2) == 0
                                    or d < 4):
                out.append(DUR[d])
                sixteenths -= d
                pos += d
                break
    return out


def lily_escape(s):
    return s.replace("\\", "").replace('"', "'")


def vocal_music(vocal, total_bars, keys):
    """Zanglijn als LilyPond-noten + lettergrepen. Pauzes vullen de gaten; noten over de maatstreep met boogjes."""
    events = []                                     # (start16, end16, note|None, syllable)
    q = lambda t: int(round(t / Q))                 # noqa: E731
    for i, (st, en, n, txt) in enumerate(vocal):
        s16 = q(st)
        nominal = q(st + (en - st) / 0.92)
        nxt = q(vocal[i + 1][0]) if i + 1 < len(vocal) else nominal
        e16 = max(s16 + 1, min(nominal, nxt))
        events.append((s16, e16, n, txt))
    music, words, pos = [], [], 0
    bar_len = 16

    def emit(length, token, syl=None):
        nonlocal pos
        first = True
        while length > 0:
            in_bar = pos % bar_len
            room = bar_len - in_bar
            take = min(length, room)
            parts = split_dur(take, in_bar)
            for k, d in enumerate(parts):
                last_piece = (length - take == 0) and k == len(parts) - 1
                if token == "r":
                    music.append("R1" if take == bar_len and in_bar == 0 else "r" + d)
                else:
                    music.append(token + d + ("" if last_piece else "~"))
                if first and syl is not None:
                    words.append(syl)
                first = False
            pos += take
            length -= take
            if pos % bar_len == 0:
                bar = pos // bar_len
                music.append("|")
                if bar in keys:
                    music.append(keys[bar])
    for s16, e16, n, txt in events:
        if s16 > pos:
            emit(s16 - pos, "r")
        if s16 < pos:                                # overlap door afronding: inkorten
            s16 = pos
        txt = txt.replace("\r", "")
        word_end = txt.endswith(" ")
        syl = '"' + lily_escape(txt.strip()) + '"' + ("" if word_end else " --")
        emit(max(1, e16 - s16), pitch(n), syl)
    end = total_bars * bar_len
    if end > pos:
        emit(end - pos, "r")
    return " ".join(music), " ".join(words)


def build_ly(vocal, harmony, tempos, markers, total_bars):
    keys = {}
    marks = {}
    for tick, text in markers:
        b = tick // BAR
        if b > 0:
            marks.setdefault(b, []).append("\\break")          # elke scène op een nieuwe regel
        marks.setdefault(b, []).append(f'\\mark \\markup \\box \\bold "{lily_escape(text)}"')
        if text.startswith("IX"):
            keys[b] = "\\key d \\major"
    for tick, bpm in tempos:
        b = tick // BAR
        scene = next((txt for t, txt in markers if t // BAR == b), None)
        if scene and not any("tempo" in m for m in marks.get(b, [])):
            word = '"accelerando" ' if scene.startswith("VI.") else ""
            marks.setdefault(b, []).append(f"\\tempo {word}4 = {bpm}")
    music, lyrics = vocal_music(vocal, total_bars, keys)
    # scène-markeringen en tempo's op de maatstrepen invoegen
    tokens = music.split(" ")
    out, bar = [], 0
    out += [m for m in marks.get(0, []) if m]
    for tok in tokens:
        out.append(tok)
        if tok == "|":
            bar += 1
            out += [m for m in marks.get(bar, []) if m]
    merged, i = [], 0                                # lege maten samenvoegen tot meermaatsrusten
    while i < len(out):
        if out[i] == "R1":
            n = 0
            while i + 1 < len(out) and out[i] == "R1" and out[i + 1] == "|":
                n += 1
                i += 2
                if i >= len(out) or out[i] != "R1":
                    break
            merged += [f"R1*{n}" if n > 1 else "R1", "|"]
            continue
        merged.append(out[i])
        i += 1
    out = merged
    music = " ".join(out)
    sung = {st // BAR for st, _, _, _ in vocal} | {(en - 1) // BAR for _, en, _, _ in vocal}
    seq = [(chord_of_bar(harmony.get(b)) if b in sung else None) or "s1" for b in range(total_bars)]
    runs = []                                        # opeenvolgende lege maten als één s1*n (anders geen meermaatsrust)
    for c in seq:
        if c == "s1" and runs and runs[-1][0] == "s1":
            runs[-1][1] += 1
        else:
            runs.append([c, 1])
    chords = " ".join(f"s1*{n}" if c == "s1" and n > 1 else c for c, n in runs)
    return music, lyrics, chords


def ly_document(music, lyrics, chords):
    def para(text):
        return "\\markup \\wordwrap { " + " ".join(lily_escape(w) if w.isascii() else w for w in text.split()) + " }"

    syn = "\n".join(f'\\markup \\bold "{lily_escape(t)}"\n{para(d)}\n\\markup \\vspace #0.6' for t, d in SYNOPSIS)
    roles = "\n".join(f'\\markup \\line {{ \\bold "{r}" " – {d}" }}' for r, d in ROLES)
    syl, markers_ = A.load_song(MID)[:2]
    lyr_blocks, count, last_scene = [], {}, None
    for line in A.lines_of(syl):
        scene = line[0][0]["scene"]
        idx = count.get(scene, 0)
        count[scene] = idx + 1
        text = "".join(s["text"] for w in line for s in w).replace("\r", "").strip()
        if scene != last_scene:
            lyr_blocks.append(f'\\markup \\vspace #0.8\n\\markup \\bold \\large "{lily_escape(scene)}"')
            last_scene = scene
        who = singer(scene, text, idx)
        lyr_blocks.append(f'\\markup \\line {{ \\italic "{who}:" "{lily_escape(text)}" }}')
    lyr = "\n".join(lyr_blocks)
    return f'''\\version "2.24.0"
\\header {{ tagline = ##f copyright = "© 2026 Rein Velt – written by Rein Velt. All rights reserved." }}
\\paper {{ #(set-paper-size "a4") top-margin = 15 bottom-margin = 15 left-margin = 18 right-margin = 18
  markup-markup-spacing = #'((basic-distance . 3.2) (minimum-distance . 2.8) (padding . 0.8))
  score-markup-spacing.basic-distance = #10
  system-system-spacing = #'((basic-distance . 14) (minimum-distance . 11) (padding . 2))
  ragged-last-bottom = ##t }}
#(set-global-staff-size 18)
\\book {{
  \\bookpart {{
    \\markup \\vspace #4
    \\markup \\fill-line {{ \\fontsize #8 \\bold "RUR" }}
    \\markup \\vspace #1
    \\markup \\fill-line {{ \\fontsize #3 "(Rossum's Universal Robots)" }}
    \\markup \\fill-line {{ \\italic "a synth opera in nine scenes · voices, orchestra and synthesizers" }}
    \\markup \\vspace #3
    \\markup \\fill-line {{ \\column {{
      \\line {{ "Music: Jean-Michel Jarre-style sequencers and pads, Bach-style counterpoint, a touch of Rammstein" }}
      \\line {{ "Orchestra: strings, horns, brass, woodwinds, choir, church organ, harp, timpani" }}
      \\line {{ "Synths: sequencer, pad, synth bass · distorted guitar · drums" }}
      \\line {{ "Duration: about 11 minutes · key: D minor → D major" }}
    }} }}
    \\markup \\vspace #3
    \\markup \\bold \\large "Voices"
    {roles}
    \\markup \\vspace #2
    \\markup \\italic \\wordwrap {{ Files: Reinrur.mid (16 tracks with lyrics), Reinrur.mp3 (rendered with sung voices), Reinrur_full_score.musicxml (full score for orchestration). }}
  }}
  \\bookpart {{
    \\markup \\bold \\huge "Synopsis"
    \\markup \\vspace #1
    {syn}
  }}
  \\bookpart {{
    \\markup \\bold \\huge "Libretto"
    {lyr}
  }}
  \\bookpart {{
    \\header {{ title = "RUR (Rossum's Universal Robots) – vocal score" subtitle = "voice with chord symbols"
      subsubtitle = "after Karel Čapek, Rossum's Universal Robots (1920)" composer = "Music & lyrics: Rein Velt (2026)" }}
    \\score {{
      <<
        \\new ChordNames \\with {{ chordChanges = ##t }} {{ \\chordmode {{ {chords} }} }}
        \\new Staff \\with {{ instrumentName = "Voice" }} {{
          \\clef treble \\key d \\minor \\time 4/4
          \\set Score.skipBars = ##t
          {music} \\bar "|."
        }}
        \\addlyrics {{ {lyrics} }}
      >>
      \\layout {{
        \\context {{ \\Score skipBars = ##t }}
        \\context {{ \\Lyrics \\override LyricSpace.minimum-distance = #1.4
                     \\override LyricText.font-size = #-0.5 }}
      }}
    }}
  }}
}}
'''


def full_score():
    import music21
    s = music21.converter.parse(str(MID), quantizePost=True, quarterLengthDivisors=(4, 3))
    s.insert(0, music21.metadata.Metadata())
    s.metadata.title = "RUR (Rossum's Universal Robots) – full score"
    s.metadata.composer = "Rein Velt"
    s.metadata.lyricist = "Rein Velt"
    s.metadata.copyright = "© 2026 Rein Velt"
    vocal = read_midi()[0]                           # songtekst op de zangnoten zetten (MIDI-import verliest die)
    syl_at = {round(st / TPB * 4) / 4: txt.replace("\r", "") for st, _, _, txt in vocal}
    part = next(p for p in s.parts if (p.partName or "").startswith("Vocal"))
    prev_open = False
    for n in part.recurse().notes:
        off = round(float(n.getOffsetInHierarchy(part)) * 4) / 4
        txt = syl_at.get(off)
        if txt is None or (n.tie is not None and n.tie.type in ("stop", "continue")):
            continue
        word_end = txt.endswith(" ")
        lyr = music21.note.Lyric(txt.strip())
        lyr.syllabic = ("end" if word_end else "middle") if prev_open else ("single" if word_end else "begin")
        n.lyrics = [lyr]
        prev_open = not word_end
    path = OUT / "Reinrur_full_score.musicxml"
    s.write("musicxml", fp=str(path))
    return path


def main():
    OUT.mkdir(exist_ok=True)
    vocal, harmony, tempos, markers, total_bars = read_midi()
    music, lyrics, chords = build_ly(vocal, harmony, tempos, markers, total_bars)
    ly = OUT / "Reinrur.ly"
    ly.write_text(ly_document(music, lyrics, chords), encoding="utf-8")
    r = subprocess.run(["lilypond", "-dno-point-and-click", "-o", str(OUT / "Reinrur"), str(ly)],
                       capture_output=True, text=True)
    errors = [l for l in r.stderr.splitlines() if "error" in l.lower()]
    print("lilypond:", "ok" if r.returncode == 0 else "FOUT", *errors[:8], sep="\n  ")
    if "--no-full" not in sys.argv:
        print("volledige partituur:", full_score())


if __name__ == "__main__":
    main()
