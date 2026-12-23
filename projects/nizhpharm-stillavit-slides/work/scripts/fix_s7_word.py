"""Слайд 7 (картинка из ролика): «ХОНДРОИТИНА» → «ХОНДРОИТИН» по замечанию медиков 23.12.
Последняя «А» убирается, слово сдвигается вправо, чтобы правый край остался выровнен, как было."""
import sys
import numpy as np
from PIL import Image
W = sys.argv[1]
src = f"{W}/assets/client_slides/ret_s7_clean.jpg"
im = Image.open(src).convert("RGB")
a = np.asarray(im).astype(float)
X0, X1, XA, Y0, Y1 = 1478, 1738, 1710, 294, 334   # слово, начало «А», строки слова
word = a[Y0:Y1, X0:XA].copy()
fill = a[Y0 - 3:Y0 - 1, X0:X1].mean(axis=0)      # фон плашки над словом, по столбцам
src_bg = np.broadcast_to(fill[: XA - X0], word.shape)
a[Y0:Y1, X0:X1] = fill
shift = 1731 - 1709
ink = np.array([52, 56, 106.])                      # цвет букв заголовка
# доля «чернил» в каждом пикселе относительно своего фона — сохраняет толщину и сглаживание
alpha = np.clip((src_bg.mean(axis=2) - word.mean(axis=2)) / (src_bg.mean(axis=2) - ink.mean()), 0, 1)[..., None]
dst = a[Y0:Y1, X0 + shift:XA + shift]
a[Y0:Y1, X0 + shift:XA + shift] = dst * (1 - alpha) + ink * alpha
Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(f"{W}/assets/client_slides/ret_s7_fixed.jpg", quality=92)
print("ok")
