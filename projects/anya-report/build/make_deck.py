# -*- coding: utf-8 -*-
"""Интерактивная версия отчёта: HTML (один файл, работает офлайн) + PDF + PPTX (слайды-картинки).

python3 build/make_deck.py
"""
import base64
import json
import os
import sys

import subprocess
from pptx import Presentation
from pptx.util import Emu
from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "out")
NAME = "Маркетинговый_отчёт_ЦФ_Др_Тайсс_Валокордин_и_Валокордин_Доксиламин_v3"


def b64(path, mime):
    with open(path, "rb") as f:
        return f"data:{mime};base64," + base64.b64encode(f.read()).decode()


def fonts_css():
    ranges = {
        "cyr": "U+0301, U+0400-045F, U+0490-0491, U+04B0-04B1, U+2116",
        "cyrext": "U+0460-052F, U+1C80-1C8A, U+20B4, U+2DE0-2DFF, U+A640-A69F, U+FE2E-FE2F",
        "lat": "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, "
               "U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD",
        "latext": "U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, "
                  "U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C0, U+2113, U+2C60-2C7F, U+A720-A7FF",
    }
    css = ""
    for k, r in ranges.items():
        src = b64(os.path.join(HERE, "assets", "fonts", f"manrope-{k}.woff2"), "font/woff2")
        css += (f"@font-face{{font-family:'Manrope';font-style:normal;font-weight:200 800;font-display:block;"
                f"src:url({src}) format('woff2');unicode-range:{r};}}\n")
    return css


def build_html():
    tpl = open(os.path.join(HERE, "deck.template.html"), encoding="utf-8").read()
    data = open(os.path.join(HERE, "data.json"), encoding="utf-8").read()
    img = {
        "cbt": b64(os.path.join(HERE, "assets", "logo_cbt.png"), "image/png"),
        "cp": b64(os.path.join(HERE, "assets", "centerpharma.png"), "image/png"),
        "dt": b64(os.path.join(HERE, "assets", "drtheiss.png"), "image/png"),
    }
    html = (tpl.replace("/*__FONTS__*/", fonts_css())
            .replace("/*__DATA__*/", data)
            .replace("/*__IMG__*/", json.dumps(img)))
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, NAME + ".html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    return path


def render(html_path, shots_dir):
    pdf_path = os.path.join(OUT, NAME + ".pdf")
    r = subprocess.run(["node", os.path.join(HERE, "render.js"), html_path, shots_dir, pdf_path],
                       capture_output=True, text=True, cwd=HERE)
    print(r.stdout, r.stderr[-2000:])
    files = sorted(os.path.join(shots_dir, f) for f in os.listdir(shots_dir) if f.endswith(".jpg"))
    return files, pdf_path, len(files)


def build_pptx(files):
    prs = Presentation()
    prs.slide_width = Emu(12192000)   # 16:9, 13.333 × 7.5 in
    prs.slide_height = Emu(6858000)
    blank = prs.slide_layouts[6]
    for fp in files:
        s = prs.slides.add_slide(blank)
        s.shapes.add_picture(fp, 0, 0, prs.slide_width, prs.slide_height)
    lp = os.path.join(os.path.dirname(files[0]), "links.json")
    links = json.load(open(lp)) if os.path.exists(lp) else []
    W, H = prs.slide_width, prs.slide_height
    for i, lst in enumerate(links):
        for L in lst:
            if L["t"] is None or L["w"] <= 0:
                continue
            sh = prs.slides[i].shapes.add_shape(1, int(L["x"] * W), int(L["y"] * H), int(L["w"] * W), int(L["h"] * H))
            sh.fill.solid()
            sh.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            sf = sh.fill._xPr.find(qn("a:solidFill"))[0]
            etree.SubElement(sf, qn("a:alpha"), val="0")
            sh.line.fill.background()
            sh.click_action.target_slide = prs.slides[L["t"]]
    path = os.path.join(OUT, NAME + ".pptx")
    prs.save(path)
    return path


if __name__ == "__main__":
    html = build_html()
    shots = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "scratch", "shots")
    files, pdf, n = render(html, shots)
    pptx = build_pptx(files)
    print(html, pdf, pptx, n, "pages")
