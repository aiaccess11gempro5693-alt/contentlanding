"""Вырезает круглые фото из кадров ролика (без неоновой рамки — её рисуем в pptx)."""
import json, sys
from PIL import Image, ImageDraw
W = sys.argv[1]
spec = {
 "v_f238.png": {"mol_hyaluronate": (1154, 366, 78), "mol_panthenol": (1234, 606, 78), "mol_chondroitin": (1154, 836, 78)},
 "v_f372.png": {"ph_office": (470, 340, 112), "ph_gadget": (794, 340, 112), "ph_rub_eye": (1120, 340, 112),
                "ph_reader": (1460, 350, 112), "ph_gamer": (610, 730, 112), "ph_plane": (960, 730, 112), "ph_aircon": (1310, 730, 112)},
 "v_f510.png": {"ph_red_eye": (500, 500, 172), "ph_exam": (960, 500, 172), "ph_damaged_eye": (1420, 500, 172)},
}
for f, items in spec.items():
    im = Image.open(f"{W}/ref/{f}").convert("RGBA")
    for name, (cx, cy, r) in items.items():
        c = im.crop((cx - r, cy - r, cx + r, cy + r))
        m = Image.new("L", (4 * r, 4 * r), 0); ImageDraw.Draw(m).ellipse((0, 0, 4 * r - 1, 4 * r - 1), 255)
        c.putalpha(m.resize((2 * r, 2 * r), Image.LANCZOS)); c.save(f"{W}/assets/{name}.png")
print("ok")
