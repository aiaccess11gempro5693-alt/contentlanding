# -*- coding: utf-8 -*-
"""Сборка доработанного маркетингового отчёта (Валокордин / Валокордин-Доксиламин).

Берёт исходник source/report_v1.pptx (оставляет обложку, титул и контакты, тему и мастер),
остальные слайды строит заново. Запуск: python3 build/build.py  -> out/report_v2.pptx
"""
import copy
import os
import re

from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "source", "report_v1.pptx")
OUT_DIR = os.path.join(ROOT, "out")
A = lambda n: os.path.join(HERE, "assets", n)

# ---------------------------------------------------------------- палитра (из исходника)
NAVY = RGBColor(0x1F, 0x3E, 0x7A)
BLUE = RGBColor(0x00, 0x6C, 0xE6)
DBLUE = RGBColor(0x00, 0x43, 0x98)
CYAN = RGBColor(0x00, 0xA3, 0xFF)
RED = RGBColor(0xE5, 0x2B, 0x2B)
LRED = RGBColor(0xFF, 0x59, 0x5A)
GREEN = RGBColor(0x2E, 0x9E, 0x4F)
GREY = RGBColor(0x6C, 0x73, 0x7D)
LGREY = RGBColor(0xA9, 0xB8, 0xCF)
PALE = RGBColor(0xF0, 0xF4, 0xFA)
PALE2 = RGBColor(0xDC, 0xE8, 0xF8)
LINE = RGBColor(0xD6, 0xE0, 0xF0)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
ORANGE = RGBColor(0xF2, 0x8C, 0x28)

VAL = BLUE        # Валокордин
VD = NAVY         # Валокордин-Доксиламин
BEFORE = LGREY    # замер «до»

HFONT = "Inter"
BFONT = "Calibri"

# ---------------------------------------------------------------- типографика
PREP = r"(?:в|и|к|с|о|у|а|на|по|до|из|за|от|не|без|при|для|что|но|их|ни|то|же|ли|об|со|во|ко)"


def nb(t):
    """Неразрывные пробелы: число + слово, короткие предлоги, тире."""
    t = re.sub(r"(\d) (?=\d{3}\b)", "\\1\u00a0", t)                 # 1 311
    t = re.sub(r"(\d) (?=[А-Яа-яЁёA-Za-z%№])", "\\1\u00a0", t)       # 843 врача
    t = re.sub(r"(?<![\w])(" + PREP + r") ", "\\1\u00a0", t, flags=re.I)
    t = re.sub(r" (—|–)", "\u00a0\\1", t)
    t = re.sub(r"(?<![\w])-(?=\d)", "\u2212", t)               # минус
    return t


# ---------------------------------------------------------------- базовые помощники
def emu(v):
    return Inches(v)


def set_shadow(shape, alpha=16000, blur=90000, dist=30000):
    spPr = shape._element.spPr
    eff = etree.SubElement(spPr, qn("a:effectLst"))
    sh = etree.SubElement(eff, qn("a:outerShdw"), blurRad=str(blur), dist=str(dist), dir="5400000",
                          algn="t", rotWithShape="0")
    clr = etree.SubElement(sh, qn("a:srgbClr"), val="1F3E7A")
    etree.SubElement(clr, qn("a:alpha"), val=str(alpha))


def box(slide, x, y, w, h, fill=WHITE, line=None, radius=0.14, shadow=True, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
        line_w=1.0):
    s = slide.shapes.add_shape(shape, emu(x), emu(y), emu(w), emu(h))
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = min(0.5, radius / min(w, h))
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(line_w)
    if shadow:
        set_shadow(s)
    s.text_frame.text = ""
    return s


def _apply_run(r, size, color, bold, font, italic=False):
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.name = font
    if color is not None:
        r.font.color.rgb = color


def text(slide, x, y, w, h, paras, size=12, color=NAVY, bold=False, align=PP_ALIGN.LEFT, font=BFONT,
         anchor=MSO_ANCHOR.TOP, spacing=None, margin=0.0, line_spacing=None):
    """paras: str | list[str | list[(text, {opts})]]"""
    tb = slide.shapes.add_textbox(emu(x), emu(y), emu(w), emu(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    for side in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, side, emu(margin))
    tf.vertical_anchor = anchor
    fill_tf(tf, paras, size, color, bold, align, font, spacing, line_spacing)
    return tb


def fill_tf(tf, paras, size=12, color=NAVY, bold=False, align=PP_ALIGN.LEFT, font=BFONT, spacing=None,
            line_spacing=None):
    if isinstance(paras, str):
        paras = [paras]
    first = True
    for p in paras:
        para = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        para.alignment = align
        if spacing is not None:
            para.space_after = Pt(spacing)
        if line_spacing is not None:
            para.line_spacing = line_spacing
        runs = [(p, {})] if isinstance(p, str) else p
        for t, o in runs:
            r = para.add_run()
            r.text = nb(t)
            _apply_run(r, o.get("size", size), o.get("color", color), o.get("bold", bold), o.get("font", font),
                       o.get("italic", False))
    return tf


def label_in(shape, paras, size=12, color=WHITE, bold=True, align=PP_ALIGN.CENTER, font=BFONT,
             anchor=MSO_ANCHOR.MIDDLE, margin=0.06):
    tf = shape.text_frame
    tf.word_wrap = True
    for side in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, side, emu(margin))
    tf.vertical_anchor = anchor
    tf.paragraphs[0].text = ""
    fill_tf(tf, paras, size, color, bold, align, font)
    return shape


# ---------------------------------------------------------------- каркас слайда
class Deck:
    def __init__(self):
        self.prs = Presentation(SRC)
        self.layout = self.prs.slides[3].slide_layout
        self.page = 3  # нумерация с 3 (обложка и титул — 1 и 2)

    def slide(self, title, page=True):
        s = self.prs.slides.add_slide(self.layout)
        for ph in list(s.placeholders):
            ph._element.getparent().remove(ph._element)
        s.shapes.add_picture(A("bg.png"), 0, 0, self.prs.slide_width, self.prs.slide_height)
        s.shapes.add_picture(A("logo_cbt.png"), emu(9.41), emu(0.09), emu(1.66), emu(0.93))
        if title:
            s.shapes.add_picture(A("header_pill.png"), emu(0.18), emu(0.38), emu(7.43), emu(0.74))
            s.shapes.add_picture(A("header_icon.png"), emu(7.02), emu(0.45), emu(0.5), emu(0.5))
            text(s, 0.33, 0.47, 6.6, 0.55, title, size=22 if len(title) <= 26 else (19 if len(title) <= 32 else 17), color=WHITE, font=HFONT, align=PP_ALIGN.CENTER,
                 anchor=MSO_ANCHOR.MIDDLE)
        if page:
            text(s, 10.45, 7.12, 0.6, 0.25, str(self.page), size=9, color=GREY, align=PP_ALIGN.RIGHT)
            self.page += 1
        return s


def footnote(s, t, y=7.1, w=9.9):
    text(s, 0.45, y, w, 0.32, t, size=8, color=GREY)


def conclusion(s, paras, y=6.08, h=0.95, x=0.45, w=10.35, size=12):
    b = box(s, x, y, w, h, fill=WHITE, line=None)
    bar = box(s, x, y, 0.12, h, fill=RED, radius=0.05, shadow=False, shape=MSO_SHAPE.RECTANGLE)
    text(s, x + 0.3, y, 1.15, h, "ВЫВОД", size=12, color=RED, bold=True, font=HFONT, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + 1.45, y + 0.04, w - 1.65, h - 0.08, paras, size=size, color=NAVY, anchor=MSO_ANCHOR.MIDDLE,
         spacing=2)
    return b


def subhead(s, x, y, w, t, color=NAVY, size=12, align=PP_ALIGN.LEFT):
    return text(s, x, y, w, 0.3, t, size=size, color=color, bold=True, align=align, font=HFONT)


def chip(s, x, y, w, h, t, fill=BLUE, color=WHITE, size=11, bold=True, radius=None):
    c = box(s, x, y, w, h, fill=fill, shadow=False, radius=radius if radius else h / 2)
    label_in(c, t, size=size, color=color, bold=bold)
    return c


def kpi(s, x, y, w, h, big, small, fill=WHITE, big_color=BLUE, small_color=NAVY, big_size=30, small_size=11,
        sub=None, sub_color=GREY):
    box(s, x, y, w, h, fill=fill)
    text(s, x + 0.1, y + 0.12, w - 0.2, 0.62, big, size=big_size, color=big_color, bold=True, font=HFONT,
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + 0.12, y + 0.78, w - 0.24, h - 0.85, ([small] if isinstance(small, str) else small) +
         ([[(sub, {"color": sub_color, "bold": False, "size": small_size - 1})]] if sub else []),
         size=small_size, color=small_color, bold=True, align=PP_ALIGN.CENTER)


