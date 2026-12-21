"""Слайд 25 неврологов: в кадре ролика заменяем фото мужчины на пару (правка клиента 21.12)."""
from PIL import Image, ImageDraw
PRJ = "/home/user/contentlanding/projects/promomed-clm"
fr = Image.open(f"{PRJ}/design/full/n25_k9_trim.png").convert("RGBA")
er = Image.new("L", fr.size, 255); d = ImageDraw.Draw(er)
d.rectangle((0, 0, 880, 712), fill=0); d.rectangle((0, 0, 330, 770), fill=0)
fr.putalpha(Image.composite(fr.split()[3], Image.new("L", fr.size, 0), er))
card = Image.open(f"{PRJ}/design/review_21-12/pair_card.png").convert("RGBA")
s = 712 / card.height; card = card.resize((round(card.width * s), 712), Image.LANCZOS)
fr.alpha_composite(card, (95, 0))
pk = Image.open(f"{PRJ}/design/showcase/layers/psd_pack60.png").convert("RGBA"); pk = pk.crop(pk.getbbox())
s = 285 / pk.width; pk = pk.resize((285, round(pk.height * s)), Image.LANCZOS)
fr.alpha_composite(pk, (10, 575))
fr.save(f"{PRJ}/design/review_21-12/n25_pair.png")
print(pk.size)
