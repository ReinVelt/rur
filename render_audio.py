#!/usr/bin/env python3
"""RUR (Rossum's Universal Robots) – audio-render met zang.

Maakt van midi/Reinrur.mid een MP3 met gezongen tekst:
  * orkest/synths via FluidSynth (FluidR3 GM-soundfont); de vocal-track wordt gedempt
  * zang: Piper-TTS spreekt elk woord uit, de WORLD-vocoder zet het op de noten van de vocal-track
    (medeklinkers houden hun lengte, klinkers worden uitgerekt, toonhoogte exact op de noot)
  * mensen (verteller, Helena, Alquist, Adam & Eve) zingen met natuurlijke stemmen,
    robots met een metalige vocoder-stem (vaste toonhoogte, zoemende excitatie, ringmodulatie, kamfilter)
Uitvoer: audio/Reinrur.mp3 (+ .wav, .lrc met gesynchroniseerde tekst, stems/ met zang en orkest apart)

Gebruik:  .venv/bin/python render_audio.py            volledige render (± 9 min)
          .venv/bin/python render_audio.py --remix    alleen opnieuw mixen uit audio/stems/ (± 1 min)
          .venv/bin/python render_audio.py --test     proef: scène III en V

Copyright © 2026 Rein Velt. Geschreven door Rein Velt. Alle rechten voorbehouden.
"""
import subprocess
import sys
import warnings
from functools import lru_cache
from pathlib import Path

import mido
import numpy as np
import pyworld as pw
import soundfile as sf
from scipy.signal import resample_poly, fftconvolve

warnings.filterwarnings("ignore")
from piper import PiperVoice  # noqa: E402

HERE = Path(__file__).resolve().parent
MID = HERE / "midi" / "Reinrur.mid"
OUT = HERE / "audio"
STEMS = OUT / "stems"
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
SR = 44100
FP = 5.0                       # WORLD-frameperiode (ms)
VOICES = {
    "amy": HERE / "voices" / "en_US-amy-medium.onnx",
    "ryan": HERE / "voices" / "en_US-ryan-high.onnx",
    "alan": HERE / "voices" / "en_GB-alan-medium.onnx",
    "thorsten": HERE / "voices" / "de_DE-thorsten-medium.onnx",
}


# --------------------------------------------------------------------------------------
# MIDI inlezen: lettergrepen met noot, tijd en scène
# --------------------------------------------------------------------------------------
def tempo_map(mf):
    tm = sorted({(sum(m.time for m in t[:i + 1]), m.tempo) for t in mf.tracks
                 for i, m in enumerate(t) if m.type == "set_tempo"})
    segs, secs = [], 0.0
    for i, (tick, tempo) in enumerate(tm):
        if segs:
            pt, ps, ptempo = segs[-1]
            secs = ps + mido.tick2second(tick - pt, mf.ticks_per_beat, ptempo)
        segs.append((tick, secs, tempo))
    if not segs or segs[0][0] > 0:
        segs.insert(0, (0, 0.0, 500000))

    def t2s(tick):
        seg = max((s for s in segs if s[0] <= tick), key=lambda s: s[0])
        return seg[1] + mido.tick2second(tick - seg[0], mf.ticks_per_beat, seg[2])
    return t2s


def load_song(path):
    mf = mido.MidiFile(path)
    t2s = tempo_map(mf)
    markers = []
    for t in mf.tracks:
        now = 0
        for m in t:
            now += m.time
            if m.type == "marker":
                markers.append((t2s(now), m.text))
    vocal = next(t for t in mf.tracks if t.name.startswith("Vocal"))
    now, lyr, on, notes = 0, {}, {}, []
    for m in vocal:
        now += m.time
        if m.type == "lyrics":
            lyr[now] = m.text
        elif m.type == "note_on" and m.velocity:
            on[m.note] = (now, m.velocity)
        elif m.type in ("note_off", "note_on") and m.note in on:
            st, vel = on.pop(m.note)
            notes.append((st, now, m.note, vel))
    syl = []
    for st, en, n, vel in sorted(notes):
        text = lyr.get(st, "")
        t0 = t2s(st)
        scene = max((mk for mk in markers if mk[0] <= t0 + 1e-6), key=lambda mk: mk[0])[1]
        syl.append(dict(t=t0, dur=t2s(en) - t0, note=n, vel=vel, text=text, scene=scene))
    return syl, markers, mf.length


