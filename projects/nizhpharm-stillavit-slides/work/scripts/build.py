"""Сборка pptx «Стиллавит — слайды в стиле ролика».
Координаты задаём в пикселях кадра 1920×1080 (1 px = 6350 EMU), шрифт — Arial Narrow.
Запуск из папки work: python3 -I scripts/build.py"""
import pathlib, copy
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

W = pathlib.Path(__file__).resolve().parent.parent
A = W / "assets"
FONT = "Arial Narrow"
WHITE, NAVY, CYAN, YELLOW = "FFFFFF", "0B2A6B", "3FE6FF", "FFE34D"


def px(v):
    return Emu(int(round(v * 6350)))


def _sub(parent, tag, **attrs):
    el = etree.SubElement(parent, qn(tag))
    for k, v in attrs.items():
        el.set(k, str(v))
    return el


def solid(shape, hexcol, alpha=100):
    """Заливка цветом с прозрачностью (alpha в %)."""
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor.from_string(hexcol)
    if alpha < 100:
        clr = shape.fill._xPr.find(qn("a:solidFill"))[0]
        _sub(clr, "a:alpha", val=int(alpha * 1000))


def gradient(shape, stops, angle=0):
    """stops: [(позиция 0..100, цвет, alpha%)]; angle — градусы."""
    spPr = shape.fill._xPr
    for tag in ("a:solidFill", "a:gradFill", "a:noFill"):
        for el in spPr.findall(qn(tag)):
            spPr.remove(el)
    g = etree.Element(qn("a:gradFill"), rotWithShape="1")
    gs = _sub(g, "a:gsLst")
    for pos, col, al in stops:
        s = _sub(gs, "a:gs", pos=int(pos * 1000))
        c = _sub(s, "a:srgbClr", val=col)
        if al < 100:
            _sub(c, "a:alpha", val=int(al * 1000))
    _sub(g, "a:lin", ang=int(angle * 60000), scaled="0")
    geom = spPr.find(qn("a:prstGeom"))
    geom.addnext(g)


def line(shape, hexcol=None, width=1.0, dash=None, alpha=100):
    if hexcol is None:
        shape.line.fill.background()
        return
    shape.line.color.rgb = RGBColor.from_string(hexcol)
    shape.line.width = Pt(width)
    ln = shape.line._get_or_add_ln()
    if alpha < 100:
        _sub(ln.find(qn("a:solidFill"))[0], "a:alpha", val=int(alpha * 1000))
    if dash:
        _sub(ln, "a:prstDash", val=dash)


def glow(shape, hexcol=CYAN, rad_px=14, alpha=55):
    spPr = shape._element.spPr
    eff = spPr.find(qn("a:effectLst"))
    if eff is None:
        eff = _sub(spPr, "a:effectLst")
    g = _sub(eff, "a:glow", rad=int(rad_px * 6350))
    c = _sub(g, "a:srgbClr", val=hexcol)
    _sub(c, "a:alpha", val=int(alpha * 1000))


def box(slide, x, y, w, h, shape=MSO_SHAPE.RECTANGLE, radius=None):
    s = slide.shapes.add_shape(shape, px(x), px(y), px(w), px(h))
    s.shadow.inherit = False
    if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = radius
    s.fill.background()
    line(s, None)
    s.text_frame.text = ""
    return s


