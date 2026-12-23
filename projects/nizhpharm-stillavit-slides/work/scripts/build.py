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
WHITE, NAVY, CYAN, YELLOW = "FFFFFF", "2E3A78", "3FE6FF", "FFE34D"
PLAQUE = [(0, "F4F6F7", 97), (70, "E4E8EB", 93), (100, "D3DAE0", 45)]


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


import re as _re
NBSP = "\u00a0"


def typo(t):
    """Неразрывные пробелы: после коротких слов, между числом и единицей, перед последним коротким словом."""
    t = _re.sub(r"(?<![\w-])([А-Яа-яЁёA-Za-z]{1,2}) (?=\S)", lambda m: m.group(1) + NBSP, t)
    t = _re.sub(r"(\d[%]?) (?=[А-Яа-яЁёA-Za-z]{1,6}\b)", lambda m: m.group(1) + NBSP, t)
    t = _re.sub(r"(\d) ([–-]) (?=\d)", lambda m: m.group(1) + NBSP + m.group(2) + NBSP, t)
    t = _re.sub(r" (\S{1,4}[.,:;!?»)]*)$", lambda m: NBSP + m.group(1), t)
    if len(t.split()) >= 4:  # последние два слова абзаца не разрываем — без висячих хвостов
        i = t.rfind(" ")
        t = t[:i] + NBSP + t[i + 1:]
    return t


def text(slide, x, y, w, h, runs, size=20, color=WHITE, bold=True, align=PP_ALIGN.CENTER,
         anchor=MSO_ANCHOR.MIDDLE, spacing=None, line_spacing=0.95, wrap=True):
    """runs: строка или список абзацев; абзац — строка или список (текст, {опции})."""
    tb = slide.shapes.add_textbox(px(x), px(y), px(w), px(h))
    tf = tb.text_frame
    tf.word_wrap = wrap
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
            r.text = typo(t)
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


def background(slide, name="bg_main.jpg"):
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


def plaque(slide, x, y, w, h, label, size=18, align=PP_ALIGN.CENTER, flip=False, pad=20, bold=True):
    """Светлая плашка с затуханием — как «ДЕЙСТВУЕТ НА ВСЕ ЗВЕНЬЯ…» в ролике."""
    p = box(slide, x, y, w, h)
    st = PLAQUE
    if flip:
        st = [(100 - a, b, c) for a, b, c in reversed(st)]
    gradient(p, st)
    return text(slide, x + pad, y, w - 2 * pad, h, label, size=size, color=NAVY, align=align, bold=bold)


NOTE_SIZE = 9  # единый размер источников на всех слайдах
APPROVAL = "POS-21.12.2028-2245"  # номер одобрения от клиента (21.12.2026)
APPROVAL_ON = "first_last"  # "first_last" — первый и последний слайд, "all" — каждый слайд


def approval(slide):
    """Номер одобрения: мелко в правом нижнем углу, на одной линии с низом сносок."""
    text(slide, 1560, 1030, 300, 32, APPROVAL, size=NOTE_SIZE, bold=False, color="C9D8FF",
         align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.BOTTOM, wrap=False)


def footnote(slide, lines, top=900):
    """Источники: каждый с новой строки, по центру, обычными буквами, один шрифт и размер."""
    lines = lines if isinstance(lines, list) else [lines]
    text(slide, 80, top, 1760, 1062 - top, lines, size=NOTE_SIZE, bold=False, color="C9D8FF",
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.BOTTOM, line_spacing=1.0)