def lines_of(syl):
    """Lettergrepen → regels (een regel eindigt op '\\r') → woorden (eindigen op spatie)."""
    lines, cur = [], []
    for s in syl:
        cur.append(s)
        if "\r" in s["text"]:
            lines.append(cur)
            cur = []
    if cur:
        lines.append(cur)
    out = []
    for line in lines:
        words, w = [], []
        for s in line:
            w.append(s)
            if s["text"].rstrip("\r").endswith(" ") or "\r" in s["text"]:
                words.append(w)
                w = []
        if w:
            words.append(w)
        out.append(words)
    return out


# --------------------------------------------------------------------------------------
# Rolverdeling (mens / robot) per scène en regel
# --------------------------------------------------------------------------------------
def cast(scene, line_text, idx_in_scene):
    """→ lijst van (stem, robot?, transpositie, gain) – meerdere = koor/duet."""
    lt = line_text.lower()
    if scene.startswith("III."):
        if lt.startswith("made, not born"):
            return [("alan", True, 0, 1.0), ("alan", True, -12, 0.55), ("ryan", True, 0, 0.5)]
        return [("ryan", False, 0, 1.0)]                                # verteller
    if scene.startswith("IV."):
        if any(w in lt for w in ("arbeit", "stahl", "niemand")):
            return [("thorsten", True, 0, 1.0), ("thorsten", True, -12, 0.6), ("alan", True, 12, 0.25)]
        return [("alan", True, 0, 1.0), ("alan", True, -12, 0.6)]
    if scene.startswith("V. "):
        return [("amy", False, 0, 1.0)]                                 # Helena
    if scene.startswith("VII."):
        return [("alan", True, 0, 1.0), ("alan", True, -12, 0.6), ("thorsten", True, 7, 0.3)]
    if scene.startswith("VIII."):
        return [("ryan", False, 0, 1.0)]                                # Alquist
    if scene.startswith("IX."):
        return [[("ryan", False, 0, 1.0)], [("amy", False, 0, 1.0)],     # Adam / Eve
                [("ryan", False, 0, 0.8), ("amy", False, 0, 0.8)],
                [("amy", False, 0, 0.8), ("ryan", False, -12, 0.7)]][min(idx_in_scene, 3)]
    return [("ryan", False, 0, 1.0)]


RANGE = {"amy": (57, 79), "ryan": (45, 67), "alan": (40, 76), "thorsten": (40, 76)}


def fit_range(voice, note):
    lo, hi = RANGE[voice]
    while note > hi:
        note -= 12
    while note < lo:
        note += 12
    return note


# --------------------------------------------------------------------------------------
# Spraak → zang (WORLD)
# --------------------------------------------------------------------------------------
_voices = {}


def piper_voice(name):
    if name not in _voices:
        _voices[name] = PiperVoice.load(str(VOICES[name]))
    return _voices[name]


@lru_cache(maxsize=4096)
def speak(voice, word):
    """Eén woord uitspreken; geeft (audio float64, samplerate), stilte aan de randen weg."""
    v = piper_voice(voice)
    chunks = list(v.synthesize(word))
    x = np.concatenate([c.audio_float_array for c in chunks]).astype(np.float64)
    fs = chunks[0].sample_rate
    env = np.abs(x) > 0.02 * np.max(np.abs(x))
    idx = np.nonzero(env)[0]
    if len(idx):
        x = x[max(0, idx[0] - int(0.01 * fs)): idx[-1] + int(0.02 * fs)]
    return x, fs


@lru_cache(maxsize=4096)
def analyse(voice, word):
    x, fs = speak(voice, word)
    f0, t = pw.dio(x, fs, frame_period=FP)
    f0 = pw.stonemask(x, f0, t, fs)
    sp = pw.cheaptrick(x, f0, t, fs)
    ap = pw.d4c(x, f0, t, fs)
    return f0, sp, ap, fs