def text(slide, x, y, w, h, runs, size=20, color=WHITE, bold=True, align=PP_ALIGN.CENTER,
         anchor=MSO_ANCHOR.MIDDLE, spacing=None, line_spacing=0.95):
    """runs: строка или список абзацев; абзац — строка или список (текст, {опции})."""
    tb = slide.shapes.add_textbox(px(x), px(y), px(w), px(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, m, 0)
    if isinstance(runs, list) and runs and isinstance(runs[0], tuple):
        runs = [runs]  # один абзац из нескольких кусков
    paras = runs if isinstance(runs, list) else [runs]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        parts = para if isinstance(para, list) else [(para, {})]
        for t, o in parts:
            r = p.add_run()
            r.text = t
            f = r.font
            f.name = FONT
            f.size = Pt(o.get("size", size))
            f.bold = o.get("bold", bold)
            f.color.rgb = RGBColor.from_string(o.get("color", color))
            if o.get("sup"):
                r._r.get_or_add_rPr().set("baseline", "30000")
            if spacing is not None:
                r._r.get_or_add_rPr().set("spc", str(int(spacing * 100)))
    return tb


def picture(slide, path, x, y, w=None, h=None):
    from PIL import Image
    iw, ih = Image.open(path).size
    if w is None:
        w = h * iw / ih
    if h is None:
        h = w * ih / iw
    return slide.shapes.add_picture(str(path), px(x), px(y), px(w), px(h))


def background(slide, name="bg_main.png"):
    picture(slide, A / name, 0, 0, 1920, 1080)


def title(slide, framed, rest="", line2="", y=46, size=30, framed_color=WHITE, rest_color=WHITE):
    """Заголовок ролика: ключевые слова в пунктирной рамке, остальное рядом, вторая строка ниже."""
    from PIL import ImageFont
    font = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Bold.ttf", int(size * 2))
    # ширина надписи в px кадра (size pt = 2*size px)
    def tw(s):
        return font.getlength(s) * 1.04 + 4
    framed_txt = framed if isinstance(framed, str) else "".join(t for t, _ in framed)
    fw = tw(framed_txt) + 36
    rw = tw(" " + rest) if rest else 0
    x0 = (1920 - fw - rw) / 2
    h = size * 2 + 22
    fr = box(slide, x0, y, fw, h)
    line(fr, "FFFFFF", 1.25, dash="sysDash", alpha=85)
    text(slide, x0, y, fw, h, [framed if isinstance(framed, list) else [(framed, {})]], size=size, color=framed_color)
    if rest:
        text(slide, x0 + fw + 8, y, rw, h, rest, size=size, color=rest_color, align=PP_ALIGN.LEFT)
    yy = y + h
    if line2:
        text(slide, 160, yy + 4, 1600, h - 10, line2, size=size)
        yy += h
    # тонкая светящаяся линия под заголовком
    ln = box(slide, 330, yy + 14, 1260, 3)
    gradient(ln, [(0, "FFFFFF", 0), (50, "BFE9FF", 85), (100, "FFFFFF", 0)])
    return yy + 20


def tab(slide, x, y, w, h, label, color=WHITE, size=22):
    """Тёмная плашка с неоновой рамкой — «ДЛЯ УВЛАЖНЕНИЯ»."""
    t = box(slide, x, y, w, h)
    gradient(t, [(0, "06163F", 92), (100, "0B2F7A", 92)], angle=90)
    line(t, CYAN, 2.0)
    glow(t, CYAN, 12, 50)
    text(slide, x, y, w, h, label, size=size, color=color)


def panel(slide, x, y, w, h):
    p = box(slide, x, y, w, h, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.04)
    gradient(p, [(0, "2F7BFF", 55), (100, "1B4FD0", 45)], angle=90)
    line(p, "7FB6FF", 1.0, alpha=60)
    return p


def plaque(slide, x, y, w, h, label, size=18):
    """Светлая плашка с затуханием вправо — как «ДЕЙСТВУЕТ НА ВСЕ ЗВЕНЬЯ…» в ролике."""
    p = box(slide, x, y, w, h)
    gradient(p, [(0, "FFFFFF", 96), (70, "DCE9FF", 90), (100, "B8D4FF", 55)])
    text(slide, x + 20, y, w - 40, h, label, size=size, color=NAVY)


def footnote(slide, lines, y=1000, size=9):
    text(slide, 80, y, 1760, 1080 - y - 20, lines, size=size, bold=False, color="C9D8FF",
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.BOTTOM)


# ---------------------------------------------------------------- слайды
def slide_13(prs):
    """Линейка Стиллавит: состав двух средств."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    background(s)
    title(s, [("ЛИНЕЙКА СТИЛЛАВИТ", {}), ("®", {"sup": True})],
          line2=[("УНИКАЛЬНЫЙ", {}), ("*", {"sup": True}), (" И КОМБИНИРОВАННЫЙ СОСТАВ", {})])

    # центр: капля, подиум, упаковки (коробки одной высоты)
    H, bottom = 450, 812
    picture(s, A / "drop.png", 893, 225, h=180)
    picture(s, A / "podium.png", 510, 690, w=900)
    w1, w2 = H * 503 / 744, H * 746 / 999
    x1 = 960 - (w1 + w2 + 10) / 2
    picture(s, A / "pack_stillavit_set.png", x1, bottom - H, h=H)
    picture(s, A / "pack_intensiv_set.png", x1 + w1 + 10, bottom - H, h=H)

    rows = [("ДЕКСПАНТЕНОЛ", "1%", "5%"),
            ("ГИАЛУРОНАТ НАТРИЯ", "0,16%", "0,18%"),
            ("ХОНДРОИТИНА\nСУЛЬФАТ НАТРИЯ", "0,05%", "0,07%")]
    PW, LX, RX = 540, 80, 1300
    # слева — Стиллавит
    tab(s, LX, 360, PW, 96, [[("СТИЛЛАВИТ", {}), ("®", {"sup": True})],
                             [("ДЛЯ УВЛАЖНЕНИЯ", {"size": 17, "color": "BFEFFF"})]], size=24)
    panel(s, LX, 476, PW, 280)
    for i, (n, l, r) in enumerate(rows):
        yy = 494 + i * 86
        text(s, LX + 28, yy, 320, 76, n.split("\n"), size=16, align=PP_ALIGN.LEFT)
        text(s, LX + PW - 200, yy, 172, 76, l, size=26, align=PP_ALIGN.RIGHT)
    # справа — Интенсив
    tab(s, RX, 360, PW, 96, [[("СТИЛЛАВИТ", {}), ("®", {"sup": True}), (" ИНТЕНСИВ", {"color": YELLOW})],
                             [("ДЛЯ ЗАЖИВЛЕНИЯ", {"size": 17, "color": "BFEFFF"})]], size=24)
    panel(s, RX, 476, PW, 280)
    hl = box(s, RX + 12, 490, PW - 24, 80)
    line(hl, "FFFFFF", 1.25, dash="sysDash", alpha=85)
    for i, (n, l, r) in enumerate(rows):
        yy = 494 + i * 86
        text(s, RX + 28, yy, 172, 76, r, size=26, align=PP_ALIGN.LEFT)
        text(s, RX + PW - 348, yy, 320, 76, n.split("\n"), size=16, align=PP_ALIGN.RIGHT)
    plaque(s, RX, 784, PW, 86, ["ВЫСОКАЯ КОНЦЕНТРАЦИЯ", "D-ПАНТЕНОЛА — 5%"], size=19)

    footnote(s, "* В составе комплексной терапии")
    return s


def main():
    prs = Presentation()
    prs.slide_width, prs.slide_height = px(1920), px(1080)
    slide_13(prs)
    out = W / "out" / "Stillavit_slides.pptx"
    out.parent.mkdir(exist_ok=True)
    prs.save(out)
    print(out)


if __name__ == "__main__":
    main()
