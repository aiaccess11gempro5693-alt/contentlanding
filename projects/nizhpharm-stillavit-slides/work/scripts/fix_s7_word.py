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
shift = 1731 - 1709
src_bg = fill[: XA - X0]                            # фон там, где буквы стояли
dst_bg = fill[shift: shift + XA - X0]               # фон там, куда они встают
a[Y0:Y1, X0:X1] = fill                              # стираем слово целиком
# переносим исходные пиксели слова без перекраски: буквы = свой фон + та же разница, что в оригинале
a[Y0:Y1, X0 + shift:XA + shift] = dst_bg + (word - src_bg)
Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(f"{W}/assets/client_slides/ret_s7_fixed.jpg", quality=92)
print("ok")
