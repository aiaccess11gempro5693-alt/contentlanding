"""Подбор кегля для «БАД. НЕ ЯВЛЯЕТСЯ...» так, чтобы рамка видимых букв была ровно 7% кадра 1920×1080.
Печатает кегль и размеры рамки. Использование: python bad_fit.py [доля=0.07]"""
import sys, subprocess, os, tempfile, numpy as np
from PIL import Image
TXT = "БАД. НЕ ЯВЛЯЕТСЯ ЛЕКАРСТВЕННЫМ СРЕДСТВОМ"
target = float(sys.argv[1]) if len(sys.argv) > 1 else 0.07
here = os.path.dirname(os.path.abspath(__file__))
def box(fs):
    d = tempfile.mkdtemp(); h = os.path.join(d, "t.html"); png = os.path.join(d, "t.png")
    open(h, "w").write(f"""<!doctype html><meta charset=utf-8><body style="margin:0;width:1920px;height:1080px;background:#fff">
<div style="position:absolute;left:0;right:0;top:400px;text-align:center;font-family:Oswald;font-weight:{os.environ.get("W","400")};font-size:{fs}px;line-height:1;letter-spacing:0;color:#000;white-space:nowrap;transform:scaleY(1.12)">{TXT}</div>""")
    subprocess.run(["node", os.path.join(here, "render.js"), h, png], check=True)
    a = np.asarray(Image.open(png).convert("L")) < 128; ys, xs = np.nonzero(a)
    return xs.max() - xs.min() + 1, ys.max() - ys.min() + 1
fs = 85.0
for _ in range(4):
    w, hgt = box(fs); share = w * hgt / (1920 * 1080)
    fs = fs * (target / share) ** 0.5
w, hgt = box(round(fs, 1)); print(round(fs, 1), w, hgt, round(w * hgt / (1920 * 1080) * 100, 3), "%")
