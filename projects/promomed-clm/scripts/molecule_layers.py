"""Слои для нативной анимации молекул (Figma Smart Animate): две молекулы и сфера, вырезанные из кадров видео ТЗ."""
import numpy as np
from PIL import Image
from scipy import ndimage
L = 'design/neuro/layers'; O = 'design/full'

def cut_bg(im, tol=18, holes_too=True):
    a = np.array(im.convert('RGB')).astype(int)
    near = (255 - a.min(axis=2)) < tol
    lab, n = ndimage.label(near)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    sizes = ndimage.sum(near, lab, range(1, n + 1))
    holes = [i + 1 for i, sz in enumerate(sizes) if sz > 3000 and holes_too]  # большие белые «дырки» (кольцо молекулы) — тоже фон
    alpha = np.where(np.isin(lab, list(border) + holes), 0, 255).astype(float)
    alpha = ndimage.gaussian_filter(alpha, 1)
    return np.dstack([a.astype(np.uint8), alpha.astype(np.uint8)])

s = cut_bg(Image.open(f'{L}/video_molecules_start.png'))
a = s[..., 3] > 40
rgb = s[..., :3].astype(int)
orange = rgb[..., 0] > rgb[..., 2] + 15
# молекулы разделяем по цвету с «растягиванием» маски, чтобы связи попадали к своей молекуле
om = ndimage.binary_dilation(orange & a, iterations=12) & a
bm = a & ~om
info = {}
for name, m in [('orange', om), ('blue', bm)]:
    lab, n = ndimage.label(m)
    big = np.argmax(ndimage.sum(m, lab, range(1, n + 1))) + 1
    keep = ndimage.binary_dilation(lab == big, iterations=6) & m
    ys, xs = np.where(keep)
    x0, y0, x1, y1 = xs.min() - 4, ys.min() - 4, xs.max() + 5, ys.max() + 5
    out = s.copy(); out[..., 3] = np.where(keep, s[..., 3], 0)
    Image.fromarray(out[y0:y1, x0:x1]).save(f'{O}/mol_{name}.png')
    info[name] = (int(x0), int(y0), int(x1 - x0), int(y1 - y0))
e = cut_bg(Image.open(f'{L}/video_molecules_end.png'), tol=10, holes_too=False)
Image.fromarray(e).save(f'{O}/mol_sphere.png')
print(info)
