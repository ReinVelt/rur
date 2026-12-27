#!/usr/bin/env python3
"""Componeert Reinrur.mid – een synth-opera in negen scènes naar R.U.R. (Rossum's Universal Robots,
Karel Čapek, 1920). Muzikaal: Jean-Michel Jarre (Revolutions / Oxygène / Equinoxe), Bach-contrapunt
en een vleug Rammstein. Eigen muziek en eigen tekst.

Opzet voor orkest/film: 16 kanalen met orkestpartijen (strijkers, koper, hout, koor, orgel, harp,
pauken) plus synths, gitaar en een zangpartij met songtekst (lyrics-events, karaoke-klaar).
Scènes staan als markers in het bestand.

Gebruik:  .venv/bin/python compose_reinrur.py   → midi/Reinrur.mid

Copyright © 2026 Rein Velt. Geschreven door Rein Velt. Alle rechten voorbehouden.
"""
import random
from pathlib import Path

import mido

TPB = 480
BAR = 4 * TPB
OUT = Path(__file__).resolve().parent / "midi" / "Reinrur.mid"
rng = random.Random(1920)

# ------------------------------------------------------------------------------------------
# Harmonie
# ------------------------------------------------------------------------------------------
NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7,
        "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}
QUAL = {"": (0, 4, 7), "m": (0, 3, 7), "7": (0, 4, 7, 10), "m7": (0, 3, 7, 10), "5": (0, 7, 12),
        "sus4": (0, 5, 7), "dim": (0, 3, 6)}


def chord(name):
    """'Dm' → (grondtoon-pc, intervallen)."""
    root = name[:2] if len(name) > 1 and name[1] in "#b" else name[:1]
    return NOTE[root], QUAL[name[len(root):]]


D_MINOR = [2, 4, 5, 7, 9, 10, 0]          # D E F G A Bb C
D_HARM = [2, 4, 5, 7, 9, 10, 1]           # met C#
D_MAJOR = [2, 4, 6, 7, 9, 11, 1]


def degree(scale, d, base_oct=5):
    """Trap d van de toonladder (0 = D) → MIDI-noot rond D4 (62) bij base_oct=5."""
    octv, idx = divmod(d, 7)
    pc = scale[idx]
    n = 12 * (base_oct + octv) + pc
    if idx > 0 and pc < scale[0]:
        n += 12
    return n


# ------------------------------------------------------------------------------------------
# Kanalen: kanaal, GM-programma, naam, volume, pan, reverb, chorus
# ------------------------------------------------------------------------------------------
LAYOUT = {
    "violins": (0, 48, "Violins", 100, 44, 70, 20),
    "lowstr": (1, 48, "Violas & Cellos", 96, 80, 70, 20),
    "contrabass": (2, 43, "Contrabass", 100, 70, 55, 0),
    "horns": (3, 60, "French Horns", 92, 52, 80, 10),
    "brass": (4, 61, "Brass (Trumpets/Trombones)", 96, 76, 70, 10),
    "winds": (5, 73, "Woodwinds (Flute/Oboe)", 84, 36, 75, 10),
    "choir": (6, 52, "Choir", 96, 64, 100, 30),
    "organ": (7, 19, "Church Organ", 96, 64, 110, 0),
    "harp": (8, 46, "Harp & Celesta", 80, 28, 90, 20),
    "drums": (9, 0, "Drums & Percussion", 104, 64, 40, 0),
    "timpani": (10, 47, "Timpani", 104, 64, 80, 0),
    "seq": (11, 81, "Synth Sequencer", 88, 64, 55, 40),
    "pad": (12, 89, "Synth Pad", 84, 64, 115, 60),
    "synthbass": (13, 38, "Synth Bass", 104, 64, 20, 0),
    "guitar": (14, 30, "Distortion Guitar", 92, 64, 30, 10),
    "vocal": (15, 54, "Vocal (lyrics)", 110, 64, 70, 10),
}
events = {k: [] for k in LAYOUT}
meta_events = []                       # (tick, volgorde, MetaMessage) – tempo en markers
lyric_events = []                      # (tick, tekst) – in de vocal-track


