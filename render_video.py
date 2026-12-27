#!/usr/bin/env python3
"""RUR (Rossum's Universal Robots) – videoclip met ondertitels.

Maakt uit audio/Reinrur.mp3 en de tekst in midi/Reinrur.mid:
  * video/Reinrur.ass   – karaoke-ondertitels (per lettergreep oplichtend, met rolnaam),
                          scènetitels, titel- en aftiteling
  * video/Reinrur.srt   – gewone ondertitels (per regel)
  * video/Reinrur.mp4   – 1920×1080 clip: spectrum-visualisatie (showcqt), ingebrande karaoke,
                          AAC-audio en een uitschakelbaar ondertitelspoor (SRT)

Gebruik:  .venv/bin/python render_video.py [--preview SECONDEN]   (preview: alleen de eerste N s)

Copyright © 2026 Rein Velt. Geschreven door Rein Velt. Alle rechten voorbehouden.
"""
import subprocess
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
import render_audio as A  # noqa: E402
from render_score import singer  # noqa: E402

HERE = Path(__file__).resolve().parent
AUDIO = A.OUT / "Reinrur.mp3"
OUT = HERE / "video"
W, H, FPS = 1920, 1080, 30
TITLE = "RUR (Rossum's Universal Robots)"
COPYRIGHT = "© 2026 Rein Velt – written by Rein Velt. All rights reserved."


