"""Убирает чёрный фон у светящихся элементов: прозрачность по яркости. python3 -I key_black.py in.png out.png [порог]"""
import sys, numpy as np
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]; thr = float(sys.argv[3]) if len(sys.argv) > 3 else 40
a = np.asarray(Image.open(src).convert("RGB")).astype(float)
m = a.max(axis=2)
alpha = np.clip((m - 6) / (thr - 6), 0, 1)
rgb = np.where(alpha[..., None] > 0, np.clip(a / np.maximum(alpha[..., None], 1e-3), 0, 255), 0)
out = np.dstack([rgb, alpha * 255]).astype(np.uint8)
im = Image.fromarray(out, "RGBA"); bb = im.getbbox(); im = im.crop(bb) if bb else im
im.save(dst); print(dst, im.size)