def note(track, tick, dur, n, vel):
    ch = LAYOUT[track][0]
    n = max(0, min(127, int(n)))
    vel = max(1, min(127, int(vel)))
    tick, dur = int(round(tick)), max(20, int(round(dur)))
    events[track].append((tick, 1, mido.Message("note_on", channel=ch, note=n, velocity=vel)))
    events[track].append((tick + dur, 0, mido.Message("note_off", channel=ch, note=n, velocity=0)))


def cc(track, tick, ctl, val):
    ch = LAYOUT[track][0]
    events[track].append((int(round(tick)), 0, mido.Message("control_change", channel=ch, control=ctl,
                                                            value=max(0, min(127, int(val))))))


def ramp(track, ctl, t0, t1, v0, v1, steps=24):
    for i in range(steps + 1):
        cc(track, t0 + (t1 - t0) * i / steps, ctl, v0 + (v1 - v0) * i / steps)


def tempo(tick, bpm):
    meta_events.append((int(tick), 0, mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm))))


def marker(tick, text):
    meta_events.append((int(tick), 1, mido.MetaMessage("marker", text=text)))


def T(bar, beat=0.0):
    return int(round(bar * BAR + beat * TPB))


# ------------------------------------------------------------------------------------------
# Orkestratiebouwstenen
# ------------------------------------------------------------------------------------------
def voicing(name, low, count=4, spread=True):
    """Akkoordtonen vanaf 'low' omhoog (open ligging als spread)."""
    pc, iv = chord(name)
    base = low + ((pc - low) % 12)
    tones = [base + iv[i % len(iv)] + 12 * (i // len(iv)) for i in range(count)]
    if spread and len(tones) >= 3:
        tones[1] += 12                                     # open ligging: tweede toon een octaaf hoger
    return sorted(set(tones))


def strings_chord(bar, beats, name, vel=70, high=False, swell=True):
    for n in voicing(name, 67 if high else 55, 3):
        note("violins", T(bar), beats * TPB - 40, n, vel)
    for n in voicing(name, 48, 2, spread=False):
        note("lowstr", T(bar), beats * TPB - 40, n, vel - 4)
    pc, _ = chord(name)
    note("contrabass", T(bar), beats * TPB - 40, 36 + (pc - 36) % 12, vel)
    if swell:
        ramp("violins", 11, T(bar), T(bar, min(2, beats)), 70, 118, 6)
        ramp("violins", 11, T(bar, beats - 1), T(bar, beats), 118, 90, 3)


def brass_stab(bar, beat, name, vel=100, length=0.75):
    for n in voicing(name, 55, 3):
        note("brass", T(bar, beat), length * TPB, n, vel)
    for n in voicing(name, 48, 2):
        note("horns", T(bar, beat), length * TPB, n, vel - 8)


def pad_chord(bar, beats, name, vel=60, low=57):
    for n in voicing(name, low, 4):
        note("pad", T(bar), beats * TPB - 20, n, vel)


def timpani_roll(bar, beats, n, v0=50, v1=110):
    steps = int(beats * 6)
    for i in range(steps):
        note("timpani", T(bar, i / 6), TPB / 6, n, v0 + (v1 - v0) * i / steps)


def drum(tick, n, v):
    note("drums", tick, 60, n, v + rng.randint(-5, 5))


# --- de fuga ('Rossum-thema'): Bach-achtig onderwerp in D-mineur, 2 maten ----------------
SUBJECT = [(0, .5, 0), (.5, .5, -5), (1, .5, -9), (1.5, .5, -5), (2, .5, 0), (2.5, .5, 2), (3, .5, 3),
           (3.5, .5, 2), (4, .5, 0), (4.5, .5, -1), (5, .5, 0), (5.5, .5, 2), (6, 1, -5), (7, 1, -7)]
COUNTER = [(0, 1, 3), (1, .5, 5), (1.5, .5, 3), (2, 1, 2), (3, .25, 0), (3.25, .25, 2), (3.5, .5, 3),
           (4, .5, 5), (4.5, .5, 7), (5, 1, 8), (6, .5, 7), (6.5, .5, 5), (7, 1, 3)]


def subject(track, bar, root, vel=90, transpose=0, durscale=1.0):
    for beat, dur, iv in SUBJECT:
        note(track, T(bar, beat * durscale), dur * durscale * TPB * 0.95, root + iv + transpose, vel)


def countersubject(track, bar, root, vel=80):
    for beat, dur, iv in COUNTER:
        note(track, T(bar, beat), dur * TPB * 0.95, root + iv, vel)


# --- sequencers (Jarre) ----------------------------------------------------------------------
def revolutions_seq(bar, name, vel=88, octave=0):
    """Industriële 16en: grondtoon-pomp met octaafsprongen en een kwint/terts-tik."""
    pc, iv = chord(name)
    r = 38 + (pc - 38) % 12 + octave
    pat = [0, 12, 0, iv[1], 0, 12, iv[2], 12, 0, 12, 0, iv[1], 24, 12, iv[2], 19]
    for i, o in enumerate(pat):
        note("seq", T(bar, i * .25), .2 * TPB, r + 12 + o, vel if i % 4 == 0 else vel - 22)


def equinoxe_seq(bar, name, vel=84):
    """Huppelende Equinoxe-sequencer: octaafbas op de 8en + arpeggio met echo-accent."""
    pc, iv = chord(name)
    r = 38 + (pc - 38) % 12
    for i in range(8):
        note("synthbass", T(bar, i * .5), .4 * TPB, r + (12 if i % 2 else 0), 104 if i % 2 == 0 else 86)
    arp = [iv[0], iv[1], iv[2], 12, iv[2], iv[1]]
    for i in range(16):
        note("seq", T(bar, i * .25), .18 * TPB, r + 24 + arp[i % len(arp)], vel if i % 3 == 0 else vel - 20)


def oxygene_bed(bar, name, beats=4):
    pad_chord(bar, beats, name, 58, 55)
    pc, iv = chord(name)
    for i in range(int(beats * 2)):                         # zachte harp-arpeggio
        note("harp", T(bar, i * .5), TPB * 1.2, 60 + (pc - 60) % 12 + [0, iv[1], iv[2], 12][i % 4], 46)


# --- Rammstein-riff ---------------------------------------------------------------------------
def riff(bar, name="D5", vel=104):
    pc, _ = chord(name)
    r = 38 + (pc - 38) % 12
    pattern = [(0, .5, 0, 1), (.5, .25, 0, 0), (.75, .25, 0, 0), (1, .5, 0, 1), (1.5, .5, 3, 1),
               (2, .5, 0, 1), (2.5, .25, 0, 0), (2.75, .25, 0, 0), (3, .5, 5, 1), (3.5, .5, 3, 1)]
    for beat, dur, iv, acc in pattern:
        for n in (r + iv, r + iv + 7, r + iv + 12):          # powerchord
            note("guitar", T(bar, beat), dur * TPB * 0.85, n, vel if acc else vel - 25)
        note("synthbass", T(bar, beat), dur * TPB * 0.85, r + iv - 12, vel)


def rock_beat(bar, stomp=True, fill=False):
    for q in range(4):
        drum(T(bar, q), 36, 118 if stomp or q in (0, 2) else 0)
        if q in (1, 3):
            drum(T(bar, q), 38, 112)
        drum(T(bar, q), 42, 70)
        drum(T(bar, q + .5), 42, 58)
    if fill:
        for k, t in enumerate((3, 3.25, 3.5, 3.75)):
            drum(T(bar, t), [48, 47, 45, 41][k], 100)


def march_beat(bar):
    drum(T(bar, 0), 36, 120)
    drum(T(bar, 2), 36, 110)
    for s in range(8):
        drum(T(bar, s * .5), 38 if s in (2, 6) else 40, 108 if s in (2, 6) else 62)
    if bar % 4 == 0:
        drum(T(bar), 49, 110)


# ------------------------------------------------------------------------------------------
# Zang + songtekst
# ------------------------------------------------------------------------------------------
def syllables(line):
    """'Ros-sum found' → ['Ros', 'sum ', 'found ']; koppeltekens = lettergreepgrenzen."""
    out = []
    for word in line.split():
        if not any(c.isalnum() for c in word):             # '—' e.d. hoort bij de vorige lettergreep
            if out:
                out[-1] = out[-1] + word + " "
            continue
        parts = word.split("-")
        for i, p in enumerate(parts):
            out.append(p + (" " if i == len(parts) - 1 else ""))
    return out


def sing(bar, beats, line, contour, scale=D_MINOR, base=0, rhythm=None, vel=100, pickup=0.0):
    """Zingt één regel: lettergrepen op een ritme binnen 'beats' tellen, toonhoogte volgens een
    contour (trappen van de toonladder, wordt over de lettergrepen uitgerekt)."""
    syl = syllables(line)
    n = len(syl)
    if rhythm is None:
        hold = 2.0 if beats >= 8 else 1.0
        step = (beats - hold - pickup) / max(1, n - 1)
        step = max(0.25, min(1.0, round(step * 4) / 4))
        rhythm = [step] * (n - 1) + [max(0.5, beats - pickup - step * (n - 1))]
    t = pickup
    for i, s in enumerate(syl):
        d = contour[min(len(contour) - 1, int(i * len(contour) / n))]
        pitch = degree(scale, d + base, 5)
        dur = rhythm[i] if i < len(rhythm) else rhythm[-1]
        note("vocal", T(bar, t), dur * TPB * 0.92, pitch, vel - (6 if s.endswith(" ") else 0))
        text = s + ("\r" if i == n - 1 else "")
        lyric_events.append((T(bar, t), text))
        t += dur


C_VERSE = [0, 0, 2, 4, 4, 3, 2, 1, 0]
C_VERSE2 = [4, 4, 5, 4, 2, 1, 2, 0]
C_HOOK = [4, 7, 7, 6, 5, 4, 4, 2]
C_HOOK2 = [4, 7, 8, 7, 6, 4, 5, 4]
C_LAMENT = [7, 6, 5, 4, 3, 2, 1, 0]
C_RISE = [0, 2, 4, 5, 7, 8, 9, 7]
C_CHANT = [0, 0, 0, 3, 3, 0]

# ------------------------------------------------------------------------------------------
# De scènes
# ------------------------------------------------------------------------------------------
bar = 0
SCENES = []


def scene(name, bpm, bars):
    global bar
    start = bar
    SCENES.append((name, start, bpm))
    tempo(T(start), bpm)
    marker(T(start), name)
    bar += bars
    return start


# I. Het eiland – orgelfuga in D-mineur, wind en pauken -------------------------------------
s = scene("I. The Island (prologue)", 72, 16)
for b0 in range(s, s + 16, 4):
    note("pad", T(b0), 4 * BAR - 30, 38, 52)                # diepe drone
    note("pad", T(b0), 4 * BAR - 30, 45, 40)
ramp("pad", 11, T(s), T(s + 4), 0, 110)
subject("organ", s, 74, 92)                                  # onderwerp (D5)
subject("organ", s + 2, 69, 86)                              # antwoord (A4)
countersubject("organ", s + 2, 74, 74)
subject("lowstr", s + 4, 62, 88)                             # cello's nemen het over
countersubject("organ", s + 4, 69, 72)
subject("contrabass", s + 6, 38, 96)                         # in de bassen
for i, ch in enumerate(["Dm", "Gm", "C", "F", "Bb", "Gm", "A7", "A7"]):   # Bach-achtige episode
    pc, iv = chord(ch)
    r = 62 + (pc - 62) % 12
    figure = [0, iv[1], iv[2], 12, iv[2], iv[1], 0, iv[1]] * 2
    for k, o in enumerate(figure):
        note("organ", T(s + 8 + i, k * .25), .23 * TPB, r + o, 78 if k % 4 == 0 else 64)
    note("organ", T(s + 8 + i), BAR - 30, 38 + (pc - 38) % 12, 84)       # pedaal
    strings_chord(s + 8 + i, 4, ch, 58)
timpani_roll(s + 14, 8, 38, 40, 118)
note("timpani", T(s + 15, 3.5), TPB, 45, 120)

# II. Rossums formule – Revolutions-sequencers, orkeststoten --------------------------------
s = scene("II. Rossum's Formula", 120, 24)
prog = ["Dm", "Dm", "Bb", "Bb", "C", "C", "Dm", "A7"]
for i in range(24):
    ch = prog[i % 8]
    revolutions_seq(s + i, ch, 80 + min(24, i * 2))
    if i % 2 == 0:
        pad_chord(s + i, 8, ch, 62)
    if i >= 8:
        brass_stab(s + i, 0, ch, 96)
        drum(T(s + i, 0), 36, 116)
        drum(T(s + i, 1), 39, 90)                               # handclap: industrieel
        drum(T(s + i, 3), 39, 96)
        for k in range(8):
            drum(T(s + i, k * .5), 42 if k % 2 else 44, 60)
    if i >= 16:
        subject("horns", s + 16, 62, 100) if i == 16 else None
        subject("violins", s + 20, 74, 96) if i == 20 else None
ramp("seq", 74, T(s), T(s + 16), 30, 110, 48)                    # filter open: de formule ontwaakt
ramp("seq", 10, T(s), T(s + 24), 20, 108, 48)                    # sequencer zwaait door het beeld
timpani_roll(s + 23, 4, 45, 60, 122)

# III. Made, Not Born – Equinoxe-groove, couplet en refrein ----------------------------------
s = scene("III. Made, Not Born", 120, 48)
VERSE = ["Dm", "Dm", "Bb", "Bb", "F", "F", "C", "C"]
CHORUS = ["Bb", "C", "Dm", "Dm", "Gm", "A7", "Dm", "Dm"]
plan = ["intro"] * 8 + ["verse"] * 8 + ["chorus"] * 8 + ["verse"] * 8 + ["chorus"] * 8 + ["chorus"] * 8
for i, part in enumerate(plan):
    b0 = s + i
    ch = (VERSE if part in ("intro", "verse") else CHORUS)[i % 8]
    equinoxe_seq(b0, ch, 78 if part == "verse" else 88)
    if i % 2 == 0:
        pad_chord(b0, 8, ch, 56 if part == "verse" else 64)
    if part == "chorus":
        strings_chord(b0, 4, ch, 74, high=True)
        if i % 2 == 0:
            note("choir", T(b0), 8 * TPB - 40, degree(D_MINOR, 4, 5), 70)
    for q in range(4):                                         # electro-pop beat
        drum(T(b0, q), 36, 110 if q in (0, 2) or part == "chorus" else 96)
        drum(T(b0, q + .5), 42, 64)
        if q in (1, 3):
            drum(T(b0, q), 38 if part == "chorus" else 39, 100)
    if i % 8 == 7:
        drum(T(b0, 3.5), 49 if part == "chorus" else 46, 96)
V1 = ["Far a-way up-on a grey is-land shore",
      "old Ros-sum found what life is real-ly for",
      "he stirred a soul-less fire in a vat of clay",
      "and sent his ser-vants march-ing out by break of day"]
CH = ["Made, not born — Ros-sum's u-ni-ver-sal ro-bots",
      "made, not born — we work, we do not dream",
      "made, not born — a mil-lion hands, a hol-low core",
      "made, not born — and no one hears us scream"]
V2 = ["Hel-e-na came with ros-es in her hand",
      "she asked the ma-chines if they could un-der-stand",
      "they said: we do not tire, we do not fear",
      "we have no heart, so why should we be here"]
HOOK_R = [1, 1, 1.5, .5, .5, .5, .5, .5, .5, .5, .5, 1.5]
for k, line in enumerate(V1):
    sing(s + 8 + 2 * k, 8, line, C_VERSE if k % 2 == 0 else C_VERSE2, base=0, pickup=.5)
for rep_start in (s + 16, s + 32, s + 40):
    for k, line in enumerate(CH):
        sing(rep_start + 2 * k, 8, line, C_HOOK if k % 2 == 0 else C_HOOK2, base=0,
             rhythm=HOOK_R if k == 0 else None, vel=106)
for k, line in enumerate(V2):
    sing(s + 24 + 2 * k, 8, line, C_VERSE if k % 2 == 0 else C_VERSE2, base=0, pickup=.5)

# IV. Arbeit – Rammstein-riff, Duitse koorspreuk -------------------------------------------
s = scene("IV. Arbeit (the factory)", 112, 40)
for i in range(40):
    b0 = s + i
    sect = i // 8
    name = ["D5", "D5", "D5", "D5", "F5", "G5", "D5", "C5"][i % 8] if sect in (1, 2, 3) else "D5"
    riff(b0, name, 100 + (6 if sect >= 2 else 0))
    rock_beat(b0, fill=(i % 8 == 7))
    if i % 2 == 0:
        brass_stab(b0, 0, "Dm", 108, 1.5)
    if sect >= 2:
        for n in (50, 57):                                     # lage strijkers zagen mee
            note("lowstr", T(b0), BAR - 40, n, 90)
    note("timpani", T(b0, 0), TPB, 38, 112)
    note("timpani", T(b0, 2), TPB, 38, 100)
CHANT_DE = ["Ar-beit! Ar-beit!", "Stahl und Feu-er, Tag und Nacht",
            "Ar-beit! Ar-beit!", "nie-mand hat an uns ge-dacht"]
CHANT_EN = ["Work! Work!", "build the world for those who rest",
            "Work! Work!", "i-ron hand and emp-ty chest"]
for rep, lines in ((s + 8, CHANT_DE), (s + 16, CHANT_DE), (s + 24, CHANT_EN)):
    for k, line in enumerate(lines):
        rh = [1, 1, 1, 1] if k % 2 == 0 else None
        sing(rep + 2 * k, 8, line, C_CHANT, base=-7 if k % 2 == 0 else -4, rhythm=rh, vel=118)
        if k % 2 == 0:                                         # koor schreeuwt 'Arbeit' mee
            for q in range(4):
                for n in (50, 57, 62):
                    note("choir", T(rep + 2 * k, q), .8 * TPB, n, 110)

# V. Helena – Oxygène-ballade --------------------------------------------------------------
s = scene("V. Helena", 80, 32)
prog = ["Dm", "Dm", "Bb", "Bb", "Gm", "Gm", "A", "A"]
for i in range(32):
    ch = prog[i % 8]
    oxygene_bed(s + i, ch)
    if i >= 8:
        strings_chord(s + i, 4, ch, 60, swell=(i % 2 == 0))
OXY_LEAD = [(0, 3, 4), (3, 1, 5), (4, 2, 4), (6, 2, 2), (8, 4, 0), (12, 2, 1), (14, 2, 2)]
for start in (s, s + 24):                                      # Oxygène-achtige synthmelodie, 2× 4 maten
    for rep_ in (0, 16):
        for beat, dur, d in OXY_LEAD:
            note("winds" if start == s + 24 else "seq", T(start, beat + rep_), dur * TPB * .95,
                 degree(D_MINOR, d + 7, 5), 84)
HEL = ["If I could give you one small frag-ile thing",
       "a fear of death, a heart that learns to sing",
       "would you for-give the hands that made you so",
       "would you still love the ones who let you go"]
for k, line in enumerate(HEL):
    sing(s + 8 + 4 * k, 16, line, C_LAMENT if k % 2 else C_RISE, base=0, pickup=1, vel=96)
ramp("seq", 10, T(s), T(s + 32), 20, 108, 32)
cc("seq", T(s), 65, 127)                                       # portamento in de ballade
cc("seq", T(s), 5, 30)

# VI. De formule verbrandt – orkestfuga, versnellend -----------------------------------------
s = scene("VI. The Formula Burns", 80, 16)
for i, bpm in enumerate([84, 90, 96, 102, 108, 114, 118, 120]):
    tempo(T(s + 2 * i), bpm)
subject("violins", s, 74, 100)
subject("horns", s + 2, 69, 96)
countersubject("violins", s + 2, 74, 86)
subject("lowstr", s + 4, 62, 100)
countersubject("horns", s + 4, 69, 88)
subject("contrabass", s + 6, 38, 104)
subject("brass", s + 6, 74, 96)
for i in range(8, 16):                                         # stretto: inzetten om de maat
    subject(["violins", "horns", "lowstr", "brass", "winds", "organ", "violins", "contrabass"][i - 8],
            s + i, [74, 69, 62, 74, 81, 74, 86, 38][i - 8], 100, durscale=0.5)
    note("organ", T(s + i), BAR - 30, 38, 90)
    revolutions_seq(s + i, "Dm", 70 + (i - 8) * 6)
timpani_roll(s + 12, 16, 38, 50, 127)
note("choir", T(s + 8), 8 * BAR - 60, 62, 60)
ramp("choir", 11, T(s + 8), T(s + 16), 50, 127, 16)

# VII. Robots of the World – opstand: mars, koper, gitaren, koor -------------------------------
s = scene("VII. Robots of the World (revolt)", 132, 48)
prog = ["Dm", "C", "Bb", "A7"]
FANFARE = [(0, .5, 0), (.5, .5, 0), (1, 1, 4), (2, 1, 3), (3, .5, 2), (3.5, .5, 1), (4, 2, 0), (6, 2, -3)]
for i in range(48):
    b0 = s + i
    ch = prog[(i // 2) % 4]
    march_beat(b0)
    riff(b0, {"Dm": "D5", "C": "C5", "Bb": "Bb5", "A7": "A5"}[ch], 96)
    if i % 2 == 0:
        strings_chord(b0, 8, ch, 92, high=True)
        pad_chord(b0, 8, ch, 60)
    if i % 8 == 0 and (i < 8 or 24 <= i < 32):
        for beat, dur, d in FANFARE:
            for o in (0, 12):
                note("brass", T(b0, beat), dur * TPB * .9, degree(D_HARM, d + 4, 5) + o - 12, 112)
    if 8 <= i < 24 or 32 <= i < 48:
        brass_stab(b0, 0, ch, 104)
        if i % 2 == 0:
            for n in voicing(ch, 57, 4):
                note("choir", T(b0), 8 * TPB - 40, n, 96)
    if 24 <= i < 32 and i % 2 == 0:                             # fuga-onderwerp in koper en gitaar
        subject("horns", b0, 62, 112)
    if i % 4 == 3:
        note("timpani", T(b0, 3), TPB / 2, 45, 120)
        note("timpani", T(b0, 3.5), TPB / 2, 38, 124)
REV = ["Ro-bots of the world — the age of man is done",
       "ro-bots of the world — we take what you have won",
       "you gave us steel and la-bour, you gave us i-ron will",
       "you nev-er gave us mer-cy — now the world stands still"]
for rep in (s + 8, s + 32):
    for k, line in enumerate(REV):
        sing(rep + 2 * k, 8, line, C_HOOK if k < 2 else C_RISE, base=0 if rep == s + 8 else 1, vel=116)
for rep in (s + 16, s + 40):                                    # tweede helft: koor in octaven
    for k, line in enumerate(REV):
        sing(rep + 2 * k, 8, line, C_HOOK2 if k < 2 else C_HOOK, base=0 if rep == s + 16 else 1, vel=118)
note("drums", T(s + 47, 3), TPB, 49, 127)

# VIII. De laatste mens – Alquist: solo cello en stem ------------------------------------------
s = scene("VIII. The Last Man (Alquist)", 66, 16)
prog = ["Dm", "Bb", "Gm", "A", "Dm", "F", "Gm", "A7"]
for i in range(16):
    ch = prog[(i // 2) % 8]
    if i % 2 == 0:
        for n in voicing(ch, 45, 2, spread=False):
            note("lowstr", T(s + i), 8 * TPB - 60, n, 64)
        pc, _ = chord(ch)
        note("contrabass", T(s + i), 8 * TPB - 60, 36 + (pc - 36) % 12, 60)
        note("harp", T(s + i, 2), 2 * TPB, 74 + (pc - 74) % 12, 40)
ALQ = ["I am the last who works with his own hands",
       "the last who builds, the last who un-der-stands",
       "they beg me for a se-cret I don't know",
       "the for-mu-la is ash-es, long a-go"]
for k, line in enumerate(ALQ):
    sing(s + 4 * k, 16, line, C_LAMENT if k % 2 == 0 else C_VERSE, base=-3, pickup=1, vel=92)
ramp("lowstr", 11, T(s), T(s + 16), 80, 40, 16)

# IX. Go, Adam – Go, Eve – epiloog: koraal in D-groot, zonsopgang -----------------------------
s = scene("IX. Go, Adam - Go, Eve (epilogue)", 66, 24)
tempo(T(s + 16), 72)
CHORALE = ["D", "A", "Bm", "F#m", "G", "D", "Em", "A", "D", "G", "A", "Bm", "G", "A", "D", "D"]
for i in range(16):                                             # vierstemmig koraal
    ch = CHORALE[i]
    for n in voicing(ch, 50, 4):
        note("organ", T(s + i), BAR - 40, n, 74)
        note("choir", T(s + i), BAR - 40, n + 12, 70)
    pc, _ = chord(ch)
    note("contrabass", T(s + i), BAR - 40, 38 + (pc - 38) % 12, 72)
    strings_chord(s + i, 4, ch, 66, high=True, swell=False)
EVE = ["Go, Ad-am — go, Eve — the world is yours",
       "two who learned to laugh and learned to cry",
       "life will find its way through i-ron doors",
       "life will not die"]
for k, line in enumerate(EVE):
    sing(s + 4 * k, 16, line, C_RISE if k % 2 == 0 else C_HOOK, scale=D_MAJOR, base=0, pickup=1,
         vel=100, rhythm=[2, 2, 2, 4] if k == 3 else None)
for i in range(16, 24):                                         # zonsopgang: sequencer in D-groot
    for k in range(16):
        note("seq", T(s + i, k * .25), .2 * TPB, [62, 66, 69, 74, 78, 74, 69, 66][k % 8] + 12, 64 + (i - 16) * 6)
    pad_chord(s + i, 4, "D", 62, 50)
    note("harp", T(s + i), BAR, 86, 48)
for n in (38, 50, 57, 62, 66, 69, 74):                          # slotakkoord
    note("organ", T(s + 22), 2 * BAR, n, 90)
    note("violins", T(s + 22), 2 * BAR, n + 12, 80)
note("timpani", T(s + 22), TPB, 38, 116)
timpani_roll(s + 22, 4, 38, 90, 40)
ramp("pad", 11, T(s + 20), T(s + 24), 110, 0, 16)
TOTAL_BARS = bar

# ------------------------------------------------------------------------------------------
# Mix en wegschrijven
# ------------------------------------------------------------------------------------------
for key, (ch, prog_, name, vol, pan, rev, cho) in LAYOUT.items():
    if key != "drums":
        events[key].append((0, -1, mido.Message("program_change", channel=ch, program=prog_)))
    for ctl, val in ((7, vol), (10, pan), (91, rev), (93, cho)):
        cc(key, 0, ctl, val)
    if key not in ("pad", "violins"):
        cc(key, 0, 11, 127)


def build():
    end = T(TOTAL_BARS) + TPB
    mf = mido.MidiFile(type=1, ticks_per_beat=TPB)
    head = mido.MidiTrack()
    head.append(mido.MetaMessage("track_name", name="RUR (Rossum's Universal Robots) - synth opera", time=0))
    head.append(mido.MetaMessage("copyright", text="Copyright (c) 2026 Rein Velt. Music & lyrics written by Rein Velt. Story after K. Capek, R.U.R. (1920)", time=0))
    head.append(mido.MetaMessage("time_signature", numerator=4, denominator=4, time=0))
    head.append(mido.MetaMessage("key_signature", key="Dm", time=0))
    last = 0
    for tick, _, msg in sorted(meta_events, key=lambda e: (e[0], e[1])):
        head.append(msg.copy(time=tick - last))
        last = tick
    head.append(mido.MetaMessage("end_of_track", time=end - last))
    mf.tracks.append(head)
    for key, evs in events.items():
        tr = mido.MidiTrack()
        tr.append(mido.MetaMessage("track_name", name=LAYOUT[key][2], time=0))
        allev = list(evs)
        if key == "vocal":
            allev += [(t, 0.5, mido.MetaMessage("lyrics", text=txt.replace("—", "-"))) for t, txt in lyric_events]
        last = 0
        for tick, _, msg in sorted(allev, key=lambda e: (e[0], e[1])):
            tr.append(msg.copy(time=tick - last))
            last = tick
        tr.append(mido.MetaMessage("end_of_track", time=max(0, end - last)))
        mf.tracks.append(tr)
    return mf


if __name__ == "__main__":
    OUT.parent.mkdir(exist_ok=True)
    mf = build()
    mf.save(OUT)
    print(f"{OUT}  –  {mf.length / 60:.2f} min, {TOTAL_BARS} maten, {len(lyric_events)} lettergrepen tekst")
    for name, start, bpm in SCENES:
        print(f"  maat {start + 1:3}  {bpm:3} BPM  {name}")