def syllable_bounds(voiced, n):
    """Verdeel de frames van een woord over n lettergrepen op basis van stemhebbende stukken."""
    T = len(voiced)
    runs, i = [], 0
    while i < T:
        if voiced[i]:
            j = i
            while j < T and voiced[j]:
                j += 1
            if j - i >= 3:
                runs.append((i, j))
            i = j
        else:
            i += 1
    if n <= 1 or not runs:
        return [(0, T)]
    if len(runs) >= n:                                   # de n grootste stemhebbende stukken als kernen
        runs = sorted(sorted(runs, key=lambda r: r[1] - r[0])[-n:])
        cuts = [0] + [(runs[k][1] + runs[k + 1][0]) // 2 for k in range(n - 1)] + [T]
    else:                                                 # te weinig: het stemhebbende deel gelijk verdelen
        a, b = runs[0][0], runs[-1][1]
        cuts = [0] + [a + (b - a) * k // n for k in range(1, n)] + [T]
    return [(cuts[k], cuts[k + 1]) for k in range(n)]


def midi_hz(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def sing_word(voice, word_syl, robot, transpose, prev_hz):
    """Zingt één woord over zijn noten. Geeft (audio @ fs, starttijd in s, fs, laatste frequentie)."""
    text = "".join(s["text"] for s in word_syl).replace("\r", "").strip(" ,.!?;:—-")
    text = text or "ah"
    f0, sp, ap, fs = analyse(voice, text)
    voiced = f0 > 0
    parts = syllable_bounds(voiced, len(word_syl))
    frames_per_s = 1000.0 / FP
    F0, SP, AP = [], [], []
    onset_s = 0.0
    hz_prev = prev_hz
    for k, ((a, b), s) in enumerate(zip(parts, word_syl)):
        v = voiced[a:b]
        vi = np.nonzero(v)[0]
        if len(vi):
            on, core_a, core_b = vi[0], a + vi[0], a + vi[-1] + 1
        else:
            on, core_a, core_b = 0, a, b
        onset = list(range(a, core_a))
        coda = list(range(core_b, b)) if k == len(parts) - 1 else []
        if k == 0:
            onset_s = len(onset) / frames_per_s                # medeklinker vóór de tel
        target = max(4, int(round(s["dur"] * frames_per_s)) - len(coda) - (len(onset) if k else 0))
        core_idx = np.linspace(core_a, core_b - 1, target).round().astype(int) if core_b > core_a else \
            np.full(target, a)
        idx = onset + list(core_idx) + coda
        note = fit_range(voice, s["note"]) + transpose
        hz = midi_hz(note)
        f = np.zeros(len(idx))
        core_start = len(onset)
        for i in range(len(idx)):
            if core_start <= i < core_start + target:
                tt = (i - core_start) / frames_per_s
                cur = hz
                if not robot:
                    if hz_prev and tt < 0.06:                  # portamento vanaf de vorige noot
                        cur = hz_prev * (hz / hz_prev) ** (tt / 0.06)
                    if tt > 0.25:                              # vibrato op lange noten
                        depth = min(1.0, (tt - 0.25) / 0.3) * 0.022
                        cur *= 2 ** (depth * np.sin(2 * np.pi * 5.6 * tt))
                f[i] = cur
            else:
                f[i] = 0.0 if not voiced[idx[i]] else hz
        F0.append(f)
        SP.append(sp[idx])
        A = ap[idx].copy()
        if robot:
            A[f > 0] = 0.001                                   # zoemende, puur periodieke excitatie
        AP.append(A)
        hz_prev = hz
    F0, SP, AP = np.concatenate(F0), np.concatenate(SP), np.concatenate(AP)
    y = pw.synthesize(F0, np.ascontiguousarray(SP), np.ascontiguousarray(AP), fs, FP)
    y = y / (np.sqrt(np.mean(y ** 2)) + 1e-9) * 0.12
    fade = min(len(y) // 4, int(0.01 * fs))
    if fade:
        y[:fade] *= np.linspace(0, 1, fade)
        y[-fade:] *= np.linspace(1, 0, fade)
    return y, word_syl[0]["t"] - onset_s, fs, hz_prev


def robotize(y, sr):
    t = np.arange(len(y)) / sr
    y = y * (0.55 + 0.45 * np.sin(2 * np.pi * 73 * t))          # ringmodulatie
    d = int(0.0045 * sr)                                       # metalig kamfilter
    out = y.copy()
    out[d:] += 0.55 * out[:-d]
    q = 2 ** 7                                                 # lichte bit-crush
    return np.round(out * q) / q


def reverb_ir(sr, secs=2.2, seed=7):
    rng = np.random.default_rng(seed)
    n = int(secs * sr)
    ir = rng.standard_normal(n) * np.exp(-np.linspace(0, 7.5, n))
    ir[0] = 1.0
    return ir / np.sqrt(np.sum(ir ** 2))


# --------------------------------------------------------------------------------------
# Render
# --------------------------------------------------------------------------------------
def render_vocals(syl, length_s, only_scene=None):
    human = np.zeros((int((length_s + 5) * SR), 2))
    robot = np.zeros_like(human)
    lines = lines_of(syl)
    count = {}
    for line in lines:
        scene = line[0][0]["scene"]
        if only_scene and not scene.startswith(only_scene):
            continue
        idx = count.get(scene, 0)
        count[scene] = idx + 1
        text = "".join(s["text"] for w in line for s in w).replace("\r", "")
        for voice, is_robot, transpose, gain in cast(scene, text, idx):
            prev = None
            pan = {"amy": 0.42, "ryan": 0.58, "alan": 0.5, "thorsten": 0.5}[voice]
            if is_robot and transpose:
                pan = 0.25 if transpose < 0 else 0.75                  # koorlagen links/rechts
            for word in line:
                y, start, fs, prev = sing_word(voice, word, is_robot, transpose, prev)
                y = resample_poly(y, SR, fs)
                vel = np.mean([s["vel"] for s in word]) / 110
                i0 = max(0, int(start * SR))
                seg = y[: max(0, len(human) - i0)] * gain * vel
                buf = robot if is_robot else human
                buf[i0:i0 + len(seg), 0] += seg * np.sqrt(1 - pan)
                buf[i0:i0 + len(seg), 1] += seg * np.sqrt(pan)
        print(f"  {scene[:28]:28} {text[:60]}", flush=True)
    for ch in range(2):
        robot[:, ch] = robotize(robot[:, ch], SR)
    ir = reverb_ir(SR)
    wet_h = np.stack([fftconvolve(human[:, c], ir)[:len(human)] for c in range(2)], 1)
    wet_r = np.stack([fftconvolve(robot[:, c], ir * 0.8)[:len(robot)] for c in range(2)], 1)
    return human + 0.28 * wet_h + robot + 0.22 * wet_r


def render_instruments(wav):
    mf = mido.MidiFile(MID)
    inst = mido.MidiFile(type=1, ticks_per_beat=mf.ticks_per_beat)
    for t in mf.tracks:
        if t.name.startswith("Vocal"):                         # zangpartij: echte stem i.p.v. GM-'voice'
            t = mido.MidiTrack([m for m in t if m.is_meta])
        inst.tracks.append(t)
    tmp = OUT / "_instrumental.mid"
    inst.save(tmp)
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.55", "-r", str(SR), "-o", "synth.reverb.active=1",
                    "-o", "synth.chorus.active=1", "-F", str(wav), SF2, str(tmp)], check=True)
    tmp.unlink()


def write_lrc(syl, path):
    lines = lines_of(syl)
    with open(path, "w", encoding="utf-8") as f:
        f.write("[ti:RUR (Rossum's Universal Robots)]\n[ar:Rein Velt]\n[al:RUR (Rossum's Universal Robots)]\n[au:Rein Velt]\n[by:Rein Velt]\n")
        for line in lines:
            t = line[0][0]["t"]
            text = "".join(s["text"] for w in line for s in w).replace("\r", "").strip()
            f.write(f"[{int(t // 60):02d}:{t % 60:05.2f}]{text}\n")


def mix_stems(inst, voc, markers, sr=SR, above_db=3.0):
    """Zang per scène op ≈ +3 dB boven het orkest zetten (gemeten op de actieve zangstukken),
    met vloeiende overgangen; daarna zachte limiter en normaliseren naar −1 dBFS."""
    n = max(len(inst), len(voc))
    I = np.zeros((n, 2)); V = np.zeros((n, 2))
    I[:len(inst)] = inst / (np.abs(inst).max() + 1e-9)
    V[:len(voc)] = voc / (np.abs(voc).max() + 1e-9)
    rms = lambda x: np.sqrt(np.mean(x ** 2)) + 1e-9            # noqa: E731
    gain = np.ones(n)
    bounds = [int(m[0] * sr) for m in markers] + [n]
    for a, b in zip(bounds, bounds[1:]):
        v = V[a:b]
        act = np.abs(v).max(1) > 1e-3
        if act.sum() < sr:                                     # (bijna) instrumentale scène
            continue
        want = rms(I[a:b]) * 10 ** (above_db / 20)
        gain[a:b] = np.clip(want / rms(v[act]), 0.5, 6.0)
    k = int(0.8 * sr)                                          # overgangen gladstrijken
    gain = np.convolve(np.pad(gain, (k, k), mode="edge"), np.ones(k) / k, mode="same")[k:-k]
    mix = 0.72 * I + 0.72 * V * gain[:, None]
    mix = np.tanh(1.4 * mix / np.abs(mix).max()) / np.tanh(1.4)
    mix = mix / np.abs(mix).max() * 0.89
    end = np.nonzero(np.abs(mix).max(1) > 1e-4)[0][-1] + sr
    return mix[:end]


def export(mix, syl):
    with sf.SoundFile(OUT / "Reinrur.wav", "w", SR, mix.shape[1], subtype="PCM_16") as f:
        f.title, f.artist, f.album = "RUR (Rossum's Universal Robots)", "Rein Velt", "RUR (Rossum's Universal Robots)"
        f.copyright, f.date = "Copyright (c) 2026 Rein Velt", "2026"
        f.comment = "Written by Rein Velt. After Karel Capek, R.U.R. (1920)."
        f.write(mix)
    write_lrc(syl, OUT / "Reinrur.lrc")
    lyrics = open(OUT / "Reinrur.lrc", encoding="utf-8").read()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(OUT / "Reinrur.wav"), "-codec:a", "libmp3lame",
                    "-b:a", "320k", "-id3v2_version", "3",
                    "-metadata", "title=RUR (Rossum's Universal Robots)", "-metadata", "artist=Rein Velt",
                    "-metadata", "album_artist=Rein Velt", "-metadata", "composer=Rein Velt",
                    "-metadata", "lyricist=Rein Velt", "-metadata", "copyright=© 2026 Rein Velt",
                    "-metadata", "date=2026",
                    "-metadata", "album=RUR (Rossum's Universal Robots)", "-metadata", "genre=Synth / Orchestral",
                    "-metadata", "comment=Written by Rein Velt. After Karel Capek, R.U.R. (1920). Voices: Piper TTS + WORLD vocoder.",
                    "-metadata", f"lyrics={lyrics}", str(OUT / "Reinrur.mp3")], check=True)
    print("klaar:", OUT / "Reinrur.mp3", f"{len(mix) / SR / 60:.2f} min")