# ---------------------------------------------------------------- слайды
def slide_13(prs):
    """Линейка Стиллавит: состав двух средств."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    background(s)
    title(s, [("ЛИНЕЙКА СТИЛЛАВИТ", {}), ("®", {"sup": True})],
          line2=[("КОМБИНИРОВАННЫЙ", {}), ("*", {"sup": True}), (" СОСТАВ", {})])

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
            ("ХОНДРОИТИН\nСУЛЬФАТ НАТРИЯ", "0,05%", "0,07%")]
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
    plaque(s, RX, 784, PW, 86, [[("ВЫСОКАЯ КОНЦЕНТРАЦИЯ", {})], [("D-ПАНТЕНОЛА", {}), ("**", {"sup": True})]], size=19)

    # сноски по замечанию медиков 23.12; текст IQVIA — от Ирины (исправлена опечатка «Хонраитина»)
    footnote(s, ["*Согласно данным баз «ООО АЙКЬЮВИА Солюшенс «Розничный аудит ГЛС и БАД в РФ» и «Розничный аудит "
                 "медицинских изделий в РФ по итогам августа 2024 года на рынке РФ ЛС и медизделия с составом "
                 "«Гиалуронат натрия + Хондроитина сульфат + D – пантенол представлены только торговым наименованием "
                 "Стиллавит (на основании состава).",
                 "**Относительно глазных капель «Стиллавит®»"])
    return s



# ---------------------------------------------------------------- доп. элементы
def ring(slide, cx, cy, r, width=3.5, color=CYAN, glow_px=16):
    e = box(slide, cx - r, cy - r, 2 * r, 2 * r, MSO_SHAPE.OVAL)
    line(e, color, width)
    glow(e, color, glow_px, 60)
    return e


def photo_circle(slide, path, cx, cy, r, ring_w=4):
    picture(slide, path, cx - r, cy - r, 2 * r, 2 * r)
    ring(slide, cx, cy, r + 3, ring_w)


def icon(slide, name, cx, cy, d):
    picture(slide, A / f"{name}.png", cx - d / 2, cy - d / 2, d, d)


def photo_frame(slide, path, x, y, w, h):
    """Фото в скруглённой рамке с неоновой обводкой; лишнее обрезается по центру."""
    from PIL import Image
    iw, ih = Image.open(path).size
    pic = slide.shapes.add_picture(str(path), px(x), px(y), px(w), px(h))
    ar, tr = iw / ih, w / h
    if ar > tr:
        c = (1 - tr / ar) / 2
        pic.crop_left = pic.crop_right = c
    elif ar < tr:
        c = (1 - ar / tr) / 2
        pic.crop_top = pic.crop_bottom = c
    pic.auto_shape_type = MSO_SHAPE.ROUNDED_RECTANGLE
    geom = pic._element.spPr.find(qn("a:prstGeom"))
    av = geom.find(qn("a:avLst"))
    if av is None:
        av = _sub(geom, "a:avLst")
    _sub(av, "a:gd", name="adj", fmla="val 5000")
    pic.line.color.rgb = RGBColor.from_string(CYAN)
    pic.line.width = Pt(2.5)
    spPr = pic._element.spPr
    eff = _sub(spPr, "a:effectLst")
    g = _sub(eff, "a:glow", rad=int(14 * 6350))
    _sub(_sub(g, "a:srgbClr", val=CYAN), "a:alpha", val="55000")
    return pic


def connector(slide, x1, y1, x2, y2, color="FFFFFF", width=1.75, arrow=False, dots=True, alpha=90):
    from pptx.enum.shapes import MSO_CONNECTOR
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, px(x1), px(y1), px(x2), px(y2))
    c.line.color.rgb = RGBColor.from_string(color)
    c.line.width = Pt(width)
    ln = c.line._get_or_add_ln()
    if alpha < 100:
        _sub(ln.find(qn("a:solidFill"))[0], "a:alpha", val=int(alpha * 1000))
    if arrow:
        _sub(ln, "a:tailEnd", type="triangle", w="med", len="med")
    if dots:
        for (x, y) in ((x1, y1), (x2, y2)):
            d = box(slide, x - 7, y - 7, 14, 14, MSO_SHAPE.OVAL)
            solid(d, "FFFFFF")
            glow(d, CYAN, 8, 70)
    return c


def bubble(slide, cx, cy, r, big, small, big_size=44, small_size=15):
    """Круг-«шаг»: большая цифра и подпись (4 раза в день, 7 дней…)."""
    e = box(slide, cx - r, cy - r, 2 * r, 2 * r, MSO_SHAPE.OVAL)
    gradient(e, [(0, "0B2F7A", 95), (100, "06163F", 95)], angle=90)
    line(e, CYAN, 3)
    glow(e, CYAN, 16, 55)
    text(slide, cx - r, cy - r * 0.62, 2 * r, r * 0.9, big, size=big_size)
    text(slide, cx - r + 10, cy + r * 0.22, 2 * r - 20, r * 0.6, small, size=small_size, color="BFEFFF",
         anchor=MSO_ANCHOR.TOP)


def badge(slide, cx, cy, r, ok):
    """Круглый значок: зелёная галочка или красный крестик."""
    e = box(slide, cx - r, cy - r, 2 * r, 2 * r, MSO_SHAPE.OVAL)
    col = "1FC77A" if ok else "E8285F"
    solid(e, col)
    line(e, "FFFFFF", 2.5)
    glow(e, col, 14, 60)
    if ok:
        k = r / 40
        fb = slide.shapes.build_freeform(px(cx - 20 * k), px(cy + 1 * k), scale=1.0)
        fb.add_line_segments([(px(cx - 6 * k), px(cy + 15 * k)), (px(cx + 21 * k), px(cy - 14 * k))], close=False)
        sh = fb.convert_to_shape()
    else:
        sh = slide.shapes.add_shape(MSO_SHAPE.MATH_MULTIPLY, px(cx - r * 0.75), px(cy - r * 0.75), px(r * 1.5), px(r * 1.5))
        solid(sh, "FFFFFF")
        line(sh, None)
        sh.shadow.inherit = False
        return
    sh.fill.background()
    sh.shadow.inherit = False
    line(sh, "FFFFFF", 6)


def podium_with(slide, cx, bottom, H, packs, pod_w=None, drop=True, gap=10):
    """Подиум с упаковками. packs: [(файл, ширина/высота)]."""
    pod_w = pod_w or H * 2.0
    picture(slide, A / "podium.png", cx - pod_w / 2, bottom - 0.34 * pod_w * 554 / 1376, w=pod_w)
    ws = [H * ar for _, ar in packs]
    tot = sum(ws) + gap * (len(ws) - 1)
    if drop:
        dh = H * 0.4
        picture(slide, A / "drop.png", cx - dh * 848 / 995 / 2, bottom - H - dh * 0.55, h=dh)
    x = cx - tot / 2
    for (f, ar), w in zip(packs, ws):
        picture(slide, A / f, x, bottom - H, h=H)
        x += w + gap


STILL = ("pack_stillavit_set.png", 503 / 744)
INTENS = ("pack_intensiv_set.png", 746 / 999)
C = A / "client"
R_ = ("®", {"sup": True})


def slide_01(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    background(s, "bg_alt.jpg")
    picture(s, C / "logo_nizhpharm_ru.png", 80, 60, h=78)
    CX = 510  # центр левой колонки, всё выровнено по нему
    fr = box(s, CX - 290, 240, 580, 222)
    line(fr, "FFFFFF", 1.25, dash="sysDash", alpha=85)
    text(s, CX - 290, 250, 580, 180, ["ОТ УВЛАЖНЕНИЯ", "ДО ЗАЖИВЛЕНИЯ:"], size=34, line_spacing=1.0)
    text(s, CX - 450, 482, 900, 64, "ЛИНЕЙКА", size=36, wrap=False)
    text(s, CX - 450, 540, 900, 130, [[("СТИЛЛАВИТ", {}), ("®", {"sup": True, "size": 36})]], size=76, wrap=False)
    ln = box(s, CX - 330, 698, 660, 3)
    gradient(ln, [(0, "FFFFFF", 0), (50, "BFE9FF", 90), (100, "FFFFFF", 0)])
    podium_with(s, 1400, 850, 460, [STILL, INTENS], pod_w=860)
    return s


def slide_04(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    background(s)
    title(s, "КАПЕЛЬ МНОГО,", "КАК ВЫБРАТЬ ПРАВИЛЬНО?")
    items = [("ic_one_drop", "1 КОМПОНЕНТ", False), ("ic_many", "МНОГО КОМПОНЕНТОВ", True)]
    xs = [640, 1280]
    cy = 410
    connector(s, xs[0] + 175, cy, xs[1] - 175, cy, arrow=True, dots=False, alpha=70)
    for (ic, lab, ok), cx in zip(items, xs):
        icon(s, ic, cx, cy, 290)
        badge(s, cx + 106, cy - 106, 40, ok)
        tab(s, cx - 230, 610, 460, 84, lab, size=22, color=WHITE if not ok else YELLOW)
    plaque(s, 240, 770, 1440, 140, [[("КОМБИНИРОВАННЫЕ СОСТАВЫ БОЛЕЕ ЭФФЕКТИВНЫ,", {})],
                                     [("ЧЕМ ИСКУССТВЕННЫЕ СЛЕЗЫ С ОДНИМ АКТИВНЫМ КОМПОНЕНТОМ", {}),
                                      ("1", {"sup": True})]], size=23)
    footnote(s, "1. Semp D. A., Beeson D., Sheppard A. L., Dutta D., Wolffsohn J. S. Artificial Tears: A Systematic "
                "Review // Clinical Optometry. 2023. Vol. 15. P. 9–27. DOI: 10.2147/OPTO.S350185")
    return s


def _case_title(s, after):
    title(s, "СУХОЙ ГЛАЗ", "ПАЦИЕНТ Л, 51 ГОД")
    lab = [("ПОСЛЕ СТИЛЛАВИТ" if after else "ДО СТИЛЛАВИТ", {}), ("®", {"sup": True})]
    tab(s, 760, 168, 400, 60, lab, size=20, color=YELLOW if after else WHITE)


def slide_05(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    background(s)
    _case_title(s, False)
    h = 420
    w1, w2 = h * 800 / 452, h * 842 / 635
    x0 = (1920 - w1 - w2 - 110) / 2
    photo_frame(s, C / "u_5_65.png", x0, 255, w1, h)
    photo_frame(s, C / "u_5_75.png", x0 + w1 + 110, 255, w2, h)
    dash = dotted(s, x0 + w1 + 18, 255 + h / 2, x0 + w1 + 92, 255 + h / 2)
    animate(s, 5, {"335": dash})
    y, hh = 720, 230
    blocks = [(80, 680), (790, 560), (1380, 460)]
    for bx, bw in blocks:
        panel(s, bx, y, bw, hh)
    icon(s, "ic_eye_tired", 165, y + hh / 2, 130)
    text(s, 245, y + 20, 490, 50, "ЖАЛОБЫ:", size=20, align=PP_ALIGN.LEFT)
    text(s, 245, y + 66, 490, 150, "на зрительную усталость, покраснения обоих глаз, ощущения периодического "
         "тумана и пленки перед обоими глазами", size=16, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP)
    icon(s, "ic_monitor", 875, y + hh / 2, 130)
    text(s, 955, y + 14, 375, 64, ["РАБОТАЕТ ЗА", "КОМПЬЮТЕРОМ ПО"], size=15, align=PP_ALIGN.LEFT)
    text(s, 955, y + 80, 370, 80, "10 ЧАСОВ", size=42, align=PP_ALIGN.LEFT, color=YELLOW)
    text(s, 955, y + 164, 370, 44, "в день ежедневно", size=17, bold=False, align=PP_ALIGN.LEFT)
    icon(s, "ic_acuity", 1465, y + hh / 2, 130)
    text(s, 1545, y + 40, 280, 100, "0,8", size=56, align=PP_ALIGN.LEFT, color=YELLOW)
    text(s, 1545, y + 140, 280, 50, "острота зрения", size=18, bold=False, align=PP_ALIGN.LEFT)
    footnote(s, CASE)
    return s


def slide_06(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    background(s)
    _case_title(s, True)
    h = 400
    w1, w2 = h * 800 / 412, h * 512 / 452
    x0 = (1920 - w1 - w2 - 110) / 2
    photo_frame(s, C / "u_6_84.png", x0, 255, w1, h)
    photo_frame(s, C / "u_6_85.png", x0 + w1 + 110, 255, w2, h)
    dash = dotted(s, x0 + w1 + 18, 255 + h / 2, x0 + w1 + 92, 255 + h / 2)
    animate(s, 6, {"354": dash})
    podium_with(s, 420, 905, 250, [STILL], pod_w=400, drop=False)
    tab(s, 720, 720, 1120, 90, [("СТИЛЛАВИТ", {}), ("®", {"sup": True}), (" 3 РАЗА В ДЕНЬ 2 НЕДЕЛИ:", {})], size=26)
    plaque(s, 720, 850, 545, 100, ["СТАБИЛИЗАЦИЯ", "СЛЕЗНОЙ ПЛЕНКИ"], size=21)
    plaque(s, 1295, 850, 545, 100, ["УМЕНЬШЕНИЕ", "ПОКРАСНЕНИЯ ГЛАЗ"], size=21)
    footnote(s, CASE)
    return s


def slide_08(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    background(s)
    title(s, [("ВАЖНО!!!", {"color": YELLOW})], "НАЛИЧИЕ ХОНДРОИТИНА СУЛЬФАТА НАТРИЯ")
    # по замечанию медиков: отдельной строкой под линией, как подпись к схеме, а не часть заголовка
    text(s, 360, 168, 1200, 50, "ДЕЙСТВИЕ НА ГЛАЗНУЮ ПОВЕРХНОСТЬ", size=20, color="BFEFFF")
    # Схема как в исходнике клиента: 4 механизма-стрелки остриём к хондроитину,
    # сверху и снизу — два итоговых эффекта. Цвет пар как в исходнике: синие (верх) и серые (низ).
    # Строгая сетка, всё симметрично относительно центра слайда:
    #   итог сверху | ряд стрелок | ряд стрелок | итог снизу — с равными промежутками
    #   молекула — ровно в центре между рядами (cy = 590), зазор стрелка–круг одинаковый с обеих сторон.
    cx = 960
    RH, AH = 100, 160                      # высота итоговых плашек и стрелок
    TOP_Y, BOTTOM = 250, 930               # от верха верхнего итога до низа нижнего
    G = (BOTTOM - TOP_Y - 2 * RH - 2 * AH) / 3   # один и тот же промежуток между всеми рядами
    ROW1 = TOP_Y + RH + G
    ROW2 = ROW1 + AH + G
    BOT_Y = ROW2 + AH + G
    cy = (ROW1 + ROW2 + AH) / 2            # центр молекулы = середина между рядами
    r = 150
    GAP = 45                               # зазор от острия стрелки до круга
    AW = cx - r - GAP - 70                 # ширина стрелки: от поля 70 до острия
    def arrow(y, to_right, blue, ic, lab):
        x = 70 if to_right else cx + r + GAP
        sh = s.shapes.add_shape(MSO_SHAPE.PENTAGON, px(x), px(y), px(AW), px(AH))
        sh.shadow.inherit = False
        sh.adjustments[0] = 0.32
        if not to_right:
            sh._element.spPr.find(qn("a:xfrm")).set("flipH", "1")
        if blue:
            gradient(sh, [(0, "2F7BFF", 85), (100, "1B4FD0", 85)], angle=90)
            line(sh, CYAN, 2.0)
            glow(sh, CYAN, 10, 45)
        else:
            gradient(sh, PLAQUE if to_right else [(100 - a, b, c) for a, b, c in reversed(PLAQUE)])
            line(sh, "D3DAE0", 1.0, alpha=70)
        tip = AH * 0.32
        ICON, PAD = 120, 20
        if to_right:   # [иконка][текст →]
            icon(s, ic, x + PAD + ICON / 2, y + AH / 2, ICON)
            tx, al = x + PAD + ICON + 24, PP_ALIGN.LEFT
        else:          # [← текст][иконка], зеркально
            icon(s, ic, x + AW - PAD - ICON / 2, y + AH / 2, ICON)
            tx, al = x + tip + 10, PP_ALIGN.RIGHT
        tw = AW - PAD - ICON - 24 - tip - 10
        text(s, tx, y, tw, AH, lab, size=17, color=WHITE if blue else NAVY, line_spacing=1.0)
    arrow(ROW1, True, True, "ic_collagen_link", "СВЯЗЬ С ПОВРЕЖДЕННЫМИ КОЛЛАГЕНОВЫМИ ЧАСТЯМИ РОГОВИЦЫ")
    arrow(ROW2, True, False, "ic_fibers", "ОРГАНИЗАЦИЯ ПРОТОФИБРИЛЛ В ФИБРИЛЛЫ И В ВОЛОКНА КОЛЛАГЕНА")
    arrow(ROW1, False, True, "ic_mediators_down", "УМЕНЬШЕНИЕ ХЕМОАТТРАКЦИИ МЕДИАТОРОВ ВОСПАЛЕНИЯ")
    arrow(ROW2, False, False, "ic_gag_up", "СТИМУЛЯЦИЯ СОБСТВЕННЫХ ГЛИКОЗАМИНОГЛИКАНОВ – РЕГУЛЯЦИЯ ЗАЖИВЛЕНИЯ")
    # молекула и подпись (подпись по центру на нижнем крае круга)
    photo_circle(s, A / "mol_big.png", cx, cy, r, ring_w=5)
    tab(s, cx - 200, cy + r - 26, 400, 52, "ХОНДРОИТИН СУЛЬФАТ НАТРИЯ", size=14)
    # итоговые эффекты: одинаковые плашки, по центру сверху и снизу
    RW = 1020
    def result(y, ic, lab):
        x = cx - RW / 2
        t = box(s, x, y, RW, RH, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.18)
        gradient(t, [(0, "06163F", 92), (100, "0B2F7A", 92)], angle=90)
        line(t, CYAN, 2.5)
        glow(t, CYAN, 14, 55)
        icon(s, ic, x + 60, y + RH / 2, 84)
        text(s, x + 110, y, RW - 220, RH, lab, size=19, color=YELLOW, line_spacing=1.0)
    result(TOP_Y, "ic_inflammation_down", "СНИЖЕНИЕ ВОСПАЛЕНИЯ")
    result(BOT_Y, "ic_clear_cornea", ["ЗАЖИВЛЕНИЕ БЕЗ ИЗЛИШНЕГО РУБЦЕВАНИЯ /",
                                      "ПРЕДОТВРАЩЕНИЕ ПОМУТНЕНИЯ РОГОВИЦЫ"])
    footnote(s, ["Тахчиди Е.Х., Горбунова К.С. ФГБУ «МНТК «Микрохирургия глаза им. акад. С.Н. Федорова» Минздрава "
                 "России E-mail: filial-nauka@yandex.ru Применение сульфатированных гликозаминогликанов в офтальмологии",
                 "Анисимов С.И. Основные механизмы протекции тканей глаза с применением сульфатированных "
                 "гликозаминогликанов. Экспериментальные исследования // Глаукома.– 2007.№2.– С. 23–27.",
                 "S. Meier, E.D. Hay. Stimulation of Extracellular Matrix Synthesis in the Developing Cornea by "
                 "Glycosaminoglycans (epithelium/tissue interaction). Proc. Nat. Acad. Sci. pp. 2310-2313"])
    return s


def slide_09(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    background(s)
    title(s, "ДОПРОДАЖА", "К АНТИГЛАУКОМНЫМ КАПЛЯМ",
          line2=[("ДЕЙСТВИЕ БАХ", {}), ("*", {"sup": True}), (" НА ПЕРЕДНЮЮ ПОВЕРХНОСТЬ ГЛАЗА", {})])
    rows = [("0,1 – 0,05%", "РАСТВОРЫ БАХ", "ВЫЗЫВАЮТ МГНОВЕННЫЙ ЛИЗИС КОНЪЮНКТИВЫ"),
            ("0,01%", "РАСТВОР БАХ", "ГИБЕЛЬ КЛЕТОК В ТЕЧЕНИЕ 24 ЧАСОВ"),
            ("0,005 – 0,0001%", "РАСТВОР БАХ",
             "РАСТВОР ТОРМОЗИТ РОСТ И РАЗВИТИЕ КЛЕТОК И ЗАПУСКАЕТ ПРОЦЕСС ИХ ГИБЕЛИ В ТЕЧЕНИЕ 24–72 Ч")]
    for i, (v, lab, t) in enumerate(rows):
        y = 265 + i * 225
        tab(s, 80, y, 410, 170, [[(v, {})], [(lab, {"size": 18, "color": "BFEFFF"})]], size=30)
        plaque(s, 510, y, 700, 170, t, size=19, pad=32)
    photo_circle(s, A / "ph_red_eye.png", 1530, 600, 290, ring_w=5)
    footnote(s, ["*Бензалкония хлорид",
                 "Epstein SP, Ahdoot M, Marcus E, Asbell PA. Comparative toxicity of preservatives on immortalized corneal "
                 "and conjunctival epithelial cells. J Ocul Pharmacol Ther. 2009 Apr;25(2):113-9. "
                 "doi: 10.1089/jop.2008.0098. PMID: 19284328; PMCID: PMC2958436."])
    return s


def slide_10(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    background(s)
    title(s, [("ПРОФИЛАКТИКА ДЕЙСТВИЯ БАХ", {}), ("*", {"sup": True})], line2="ПАЦИЕНТКА Н, 50 ЛЕТ")
    w, h = 560, 360
    photo_frame(s, C / "u_10_141.png", 80, 320, w, h)
    tab(s, 1280, 250, 200, 56, "ИТОГ", size=22, color=YELLOW)
    photo_frame(s, C / "u_10_142.png", 1280, 320, w, h)
    # белые кружки, как у клиента (доли исходного фото; второе фото обрезано по высоте до 1,556)
    c1 = circle_mark(s, 80 + 0.105 * w, 320 + 0.5517 * h, 0.1244 * w)
    c2 = circle_mark(s, 80 + 0.6278 * w, 320 + 0.5783 * h, 0.1876 * w)
    c3 = circle_mark(s, 1280 + 0.5 * w, 320 + 0.5 * h, 0.1894 * w)
    animate(s, 10, {"604": c1, "603": c2, "605": c3})
    bubble(s, 830, 470, 100, "4", ["РАЗА В ДЕНЬ"], small_size=14)
    bubble(s, 1090, 470, 100, "7", ["ДНЕЙ"], small_size=14)
    connector(s, 650, 470, 728, 470, dots=False, alpha=70)
    connector(s, 932, 470, 988, 470, dots=False, alpha=70)
    connector(s, 1192, 470, 1268, 470, arrow=True, dots=False, alpha=70)
    plaque(s, 680, 600, 560, 100, ["ЗА 30 МИНУТ ДО ИНСТИЛЛЯЦИЙ", "ЛАТАНОПРОСТА"], size=19)
    podium_with(s, 960, 905, 190, [INTENS], pod_w=360, drop=False)
    footnote(s, ["*бензалкония хлорид", CASE])
    return s


def slide_11(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    background(s)
    title(s, "ТРАВМАТИЧЕСКОЕ ПОРАЖЕНИЕ", "РОГОВИЦЫ")
    xs = [250, 605, 960, 1315, 1670]
    cy, r = 390, 140
    for i in range(4):
        connector(s, xs[i] + r + 14, cy, xs[i + 1] - r - 14, cy, arrow=True, dots=False, alpha=75)
    for i, x in enumerate(xs, 1):
        photo_circle(s, C / f"trauma_{i}.png", x, cy, r, ring_w=4 if i < 5 else 6)
    tab(s, xs[-1] - 110, cy + r + 30, 220, 60, "ИТОГ", size=24, color=YELLOW)
    podium_with(s, 700, 905, 250, [INTENS], pod_w=440, drop=False)
    bubble(s, 1100, 780, 110, "6", ["РАЗ В ДЕНЬ"], big_size=52)
    bubble(s, 1400, 780, 110, "1", ["МЕСЯЦ"], big_size=52)
    connector(s, 900, 780, 986, 780, dots=False, alpha=70)
    connector(s, 1214, 780, 1286, 780, dots=False, alpha=70)
    footnote(s, CASE)
    return s


def slide_12(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    background(s)
    title(s, "ЗАЖИВЛЕНИЕ", "ПРИ ТРАВМАХ РОГОВИЦЫ", line2="И ПОСЛЕ ОПЕРАЦИЙ")
    comps = [("mol_hyaluronate", "НАТРИЯ ГИАЛУРОНАТ",
              ["Связывает молекулы воды (увлажняет), усиливает миграцию клеток в очаг воспаления",
               "Улучшает секрецию всех компонентов слезы, начиная с муцинового"]),
             ("mol_panthenol", "D-ПАНТЕНОЛ",
              ["Стимулирует репаративные процессы в тканях глазной поверхности после перенесенного воспаления"]),
             ("mol_chondroitin", "ХОНДРОИТИН СУЛЬФАТ НАТРИЯ",
              ["Оказывает противовоспалительное, противоотечное действие, снижает рубцевание",
               "Уменьшает отек, механическое сдавление протоков желез, рубцовые изменения тканей конъюнктивы, "
               "особенно при вирусных конъюнктивитах"])]
    for i, (mol, name, bullets) in enumerate(comps):
        y = 225 + i * 250
        photo_circle(s, A / f"{mol}.png", 170, y + 100, 88)
        plaque(s, 290, y, 640, 58, name, size=19, align=PP_ALIGN.LEFT)
        text(s, 300, y + 68, 1040, 170, [[("•  " + b, {})] for b in bullets], size=15, bold=False,
             align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, line_spacing=1.05)
    podium_with(s, 1598, 860, 440, [INTENS], pod_w=640)
    footnote(s, "Майчук Д.Ю., Лошкарева А.О. Особенности терапии пациентов с синдромом сухого глаза, в том числе "
                "с нарушением эпителизации роговицы. Офтальмология. 2019;16(4):529–536. "
                "https://doi.org/10.18008/1816-5095-2019-4-529-536")
    return s


def slide_14(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    background(s)
    title(s, "ДЛЯ КОГО")
    cols = [(80, [[("СТИЛЛАВИТ", {}), R_], [("ДЛЯ УВЛАЖНЕНИЯ", {"size": 17, "color": "BFEFFF"})]], STILL,
             [("ph_rub_eye", [[("ПРИ ПЕРВЫХ ПРИЗНАКАХ СИНДРОМА «СУХОГО ГЛАЗА»", {}), ("*", {"sup": True})]]),
              ("ph_eye_healthy", [[("ПРОФИЛАКТИКА РУБЦЕВАНИЯ ДО ОПЕРАЦИИ", {}), ("**", {"sup": True})]]),
              ("ph_office", [[("УСТАЛОСТЬ ГЛАЗ ПРИ ДЛИТЕЛЬНОЙ РАБОТЕ НА КОМПЬЮТЕРЕ, ПЕРЕД ТЕЛЕВИЗОРОМ, "
                               "ПЛАНШЕТОМ, МОБИЛЬНЫМ ТЕЛЕФОНОМ", {})]])]),
            (1000, [[("СТИЛЛАВИТ", {}), R_, (" ИНТЕНСИВ", {"color": YELLOW})],
                    [("ДЛЯ ЗАЖИВЛЕНИЯ", {"size": 17, "color": "BFEFFF"})]], INTENS,
             [("ph_damaged_eye", [[("ПРИ ПОВРЕЖДЕНИЯХ, ТРАВМАХ РОГОВИЦЫ", {}), ("***", {"sup": True})]]),
              ("ph_exam", [[("ПОСЛЕ ОФТАЛЬМОЛОГИЧЕСКИХ ХИРУРГИЧЕСКИХ ОПЕРАЦИЙ", {}), ("***", {"sup": True})]]),
              ("ph_red_eye", [[("ПРИ РАЗЛИЧНЫХ КОНЪЮНКТИВИТАХ И КЕРАТИТАХ", {}), ("***", {"sup": True})]])])]
    for x0, head, pack, items in cols:
        tab(s, x0, 180, 840, 96, head, size=26)
        for i, (ph, lab) in enumerate(items):
            y = 320 + i * 220
            photo_circle(s, A / f"{ph}.png", x0 + 88, y + 75, 85)
            plaque(s, x0 + 195, y - 5, 645, 160, lab, size=15, align=PP_ALIGN.LEFT, pad=28)
    footnote(s, ["*Яни Е.В., Селиверстова К.Е. Слезозаместители комплексного состава в лечении синдрома «сухого "
                 "глаза». Российский офтальмологический журнал. 2018; 11 (3): DOI: 10.21516/2072-0076-2018-11-3",
                 "**Makashova NV, Vasillyeva AE, Kolosova OYu. Three-component tear substitute as preoperative support in "
                 "glaucoma surgery. Russian Annals of Ophthalmology. 2024;140(3):51-58. (In Russ.)",
                 "*** В составе комплексной терапии"])
    return s


CASE = "Клинический случай из личного архива Дизер Анастасии Евгеньевны к.м.н., руководитель офтальмологического центра сети клиник “Столица”, г. Москва"


def dotted(slide, x1, y1, x2, y2):
    from pptx.enum.shapes import MSO_CONNECTOR
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, px(x1), px(y1), px(x2), px(y2))
    c.line.color.rgb = RGBColor.from_string("FFFFFF")
    c.line.width = Pt(2.5)
    _sub(c.line._get_or_add_ln(), "a:prstDash", val="sysDot")
    return c


def circle_mark(slide, cx, cy, r):
    e = box(slide, cx - r, cy - r, 2 * r, 2 * r, MSO_SHAPE.OVAL)
    line(e, "FFFFFF", 3)
    return e


CLIENT_PPTX = W.parent / "source" / "client_return_18-12" / "Стиллавит_ФК_1кв_2027_с_согласования.pptx"
_CLIENT = None


def animate(slide, n, mapping):
    """Копирует анимацию со слайда n файла клиента; mapping: номер фигуры клиента -> наша фигура."""
    global _CLIENT
    if _CLIENT is None:
        _CLIENT = Presentation(CLIENT_PPTX)
    src_slide = _CLIENT.slides[n - 1]
    names = {str(sh.shape_id): (sh.name.split(";")[1] if ";" in sh.name else sh.name) for sh in src_slide.shapes}
    t = copy.deepcopy(src_slide._element.find(qn("p:timing")))
    for el in t.iter():
        sp = el.get("spid")
        if sp is not None:
            el.set("spid", str(mapping[names[sp]].shape_id))
    ext = slide._element.find(qn("p:extLst"))
    (ext.addprevious(t) if ext is not None else slide._element.append(t))


def client_bg(prs, n):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    name = "ret_s7_fixed" if n == 7 else f"ret_s{n}_clean"   # сл. 7: «хондроитин» по замечанию медиков
    picture(s, A / "client_slides" / f"{name}.jpg", 0, 0, 1920, 1080)
    return s


def slide_c2(prs):
    s = client_bg(prs, 2)
    tab(s, 60, 760, 960, 96, [[("ВНИМАНИЕ!!!", {"color": YELLOW}), (" КАЖДЫЙ ВТОРОЙ СТРАДАЕТ ССГ", {}),
                                ("*1", {"sup": True})]], size=22)
    footnote(s, ["**ССГ – синдром сухого глаза",
                 "1. Егоров А. Е., Елисеева Т. О. Препараты гиалуроновой кислоты в лечении синдрома сухого глаза "
                 "// РМЖ. Клиническая офтальмология. 2016;",
                 "2. Бржеский В. В. Синдром «Сухого глаза» - болезнь цивилизации: современные возможности диагностики "
                 "и лечения // МС. 2013. №3."])
    return s


def slide_c3(prs):
    s = client_bg(prs, 3)
    footnote(s, "Горенков Р. В., Рябцева А. А., Агафонов Б. В. и др. Синдром сухого глаза в общей врачебной практике "
                "// Эффективная фармакотерапия. 2019; Т. 15; 33: 30–36")
    return s


def slide_c7(prs):
    s = client_bg(prs, 7)
    fr = box(s, 60, 40, 300, 82)
    line(fr, "FFFFFF", 1.25, dash="sysDash", alpha=85)
    text(s, 60, 40, 300, 82, "РЕШЕНИЕ", size=30, color=YELLOW)
    footnote(s, "Майчук Д.Ю., Лошкарева А.О. Особенности терапии пациентов с синдромом сухого глаза, в том числе "
                "с нарушением эпителизации роговицы. Офтальмология. 2019;16(4):529–536")
    return s


OURS = {1: slide_01, 4: slide_04, 5: slide_05, 6: slide_06, 8: slide_08, 9: slide_09, 10: slide_10,
        11: slide_11, 12: slide_12, 13: slide_13, 14: slide_14}
CLIENT = {2: slide_c2, 3: slide_c3, 7: slide_c7}


def new_prs():
    prs = Presentation()
    prs.slide_width, prs.slide_height = px(1920), px(1080)
    return prs


def main():
    import sys
    out = W / "out"
    out.mkdir(exist_ok=True)
    only = [int(a) for a in sys.argv[1:]]
    if only:  # быстрый просмотр отдельных слайдов
        prs = new_prs()
        for n in only:
            {**OURS, **CLIENT}[n](prs)
        prs.save(out / "Stillavit_slides.pptx")
        print(out / "Stillavit_slides.pptx")
        return
    def mark(prs):
        sl = list(prs.slides)
        for sld in (sl if APPROVAL_ON == "all" else [sl[0], sl[-1]]):
            approval(sld)

    prs = new_prs()
    for n in sorted(OURS):
        OURS[n](prs)
    mark(prs)
    prs.save(out / "Стиллавит_переделанные_11_слайдов.pptx")
    prs = new_prs()
    for n in range(1, 15):
        {**OURS, **CLIENT}[n](prs)
    mark(prs)
    prs.save(out / "Стиллавит_ФК_1кв_2027_полная.pptx")
    print("ok")


if __name__ == "__main__":
    main()