def hbars(s, x, y, w, rows, maxv=None, bar_h=0.2, gap=0.12, label_w=1.9, color=BLUE, size=10, val_fmt=None,
          val_w=0.55, label_color=NAVY, highlight=None):
    """Горизонтальные полосы: rows = [(label, value)]"""
    maxv = maxv or max(v for _, v in rows) or 1
    bw = w - label_w - val_w
    for i, (lab, v) in enumerate(rows):
        yy = y + i * (bar_h + gap)
        text(s, x, yy - 0.04, label_w - 0.08, bar_h + 0.08, lab, size=size, color=label_color,
             align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
        box(s, x + label_w, yy, bw, bar_h, fill=PALE, shadow=False, radius=bar_h / 2)
        c = color if not highlight or i not in highlight else highlight[i]
        if v > 0:
            box(s, x + label_w, yy, max(bar_h, bw * v / maxv), bar_h, fill=c, shadow=False, radius=bar_h / 2)
        text(s, x + label_w + bw + 0.06, yy - 0.04, val_w, bar_h + 0.08, val_fmt(v) if val_fmt else str(v),
             size=size, color=NAVY, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    return y + len(rows) * (bar_h + gap)


def pct(v, d=0):
    s = f"{v:.{d}f}".replace(".", ",")
    return s + "%"


def fmt(v, d=1):
    return f"{v:.{d}f}".replace(".", ",")


# ---------------------------------------------------------------- диаграммы (нативные, редактируемые)
def style_chart(ch, size=10, legend=True):
    ch.font.size = Pt(size)
    ch.font.name = BFONT
    ch.font.color.rgb = NAVY
    ch.has_legend = legend
    if legend:
        ch.legend.position = XL_LEGEND_POSITION.TOP
        ch.legend.include_in_layout = False
        ch.legend.font.size = Pt(size)
        ch.legend.font.color.rgb = NAVY


def column_chart(s, x, y, w, h, cats, series, colors, size=10, legend=True, num_fmt='0', gap=60, overlap=-10,
                 vmax=None, vmin=None, label_size=None, bar=False):
    cd = CategoryChartData()
    cd.categories = cats
    for name, vals in series:
        cd.add_series(name, vals)
    kind = XL_CHART_TYPE.BAR_CLUSTERED if bar else XL_CHART_TYPE.COLUMN_CLUSTERED
    gf = s.shapes.add_chart(kind, emu(x), emu(y), emu(w), emu(h), cd)
    ch = gf.chart
    style_chart(ch, size, legend)
    plot = ch.plots[0]
    plot.gap_width = gap
    plot.overlap = overlap
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.number_format = num_fmt
    dl.number_format_is_linked = False
    dl.font.size = Pt(label_size or size)
    dl.font.bold = True
    dl.font.color.rgb = NAVY
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    for ser, c in zip(plot.series, colors):
        ser.format.fill.solid()
        ser.format.fill.fore_color.rgb = c
        ser.format.line.fill.background()
        ser.invert_if_negative = False
    va = ch.value_axis
    va.visible = False
    va.has_major_gridlines = False
    va.major_tick_mark = 2  # none
    if vmax is not None:
        va.maximum_scale = vmax
    if vmin is not None:
        va.minimum_scale = vmin
    ca = ch.category_axis
    ca.tick_labels.font.size = Pt(size)
    ca.tick_labels.font.color.rgb = NAVY
    ca.format.line.color.rgb = LINE
    ca.has_major_gridlines = False
    if bar:
        ca.reverse_order = True
    return ch


# ---------------------------------------------------------------- таблицы
def table(s, x, y, w, h, data, col_w=None, size=10, header_fill=BLUE, first_col_bold=True, zebra=True,
          row_h=None, cell_colors=None, bold_rows=(), align_first=PP_ALIGN.LEFT, header_size=None,
          header_rows=1):
    rows, cols = len(data), len(data[0])
    gt = s.shapes.add_table(rows, cols, emu(x), emu(y), emu(w), emu(h))
    tbl = gt.table
    tblPr = tbl._tbl.tblPr
    # убрать встроенный стиль
    for el in tblPr.findall(qn("a:tableStyleId")):
        tblPr.remove(el)
    tbl.first_row = False
    tbl.horz_banding = False
    if col_w:
        tot = sum(col_w)
        for i, cw in enumerate(col_w):
            tbl.columns[i].width = emu(w * cw / tot)
    if row_h:
        for i in range(rows):
            tbl.rows[i].height = emu(row_h if not isinstance(row_h, list) else row_h[i])
    for r in range(rows):
        for c in range(cols):
            cell = tbl.cell(r, c)
            v = data[r][c]
            cell.margin_left = cell.margin_right = emu(0.06)
            cell.margin_top = cell.margin_bottom = emu(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            hdr = r < header_rows
            fill = header_fill if hdr else (PALE if (zebra and r % 2 == 0) else WHITE)
            if r in bold_rows:
                fill = PALE2
            col = WHITE if hdr else NAVY
            if cell_colors and (r, c) in cell_colors:
                cc = cell_colors[(r, c)]
                if cc[0] is not None:
                    fill = cc[0]
                if cc[1] is not None:
                    col = cc[1]
            cell.fill.solid()
            cell.fill.fore_color.rgb = fill
            tf = cell.text_frame
            tf.word_wrap = True
            tf.paragraphs[0].text = ""
            bold = hdr or (c == 0 and first_col_bold) or r in bold_rows
            fill_tf(tf, str(v), size=(header_size or size) if hdr else size, color=col, bold=bold,
                    align=(align_first if c == 0 and not hdr else PP_ALIGN.CENTER))
            # тонкие границы
            tcPr = cell._tc.get_or_add_tcPr()
            for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
                ln = etree.SubElement(tcPr, qn(tag), w="6350")
                sf = etree.SubElement(ln, qn("a:solidFill"))
                etree.SubElement(sf, qn("a:srgbClr"), val="D6E0F0")
    return tbl


def merge(tbl, r1, c1, r2, c2):
    tbl.cell(r1, c1).merge(tbl.cell(r2, c2))


# ================================================================ ДАННЫЕ
SPEC = ["Терапевты", "Кардиологи", "Неврологи"]
PLAN = [500, 200, 300]
CONN = [629, 272, 410]
DONE = [438, 140, 265]
LPU = [56, 72, 150]

NPS = {  # (до, после, прирост из отчёта)
    "V": [(36, 74, 37.5), (51, 81, 29.7), (35, 77, 42.6)],
    "D": [(20, 63, 42.9), (34, 74, 39.1), (31, 68, 36.8)],
}
NPS_ALL = {"V": (38, 76, 37.8), "D": (26, 66, 40.3)}

# распределение до/после: (ответов, критики, нейтралы, сторонники, NPS, ср. балл)
NPSTAB = {
    "Терапевты": {"V": [(439, 120, 41, 278, 36, "7,7"), (438, 30, 56, 352, 74, "9,1")],
                  "D": [(439, 131, 88, 220, 20, "7,4"), (438, 53, 55, 330, 63, "8,8")]},
    "Кардиологи": {"V": [(145, 31, 9, 105, 51, "8,1"), (140, 8, 11, 121, 81, "9,3")],
                   "D": [(145, 35, 25, 85, 34, "7,9"), (140, 12, 13, 115, 74, "9,1")]},
    "Неврологи": {"V": [(270, 81, 14, 175, 35, "7,7"), (266, 20, 20, 226, 77, "9,2")],
                  "D": [(270, 70, 46, 154, 31, "7,6"), (265, 28, 29, 208, 68, "9,0")]},
}
# частота назначения до курса: (врачей, доля, NPS до, NPS после)
FREQ = {
    "Терапевты": {"V": [(121, 28, 75, 92), (259, 59, 42, 78), (58, 13, -76, 17)],
                  "D": [(88, 20, 61, 94), (289, 66, 27, 70), (61, 14, -70, -13)]},
    "Кардиологи": {"V": [(44, 31, 96, 100), (90, 64, 44, 74), (6, 4, -83, 33)],
                   "D": [(33, 24, 64, 91), (94, 67, 43, 83), (13, 9, -85, -38)]},
    "Неврологи": {"V": [(85, 32, 68, 92), (153, 58, 40, 81), (27, 10, -85, 11)],
                  "D": [(61, 23, 64, 93), (181, 68, 35, 74), (23, 9, -87, -44)]},
}
# переходы: критики до -> (сторонники, нейтралы, критики); нейтралы до -> (сторонники, нейтралы, критики); сторонники до
TRANS = {
    "Терапевты": {"V": ((49, 41, 30), (26, 15, 0), 277), "D": ((37, 41, 53), (74, 14, 0), 219)},
    "Кардиологи": {"V": ((12, 7, 8), (5, 4, 0), 104), "D": ((9, 12, 12), (23, 1, 0), 83)},
    "Неврологи": {"V": ((39, 19, 19), (12, 1, 1), 174), "D": ((15, 26, 28), (41, 3, 0), 152)},
}
REASONS = ["Эффективность", "Безопасность", "Доверие производителю", "Форма выпуска", "Цена", "Другое"]
# драйверы до, драйверы после, барьеры до, барьеры после (кол-во врачей)
DRB = {
    "Терапевты": {"V": ([91, 59, 53, 45, 25, 5], [146, 79, 75, 39, 11, 2], [45, 52, 19, 13, 11, 21], [36, 28, 13, 7, 1, 1]),
                  "D": ([90, 36, 47, 26, 18, 3], [153, 66, 63, 35, 7, 6], [67, 57, 29, 11, 11, 44], [41, 29, 18, 15, 2, 3])},
    "Кардиологи": {"V": ([39, 28, 16, 13, 7, 2], [61, 33, 10, 11, 5, 1], [10, 11, 5, 5, 5, 4], [3, 7, 7, 2, 0, 0]),
                   "D": ([35, 15, 15, 10, 6, 4], [50, 22, 25, 14, 0, 4], [20, 7, 11, 11, 2, 9], [13, 4, 3, 3, 0, 2])},
    "Неврологи": {"V": ([77, 25, 26, 29, 15, 3], [105, 40, 49, 24, 7, 1], [29, 19, 21, 8, 10, 8], [11, 7, 10, 6, 3, 3]),
                  "D": ([44, 32, 46, 16, 14, 2], [77, 46, 62, 16, 2, 5], [38, 27, 24, 5, 7, 15], [22, 10, 16, 5, 0, 4])},
}
# оппоненты после курса (по специальностям, из отчёта)
OPP = {
    "Терапевты": {
        "V": dict(n=86, base=[("Личный опыт", 29), ("Отзывы коллег", 24), ("Образовательные материалы", 14)],
                  why=[("Рекомендации коллег / КОЛ", 27), ("Опыт пациентов", 23), ("Клинические исследования", 15),
                       ("Медпредставители", 9), ("Цена / качество", 1)],
                  trust=[("Мало информации", 4), ("Локация производства", 4), ("Мало рекламы", 3), ("Мало отзывов", 2)],
                  eff=(38, "Атаракс 28, Грандаксин 23, Стрезам 14, Феназепам 12, Алпразолам 6"),
                  safe=(29, "Пустырник 14, Валериана 13, Афобазол 8, Тенотен 8, Глицин 5")),
        "D": dict(n=108, base=[("Личный опыт", 30), ("Образовательные материалы", 21), ("Отзывы коллег", 21)],
                  why=[("Рекомендации коллег / КОЛ", 30), ("Опыт пациентов", 25), ("Клинические исследования", 20),
                       ("Медпредставители", 13), ("Цена / качество", 2)],
                  trust=[("Мало информации", 8), ("Локация производства", 5), ("Мало отзывов", 4), ("Мало рекламы", 1)],
                  eff=(42, "Донормил 21, Триттико 18, Сновитер 14, доксиламин (МНН) 10, Сомнол 9"),
                  safe=(30, "Мелатонин / Мелаксен / Меларена 30, Донормил 22, доксиламин (МНН) 5, Персен 4, Ново-Пассит 3")),
    },
    "Кардиологи": {
        "V": dict(n=19, base=[("Отзывы коллег", 4), ("Образовательные материалы", 4), ("Личный опыт", 2)],
                  why=[("Рекомендации коллег / КОЛ", 5), ("Опыт пациентов", 4), ("Клинические исследования", 2),
                       ("Медпредставители", 1), ("Цена / качество", 0)],
                  trust=[("Мало рекламы", 3), ("Мало отзывов", 2), ("Локация производства", 1), ("Мало информации", 1)],
                  eff=(3, "Тенотен 1, Атаракс 1, Стрезам 1, Донормил 1, Сомнол 1"),
                  safe=(7, "Валериана 5, Ново-Пассит 3, Пустырник 3, Афобазол 2, Валосердин 1")),
        "D": dict(n=25, base=[("Личный опыт", 11), ("Образовательные материалы", 4), ("Отзывы коллег", 2)],
                  why=[("Клинические исследования", 6), ("Опыт пациентов", 6), ("Рекомендации коллег / КОЛ", 5),
                       ("Медпредставители", 3), ("Цена / качество", 0)],
                  trust=[("Мало информации", 1), ("Мало рекламы", 1), ("Локация производства", 1), ("Мало отзывов", 0)],
                  eff=(13, "Триттико 6, Донормил 5, доксиламин (МНН) 4, Сомнол 4, Сновитер 3"),
                  safe=(4, "Мелатонин / Мелаксен / Меларена 4, доксиламин (МНН) 2, Персен 1, Донормил 1")),
    },
    "Неврологи": {
        "V": dict(n=40, base=[("Личный опыт", 10), ("Отзывы коллег", 6), ("Образовательные материалы", 3)],
                  why=[("Рекомендации коллег / КОЛ", 11), ("Опыт пациентов", 9), ("Клинические исследования", 4),
                       ("Медпредставители", 1), ("Цена / качество", 3)],
                  trust=[("Мало рекламы", 5), ("Мало отзывов", 3), ("Локация производства", 1), ("Мало информации", 1)],
                  eff=(11, "Атаракс 5, Грандаксин 5, Феназепам 3, Алпразолам 2, Пустырник 2"),
                  safe=(8, "Валериана 4, Пустырник 4, Афобазол 3, Тенотен 2, Глицин 2")),
        "D": dict(n=57, base=[("Личный опыт", 19), ("Отзывы коллег", 7), ("Образовательные материалы", 7)],
                  why=[("Опыт пациентов", 14), ("Рекомендации коллег / КОЛ", 11), ("Клинические исследования", 10),
                       ("Медпредставители", 3), ("Цена / качество", 0)],
                  trust=[("Мало отзывов", 5), ("Мало рекламы", 4), ("Мало информации", 4), ("Локация производства", 3)],
                  eff=(22, "Донормил 11, Триттико 6, Мелатонин / Мелаксен / Меларена 6, доксиламин (МНН) 5, Сновитер 4"),
                  safe=(11, "Мелатонин / Мелаксен / Меларена 10, Донормил 8, Ново-Пассит 3, Персен 2, Магне B6 1")),
    },
}
TEST = {  # без ошибок, 1–2 ошибки, 3+ (2-я партия), во 2-й партии 3+
    "Терапевты": (116, 193, 129, 15), "Кардиологи": (38, 54, 48, 4), "Неврологи": (69, 111, 85, 8)}
TEST_ALL = (223, 358, 262, 27)
# ошибки по вопросам (1-я попытка, все завершившие, из выгрузки «Тест»)
QERR1 = [192, 190, 167, 177, 185, 185, 166, 182]
QERR2 = [40, 37, 42, 32, 31, 41, 30, 37]   # из 262 получивших 2-ю партию
QERR_SPEC = {
    "Терапевты": [23.1, 20.3, 17.6, 22.8, 21.9, 22.1, 18.0, 22.1],
    "Кардиологи": [20.0, 28.6, 28.6, 19.3, 20.0, 24.3, 15.0, 24.3],
    "Неврологи": [23.8, 23.0, 18.9, 18.9, 23.0, 20.4, 24.9, 19.2],
}
# опрос (в % по специальности)
SURVEY = {
    "props": {"Терапевты": {"Клиническая эффективность": 22.1, "Механизм действия": 21.9, "Безопасность, побочные эффекты": 21.0, "Сложные клинические случаи": 16.0, "Совместимость с препаратами": 11.2, "Экономическая эффективность": 6.8},
              "Кардиологи": {"Сложные клинические случаи": 26.4, "Механизм действия": 21.4, "Клиническая эффективность": 16.4, "Безопасность, побочные эффекты": 14.3, "Совместимость с препаратами": 11.4, "Экономическая эффективность": 8.6},
              "Неврологи": {"Клиническая эффективность": 23.0, "Механизм действия": 20.4, "Сложные клинические случаи": 18.9, "Безопасность, побочные эффекты": 18.9, "Совместимость с препаратами": 10.2, "Экономическая эффективность": 7.5}},
    "topics": {"Терапевты": {"Новые методики и препараты": 25.6, "Индивидуализация терапии": 19.4, "Сопутствующие заболевания": 19.4, "Комплексный подход": 15.8, "Диагностика": 9.8, "Реабилитация, наблюдение": 8.7},
               "Кардиологи": {"Комплексный подход": 24.3, "Новые методики и препараты": 21.4, "Сопутствующие заболевания": 19.3, "Диагностика": 13.6, "Индивидуализация терапии": 12.1, "Реабилитация, наблюдение": 7.9},
               "Неврологи": {"Новые методики и препараты": 20.8, "Сопутствующие заболевания": 20.4, "Индивидуализация терапии": 18.5, "Комплексный подход": 17.0, "Диагностика": 13.2, "Реабилитация, наблюдение": 7.5}},
    "influence": {"Терапевты": {"Рекомендации коллег / КОЛ": 32.6, "Клинические исследования": 27.4, "Соотношение цена / качество": 13.2, "Промоакции компании": 13.0, "Отзывы и опыт пациентов": 10.3, "Медпредставители": 2.7},
                  "Кардиологи": {"Рекомендации коллег / КОЛ": 32.9, "Клинические исследования": 29.3, "Промоакции компании": 13.6, "Соотношение цена / качество": 10.7, "Отзывы и опыт пациентов": 10.7, "Медпредставители": 2.1},
                  "Неврологи": {"Рекомендации коллег / КОЛ": 30.9, "Клинические исследования": 27.5, "Соотношение цена / качество": 14.3, "Промоакции компании": 10.9, "Отзывы и опыт пациентов": 10.9, "Медпредставители": 3.8}},
}
RATE = {"Терапевты": (8.3, 53, 11, 8.3, 52, 12), "Кардиологи": (8.4, 60, 10, 8.3, 49, 11),
        "Неврологи": (8.2, 52, 11, 8.2, 48, 12)}  # применимость: ср, 9–10, 1–6; мнение: ср, 9–10, 1–6

REG = [  # регион, ФО, город, [(подкл, завершили) по спец.], ЛПУ
    ("Пензенская область", "ПФО", "Пенза", [(183, 131), (106, 63), (132, 90)], 63),
    ("Ярославская область", "ЦФО", "Ярославль", [(194, 124), (91, 46), (132, 79)], 56),
    ("Алтайский край", "СФО", "Барнаул", [(252, 183), (75, 31), (146, 96)], 46),
]


def wavg(d):
    """Средневзвешенное по числу завершивших (для общих диаграмм опроса)."""
    keys = list(d["Терапевты"].keys())
    out = {}
    for k in keys:
        out[k] = sum(d[s][k] * n for s, n in zip(SPEC, DONE)) / sum(DONE)
    return sorted(out.items(), key=lambda kv: -kv[1])


def tot(brand, idx):
    return [sum(DRB[s][brand][idx][i] for s in SPEC) for i in range(6)]


def agg_list(brand, key):
    acc = {}
    for s in SPEC:
        for k, v in OPP[s][brand][key]:
            acc[k] = acc.get(k, 0) + v
    return sorted(acc.items(), key=lambda kv: -kv[1])


ABBR_NPS = "NPS (Net Promoter Score) — индекс лояльности: доля сторонников минус доля критиков; п.\u00a0п. — процентные пункты."


# ================================================================ СЛАЙДЫ
def s_summary(d):
    s = d.slide("ГЛАВНЫЕ ИТОГИ")
    text(s, 0.45, 1.3, 10.3, 0.35, "Информационный модуль по брендам Валокордин и Валокордин-Доксиламин · терапевты, "
         "кардиологи, неврологи · 18.09–30.10.2026", size=12, color=GREY)
    tiles = [
        ("843", "эффективных просмотра", "84% плана (1 000)", BLUE),
        ("38 → 76", "NPS Валокордина", "+38 п.\u00a0п. после курса", VAL),
        ("26 → 66", "NPS Валокордин-Доксиламина", "+40 п.\u00a0п. после курса", VD),
        ("8,3", "из 10 — оценка материала", "половина ставит 9–10", BLUE),
    ]
    x0, w, g = 0.45, 2.45, 0.17
    for i, (b, sm, sub, c) in enumerate(tiles):
        kpi(s, x0 + i * (w + g), 1.75, w, 1.55, b, sm, big_color=c, sub=sub, big_size=28)
    cards = [
        ("1", "Курс работает", "Лояльность к обоим брендам выросла у всех трёх специальностей. Ни один сторонник "
         "бренда не стал критиком.", GREEN),
        ("2", "Главная зона роста — Валокордин-Доксиламин", "Его мало знают: половина комментариев до курса — "
         "«не знаю препарат». У врачей, которые его не назначают, NPS и после курса ниже нуля.", RED),
        ("3", "Кардиологи: самые лояльные, но не дошли", "Лучший NPS после курса (81 и 74), но план выполнен на 70%, "
         "а до конца курса дошла только половина подключённых.", ORANGE),
        ("4", "Барьер — сомнения в эффективности", "Это главная причина у оставшихся оппонентов. Главный конкурент "
         "Валокордин-Доксиламина — Донормил с тем же действующим веществом.", BLUE),
    ]
    cw, ch_ = 5.09, 1.68
    for i, (n, h, t, c) in enumerate(cards):
        x = 0.45 + (i % 2) * (cw + 0.17)
        y = 3.5 + (i // 2) * (ch_ + 0.15)
        box(s, x, y, cw, ch_)
        circ = box(s, x + 0.2, y + 0.22, 0.5, 0.5, fill=c, shadow=False, shape=MSO_SHAPE.OVAL)
        label_in(circ, n, size=16, font=HFONT)
        text(s, x + 0.85, y + 0.18, cw - 1.0, 0.6, h, size=13, bold=True, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
        text(s, x + 0.85, y + 0.8, cw - 1.0, ch_ - 0.85, t, size=11.5, color=NAVY)
    footnote(s, ABBR_NPS, y=7.12)


def s_goals(d):
    s = d.slide("ЦЕЛИ И МЕХАНИКА ПРОЕКТА")
    box(s, 0.45, 1.35, 5.6, 5.6)
    subhead(s, 0.7, 1.5, 5.0, "ЦЕЛИ ПРОЕКТА", color=BLUE)
    goals = [
        "Дать терапевтам, неврологам и кардиологам качественный контент о брендах Валокордин и "
        "Валокордин-Доксиламин",
        "Проверить усвоение: тест из 8 вопросов после ролика, для зачёта — не менее 6 верных ответов",
        "Измерить лояльность (NPS) к каждому бренду до и после ролика",
        "Выявить барьеры и конкурентов у врачей, оценивших бренд на 1–8 баллов",
        "Оценить качество контента и узнать информационные запросы аудитории",
    ]
    for i, g in enumerate(goals):
        y = 1.98 + i * 0.97
        c = box(s, 0.7, y, 0.46, 0.46, fill=BLUE, shadow=False, shape=MSO_SHAPE.OVAL)
        label_in(c, str(i + 1), size=14, font=HFONT)
        text(s, 1.32, y - 0.08, 4.55, 0.9, g, size=12, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
    # механика
    box(s, 6.25, 1.35, 4.55, 5.6)
    subhead(s, 6.5, 1.5, 4.0, "КАК ПРОХОДИЛ КУРС", color=BLUE)
    steps = [
        ("NPS до", "оценка каждого бренда по шкале 1–10", BLUE),
        ("Ролик", "клинические случаи, разграничение двух препаратов", NAVY),
        ("Тест", "8 вопросов; при 3+ ошибках — вторая партия вопросов", NAVY),
        ("NPS после", "повторная оценка сразу после ролика и теста", BLUE),
        ("Опрос", "3 вопроса о запросах и 2 оценки материала", NAVY),
    ]
    for i, (h, t, c) in enumerate(steps):
        y = 2.0 + i * 0.95
        ch = chip(s, 6.5, y, 1.35, 0.5, h, fill=c, size=11.5, radius=0.12)
        text(s, 7.98, y - 0.1, 2.7, 0.7, t, size=11, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
        if i < len(steps) - 1:
            ar = s.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, emu(7.08), emu(y + 0.55), emu(0.2), emu(0.33))
            ar.fill.solid()
            ar.fill.fore_color.rgb = LGREY
            ar.line.fill.background()
    footnote(s, ABBR_NPS)


def s_reach(d):
    s = d.slide("ОХВАТ: ПЛАН И ФАКТ")
    box(s, 0.45, 1.35, 6.3, 4.55)
    subhead(s, 0.7, 1.47, 6.0, "ЭФФЕКТИВНЫЕ ПРОСМОТРЫ ПО СПЕЦИАЛЬНОСТЯМ")
    column_chart(s, 0.6, 1.8, 6.0, 3.25, SPEC, [("План", PLAN), ("Подключено", CONN), ("Завершили курс", DONE)],
                 [LGREY, PALE2, BLUE], size=11, gap=70, overlap=-5, vmax=720)
    # % плана под графиком
    for i, (sp, p, dn) in enumerate(zip(SPEC, PLAN, DONE)):
        v = dn / p * 100
        col = GREEN if v >= 85 else RED
        cx = 0.95 + i * 1.93
        text(s, cx, 5.1, 1.75, 0.35, pct(v, 1).replace(".", ","), size=18, bold=True, color=col, font=HFONT,
             align=PP_ALIGN.CENTER)
        text(s, cx, 5.43, 1.75, 0.3, "выполнение плана", size=10, color=GREY, align=PP_ALIGN.CENTER)
    # воронка
    box(s, 6.95, 1.35, 3.85, 4.55)
    subhead(s, 7.2, 1.47, 3.5, "ВОРОНКА УЧАСТНИКОВ")
    fun = [("1 311", "подключено", 1311, PALE2, NAVY), ("854", "начали курс (65%)", 854, CYAN, WHITE),
           ("843", "завершили (64%)", 843, BLUE, WHITE)]
    for i, (n, l, v, f, tc) in enumerate(fun):
        w = 3.3 * v / 1311
        x = 7.2 + (3.3 - w) / 2
        b = box(s, x, 1.95 + i * 0.95, w, 0.78, fill=f, shadow=False, radius=0.1)
        label_in(b, [[(n + "  ", {"size": 18, "font": HFONT}), (l, {"size": 11, "bold": False})]], color=tc)
    text(s, 7.2, 4.85, 3.3, 0.95, [[("457 врачей (35%) ", {"bold": True, "color": RED}),
                                    ("подключились, но не начали курс; 11 — в процессе на дату выгрузки", {})]],
         size=11, color=NAVY, align=PP_ALIGN.CENTER)
    conclusion(s, "Врачей подключили с запасом (1 311 при плане 1 000), но треть так и не начала курс. Узкое место — "
                  "кардиологи: 70% плана и 51% доходимости. В следующей волне важнее довести подключённых до старта, "
                  "чем подключать новых.")


def s_geo(d):
    s = d.slide("ГЕОГРАФИЯ ПРОЕКТА")
    text(s, 0.45, 1.28, 10.3, 0.35, "3 федеральных округа, 3 региона, 165 ЛПУ", size=12, color=GREY)
    for i, (reg, fo, city, data, lpu) in enumerate(REG):
        conn = sum(a for a, _ in data)
        dn = sum(b for _, b in data)
        x = 0.45 + i * 3.5
        box(s, x, 1.68, 3.35, 1.72)
        chip(s, x + 0.2, 1.82, 1.5, 0.32, f"{fo} · {city}", fill=BLUE, size=10)
        text(s, x + 0.2, 2.2, 3.0, 0.3, reg, size=12, bold=True, color=NAVY)
        text(s, x + 0.2, 2.5, 1.3, 0.55, str(dn), size=28, bold=True, color=BLUE, font=HFONT)
        text(s, x + 1.45, 2.55, 1.8, 0.5, "эффективных\nпросмотров", size=10, color=GREY)
        text(s, x + 0.2, 3.05, 3.0, 0.3, f"подключено {conn} · дошли {round(dn / conn * 100)}% · ЛПУ: {lpu}",
             size=10.5, color=NAVY)
    # тепловая таблица доходимости
    subhead(s, 0.45, 3.58, 10.3, "ДОХОДИМОСТЬ: ДОЛЯ ЗАВЕРШИВШИХ ИЗ ПОДКЛЮЧЁННЫХ")
    hdr = ["Регион", "Терапевты", "Кардиологи", "Неврологи", "Все врачи"]
    rows = [hdr]
    colors = {}
    for r, (reg, fo, city, data, lpu) in enumerate(REG, start=1):
        row = [f"{reg} ({fo})"]
        for c, (a, b) in enumerate(data, start=1):
            v = b / a * 100
            row.append(f"{round(v)}%  ({b} из {a})")
            colors[(r, c)] = (RGBColor(0xFD, 0xE2, 0xE2) if v < 55 else (RGBColor(0xE3, 0xF4, 0xE8) if v >= 70 else None),
                              RED if v < 55 else None)
        conn = sum(a for a, _ in data)
        dn = sum(b for _, b in data)
        row.append(f"{round(dn / conn * 100)}%  ({dn} из {conn})")
        rows.append(row)
    rows.append(["Итого", "70%  (438 из 629)", "51%  (140 из 272)", "65%  (265 из 410)", "64%  (843 из 1 311)"])
    colors[(4, 2)] = (RGBColor(0xFD, 0xE2, 0xE2), RED)
    table(s, 0.45, 3.92, 10.35, 1.95, rows, col_w=[2.6, 1.9, 1.9, 1.9, 2.0], size=11, row_h=0.39,
          cell_colors=colors, bold_rows=(4,))
    conclusion(s, "Регионы близки между собой (60–67% доходимости). Слабое место во всех трёх — кардиологи; "
                  "хуже всего в Алтайском крае: курс прошли 31 из 75 подключённых (41%).")
    footnote(s, "ЛПУ — лечебно-профилактическое учреждение; ПФО, ЦФО, СФО — Приволжский, Центральный, Сибирский "
                "федеральные округа. Красным — доходимость ниже 55%, зелёным — 70% и выше.")


def s_nps_method(d):
    s = d.slide("КАК МЫ ИЗМЕРЯЕМ ЛОЯЛЬНОСТЬ")
    box(s, 0.45, 1.35, 10.35, 2.6)
    subhead(s, 0.75, 1.5, 9.8, "ВРАЧ ОЦЕНИВАЕТ КАЖДЫЙ БРЕНД ПО ШКАЛЕ ОТ 1 ДО 10 — ДО РОЛИКА И ПОСЛЕ НЕГО")
    for i in range(10):
        c = LRED if i < 6 else (LGREY if i < 8 else GREEN)
        b = box(s, 0.95 + i * 0.94, 2.05, 0.84, 0.62, fill=c, shadow=False, radius=0.08)
        label_in(b, str(i + 1), size=18, font=HFONT)
    for x, w, t, c in [(0.95, 5.5, "КРИТИКИ · 1–6", RED), (6.59, 1.72, "НЕЙТРАЛЫ · 7–8", GREY),
                       (8.47, 1.72, "СТОРОННИКИ · 9–10", GREEN)]:
        text(s, x, 2.75, w, 0.3, t, size=11.5, bold=True, color=c, align=PP_ALIGN.CENTER)
    text(s, 0.95, 3.2, 9.4, 0.5, [[("NPS = % сторонников − % критиков. ", {"bold": True, "size": 15}),
                                   ("Шкала от −100 до +100", {"color": GREY})]], size=13, align=PP_ALIGN.CENTER)
    # пороги
    thr = [("> 30", "высокий", CYAN), ("> 50", "очень высокий", BLUE), ("> 70", "отличный", NAVY)]
    for i, (v, t, c) in enumerate(thr):
        x = 0.45 + i * 3.5
        box(s, x, 4.15, 3.35, 1.1)
        text(s, x + 0.2, 4.25, 1.3, 0.9, v, size=26, bold=True, color=c, font=HFONT, anchor=MSO_ANCHOR.MIDDLE)
        text(s, x + 1.55, 4.25, 1.7, 0.9, "NPS — " + t, size=13, color=NAVY, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    conclusion(s, [[("Оба замера сделаны в одной сессии: ", {"bold": True}),
                    ("NPS «после» — это отношение сразу после ролика и теста. Поэтому рост — верхняя оценка эффекта; "
                     "проверить, сохранился ли он, можно отсроченным замером через 2–3 месяца.", {})]],
               y=5.45, h=1.1)
    footnote(s, ABBR_NPS)


def s_nps(d):
    s = d.slide("NPS ДО И ПОСЛЕ КУРСА")
    cats = SPEC + ["Все врачи"]
    for j, (key, name, col) in enumerate([("V", "ВАЛОКОРДИН", VAL), ("D", "ВАЛОКОРДИН-ДОКСИЛАМИН", VD)]):
        x = 0.45 + j * 5.25
        box(s, x, 1.35, 5.1, 4.55)
        subhead(s, x + 0.25, 1.47, 4.6, name, color=col)
        vals = NPS[key] + [NPS_ALL[key]]
        column_chart(s, x + 0.1, 1.75, 4.9, 3.25, cats, [("До курса", [v[0] for v in vals]),
                                                          ("После курса", [v[1] for v in vals])],
                     [BEFORE, col], size=10.5, gap=55, overlap=-5, vmax=100, vmin=0, label_size=12)
        for i, v in enumerate(vals):
            chip(s, x + 0.38 + i * 1.17, 5.12, 1.0, 0.36, "+" + fmt(v[2]).replace(",0", ""), fill=GREEN, size=11.5)
        text(s, x + 0.25, 5.53, 4.6, 0.3, "прирост, п.\u00a0п.", size=10, color=GREY, align=PP_ALIGN.CENTER)
    conclusion(s, "NPS вырос по обоим брендам у всех специальностей: +38 п.\u00a0п. у Валокордина и +40 п.\u00a0п. "
                  "у Валокордин-Доксиламина. Валокордин после курса — в зоне «отлично» (выше 70) у всех трёх "
                  "специальностей. Валокордин-Доксиламин стартует ниже и сохраняет отставание на 7–10 п.\u00a0п.")
    footnote(s, ABBR_NPS + " «Все врачи» — по всем ответившим (854 до, 843–844 после).")


def s_trans(d):
    s = d.slide("КТО ИЗМЕНИЛ МНЕНИЕ")
    text(s, 0.45, 1.28, 10.3, 0.35, "Куда перешли критики и нейтралы после курса (завершившие курс, все специальности)",
         size=12, color=GREY)

    def agg(brand, k):
        return [sum(TRANS[sp][brand][k][i] for sp in SPEC) for i in range(3)]

    rows = []
    for brand, name, col in [("V", "Валокордин", VAL), ("D", "Валокордин-Доксиламин", VD)]:
        cr, ne = agg(brand, 0), agg(brand, 1)
        sup = sum(TRANS[sp][brand][2] for sp in SPEC)
        rows.append((name, col, "критики до курса", cr))
        rows.append((name, col, "нейтралы до курса", ne))
        rows.append((name, col, "сторонники до курса", (sup, 0, 0)))
    box(s, 0.45, 1.7, 10.35, 4.2)
    # легенда
    for lx, t, c in [(3.55, "после курса: сторонники", GREEN), (6.0, "нейтралы", LGREY), (7.4, "критики", LRED)]:
        box(s, lx, 1.85, 0.22, 0.22, fill=c, shadow=False, radius=0.04)
        text(s, lx + 0.3, 1.8, 2.4, 0.3, t, size=10.5, color=NAVY)
    y = 2.3
    bx, bw = 3.55, 6.15
    for i, (name, col, lab, v) in enumerate(rows):
        if i % 3 == 0:
            text(s, 0.7, y, 2.8, 0.3, name.upper(), size=11.5, bold=True, color=col, font=HFONT)
            y += 0.33
        n = sum(v)
        text(s, 0.7, y - 0.02, 2.8, 0.36, f"{lab} — {n}", size=11, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
        xx = bx
        for val, c in zip(v, [GREEN, LGREY, LRED]):
            if val == 0:
                continue
            w = bw * val / n
            b = box(s, xx, y, w, 0.32, fill=c, shadow=False, shape=MSO_SHAPE.RECTANGLE)
            if w > 0.45:
                label_in(b, f"{round(val / n * 100)}%", size=10.5, color=WHITE if c != LGREY else NAVY)
            xx += w
        text(s, bx + bw + 0.08, y - 0.02, 0.9, 0.36, "", size=10)
        y += 0.42
        if i % 3 == 2:
            y += 0.12
    conclusion(s, "Курс никого не оттолкнул: все сторонники остались сторонниками. Нейтралов Валокордин-Доксиламина "
                  "курс убеждает почти полностью (88% стали сторонниками), а критиков — хуже, чем у Валокордина: "
                  "26% против 45%. Критикам Валокордин-Доксиламина нужен другой аргумент.")
    footnote(s, "Сторонники — 9–10 баллов, нейтралы — 7–8, критики — 1–6.")


def s_freq(d):
    s = d.slide("ЛОЯЛЬНОСТЬ И ПРАКТИКА НАЗНАЧЕНИЯ")
    text(s, 0.45, 1.28, 10.3, 0.35, "NPS до → после в зависимости от того, как часто врач назначал препарат до курса",
         size=12, color=GREY)
    groups = ["Назначают регулярно", "Время от времени", "Не назначают"]
    for j, (key, name, col) in enumerate([("V", "ВАЛОКОРДИН", VAL), ("D", "ВАЛОКОРДИН-ДОКСИЛАМИН", VD)]):
        x = 0.45 + j * 5.25
        data = [["Назначение до курса"] + ["Терапевты", "Кардиологи", "Неврологи"]]
        colors = {}
        for gi, g in enumerate(groups):
            row = [g]
            for si, sp in enumerate(SPEC):
                n, sh, b, a = FREQ[sp][key][gi]
                row.append(f"{b} → {a}")
                if a < 0:
                    colors[(gi + 1, si + 1)] = (RGBColor(0xFD, 0xE2, 0xE2), RED)
            data.append(row)
        tot_non = sum(FREQ[sp][key][2][0] for sp in SPEC)
        data.append(["Доля неназначающих"] + [f"{FREQ[sp][key][2][1]}%" for sp in SPEC])
        box(s, x, 1.7, 5.1, 3.85, fill=WHITE)
        subhead(s, x + 0.2, 1.8, 4.7, name, color=col)
        table(s, x + 0.2, 2.2, 4.7, 2.3, data, col_w=[1.9, 1.0, 1.0, 1.0], size=12, header_fill=col, row_h=0.46,
              cell_colors=colors, header_size=10.5)
        text(s, x + 0.2, 4.78, 4.7, 0.65, [[("Не назначали до курса: ", {}), (f"{tot_non} врачей", {"bold": True}),
                                            (f" ({round(tot_non / 843 * 100)}% завершивших)", {})]],
             size=11.5, color=NAVY)
    conclusion(s, "Сильнее всего курс сдвигает тех, кто Валокордин не назначал: NPS из −76…−85 поднимается до +11…+33. "
                  "С Валокордин-Доксиламином у неназначающих так не получается — NPS остаётся ниже нуля (−13…−44). "
                  "Это около 100 врачей; им нужна отдельная коммуникация о препарате.", y=5.75, h=1.1)
    footnote(s, ABBR_NPS + " Красным — NPS после курса ниже нуля.", y=7.0)


def s_drivers(d):
    s = d.slide("ПОЧЕМУ ВРАЧИ СТАВЯТ ТАКИЕ ОЦЕНКИ")
    text(s, 0.45, 1.28, 10.3, 0.35, "Главная причина оценки после курса, % ответивших (все специальности, один ответ "
         "на врача)", size=12, color=GREY)
    for j, (key, name, col) in enumerate([("V", "ВАЛОКОРДИН", VAL), ("D", "ВАЛОКОРДИН-ДОКСИЛАМИН", VD)]):
        x = 0.45 + j * 5.25
        box(s, x, 1.7, 5.1, 4.2)
        subhead(s, x + 0.2, 1.8, 4.7, name, color=col)
        drv = tot(key, 1)
        bar = tot(key, 3)
        nd, nb_ = sum(drv), sum(bar)
        column_chart(s, x + 0.05, 2.05, 5.0, 3.8, ["Эффективность", "Безопасность", "Доверие производителю",
                                                   "Форма выпуска", "Цена", "Другое"],
                     [(f"Сторонники ({nd}): почему 9–10", [v / nd * 100 for v in drv]),
                      (f"Оппоненты ({nb_}): почему 1–8", [v / nb_ * 100 for v in bar])],
                     [col, LRED], size=10, num_fmt='0"%"', gap=50, overlap=-5, vmax=52, bar=True)
    conclusion(s, "Эффективность — главный довод и «за», и «против»: её называют 43–45% сторонников и 35–40% оппонентов. "
                  "Курс убеждает в эффективности не всех: оставшимся оппонентам нужны данные исследований. Цена почти не "
                  "влияет: после курса её называют 1–3% врачей (до курса — 7–8% сторонников).")
    footnote(s, "Оппоненты — врачи, оценившие бренд на 1–8 баллов (критики и нейтралы).")


def s_opponents(d):
    s = d.slide("ОППОНЕНТЫ ПОСЛЕ КУРСА")
    text(s, 0.45, 1.28, 10.3, 0.35, "Врачи, оценившие бренд на 1–8 баллов после курса: на что они опираются "
         "(число врачей, все специальности)", size=12, color=GREY)
    blocks = [("base", "НА ЧЁМ ОСНОВАНО МНЕНИЕ"), ("why", "ПОЧЕМУ ВЫБИРАЮТ КОНКУРЕНТОВ"),
              ("trust", "ПРИЧИНЫ НЕДОВЕРИЯ К ПРОИЗВОДИТЕЛЮ")]
    for j, (key, name, col) in enumerate([("V", "ВАЛОКОРДИН", VAL), ("D", "ВАЛОКОРДИН-ДОКСИЛАМИН", VD)]):
        y = 1.7 + j * 2.18
        n = sum(OPP[sp][key]["n"] for sp in SPEC)
        box(s, 0.45, y, 10.35, 2.05)
        text(s, 0.65, y + 0.1, 5, 0.3, [[(name, {"color": col}), (f"  ·  оппонентов: {n}", {"color": GREY})]],
             size=12, bold=True, font=HFONT)
        for b, (bk, bn) in enumerate(blocks):
            bx = 0.65 + b * 3.4
            text(s, bx, y + 0.45, 3.2, 0.25, bn, size=9.5, bold=True, color=GREY)
            items = agg_list(key, bk)[:5]
            mx = max(v for _, v in agg_list("D", bk)[:1] + agg_list("V", bk)[:1])
            hbars(s, bx, y + 0.76, 3.15, items, maxv=mx, bar_h=0.17, gap=0.08, label_w=1.75, color=col, size=9.5,
                  val_w=0.35)
    conclusion(s, "Оппоненты опираются на личный опыт и мнение коллег, а конкурентов выбирают по рекомендациям коллег "
                  "и КОЛ и по опыту пациентов. Медпредставители влияют слабо. Работать с оппонентами лучше через КОЛ, "
                  "клинические случаи и данные исследований.", y=6.1, h=0.92, size=11.5)
    footnote(s, "КОЛ — ключевые лидеры мнений. Число — сколько врачей назвали вариант.", y=7.08)


def s_competitors(d):
    s = d.slide("КОНКУРЕНТНОЕ ОКРУЖЕНИЕ")
    text(s, 0.45, 1.28, 10.3, 0.35, "Какие препараты оппоненты называют вместо брендов (открытые ответы, число "
         "упоминаний, все специальности)", size=12, color=GREY)
    data = [
        ("ВАЛОКОРДИН · ТРЕВОГА, СТРЕСС", VAL, [
            ("Считают эффективнее (ответили 52)", [("Атаракс", 34), ("Грандаксин", 28), ("Стрезам", 17),
                                                  ("Феназепам", 15), ("Алпразолам", 8), ("Афобазол", 5)]),
            ("Считают безопаснее (ответили 44)", [("Валериана", 22), ("Пустырник", 21), ("Афобазол", 13),
                                                 ("Тенотен", 10), ("Ново-Пассит", 7), ("Глицин", 7)])]),
        ("ВАЛОКОРДИН-ДОКСИЛАМИН · ИНСОМНИЯ", VD, [
            ("Считают эффективнее (ответили 77)", [("Донормил", 37), ("Триттико", 30), ("Сновитер", 21),
                                                  ("доксиламин (МНН)", 19), ("Сомнол", 14), ("Золпидем", 10)]),
            ("Считают безопаснее (ответили 45)", [("Мелатонин*", 44), ("Донормил", 31), ("доксиламин (МНН)", 8),
                                                 ("Персен", 7), ("Ново-Пассит", 6), ("Магне B6", 2)])]),
    ]
    for j, (name, col, parts) in enumerate(data):
        x = 0.45 + j * 5.25
        box(s, x, 1.7, 5.1, 4.25)
        subhead(s, x + 0.2, 1.8, 4.7, name, color=col)
        for k, (h, rows) in enumerate(parts):
            y = 2.2 + k * 1.88
            text(s, x + 0.2, y, 4.7, 0.25, h, size=10.5, bold=True, color=GREY)
            hl = {0: RED} if (j == 1 and rows[0][0] == "Донормил") else None
            if j == 1 and k == 1:
                hl = {1: RED}
            hbars(s, x + 0.2, y + 0.3, 4.7, rows, maxv=44, bar_h=0.17, gap=0.07, label_w=1.6, color=col, size=10,
                  val_w=0.4, highlight=hl)
    conclusion(s, "Валокордин по эффективности сравнивают с рецептурными анксиолитиками, а по безопасности — с "
                  "фитопрепаратами. Главный конкурент Валокордин-Доксиламина — Донормил с тем же действующим веществом: "
                  "он и в «эффективнее», и в «безопаснее». Без чёткого отличия у врача нет причины выбирать наш препарат.",
               y=6.08, h=0.98, size=11.5)
    footnote(s, "МНН — международное непатентованное наименование. * Мелатонин / Мелаксен / Меларена. "
                "«Доксиламин» без бренда может означать как Валокордин-Доксиламин, так и Донормил.", y=7.1)


def s_before_comments(d):
    s = d.slide("ЧТО ГОВОРИЛИ ВРАЧИ ДО КУРСА")
    text(s, 0.45, 1.28, 10.3, 0.35, "Комментарии к первой оценке NPS (до ролика)", size=12, color=GREY)
    data = [
        ("ВАЛОКОРДИН", VAL, 43, [("Не назначают / не используют", 21, LGREY), ("Позитивный опыт", 15, GREEN),
                                 ("Устарел, барбитураты, синдром отмены", 7, LRED)],
         ["Устаревший препарат, есть более современные", "Не назначаю, т.\u00a0к. есть альтернатива без барбитуратов",
          "Опасаюсь синдрома отмены"]),
        ("ВАЛОКОРДИН-ДОКСИЛАМИН", VD, 77, [("Не знают препарат, мало информации", 40, LRED),
                                           ("Позитивный опыт", 24, GREEN),
                                           ("Не назначают, нет показаний, свои схемы", 13, LGREY)],
         ["Первый раз слышу об этом препарате", "Не знаю, чем отличается от обычного Валокордина",
          "Не назначаю, не знаю дозировку"]),
    ]
    for j, (name, col, n, parts, quotes) in enumerate(data):
        x = 0.45 + j * 5.25
        box(s, x, 1.7, 5.1, 4.2)
        text(s, x + 0.2, 1.8, 4.7, 0.3, [[(name, {"color": col}), (f"  ·  {n} комментариев", {"color": GREY})]],
             size=12, bold=True, font=HFONT)
        for k, (t, v, c) in enumerate(parts):
            y = 2.25 + k * 0.5
            big = box(s, x + 0.2, y, 0.95, 0.4, fill=c, shadow=False, radius=0.08)
            label_in(big, f"{round(v / n * 100)}%", size=14, color=WHITE if c != LGREY else NAVY, font=HFONT)
            text(s, x + 1.25, y - 0.03, 3.7, 0.46, f"{t} — {v}", size=11.5, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
        for k, q in enumerate(quotes):
            y = 3.9 + k * 0.62
            box(s, x + 0.2, y, 4.7, 0.5, fill=PALE, shadow=False, radius=0.1)
            text(s, x + 0.35, y, 4.45, 0.5, "«" + q + "»", size=11, color=NAVY, anchor=MSO_ANCHOR.MIDDLE,
                 font=BFONT).text_frame.paragraphs[0].runs[0].font.italic = True
    conclusion(s, "У Валокордин-Доксиламина главная проблема — не отношение, а знание: половина комментариев — «не знаю "
                  "препарат». У Валокордина заметен образ «устаревшего» препарата с барбитуратом — с ним стоит работать "
                  "отдельно.")


def s_test(d):
    s = d.slide("ТЕСТИРОВАНИЕ")
    box(s, 0.45, 1.35, 4.75, 4.55)
    subhead(s, 0.65, 1.47, 4.4, "РЕЗУЛЬТАТ ТЕСТА · 843 ВРАЧА")
    a, b, c, dd = TEST_ALL
    rows = [(a, "без ошибок с первой попытки", GREEN), (b, "1–2 ошибки — тест сдан с первой попытки", BLUE),
            (c, "3+ ошибки — вторая партия вопросов", ORANGE)]
    for i, (v, t, col) in enumerate(rows):
        y = 1.9 + i * 0.78
        k = box(s, 0.65, y, 1.35, 0.62, fill=col, shadow=False, radius=0.1)
        label_in(k, [[(str(v), {"size": 17, "font": HFONT})], [(f"{round(v / 843 * 100)}%", {"size": 10})]])
        text(s, 2.12, y, 2.95, 0.62, t, size=11.5, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
    k = box(s, 0.95, 4.25, 1.05, 0.52, fill=RED, shadow=False, radius=0.1)
    label_in(k, [[(str(dd), {"size": 15, "font": HFONT})], [("3%", {"size": 9})]])
    text(s, 2.12, 4.2, 2.95, 0.62, "из них и во второй партии ошиблись в 3+ вопросах", size=11, color=NAVY,
         anchor=MSO_ANCHOR.MIDDLE)
    text(s, 0.65, 4.95, 4.4, 0.9, "Вторая партия не блокирует прохождение: после неё врач видит верные ответы и "
         "переходит к NPS 2.", size=10.5, color=GREY)
    box(s, 5.4, 1.35, 5.4, 4.55)
    subhead(s, 5.6, 1.47, 5.0, "ДОЛЯ ОШИБОК ПО ВОПРОСАМ, %")
    column_chart(s, 5.5, 1.75, 5.2, 3.0, [f"В{i + 1}" for i in range(8)],
                 [("Основной вопрос (из 843)", [v / 843 * 100 for v in QERR1]),
                  ("Вопрос 2-й партии (из 262)", [v / 262 * 100 for v in QERR2])],
                 [BLUE, ORANGE], size=10, gap=45, overlap=-5, vmax=30, label_size=9)
    text(s, 5.6, 4.8, 5.0, 1.05, [[("Чаще всего ошибаются: ", {"bold": True}),
                                   ("В1 — Валокордин как препарат выбора при остром стрессе и тревоге (23%), "
                                    "В2 — Валокордин-Доксиламин при острой инсомнии (23%).", {})],
                                  [("Реже всего: ", {"bold": True}),
                                   ("В7 — разовая доза капель Валокордина, В3 — привыкание при кратковременном "
                                    "приёме (20%).", {})]], size=10.5, color=NAVY, spacing=3)
    conclusion(s, "Тест с первой попытки сдали 69% врачей. Ошибки распределены ровно (20–23% на вопрос), «провального» "
                  "вопроса нет: дело скорее во внимательности просмотра, чем в одном непонятом факте. 27 врачей засчитаны, "
                  "хотя и во второй попытке ошиблись в 3+ вопросах, — их стоит отмечать отдельно.", size=11.5)


def s_content(d):
    s = d.slide("ОЦЕНКА КУРСА И ЗАПРОСЫ ВРАЧЕЙ")
    app9 = round(sum(RATE[sp][1] * n for sp, n in zip(SPEC, DONE)) / 843)
    op9 = round(sum(RATE[sp][4] * n for sp, n in zip(SPEC, DONE)) / 843)
    for i, (big, t, sub) in enumerate([("8,3", "будут применять информацию в работе", f"9–10 баллов: {app9}%"),
                                        ("8,3", "общее мнение о материале", f"9–10 баллов: {op9}%")]):
        x = 0.45 + i * 1.98
        box(s, x, 1.35, 1.85, 2.15)
        text(s, x, 1.45, 1.85, 0.6, big, size=30, bold=True, color=BLUE, font=HFONT, align=PP_ALIGN.CENTER)
        text(s, x + 0.12, 2.05, 1.6, 0.75, t, size=10.5, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
        text(s, x + 0.12, 2.9, 1.6, 0.5, sub, size=10.5, color=GREY, align=PP_ALIGN.CENTER)
    text(s, 0.45, 3.55, 3.85, 0.3, "Средний балл из 10, все специальности", size=9.5, color=GREY,
         align=PP_ALIGN.CENTER)
    blocks = [("ЧТО ВЛИЯЕТ НА РЕШЕНИЕ О НАЗНАЧЕНИИ", "influence", 4.45, 1.35, 6.35, {0: NAVY, 1: NAVY}),
              ("КАКИЕ СВОЙСТВА ОБСУДИТЬ ДОПОЛНИТЕЛЬНО", "props", 0.45, 3.95, 5.1, None),
              ("КАКИЕ ТЕМЫ РАЗОБРАТЬ В СЛЕДУЮЩЕМ КУРСЕ", "topics", 5.7, 3.95, 5.1, None)]
    for name, key, x, y, w, hl in blocks:
        h = 2.15 if key == "influence" else 2.0
        box(s, x, y, w, h)
        subhead(s, x + 0.2, y + 0.1, w - 0.4, name, size=11)
        rows = wavg(SURVEY[key])
        hbars(s, x + 0.2, y + 0.45, w - 0.35, [(k, v) for k, v in rows], maxv=34, bar_h=0.17, gap=0.06,
              label_w=2.35, color=BLUE if key != "influence" else LGREY, size=10, val_w=0.45,
              val_fmt=lambda v: pct(v), highlight=hl)
    conclusion(s, "Материал оценён хорошо (8,3 из 10), но 9–10 ставит только половина врачей. На назначение влияют "
                  "прежде всего коллеги и КОЛ и клинические исследования (около 60% ответов), медпредставители — 3%. "
                  "Врачи просят больше данных об эффективности, механизме действия и сложных клинических случаях.",
               y=6.08, h=0.95, size=11.5)
    footnote(s, "КОЛ — ключевые лидеры мнений. Доли — средние по трём специальностям с учётом числа завершивших.",
             y=7.1)


def s_after_comments(d):
    s = d.slide("КОММЕНТАРИИ ПОСЛЕ КУРСА")
    kpi(s, 0.45, 1.35, 2.4, 1.7, "75", "комментариев в конце курса", sub="оставили 8,9% завершивших", big_size=32)
    box(s, 0.45, 3.2, 2.4, 2.7)
    subhead(s, 0.6, 3.3, 2.1, "ПО СПЕЦИАЛЬНОСТЯМ", size=11)
    for i, (sp, n, p) in enumerate([("Терапевты", 40, "9,1%"), ("Кардиологи", 13, "9,3%"), ("Неврологи", 22, "8,3%")]):
        y = 3.75 + i * 0.68
        text(s, 0.6, y, 1.3, 0.5, sp, size=11.5, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
        text(s, 1.85, y, 0.9, 0.5, [[(str(n), {"bold": True, "size": 15, "color": BLUE, "font": HFONT})],
                                    [(p, {"size": 9.5, "color": GREY})]], align=PP_ALIGN.RIGHT)
    box(s, 3.05, 1.35, 7.75, 4.55)
    subhead(s, 3.25, 1.47, 7.3, "О ЧЁМ ПИШУТ ВРАЧИ")
    themes = [("Только благодарность («спасибо»)", 28), ("Общая положительная оценка", 14),
              ("Формат клинических случаев, «детектив»", 10), ("Разграничение двух препаратов, показания", 10),
              ("Безопасность, миф о привыкании", 6), ("Дозировка, титрация, формы выпуска", 5),
              ("Критика и замечания", 2)]
    hbars(s, 3.25, 1.88, 7.35, themes, maxv=28, bar_h=0.2, gap=0.1, label_w=3.4, color=BLUE, size=10.5, val_w=0.4,
          highlight={6: RED})
    quotes = ["Формат детектива понравился, необычно для медицинского обучения",
              "Теперь чётко разделяю, когда назначать Валокордин, а когда Доксиламин",
              "Длинноват материал (кардиолог)"]
    for k, q in enumerate(quotes):
        y = 4.12 + k * 0.58
        box(s, 3.25, y, 7.35, 0.48, fill=PALE, shadow=False, radius=0.1)
        tb = text(s, 3.4, y, 7.1, 0.48, "«" + q.replace(" (кардиолог)", "") + "»" +
                  (" — кардиолог" if "кардиолог" in q else ""), size=11, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
        tb.text_frame.paragraphs[0].runs[0].font.italic = True
    conclusion(s, "37% комментариев — формальное «спасибо». Содержательные отзывы хвалят клинические случаи и "
                  "разграничение двух препаратов. Оба замечания — от кардиологов: материал длинный и воспринимается "
                  "как «неврологический».")


def s_compare(d):
    s = d.slide("СРАВНЕНИЕ СПЕЦИАЛЬНОСТЕЙ")
    G, R = (RGBColor(0xE3, 0xF4, 0xE8), GREEN), (RGBColor(0xFD, 0xE2, 0xE2), RED)
    data = [["Показатель", "Терапевты", "Кардиологи", "Неврологи"],
            ["Выполнение плана", "87,6%", "70,0%", "88,3%"],
            ["Завершили из подключённых", "69,6%", "51,5%", "64,6%"],
            ["NPS Валокордин: до → после", "36 → 74 (+37,5)", "51 → 81 (+29,7)", "35 → 77 (+42,6)"],
            ["NPS Валокордин-Доксиламин: до → после", "20 → 63 (+42,9)", "34 → 74 (+39,1)", "31 → 68 (+36,8)"],
            ["Не назначали Валокордин до курса", "13%", "4%", "10%"],
            ["Не назначали Валокордин-Доксиламин до курса", "14%", "9%", "9%"],
            ["Оппоненты после: Валокордин", "86 (20%)", "19 (14%)", "40 (15%)"],
            ["Оппоненты после: Валокордин-Доксиламин", "108 (25%)", "25 (18%)", "57 (22%)"],
            ["Тест сдан с первой попытки", "71%", "66%", "68%"],
            ["Оценка материала: применимость / мнение", "8,3 / 8,3", "8,4 / 8,3", "8,2 / 8,2"]]
    cc = {(1, 3): G, (1, 2): R, (2, 1): G, (2, 2): R, (3, 2): G, (3, 3): G, (4, 2): G, (4, 1): R,
          (7, 1): R, (8, 1): R, (7, 2): G, (8, 2): G, (9, 1): G, (9, 2): R}
    table(s, 0.45, 1.35, 10.35, 4.5, data, col_w=[3.9, 2.15, 2.15, 2.15], size=11.5, row_h=0.4, cell_colors=cc)
    conclusion(s, "Кардиологи — самый лояльный сегмент, но с худшей доходимостью и невыполненным планом. Терапевты — "
                  "самый низкий стартовый NPS Валокордин-Доксиламина и больше всего оппонентов. Неврологи — наибольший "
                  "прирост NPS Валокордина (+42,6 п.\u00a0п.).")
    footnote(s, ABBR_NPS + " Зелёным — лучший результат среди специальностей, красным — худший.")


PROFILE = {
    "Терапевты": dict(
        facts=["Самая большая группа: 438 из 843 завершивших.",
               "Самый низкий стартовый NPS Валокордин-Доксиламина (20) и больше всего оппонентов после курса: "
               "86 у Валокордина и 108 у Валокордин-Доксиламина.",
               "У тех, кто не назначал Валокордин-Доксиламин, NPS остаётся ниже нуля: −70 → −13.",
               "Главный барьер у обоих брендов — сомнения в эффективности."],
        todo=["Отдельная волна про Валокордин-Доксиламин для терапевтов, которые его не назначают.",
              "Чёткое отличие от Донормила и понятная схема дозирования."]),
    "Кардиологи": dict(
        facts=["Самые лояльные: NPS после курса 81 (Валокордин) и 74 (Валокордин-Доксиламин).",
               "Но план выполнен на 70%, а курс завершила только половина подключённых; в Алтайском крае — 41%.",
               "Барьер Валокордина после курса — безопасность (7 из 19), Валокордин-Доксиламина — эффективность (13 из 25).",
               "Замечания: «длинноват материал», «материал для неврологов»."],
        todo=["Кардиологический блок: стрессовая тахикардия, артериальная гипертензия и тревога.",
              "Сократить ролик и усилить напоминания тем, кто подключился, но не начал."]),
    "Неврологи": dict(
        facts=["Наибольший рост NPS Валокордина: 35 → 77 (+42,6 п.\u00a0п.).",
               "У тех, кто не назначал Валокордин-Доксиламин, — худший итог среди специальностей: −87 → −44.",
               "Доверие производителю — сильный драйвер: его называют 30% сторонников Валокордин-Доксиламина.",
               "Чаще всего ошибаются в разовой дозе капель Валокордина (25%)."],
        todo=["Сравнение с Донормилом и Триттико, место препарата в лечении инсомнии.",
              "Больше о производителе (Германия, GMP) и дозировках."]),
}


def s_profile(d, sp):
    i = SPEC.index(sp)
    s = d.slide(f"{sp.upper()}: ГЛАВНОЕ")
    v, dd = NPS["V"][i], NPS["D"][i]
    tiles = [(f"{DONE[i]}", f"из {PLAN[i]} по плану", pct(DONE[i] / PLAN[i] * 100, 1).replace(".", ",") + " плана",
              GREEN if DONE[i] / PLAN[i] >= .85 else RED),
             (pct(DONE[i] / CONN[i] * 100), "дошли до конца", f"из {CONN[i]} подключённых",
              GREEN if DONE[i] / CONN[i] >= .6 else RED),
             (f"{v[0]} → {v[1]}", "NPS Валокордина", "+" + fmt(v[2]) + " п.\u00a0п.", VAL),
             (f"{dd[0]} → {dd[1]}", "NPS Валокордин-Доксиламина", "+" + fmt(dd[2]) + " п.\u00a0п.", VD)]
    for k, (b, sm, sub, c) in enumerate(tiles):
        kpi(s, 0.45 + k * 2.62, 1.35, 2.48, 1.5, b, sm, big_color=c, sub=sub, big_size=26)
    box(s, 0.45, 3.05, 6.3, 3.95)
    subhead(s, 0.7, 3.17, 5.8, "ЧТО ВАЖНО", color=BLUE)
    for k, f in enumerate(PROFILE[sp]["facts"]):
        y = 3.55 + k * 0.84
        box(s, 0.72, y + 0.1, 0.13, 0.13, fill=BLUE, shadow=False, shape=MSO_SHAPE.OVAL)
        text(s, 0.97, y, 5.6, 0.82, f, size=13, color=NAVY)
    box(s, 6.95, 3.05, 3.85, 3.95, fill=BLUE)
    subhead(s, 7.2, 3.17, 3.4, "ЧТО ДЕЛАТЬ", color=WHITE)
    for k, f in enumerate(PROFILE[sp]["todo"]):
        y = 3.6 + k * 1.15
        text(s, 7.2, y, 3.4, 1.1, [[("→  ", {"bold": True}), (f, {})]], size=13, color=WHITE)
    t = TEST[sp]
    text(s, 7.2, 6.0, 3.45, 0.9, [[("Тест с 1-й попытки: ", {}), (f"{round((t[0] + t[1]) / DONE[i] * 100)}%", {"bold": True})],
                                  [("Оценка материала: ", {}), (f"{fmt(RATE[sp][0])} / {fmt(RATE[sp][3])}", {"bold": True})]],
         size=11, color=WHITE)
    footnote(s, ABBR_NPS + " Оценка материала — применимость / общее мнение, средний балл из 10.", y=7.1)


# ---------------------------------------------------------------- выводы и рекомендации
def s_conclusions(d):
    s = d.slide("ВЫВОДЫ ПО КУРСУ")
    items = [
        ("Охват", "План выполнен на 84,3%: терапевты и неврологи — около 88%, кардиологи — 70%. До конца дошли 64% "
                  "подключённых, треть не начала курс."),
        ("Лояльность", "NPS вырос по обоим брендам у всех специальностей: Валокордин 38 → 76, Валокордин-Доксиламин "
                       "26 → 66. Замер сделан сразу после ролика — это верхняя оценка эффекта."),
        ("Оппоненты", "После курса остаются 145 оппонентов Валокордина и 190 — Валокордин-Доксиламина. Их главный "
                      "барьер — сомнение в эффективности."),
        ("Конкуренты", "Валокордин уступает анксиолитикам по эффективности и фитопрепаратам по безопасности. "
                       "Валокордин-Доксиламин конкурирует с Донормилом — та же молекула."),
        ("Знание бренда", "Валокордин-Доксиламин мало известен: половина комментариев до курса — «не знаю препарат». "
                          "У неназначающих NPS и после курса ниже нуля."),
        ("Контент", "Оценка 8,2–8,4 из 10. Ценят клинические случаи и разграничение препаратов. Каждый третий "
                    "не сдал тест с первого раза."),
    ]
    cw, ch_ = 5.09, 1.68
    for i, (h, t) in enumerate(items):
        x = 0.45 + (i % 2) * (cw + 0.17)
        y = 1.35 + (i // 2) * (ch_ + 0.15)
        box(s, x, y, cw, ch_)
        c = box(s, x + 0.2, y + 0.2, 0.5, 0.5, fill=BLUE, shadow=False, shape=MSO_SHAPE.OVAL)
        label_in(c, str(i + 1), size=16, font=HFONT)
        text(s, x + 0.85, y + 0.2, cw - 1.0, 0.5, h.upper(), size=13, bold=True, color=BLUE, font=HFONT,
             anchor=MSO_ANCHOR.MIDDLE)
        text(s, x + 0.85, y + 0.72, cw - 1.0, ch_ - 0.78, t, size=11.5, color=NAVY)
    footnote(s, ABBR_NPS, y=7.12)


def s_reco(d):
    s = d.slide("РЕКОМЕНДАЦИИ")
    cols = [
        ("ОСТАВИТЬ", GREEN, [
            "Формат клинических случаев — его чаще всего хвалят в комментариях",
            "Разграничение Валокордина и Валокордин-Доксиламина («стресс ≠ бессонница»)",
            "Разбор мифа о привыкании — отвечает на реальное опасение врачей",
            "Показ верных ответов после второй партии вопросов"]),
        ("УЛУЧШИТЬ", ORANGE, [
            "Доказательность эффективности: нужны данные исследований, а не только тезисы",
            "Ответ на Донормил: капли, титрация дозы, производство в Германии",
            "Кардиологический блок (стрессовая тахикардия, АГ и тревога), короче ролик",
            "Тест: отмечать врачей, не сдавших и вторую попытку"]),
        ("ДОБАВИТЬ", BLUE, [
            "Отсроченный замер NPS через 2–3 месяца — сохранился ли эффект",
            "Мнение КОЛ и коллег — главный фактор назначения",
            "Информацию о производителе (GMP, Германия) — «мало информации» ведёт среди причин недоверия",
            "Отдельную волну о Валокордин-Доксиламине для неназначающих терапевтов"]),
    ]
    for j, (h, c, items) in enumerate(cols):
        x = 0.45 + j * 3.5
        box(s, x, 1.35, 3.35, 4.65)
        chip(s, x + 0.55, 1.5, 2.25, 0.42, h, fill=c, size=13)
        for k, t in enumerate(items):
            y = 2.12 + k * 0.96
            box(s, x + 0.22, y + 0.1, 0.12, 0.12, fill=c, shadow=False, shape=MSO_SHAPE.OVAL)
            text(s, x + 0.45, y, 2.75, 0.95, t, size=12, color=NAVY)
    b = box(s, 0.45, 6.15, 10.35, 0.82, fill=NAVY)
    text(s, 0.7, 6.15, 9.9, 0.82, [[("Для следующей волны: ", {"bold": True}),
                                    ("добавить в NPS вопрос «Назначите ли вы препарат в ближайший месяц?» — он лучше "
                                     "отражает практику, чем оценка доверия.", {})]], size=12, color=WHITE,
         anchor=MSO_ANCHOR.MIDDLE)
    footnote(s, "АГ — артериальная гипертензия; КОЛ — ключевые лидеры мнений; GMP — международный стандарт качества "
                "производства лекарств; NPS — индекс лояльности.", y=7.1)


# ---------------------------------------------------------------- приложение
def s_divider(d, title, sub):
    s = d.slide(None)
    b = box(s, 2.3, 2.6, 6.65, 2.0)
    text(s, 2.3, 2.8, 6.65, 0.8, title, size=34, bold=True, color=NAVY, font=HFONT, align=PP_ALIGN.CENTER)
    text(s, 2.5, 3.65, 6.25, 0.8, sub, size=13, color=BLUE, align=PP_ALIGN.CENTER)
    return s


def s_app_nps(d, sp):
    s = d.slide(f"{sp.upper()}: NPS ПОДРОБНО")
    for j, (key, name, col) in enumerate([("V", "ВАЛОКОРДИН", VAL), ("D", "ВАЛОКОРДИН-ДОКСИЛАМИН", VD)]):
        x = 0.45 + j * 5.25
        box(s, x, 1.35, 5.1, 5.6)
        subhead(s, x + 0.2, 1.45, 4.7, name, color=col)
        rows = [["Замер", "Ответов", "Критики", "Нейтралы", "Сторонники", "NPS", "Ср. балл"]]
        for lab, (n, cr, ne, su, npsv, avg) in zip(["До", "После"], NPSTAB[sp][key]):
            rows.append([lab, n, f"{cr} ({round(cr / n * 100)}%)", f"{ne} ({round(ne / n * 100)}%)",
                         f"{su} ({round(su / n * 100)}%)", npsv, avg])
        table(s, x + 0.15, 1.8, 4.8, 1.2, rows, col_w=[0.7, 0.75, 0.95, 0.95, 1.05, 0.55, 0.7], size=10.5,
              header_fill=col, row_h=0.4, header_size=9)
        subhead(s, x + 0.2, 3.2, 4.7, "NPS ПО ЧАСТОТЕ НАЗНАЧЕНИЯ ДО КУРСА", size=10.5)
        rows = [["До курса", "Врачей", "NPS до", "NPS после"]]
        cc = {}
        for gi, g in enumerate(["Назначают регулярно", "Время от времени", "Не назначают"]):
            n, sh, b, a = FREQ[sp][key][gi]
            rows.append([g, f"{n} ({sh}%)", b, a])
            if a < 0:
                cc[(gi + 1, 3)] = (RGBColor(0xFD, 0xE2, 0xE2), RED)
        table(s, x + 0.15, 3.52, 4.8, 1.6, rows, col_w=[1.9, 1.1, 0.9, 0.9], size=11, header_fill=col, row_h=0.4,
              cell_colors=cc, header_size=9.5)
        subhead(s, x + 0.2, 5.3, 4.7, "КУДА ПЕРЕШЛИ КРИТИКИ И НЕЙТРАЛЫ", size=10.5)
        (c1, c2, c3), (n1, n2, n3), sup = TRANS[sp][key]
        lines = [f"Критики до ({c1 + c2 + c3}): → сторонники {c1} · → нейтралы {c2} · остались критиками {c3}",
                 f"Нейтралы до ({n1 + n2 + n3}): → сторонники {n1} · остались нейтралами {n2}" +
                 (f" · → критики {n3}" if n3 else ""),
                 f"Сторонники до ({sup}): все остались сторонниками"]
        text(s, x + 0.2, 5.6, 4.7, 1.3, lines, size=10.5, color=NAVY, spacing=3)
    footnote(s, ABBR_NPS + " Критики — 1–6 баллов, нейтралы — 7–8, сторонники — 9–10.", y=7.1)


def s_app_drivers(d, sp):
    s = d.slide(f"{sp.upper()}: ПРИЧИНЫ ОЦЕНОК")
    for j, (key, name, col) in enumerate([("V", "ВАЛОКОРДИН", VAL), ("D", "ВАЛОКОРДИН-ДОКСИЛАМИН", VD)]):
        x = 0.45 + j * 5.25
        box(s, x, 1.35, 5.1, 5.6)
        subhead(s, x + 0.2, 1.45, 4.7, name, color=col)
        dd = DRB[sp][key]
        hdr = ["Причина", "Драйверы до", "Драйверы после", "Барьеры до", "Барьеры после"]
        rows = [hdr]
        for r, reason in enumerate(REASONS):
            row = [reason]
            for k in range(4):
                n = sum(dd[k])
                v = dd[k][r]
                row.append(f"{v} ({round(v / n * 100)}%)" if v else "—")
            rows.append(row)
        rows.append(["Всего ответивших"] + [str(sum(dd[k])) for k in range(4)])
        table(s, x + 0.15, 1.8, 4.8, 2.45, rows, col_w=[1.55, 0.82, 0.82, 0.82, 0.82], size=9.5, header_fill=col,
              row_h=0.3, bold_rows=(7,), header_size=8.5)
        o = OPP[sp][key]
        subhead(s, x + 0.2, 4.4, 4.7, f"ОППОНЕНТЫ ПОСЛЕ КУРСА: {o['n']}", size=10)
        j_ = lambda L: ", ".join(f"{a.lower() if a not in ('КОЛ',) else a} {b}" for a, b in L if b)
        lines = [[("Мнение основано на: ", {"bold": True}), (j_(o["base"]), {})],
                 [("Конкурентов выбирают из-за: ", {"bold": True}), (j_(o["why"]).replace("коллег / кол", "коллег / КОЛ"), {})],
                 [("Недоверие к производителю: ", {"bold": True}), (j_(o["trust"]), {})],
                 [(f"Считают эффективнее (ответили {o['eff'][0]}): ", {"bold": True}), (o["eff"][1], {})],
                 [(f"Считают безопаснее (ответили {o['safe'][0]}): ", {"bold": True}), (o["safe"][1], {})]]
        text(s, x + 0.2, 4.7, 4.7, 2.2, lines, size=10, color=NAVY, spacing=2)
    note = "Драйверы — причины у сторонников (9–10 баллов), барьеры — у критиков и нейтралов (1–8). Один ответ на врача."
    if sp == "Кардиологи":
        note += " Выборка оппонентов мала — выводы ориентировочные."
    footnote(s, note + " КОЛ — ключевые лидеры мнений.", y=7.1)


def s_app_test(d):
    s = d.slide("ТЕСТ ПО СПЕЦИАЛЬНОСТЯМ")
    box(s, 0.45, 1.35, 10.35, 2.15)
    rows = [["Специальность", "Без ошибок", "1–2 ошибки, сдали с 1-й попытки", "3+ ошибки → 2-я партия",
             "И во 2-й партии 3+ ошибки"]]
    for sp in SPEC:
        a, b, c, dd = TEST[sp]
        n = DONE[SPEC.index(sp)]
        rows.append([sp, f"{a} ({round(a / n * 100)}%)", f"{b} ({round(b / n * 100)}%)", f"{c} ({round(c / n * 100)}%)",
                     f"{dd} ({fmt(dd / n * 100)}%)"])
    a, b, c, dd = TEST_ALL
    rows.append(["Все врачи", f"{a} (26%)", f"{b} (42%)", f"{c} (31%)", f"{dd} (3,2%)"])
    table(s, 0.6, 1.5, 10.05, 1.85, rows, col_w=[2.0, 1.6, 2.3, 2.1, 2.0], size=11, row_h=0.37, bold_rows=(4,))
    box(s, 0.45, 3.65, 10.35, 3.3)
    subhead(s, 0.65, 3.75, 9.9, "ДОЛЯ ОШИБОК В ОСНОВНЫХ ВОПРОСАХ ПО СПЕЦИАЛЬНОСТЯМ, % ОТ ЗАВЕРШИВШИХ", size=11)
    column_chart(s, 0.55, 4.0, 10.15, 2.9, [f"В{i + 1}" for i in range(8)],
                 [(sp, QERR_SPEC[sp]) for sp in SPEC], [BLUE, NAVY, CYAN], size=10, gap=50, overlap=-5, vmax=33,
                 label_size=8.5)
    footnote(s, "В1 — Валокордин как препарат выбора при остром стрессе и тревоге; В2 — Валокордин-Доксиламин при острой "
                "инсомнии; В3 — привыкание при кратковременном приёме; В7 — разовая доза капель Валокордина.", y=7.05)


# ================================================================ сборка
def build():
    d = Deck()
    prs = d.prs
    keep_first, keep_last = 2, 1
    n_old = len(prs.slides)
    sldIdLst = prs.slides._sldIdLst
    old_ids = list(sldIdLst)
    # удалить старые слайды 3..34
    for sid in old_ids[keep_first:n_old - keep_last]:
        rId = sid.get(qn("r:id"))
        prs.part.drop_rel(rId)
        sldIdLst.remove(sid)

    s_summary(d)
    s_goals(d)
    s_reach(d)
    s_geo(d)
    s_nps_method(d)
    s_nps(d)
    s_trans(d)
    s_freq(d)
    s_drivers(d)
    s_opponents(d)
    s_competitors(d)
    s_before_comments(d)
    s_test(d)
    s_content(d)
    s_after_comments(d)
    s_compare(d)
    for sp in SPEC:
        s_profile(d, sp)
    s_conclusions(d)
    s_reco(d)
    s_divider(d, "ПРИЛОЖЕНИЕ", "Подробные данные по специальностям")
    for sp in SPEC:
        s_app_nps(d, sp)
        s_app_drivers(d, sp)
    s_app_test(d)

    # контакты — в конец
    ids = list(sldIdLst)
    contacts = ids[keep_first]
    sldIdLst.remove(contacts)
    sldIdLst.append(contacts)

    os.makedirs(OUT_DIR, exist_ok=True)
    out = os.path.join(OUT_DIR, "Маркетинговый_отчёт_ЦФ_Др_Тайсс_Валокордин_и_Валокордин_Доксиламин_v2.pptx")
    prs.save(out)
    print("saved", out, len(prs.slides), "slides")


if __name__ == "__main__":
    build()