def ts_ass(t):
    cs = max(0, round(t * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def ts_srt(t):
    ms = max(0, round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def ass_escape(s):
    return s.replace("\\", "\\\\").replace("{", "(").replace("}", ")").replace("\n", "\\N")


def lyric_lines(syl):
    """→ [(start, eind, rol, [(lettergreep, duur_s)], platte tekst)] met eindtijd tot de volgende regel."""
    out, count = [], {}
    lines = A.lines_of(syl)
    for i, line in enumerate(lines):
        flat = [s for w in line for s in w]
        scene = flat[0]["scene"]
        text = "".join(s["text"] for s in flat).replace("\r", "").strip()
        idx = count.get(scene, 0)
        count[scene] = idx + 1
        start = flat[0]["t"] - 0.25
        sung_end = flat[-1]["t"] + flat[-1]["dur"]
        nxt = lines[i + 1][0][0]["t"] - 0.3 if i + 1 < len(lines) else sung_end + 2
        end = min(max(sung_end + 0.6, start + 1.5), nxt)
        parts = []
        for j, s in enumerate(flat):
            until = flat[j + 1]["t"] if j + 1 < len(flat) else sung_end
            parts.append((s["text"].replace("\r", ""), until - s["t"]))
        parts[0] = (parts[0][0], parts[0][1] + 0.25)
        out.append((start, end, singer(scene, text, idx), parts, text))
    return out


def write_ass(lines, markers, length, path):
    head = f"""[Script Info]
Title: {TITLE}
Original Script: Rein Velt
Copyright: {COPYRIGHT}
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Lyric,DejaVu Sans,64,&H0000D7FF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,4,2,2,120,120,90,1
Style: Role,DejaVu Sans,38,&H00C8C8C8,&H00FFFFFF,&H00000000,&H96000000,0,-1,0,0,100,100,1,0,1,3,1,2,120,120,175,1
Style: Scene,DejaVu Serif,56,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,2,0,1,3,2,8,120,120,70,1
Style: Title,DejaVu Serif,120,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,6,0,1,5,3,5,120,120,0,1
Style: Sub,DejaVu Sans,46,&H00E0E0E0,&H00FFFFFF,&H00000000,&H96000000,0,-1,0,0,100,100,1,0,1,3,2,5,120,120,0,1
Style: Credit,DejaVu Sans,40,&H00E0E0E0,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,3,2,2,120,120,40,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []

    def add(st, en, style, text, layer=0):
        ev.append(f"Dialogue: {layer},{ts_ass(st)},{ts_ass(en)},{style},,0,0,0,,{text}")

    add(0.5, 8.0, "Title", "{\\fad(1200,1200)}RUR")
    add(1.5, 8.0, "Sub", "{\\fad(1200,1200)\\pos(960,680)}(Rossum's Universal Robots)\\N"
                         "a synth opera in nine scenes")
    add(2.5, 8.0, "Credit", "{\\fad(1200,1200)}Music & lyrics written by Rein Velt · © 2026")
    for i, (t, name) in enumerate(markers):
        add(t + (8.5 if i == 0 else 0.2), t + (14.0 if i == 0 else 6.0), "Scene",
            "{\\fad(800,800)}" + ass_escape(name))
    for st, en, role, parts, _ in lines:
        k = "".join(f"{{\\kf{max(1, round(d * 100))}}}{ass_escape(txt)}" for txt, d in parts)
        add(st, en, "Lyric", "{\\fad(150,200)}" + k.rstrip())
        if role:
            add(st, en, "Role", "{\\fad(150,200)}" + ass_escape(role), layer=1)
    end = length
    add(end - 9, end, "Title", "{\\fad(1500,1500)\\fs90}RUR")
    add(end - 8, end, "Sub", "{\\fad(1500,1500)\\pos(960,680)}Music & lyrics written by Rein Velt\\N"
                             "after Karel Čapek, R.U.R. (1920)")
    add(end - 8, end, "Credit", "{\\fad(1500,1500)}" + ass_escape(COPYRIGHT))
    path.write_text(head + "\n".join(ev) + "\n", encoding="utf-8")


def write_srt(lines, path):
    blocks = [f"{i}\n{ts_srt(st)} --> {ts_srt(en)}\n{f'[{role}] ' if role else ''}{text}\n"
              for i, (st, en, role, _, text) in enumerate(lines, 1)]
    path.write_text("\n".join(blocks), encoding="utf-8")


def audio_length(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout)


def render(ass, srt, out, preview=None):
    bg = (f"gradients=s={W}x{H}:c0=0x0a1030:c1=0x200a30:x0=0:y0=0:x1={W}:y1={H}:"
          f"speed=0.0005:r={FPS}")
    vis = (f"[0:a]showcqt=s={W}x{H}:fps={FPS}:bar_h={H * 2 // 3}:axis=0:sono_h={H // 3}:"
           f"bar_g=5:sono_g=7:tc=0.2,format=gbrp[cqt];[2:v]format=gbrp[bg];"
           f"[bg][cqt]blend=all_mode=screen:shortest=1,format=yuv420p,"
           f"drawbox=x=0:y=ih-300:w=iw:h=300:color=black@0.45:t=fill,"
           f"ass={ass.name}[v]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(AUDIO), "-i", str(srt), "-f", "lavfi", "-i", bg,
           "-filter_complex", vis, "-map", "[v]", "-map", "0:a", "-map", "1:s",
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "256k", "-c:s", "mov_text",
           "-metadata:s:s:0", "language=eng", "-metadata:s:s:0", "title=Lyrics",
           "-metadata", f"title={TITLE}", "-metadata", "artist=Rein Velt", "-metadata", "composer=Rein Velt",
           "-metadata", "album=RUR (Rossum's Universal Robots)", "-metadata", "date=2026",
           "-metadata", f"copyright={COPYRIGHT}",
           "-metadata", "comment=Written by Rein Velt. After Karel Capek, R.U.R. (1920).",
           "-movflags", "+faststart"]
    if preview:
        cmd += ["-t", str(preview)]
    subprocess.run(cmd + [str(out)], check=True, cwd=ass.parent)


def main():
    OUT.mkdir(exist_ok=True)
    preview = float(sys.argv[sys.argv.index("--preview") + 1]) if "--preview" in sys.argv else None
    syl, markers, _ = A.load_song(A.MID)
    lines = lyric_lines(syl)
    ass, srt = OUT / "Reinrur.ass", OUT / "Reinrur.srt"
    write_ass(lines, markers, audio_length(AUDIO), ass)
    write_srt(lines, srt)
    out = OUT / ("Reinrur_preview.mp4" if preview else "Reinrur.mp4")
    render(ass, srt, out, preview)
    print("klaar:", out)


if __name__ == "__main__":
    main()
