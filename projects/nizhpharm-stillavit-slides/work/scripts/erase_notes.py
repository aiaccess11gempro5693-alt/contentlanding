"""Стирает впечатанные сноски в картинках слайдов клиента (2, 3, 7): строки внутри рамки
заменяются плавным переходом между фоном над и под текстом. Оригиналы не трогаем."""
import sys
import numpy as np
from PIL import Image, ImageFilter
W = sys.argv[1]
boxes = {"ret_s2": (686, 1835, 1032, 1060), "ret_s3": (459, 1832, 1030, 1059), "ret_s7": (262, 1813, 1022, 1049)}
for name, (x0, x1, y0, y1) in boxes.items():
    im = Image.open(f"{W}/assets/client_slides/{name}.jpg").convert("RGB")
    a = np.asarray(im).astype(float)
    top = a[y0 - 3:y0 - 1].mean(axis=0)
    bot = a[y1 + 1:y1 + 3].mean(axis=0)
    for i, y in enumerate(range(y0, y1)):
        t = (i + 0.5) / (y1 - y0)
        a[y, x0:x1] = top[x0:x1] * (1 - t) + bot[x0:x1] * t
    out = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    patch = out.crop((x0 - 4, y0 - 4, x1 + 4, y1 + 4)).filter(ImageFilter.GaussianBlur(1.2))
    out.paste(patch, (x0 - 4, y0 - 4))
    out.save(f"{W}/assets/client_slides/{name}_clean.jpg", quality=92)
    print(name, "ok")
