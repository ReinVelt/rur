# RUR (Rossum's Universal Robots) – a synth opera in nine scenes

*RUR* is an original synth opera after Karel Čapek's play *R.U.R. – Rossum's Universal Robots* (1920).
The music is in the spirit of Jean-Michel Jarre (*Revolutions*, *Oxygène*, *Equinoxe*), with
Bach-style counterpoint and a touch of Rammstein. It's written for orchestra, synthesizers and
voices (human and robot). Music and lyrics written by Rein Velt (2026).

**Running time:** about 11 minutes. **Key:** D minor → D major.

| Scene | Tempo | Content |
|---|---|---|
| I. The Island | 72 | Organ fugue on the "Rossum theme" |
| II. Rossum's Formula | 120 | *Revolutions*-style sequencers, orchestral stabs |
| III. Made, Not Born | 120 | *Equinoxe* groove – narrator verses, robot chorus |
| IV. Arbeit | 112 | Heavy riff, German/English robot chant |
| V. Helena | 80 | *Oxygène*-like ballad (Helena) |
| VI. The Formula Burns | 80 → 120 | Orchestral fugue, accelerating |
| VII. Robots of the World | 132 | Revolt march – brass, guitars, robot choir |
| VIII. The Last Man | 66 | Alquist, cellos and solo voice |
| IX. Go, Adam – Go, Eve | 66 → 72 | D-major chorale, sunrise |

## Files

| Path | What it is |
|---|---|
| `midi/Reinrur.mid` | The composition: 16 tracks (orchestra, synths, guitar, drums, vocal) with lyrics and scene markers |
| `audio/Reinrur.mp3` | Rendered version with sung voices (320 kbps, lyrics in the tags) |
| `audio/Reinrur.wav` | Same mix, lossless (16-bit / 44.1 kHz) |
| `audio/Reinrur.lrc` | Lyrics with timestamps (for music players) |
| `video/Reinrur.mp4` | Video clip *RUR (Rossum's Universal Robots)*: 1080p spectrum visuals, karaoke subtitles with role names, scene titles, plus a switchable subtitle track |
| `video/Reinrur.ass`, `video/Reinrur.srt` | The subtitles separately (karaoke ASS / plain SRT) |
| `audio/stems/` | Vocals and orchestra as separate tracks (for remixing) |
| `score/Reinrur.pdf` | Booklet: title page, synopsis, libretto with roles, vocal score with chord symbols |
| `score/Reinrur.ly` | LilyPond source of the booklet |
| `score/Reinrur_full_score.musicxml` | Full score (16 parts, lyrics in the vocal part) for MuseScore, Dorico or Sibelius |
| `voices/` | Piper TTS voice models (amy, ryan, alan, thorsten) |

## Regenerating

One-time setup:

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
sudo apt install fluidsynth fluid-soundfont-gm ffmpeg lilypond
```

Then:

```sh
.venv/bin/python compose_reinrur.py        # composition   → midi/Reinrur.mid
.venv/bin/python render_audio.py           # audio + voices → audio/  (about 9 min)
.venv/bin/python render_audio.py --remix   # remix only from audio/stems/ (about 1 min)
.venv/bin/python render_score.py           # booklet + full score → score/
.venv/bin/python render_video.py           # video clip → video/  (about 40 min; --preview N for the first N s)
```

## How the voices are made

1. Each word is spoken by the neural voice model [Piper](https://github.com/rhasspy/piper).
2. The [WORLD](https://github.com/mmorise/World) vocoder sets it onto the notes of the vocal track.
   Consonants keep their natural length, while vowels are stretched to the note length. The pitch
   lands exactly on the note, with a glide between notes and vibrato on long notes.
3. Human roles sing with natural voices:
   - Narrator: *ryan*
   - Helena / Eve: *amy*
   - Alquist / Adam: *ryan*
4. Robot voices use a straight pitch without vibrato, buzzy excitation, ring modulation, a metallic
   comb filter and an octave-lower double. *alan* sings in English, *thorsten* in German.
5. The orchestra is rendered with FluidSynth and the FluidR3 GM soundfont. In the mix, the vocals
   are balanced per scene to sit 3 dB above the orchestra.

The cast per scene is defined in `render_audio.py` (`cast()`).

## Linked project

The live player in `../provsmini` plays this MIDI on a Behringer Pro VS Mini, a Donner B1 and a
Roland E-4, using the link `provsmini/tracks/Reinrur.mid → reinrur/midi/Reinrur.mid`. The Pro VS
Mini changes sound per scene, the B1 plays the synth bass, the E-4 sings the vocal line, and the
lyrics appear in the Karaoke tab.

## Credits

- Music, lyrics and code: written by Rein Velt.
- Story after Karel Čapek, *R.U.R.* (1920, public domain). Music and lyrics are original.
- Voice models: Piper / rhasspy, under the licences of the individual voices (see
  `voices/*.onnx.json`).
- Soundfont: FluidR3 GM.

## Copyright

Copyright © 2026 Rein Velt. Written by Rein Velt. All rights reserved.

The copyright notice is embedded in the MIDI file (copyright meta event), the MP3 (ID3 artist,
composer, lyricist, copyright), the WAV (INFO chunk), the LRC tags, the PDF booklet footer, the
MusicXML score and the video (title/credits and MP4 tags).
