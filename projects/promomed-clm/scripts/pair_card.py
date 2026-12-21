"""Карточка-шестиугольник с фото пары (правка клиента 21.12): слои k14, фото маской фон_фото."""
import json
from PIL import Image
PRJ = "/home/user/contentlanding/projects/promomed-clm"
L = f"{PRJ}/design/neuro/layers"
meta = json.load(open(f"{L}/layers_psd.json"))
c = Image.new("RGBA", (968 - 146, 931 - 185), (0, 0, 0, 0))
def put(nm):
    b = meta[nm]["bbox"]; c.alpha_composite(Image.open(f"{L}/{nm}").convert("RGBA"), (b[0] - 146, b[1] - 185))
put("k14_фото_фон_фото.png")
# фото пары в маске шестиугольника
b = meta["k14_фото_фон_фото.png"]["bbox"]; W, H = b[2] - b[0], b[3] - b[1]
mask = Image.open(f"{L}/k14_фото_фон_фото.png").convert("RGBA").split()[3]
ph = Image.open(f"{PRJ}/design/review_21-12/pair_young.png").convert("RGBA")
s = max(W / ph.width, H / (ph.height * 0.9)); ph = ph.resize((round(ph.width * s), round(ph.height * s)), Image.LANCZOS)
ox = (ph.width - W) // 2; ph = ph.crop((ox, 0, ox + W, H))
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.paste(ph, (0, 0), mask)
c.alpha_composite(lay, (b[0] - 146, b[1] - 185))
for nm in ["k14_фото_синяя_обводка.png", "k14_фото_оранжевая_обводка.png", "k14_фото_круг_сверху.png",
           "k14_фото_кружок_слева_сверху.png", "k14_фото_кружок_слева_снизу.png"]:
    put(nm)
c.save(f"{PRJ}/design/review_21-12/pair_card.png")
# квадратная версия для меню (без рамок, маска шестиугольника) — как фото_пациент в меню
print(c.size)
