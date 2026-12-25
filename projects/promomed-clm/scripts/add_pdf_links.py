"""Кликабельные переходы в PDF слайд-сета (как прототип в Figma).
Запуск: python add_pdf_links.py PDF links.json  — json: {"pages":[frame_id,...], "links":[[src_frame,dst_frame,x0,y0,x1,y1],...]} (пиксели слайда 2048×1536)."""
import json, sys
import pikepdf
from pikepdf import Array, Dictionary, Name
path, spec = sys.argv[1], json.load(open(sys.argv[2]))
idx = {fid: i for i, fid in enumerate(spec["pages"])}
pdf = pikepdf.open(path, allow_overwriting_input=True)
n = 0
for src, dst, x0, y0, x1, y1 in spec["links"]:
    if src not in idx or dst not in idx: continue
    page = pdf.pages[idx[src]]; mb = [float(v) for v in page.mediabox]; PW, PH = mb[2], mb[3]; s = PW / 2048
    link = pdf.make_indirect(Dictionary(Type=Name.Annot, Subtype=Name.Link, Rect=Array([x0*s, PH-y1*s, x1*s, PH-y0*s]),
        Border=Array([0, 0, 0]), H=Name.N, Dest=Array([pdf.pages[idx[dst]].obj, Name.Fit])))
    if "/Annots" in page.obj: page.obj.Annots.append(link)
    else: page.obj.Annots = pdf.make_indirect(Array([link]))
    n += 1
pdf.save(path); print("links", n)