def main():
    STEMS.mkdir(parents=True, exist_ok=True)
    test = "--test" in sys.argv
    syl, markers, length = load_song(MID)
    if "--remix" in sys.argv:                                  # alleen opnieuw mixen vanuit de stems
        inst, _ = sf.read(STEMS / "instrumental.wav")
        voc, _ = sf.read(STEMS / "vocals.wav")
        export(mix_stems(inst, voc, markers), syl)
        return
    print(f"{len(syl)} lettergrepen, {len(markers)} scènes, {length / 60:.1f} min")
    if test:                                                   # snelle proef: scène III en V
        for sc in ("III.", "V. "):
            v = render_vocals(syl, length, only_scene=sc)
            nz = np.nonzero(np.abs(v).max(1) > 1e-4)[0]
            seg = v[max(0, nz[0] - SR): nz[-1] + SR] if len(nz) else v[:SR]
            sf.write(OUT / f"test_{sc.strip('. ')}.wav", seg / (np.abs(seg).max() + 1e-9) * 0.9, SR)
        print("proef klaar:", sorted(p.name for p in OUT.glob("test_*.wav")))
        return
    print("orkest renderen (FluidSynth)…")
    render_instruments(STEMS / "instrumental.wav")
    inst, sr = sf.read(STEMS / "instrumental.wav")
    print("zang synthetiseren…")
    voc = render_vocals(syl, length)
    mix = mix_stems(inst, voc, markers)
    sf.write(STEMS / "vocals.wav", voc / (np.abs(voc).max() + 1e-9) * 0.9, SR, subtype="PCM_16")
    export(mix, syl)


if __name__ == "__main__":
    main()
