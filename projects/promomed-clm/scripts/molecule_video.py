"""Видео соединения молекул для нвр. 04 (повторяет Smart Animate из Figma, 89:2 → 89:6).

Входы (папка SRC): bg.png — слайд 2048×1536 без анимации молекул; sphere.png, meld.png, emgps.png —
слои с прозрачностью. Выход (папка OUT): frames_full/*.png, кадры раскадровки, center.mp4, full.mp4.
Запуск: python molecule_video.py SRC OUT
"""
import math
import subprocess
import sys
from pathlib import Path

from PIL import Image

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
FPS = 30
HOLD_START, MOVE, HOLD_END = 0.6, 2.0, 1.6  # секунды
# Экземпляр анимации на слайде: x=819, y=294, 410×410; компонент 580×580 → масштаб k
IX, IY, K = 819, 294, 410 / 580
# Состояния из вариантов компонента (координаты компонента): (x, y, w, h, opacity)
S1 = {"sphere": (0, 0, 580, 580, 0), "meld": (17, 42, 287, 193, 1), "emgps": (298, 258, 269, 300, 1)}
S2 = {"sphere": (0, 0, 580, 580, 1), "meld": (172, 209, 129, 87, 0), "emgps": (294, 276, 121, 135, 0)}
CROP = (712, 190, 1336, 810)  # центр слайда для видео «только середина» (624×620)

bg = Image.open(SRC / "bg.png").convert("RGBA")
layers = {n: Image.open(SRC / f"{n}.png").convert("RGBA") for n in ("sphere", "meld", "emgps")}


def ease(t):  # ease-in-out (как EASE_IN_AND_OUT в Figma)
    return 0.5 - 0.5 * math.cos(math.pi * t)


def frame(t):
    """t от 0 до 1 — доля перехода."""
    e = ease(t)
    im = bg.copy()
    for n in ("sphere", "meld", "emgps"):
        a, b = S1[n], S2[n]
        x, y, w, h, op = (a[i] + (b[i] - a[i]) * e for i in range(5))
        if op <= 0.01:
            continue
        W, H = max(1, round(w * K)), max(1, round(h * K))
        L = layers[n].resize((W, H), Image.LANCZOS)
        if op < 1:
            L.putalpha(L.getchannel("A").point(lambda v: round(v * op)))
        im.alpha_composite(L, (round(IX + x * K), round(IY + y * K)))
    return im.convert("RGB")


full_dir = OUT / "frames_full"
full_dir.mkdir(exist_ok=True)
n_start, n_move, n_end = round(HOLD_START * FPS), round(MOVE * FPS), round(HOLD_END * FPS)
ts = [0.0] * n_start + [i / (n_move - 1) for i in range(n_move)] + [1.0] * n_end
cache = {}
for i, t in enumerate(ts):
    if t not in cache:
        cache = {t: frame(t)}
    cache[t].save(full_dir / f"{i:04d}.png")

# Раскадровка: 4 кадра
for k, t in enumerate((0.0, 0.4, 0.7, 1.0), 1):
    frame(t).save(OUT / f"storyboard_{k}.png")
frame(0.0).save(OUT / "first.png")
frame(1.0).save(OUT / "last.png")

common = ["-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-crf", "18"]
x0, y0, x1, y1 = CROP
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(full_dir / "%04d.png"),
                "-vf", f"crop={x1-x0}:{y1-y0}:{x0}:{y0}", *common, str(OUT / "center.mp4")], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(full_dir / "%04d.png"),
                "-vf", "scale=1600:1200", *common, str(OUT / "full.mp4")], check=True)
print("frames", len(ts))
