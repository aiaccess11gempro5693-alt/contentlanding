"""Картинки для чистовой отрисовки слайдов: вырезки фото/документов из ТЗ, карточка пары из PSD ролика.
Координаты — в масштабе превью шириной 1400 px (design/drafts/*.png)."""
import json, os
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); PRJ = os.path.dirname(HERE)
DR, OUT, LY = f"{PRJ}/design/drafts", f"{PRJ}/design/full", f"{PRJ}/design/neuro/layers"
os.makedirs(OUT, exist_ok=True)

def cut(src, box, name, circle=False, rr=0):
    im = Image.open(f"{DR}/{src}").convert("RGBA")
    k = im.width / 1400
    c = im.crop(tuple(round(v * k) for v in box))
    if circle or rr:
        m = Image.new("L", c.size, 0); d = ImageDraw.Draw(m)
        (d.ellipse if circle else lambda b, **kw: d.rounded_rectangle(b, radius=round(rr * k), **kw))([0, 0, c.width - 1, c.height - 1], fill=255)
        c.putalpha(m)
    c.save(f"{OUT}/{name}", optimize=True); print(name, c.size)

cut("n10.png", (20, 35, 465, 455), "f10_kr.png")
cut("n10.png", (1022, 35, 1385, 460), "f10_instr.png")
cut("n13.png", (808, 288, 1228, 516), "f13_mrt.png")
cut("n26.png", (47, 367, 343, 663), "f26_photo1.png", circle=True)
cut("n26.png", (412, 367, 708, 663), "f26_photo2.png", circle=True)
cut("n28.png", (33, 30, 365, 246), "f28_b1.png")
cut("n28.png", (385, 30, 724, 246), "f28_b2.png")
cut("n28.png", (744, 30, 1078, 246), "f28_b3.png")
cut("n35.png", (58, 75, 435, 447), "f35_photo.png")
cut("t07.png", (898, 240, 1278, 625), "ft07_photo.png", rr=40)
cut("t08.png", (1045, 278, 1250, 565), "ft08_journal.png")

meta = json.load(open(f"{LY}/layers_psd.json"))
c = Image.new("RGBA", (925 - 75, 956 - 195), (0, 0, 0, 0))
for nm in ["k19_фото_фон_фото.png", "k19_фото_обводка_синяя.png", "k19_фото_кружок_слева_снизу.png", "k19_фото_фото.png"]:
    b = meta[nm]["bbox"]
    c.alpha_composite(Image.open(f"{LY}/{nm}").convert("RGBA"), (b[0] - 75, b[1] - 195))
c.save(f"{OUT}/f_k19_card.png", optimize=True); print("k19", c.size)
