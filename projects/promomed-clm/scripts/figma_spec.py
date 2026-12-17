"""Описание 3 слайдов на согласование для сборки в Figma (слои, координаты, тексты).

Повторяет scripts/build_showcase.py, но вместо SVG выдаёт JSON-дерево слоёв:
  group / rect / ellipse / text / img / svg (контуры, стрелки, многоугольники).
Из него scripts/figma_runtime.js собирает нативные слои Figma (через коннектор
use_figma или плагин). Картинки создаются пустыми прямоугольниками, затем в них
загружаются PNG из design/showcase/layers/.
Запуск: python -I scripts/figma_spec.py design/showcase design/figma/spec
"""
import json, math, os, sys
from PIL import Image

D = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else None
LY = f"{D}/layers" if D else None
W, H = 2048, 1536
NAVY = "#253866"
BLUE_D, BLUE_L = "#263C69", "#37A1D7"
ORANGE = "#DF5E1F"
GREY_T = "#4A5878"

# заливки
G_HEAD = {"lin": [[0, "#DF5E1F", 1], [0.35, "#E4834F", 1], [0.75, "#E9C2AE", 1], [1, "#ECE3DE", 0.35]]}
G_PILL = {"lin": [[0, BLUE_D, 1], [1, BLUE_L, 1]]}
G_BAR = {"lin": [[0, "#3BA6DC", 1], [1, "#243B6A", 1]], "dir": "v"}
G_BARO = {"lin": [[0, "#F29A5C", 1], [1, "#DF5E1F", 1]], "dir": "v"}
G_ORANGE = {"lin": [[0, "#DF5E1F", 1], [1, "#F0955A", 1]]}
G_LINE = {"lin": [[0, "#9AA6BC", 0.9], [1, "#9AA6BC", 0]]}
G_LINE_R = {"lin": [[0, "#9AA6BC", 0], [1, "#9AA6BC", 0.9]]}
G_GLOW = {"rad": [[0, "#FFFFFF", 0.95], [0.55, "#E6F3FB", 0.55], [1, "#E6F3FB", 0]]}
G_GLOWO = {"rad": [[0, "#F7B37F", 0.55], [1, "#F7B37F", 0]]}
WHITE = {"solid": "#FFFFFF"}

SH_L = [0, 14, 36, "#1D2F5A", 0.18]   # dx, dy, blur, цвет, непрозрачность
SH_S = [0, 6, 16, "#1D2F5A", 0.22]

_size = {}


DIRS = []  # дополнительные папки со слоями (например, design/neuro/layers)


def find(name):
    for d in [LY] + DIRS:
        if d and os.path.exists(f"{d}/{name}"):
            return f"{d}/{name}"
    raise FileNotFoundError(name)


def isize(name):
    if name not in _size:
        _size[name] = Image.open(find(name)).size
    return _size[name]


def img(name, x, y, w=None, h=None, lid=None):
    iw, ih = isize(name)
    if w and not h:
        h = w * ih / iw
    if h and not w:
        w = h * iw / ih
    if not w:
        w, h = iw, ih
    return {"t": "img", "name": lid or name.rsplit(".", 1)[0], "file": name,
            "x": round(x, 1), "y": round(y, 1), "w": round(w, 1), "h": round(h, 1)}


def rect(x, y, w, h, fill=None, r=0, name="плашка", stroke=None, sw=0, sh=None, **kw):
    d = {"t": "rect", "name": name, "x": round(x, 1), "y": round(y, 1), "w": round(w, 1), "h": round(h, 1),
         "r": r, "fill": fill}
    if stroke:
        d.update(stroke=stroke, sw=sw)
    if sh:
        d["sh"] = sh
    d.update(kw)
    return d


def ellipse(cx, cy, rx, ry, fill=None, name="эллипс", stroke=None, sw=0, **kw):
    d = {"t": "ellipse", "name": name, "x": cx - rx, "y": cy - ry, "w": 2 * rx, "h": 2 * ry, "fill": fill}
    if stroke:
        d.update(stroke=stroke, sw=sw)
    d.update(kw)
    return d


def text(x, y, runs, size, fam="Montserrat", fill=NAVY, anchor="start", ls=0, lh=None, name=None):
    """y — базовая линия первой строки (как в SVG). runs: [(текст, вес, [размер])], '\n' — перенос."""
    if isinstance(runs, str):
        runs = [(runs, 600)]
    runs = [list(r) for r in runs]
    nm = name or "".join(r[0] for r in runs).replace("\n", " ")[:40]
    return {"t": "text", "name": nm, "x": round(x, 1), "y": round(y, 1), "size": size, "fam": fam,
            "runs": runs, "fill": fill, "anchor": anchor, "ls": ls, "lh": lh}


def lines(x, y, rows, size, lh, wt=600, **kw):
    runs = []
    for i, r in enumerate(rows):
        runs.append([("\n" if i else "") + r, wt])
    return text(x, y, runs, size, lh=lh if len(rows) > 1 else None, **kw)


def svg(name, markup):
    return {"t": "svg", "name": name, "markup": markup}


def group(name, children, **kw):
    d = {"t": "group", "name": name, "children": children}
    d.update(kw)
    return d


# ---------- общие слои ----------

def background():
    return group("01_фон", [img("e0_bg_4x3.jpg", 0, 0, W, H, lid="фон_гексагоны")])


def header(rows, h_line=78, size=70, width=1640):
    h = 52 + h_line * len(rows)
    runs = []
    for i, row in enumerate(rows):
        for j, (s, b) in enumerate(row):
            s = ("\n" if i and j == 0 else "") + s
            wt = 600 if b else 400
            if "®" in s:
                a, c = s.split("®", 1)
                runs += [[a, wt], ["®", wt, round(size * 0.55), "sup"]] + ([[c, wt]] if c else [])
            else:
                runs.append([s, wt])
    out = [rect(64, 40, width, h, G_HEAD, name="плашка_заголовка"),
           text(104, 40 + 26 + h_line - 14, runs, size, fam="HEAD", ls=0.5, lh=h_line if len(rows) > 1 else None,
                name="текст_заголовка"),
           img("psd_logo.png", 1748, 58, w=250, lid="логотип_Промомед")]
    return group("02_заголовок", out)


def footer(notes):
    out = [rect(0, 1296, 1840, 3, G_LINE, name="линия_сносок")]
    if notes:
        out.append(text(64, 1326, [("\n".join(notes), 500)], 15, fill=GREY_T, lh=22, name="сноски"))
    out.append(text(64, 1398, [("Информация для медицинских и фармацевтических работников", 700)], 17, name="пометка_для_специалистов"))
    out.append(text(1984, 1398, [("RUS-XXXXXX", 700)], 17, anchor="end", name="номер_одобрения"))
    return group("90_сноски_и_юр_элементы", out)


def pill(x, y, w, h, lid, icon=None, rows=(), size=30, tab=True):
    r = h / 2
    out = [rect(x + 7, y + 5, w, h, None, r, name="кант_оранжевый", stroke=ORANGE, sw=4),
           rect(x, y, w, h, G_PILL, r, name="плашка", sh=SH_S)]
    if tab:
        out.append(rect(x + w * 0.42, y - 6, w * 0.36, 12, {"solid": ORANGE}, 6, name="язычок"))
    tx = x + 48
    if icon:
        ih = h * 0.62
        out.append(img(icon, x + 30, y + (h - ih) / 2, h=ih, lid="иконка"))
        tx = x + 30 + ih * 1.25 + 18
    n = len(rows)
    lh = size * 1.18
    y0 = y + h / 2 - (n - 1) * lh / 2 + size * 0.36
    runs = []
    for i, row in enumerate(rows):
        for j, (s, b) in enumerate(row):
            runs.append([("\n" if i and j == 0 else "") + s, 800 if b else 600])
    out.append(text(tx, y0, runs, size, fill="#FFFFFF", lh=round(lh, 2) if n > 1 else None, name="текст"))
    return group(lid, out)


def hexagon(cx, cy, r):
    return " ".join(f"{cx + r * math.cos(math.radians(60 * k)):.1f},{cy + r * math.sin(math.radians(60 * k)):.1f}"
                    for k in range(6))


def psd_group(prefix, layers, bbox_origin, x, y, scale, lid):
    ox, oy = bbox_origin
    out = [img(f"{prefix}{name}.png", x + (bx - ox) * scale, y + (by - oy) * scale, w=(bx2 - bx) * scale, lid=nm)
           for name, (bx, by, bx2, by2), nm in layers]
    return group(lid, out)


def arrow_head(x2, y2, ux, uy, size=42, color=ORANGE):
    """Треугольник-наконечник как marker SVG: центр в конце линии, длина size."""
    hx, hy = ux * size / 2, uy * size / 2
    px, py = -uy * size / 2, ux * size / 2
    pts = [(x2 + hx, y2 + hy), (x2 - hx + px, y2 - hy + py), (x2 - hx - px, y2 - hy - py)]
    return f'<polygon points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}" fill="{color}"/>'


# ---------- слайд 1: меню ----------

def slide_menu():
    b = [background(), header([[("КАКИМ ПАЦИЕНТАМ МОЖЕТ ПОДОЙТИ ", True), ("БРЕЙНМАКС®?", True)]])]
    b.append(group("03_подсказка", [
        text(1024, 250, [("ВЫБЕРИТЕ КЛИНИЧЕСКУЮ СИТУАЦИЮ", 800)], 26, fill=ORANGE, anchor="middle", ls=3, name="подсказка"),
        rect(884, 266, 280, 4, {"solid": ORANGE}, 2, name="черта")]))
    b.append(group("05_центр_мозг", [
        group("05a_свечение", [ellipse(1024, 640, 360, 330, G_GLOW, name="свечение")]),
        img("e5_hub_platform.png", 694, 548, w=660, lid="05b_платформа_гекс"),
        group("05c_мозг", [ellipse(1024, 520, 230, 210, G_GLOWO, name="свечение_оранжевое"),
                           img("psd_brain.png", 816, 282, w=416, lid="мозг")])]))
    m = ""
    for (x1, y1, x2, y2) in [(860, 520, 700, 520), (1188, 520, 1348, 520)]:
        m += (f'<path d="M{x1},{y1} L{x2},{y2}" stroke="{NAVY}" stroke-width="3" stroke-dasharray="2 10" '
              f'stroke-linecap="round" fill="none"/>'
              f'<circle cx="{x2}" cy="{y2}" r="9" fill="{ORANGE}"/><circle cx="{x1}" cy="{y1}" r="7" fill="{BLUE_L}"/>')
    b.append(svg("04_линии_связи", m))

    HEX_W, HEX_BOTTOM, MARGIN = 620, 850, 80
    s1 = HEX_W / (1859 - 1146)
    b.append(psd_group("p1_", [("bg", (1148, 152, 1857, 777), "фон_фото"), ("blue", (1146, 150, 1859, 779), "обводка_синяя"),
                               ("orange", (1129, 125, 1860, 770), "обводка_оранжевая_и_кружки"),
                               ("photo", (1165, 198, 1851, 776), "фото_пациенты")],
                       (1129, 125), MARGIN - (1146 - 1129) * s1, HEX_BOTTOM - (779 - 125) * s1, s1, "06_карточка_ХИГМ"))
    s2 = HEX_W / (954 - 175)
    b.append(psd_group("p2_", [("bg", (177, 223, 952, 906), "фон_фото"), ("blue", (175, 221, 954, 908), "обводка_синяя"),
                               ("orange", (180, 202, 975, 896), "обводка_оранжевая"), ("c1", (390, 193, 413, 216), "кружок_1"),
                               ("c2", (173, 611, 189, 626), "кружок_2"), ("c3", (335, 890, 348, 903), "кружок_3"),
                               ("photo", (177, 188, 941, 906), "фото_пациент")],
                       (173, 188), 2048 - MARGIN - HEX_W - (175 - 173) * s2, HEX_BOTTOM - (908 - 188) * s2, s2,
                       "07_карточка_переутомление"))

    b.append(pill(70, 880, 640, 138, "08_кнопка_ХИГМ", icon="ic_elderly.png",
                  rows=[[("ПАЦИЕНТ С ", False), ("ХРОНИЧЕСКОЙ", True)], [("ИШЕМИЕЙ ГОЛОВНОГО МОЗГА", True)]], size=25))
    b.append(pill(1338, 880, 640, 138, "09_кнопка_переутомление", icon="ic_battery.png",
                  rows=[[("ПАЦИЕНТ С ", False), ("ПЕРЕУТОМЛЕНИЕМ", True)], [("И ", False), ("ЛЁГКИМИ КОГНИТИВНЫМИ", True)],
                        [("НАРУШЕНИЯМИ", True)]], size=23))
    b.append(group("10_подпись_разделов", [
        text(1024, 1088, [("РАЗДЕЛЫ ПРЕЗЕНТАЦИИ", 800)], 26, anchor="middle", ls=3, name="подпись"),
        rect(64, 1078, 680, 3, G_LINE_R, name="линия_слева"),
        rect(1304, 1078, 680, 3, G_LINE, name="линия_справа")]))

    items = [("ic_molecule.png", ["УНИКАЛЬНОСТЬ", "МОЛЕКУЛЫ"]), ("ic_target.png", ["ЭФФЕКТИВНОСТЬ"]),
             ("ic_shield.png", ["БЕЗОПАСНОСТЬ"]), ("ic_compare.png", ["КОНКУРЕНТЫ"]), ("ic_capsules.png", ["РЕЖИМ", "ДОЗИРОВАНИЯ"])]
    tiles = []
    tw, gap, x0, y0, th = 360, 22, 70, 1120, 150
    for i, (ic, rows) in enumerate(items):
        x = x0 + i * (tw + gap)
        tiles.append(group(f"раздел_{i + 1}", [
            rect(x, y0, tw, th, G_PILL, 30, name="плашка", sh=SH_S),
            rect(x + 30, y0 + th - 7, tw - 60, 7, {"solid": ORANGE}, 3.5, name="черта_оранжевая"),
            ellipse(x + 62, y0 + th / 2, 38, 38, None, name="кольцо", stroke="#FFFFFF", sw=2, so=0.45),
            img(ic, x + 40, y0 + th / 2 - 22, h=44, lid="иконка"),
            lines(x + 114, y0 + th / 2 + 8 - (len(rows) - 1) * 14, rows, 21, 28, wt=800, fill="#FFFFFF", name="текст")]))
    b.append(group("11_кнопки_разделов", tiles))
    b.append(footer([]))
    return b


# ---------- слайд 2: механизм ----------

def slide_mechanism():
    b = [background(), header([[("БРЕЙНМАКС® — ЗАПАТЕНТОВАННЫЙ НЕЙРОМЕТАБОЛИЧЕСКИЙ", True)],
                               [("КОМПЛЕКС И АНТИОКСИДАНТ ", True), ("ДЛЯ УЛУЧШЕНИЯ КОГНИТИВНЫХ", False)],
                               [("ФУНКЦИЙ И РАБОТОСПОСОБНОСТИ", False)]], h_line=56, size=50, width=1560)]

    def mol_card(x, lid, title, sub, formula, fw):
        out = [rect(x, 330, 640, 290, {"solid": "#FFFFFF", "o": 0.82}, 34, name="карточка", stroke="#FFFFFF", sw=3, sh=SH_L),
               rect(x + 40, 330, 230, 10, {"solid": ORANGE}, 5, name="язычок"),
               text(x + 40, 390, [(title, 600)], 30, fam="HEAD", fill=ORANGE, ls=0.5, name="название")]
        if sub:
            out.append(text(x + 40, 428, [(sub, 600)], 24, fill=GREY_T, name="доза"))
        out.append(img(formula, x + (640 - fw) / 2, 448, w=fw, lid="формула"))
        return group(lid, out)

    b.append(mol_card(64, "03_молекула_ЭМГПС", "ЭТИЛМЕТИЛГИДРОКСИПИРИДИНА СУКЦИНАТ", "250 мг", "psd_formula_emhps.png", 560))
    b.append(mol_card(1344, "04_молекула_мельдоний", "МЕЛЬДОНИЙ", "250 мг, в виде цвиттер-иона", "psd_formula_meldonium.png", 430))

    def arrow(name, x1, x2, y):
        u = 1 if x2 > x1 else -1
        return svg(name, f'<path d="M{x1},{y} L{x2},{y}" stroke="{ORANGE}" stroke-width="6" stroke-linecap="round" fill="none"/>'
                         + arrow_head(x2, y, u, 0))

    b.append(group("05_центр_комплекс", [
        group("05a_свечение", [ellipse(1024, 500, 310, 310, G_GLOW, name="свечение"),
                               ellipse(1024, 500, 230, 230, G_GLOWO, name="свечение_оранжевое")]),
        img("e1_molecule_complex.png", 814, 294, w=420, lid="05b_комплекс_молекул_3D"),
        arrow("05c_стрелка_слева", 712, 790, 475),
        arrow("05d_стрелка_справа", 1336, 1258, 475),
        group("05e_патент", [rect(874, 716, 300, 52, {"solid": ORANGE}, 26, name="плашка", sh=SH_S),
                             text(1024, 751, [("ПАТЕНТ 020800 B1*", 800)], 24, fill="#FFFFFF", anchor="middle", ls=1, name="патент")])]))
    b.append(svg("06_связи", f'<path d="M1024,770 L1024,800 M536,830 L536,800 L1512,800 L1512,830" stroke="{NAVY}" stroke-width="3" '
                            f'fill="none" stroke-dasharray="2 9" stroke-linecap="round"/>'
                            f'<circle cx="536" cy="834" r="8" fill="{ORANGE}"/><circle cx="1512" cy="834" r="8" fill="{ORANGE}"/>'))

    def effect(x, lid, icon, head, bullets, visual, vw, vy):
        Y, Hh, VX = 846, 290, 540
        out = [rect(x, Y, 944, Hh, {"solid": "#FFFFFF", "o": 0.85}, 34, name="карточка", stroke="#FFFFFF", sw=3, sh=SH_L),
               group("визуал_с_затуханием", [
                   rect(x + VX, Y, 944 - VX, Hh, {"lin": [[0, "#FFFFFF", 0], [0.42, "#FFFFFF", 0.9], [1, "#FFFFFF", 0.9]]}, 34,
                        name="маска_затухание", mask=True),
                   img(visual, x + VX + (944 - VX - vw) / 2 + 40, Y + vy, w=vw, lid="визуал_3D")]),
               pill(x + 28, Y + 26, 560, 80, "плашка_" + lid, icon=icon, rows=[[(head, True)]], size=24, tab=False)]
        yy = Y + 150
        for s in bullets:
            out.append(ellipse(x + 52, yy - 8, 7, 7, {"solid": ORANGE}, name="маркер"))
            out.append(lines(x + 72, yy, s, 23, 29, wt=600, name="пункт"))
            yy += 29 * len(s) + 16
        return group(lid, out)

    b.append(effect(64, "07_защита", "ic_shield.png", "ЗАЩИТА И ВОССТАНОВЛЕНИЕ",
                    [["«Ловушка» для свободных радикалов"], ["Ингибирование перекисного", "окисления липидов"], ["Мембранопротекция"]],
                    "e2_membrane_shield.png", 520, 0))
    b.append(effect(1040, "08_энергия", "ic_bulb.png", "ЭНЕРГИЯ ДЛЯ МОЗГА И ТЕЛА",
                    [["Подавление энергозатратного", "β-окисления жирных кислот"], ["Переключение на более", "экономичный гликолиз"]],
                    "e3_mitochondria_energy.png", 470, 10))
    b.append(group("09_итог", [
        group("09a_плашка_итога", [
            rect(300, 1166, 1448, 92, G_ORANGE, 46, name="плашка", sh=SH_S),
            text(1024, 1205, [("УМЕНЬШЕНИЕ ПОВРЕЖДЕНИЯ И ГИБЕЛИ КЛЕТОК, СОХРАНЕНИЕ ИХ ФУНКЦИИ", 800)], 26, fill="#FFFFFF", anchor="middle", name="итог_1"),
            text(1024, 1239, [("ПОВЫШЕНИЕ УМСТВЕННОЙ И ФИЗИЧЕСКОЙ ВЫНОСЛИВОСТИ", 600)], 24, fill="#FFFFFF", anchor="middle", name="итог_2")]),
        img("psd_pack60.png", 120, 1146, w=104, lid="09b_упаковка"),
        img("psd_capsules.png", 1752, 1200, w=96, lid="09c_капсулы")]))
    b.append(footer(["* Патент 020800 B1, Евразийское патентное ведомство. 1. Журавлева М.В., Грановская М.В., Заславская К.Я. и соавт. Синергическое действие препарата с координационным комплексом триметилгидразиния",
                     "пропионата и этилметилгидроксипиридина сукцината на энергетический обмен и дыхание клетки. Фармация и фармакология. 2022;10(4):387-399. DOI: 10.19163/2307-9266-2022-10-4-387-399.",
                     "2. Инструкция по медицинскому применению препарата Брейнмакс®, капсулы ЛП-007854; раствор для инъекций ЛП-007988."]))
    return b


# ---------- слайд 3: ЭКВИЛИБРИСТ ----------

def bar_chart(x, y, w, h, lid, title, sub, vals, vmax, badge, fmt="{:.1f}"):
    base = [rect(x, y, w, h, {"solid": "#FFFFFF", "o": 0.88}, 34, name="карточка", stroke="#FFFFFF", sw=3, sh=SH_L),
            text(x + 40, y + 62, [(title, 600)], 34, fam="HEAD", ls=0.3, name="название"),
            lines(x + 40, y + 98, sub, 18, 23, wt=500, fill=GREY_T, name="пояснение")]
    cx0, cy0, ch = x + 60, y + h - 84, h - 330
    base.append(rect(cx0, cy0 - 1, x + w - 40 - cx0, 2, {"solid": "#9AA6BC"}, name="ось"))
    labels = [("До", "лечения"), ("Через", "30 дней"), ("Через", "60 дней"), ("Через", "90 дней")]
    n = len(vals); slot = (w - 110) / n; bw = slot * 0.5
    for i in range(n):
        bx = cx0 + i * slot + (slot - bw) / 2
        base.append(lines(bx + bw / 2, cy0 + 30, list(labels[i]), 18, 23, wt=600, fill=GREY_T, anchor="middle", name=f"подпись_{i + 1}"))
    out = [group(f"{lid}_основа", base)]
    tops = []
    bars, vls = [], []
    for i, v in enumerate(vals):
        bh = ch * v / vmax
        bx = cx0 + i * slot + (slot - bw) / 2
        bars.append(group(f"{lid}_столбец_{i + 1}", [rect(bx, cy0 - bh, bw, bh, G_BAR if i < n - 1 else G_BARO,
                                                          [bw / 2, bw / 2, 0, 0], name="столбец")]))
        vls.append(group(f"{lid}_значение_{i + 1}", [text(bx + bw / 2, cy0 - bh - 18, [(fmt.format(v).replace(".", ","), 800)], 30,
                                                          fill=NAVY if i < n - 1 else ORANGE, anchor="middle", name="значение")]))
        tops.append((bx + bw / 2, cy0 - bh - 58))
    out += bars + vls
    (ax, ay), (bx_, by_) = tops[0], tops[-1]
    byb = by_ - 86
    out.append(group(f"{lid}_бейдж", [rect(bx_ - 80, byb, 160, 66, G_ORANGE, 33, name="плашка", sh=SH_S),
                                      text(bx_, byb + 47, [(badge, 600)], 40, fam="HEAD", fill="#FFFFFF", anchor="middle", name="процент")]))
    sx, sy = ax + 30, ay + 10
    qx, qy = (ax + bx_) / 2 - 20, min(ay, byb) - 30
    ex, ey = bx_ - 96, byb + 30
    L = math.hypot(ex - qx, ey - qy)
    out.append(svg(f"{lid}_стрелка", f'<path d="M{sx:.1f},{sy:.1f} Q{qx:.1f},{qy:.1f} {ex:.1f},{ey:.1f}" stroke="{ORANGE}" '
                                     f'stroke-width="5" fill="none" stroke-linecap="round"/>'
                                     + arrow_head(ex, ey, (ex - qx) / L, (ey - qy) / L, size=35)))
    return group(lid, out)


def slide_equilibrist():
    b = [background(), header([[("БРЕЙНМАКС® ", True), ("НА ТРЕТЬ УМЕНЬШАЛ", True)],
                               [("ВЕСТИБУЛО-АТАКТИЧЕСКИЕ РАССТРОЙСТВА", False)]], h_line=74, size=66, width=1640)]
    b.append(group("03_подзаголовок", [
        text(64, 306, [("уже через 1,5 месяца терапии", 800)], 38, fill=ORANGE, name="подзаголовок"),
        rect(1380, 266, 604, 56, G_ORANGE, 10, name="плашка_исследования"),
        text(1682, 305, [("ИССЛЕДОВАНИЕ «ЭКВИЛИБРИСТ»", 500)], 30, fam="HEAD", fill="#FFFFFF", anchor="middle", ls=0.5, name="исследование")]))

    hx, hy_, hr = 340, 640, 280
    b.append(group("04_фото_пациентки", [
        svg("обводка_оранжевая", f'<polygon points="{hexagon(hx + 14, hy_ + 10, hr + 6)}" fill="none" stroke="{ORANGE}" stroke-width="5"/>'),
        group("фото_в_гексагоне", [
            svg("маска_гексагон", f'<polygon points="{hexagon(hx, hy_, hr)}" fill="#FFFFFF"/>') | {"mask": True},
            img("e6_elderly_balance.png", hx - hr - 20, hy_ - hr - 40, w=2 * hr + 40, lid="фото_пациентка")]),
        svg("обводка_синяя", f'<polygon points="{hexagon(hx, hy_, hr)}" fill="none" stroke="{BLUE_D}" stroke-width="5"/>'),
        ellipse(hx - hr / 2 - 6, hy_ - hr * 0.87 - 22, 11, 11, {"solid": BLUE_L}, name="кружок_1"),
        ellipse(hx + hr, hy_ + 40, 8, 8, {"solid": ORANGE}, name="кружок_2"),
        ellipse(hx + 150, hy_ + hr - 12, 7, 7, {"solid": BLUE_D}, name="кружок_3")]))
    b.append(group("05_вестибулярный_аппарат_3D", [ellipse(590, 870, 150, 120, G_GLOW, name="свечение"),
                                                   img("e4_vestibular_balance.png", 476, 742, w=230, lid="вестибулярный_аппарат")]))

    stats = [("ic_team.png", [("40", True), (" пациентов", False)]),
             ("ic_elderly.png", [("ср. возраст ", False), ("68,9 лет", True)]),
             ("ic_stairs.png", [("ДЭ II–III ст. ", True), ("и постуральные нарушения", False)])]
    st = [rect(700, 346, 1284, 104, G_PILL, 52, name="плашка", sh=SH_S)]
    for (ic, row), xx in zip(stats, [740, 1016, 1376]):
        st.append(img(ic, xx, 370, h=56, lid="иконка"))
        st.append(text(xx + 66, 407, [(s, 800 if bb else 600) for s, bb in row], 23, fill="#FFFFFF"))
    b.append(group("06_профиль_пациентов", st))

    b.append(bar_chart(700, 474, 628, 620, "07_график_ВАШ-Н", "ШКАЛА ВАШ-Н",
                       ["Баллы: самооценка неустойчивости", "и головокружения"], [54.3, 47.4, 40.2, 39.5], 62, "−27%"))
    b.append(bar_chart(1356, 474, 628, 620, "08_график_опора", "ТЕСТ НА УСТРАНЕНИЕ ОПОРЫ",
                       ["Баллы: удержание позы, шаги коррекции,", "время стояния, падения"], [2.7, 2.5, 2.1, 1.8], 3.1, "−33%"))
    b.append(pill(64, 978, 604, 112, "09_курс_терапии", icon="ic_capsules.png",
                  rows=[[("1 капсула 2 раза в сутки", True)], [("1,5 месяца, наблюдение 3 мес.", False)]], size=25))
    b.append(group("10_вывод", [
        group("10a_плашка_вывода", [
            rect(64, 1126, 1920, 106, G_ORANGE, 53, name="плашка", sh=SH_S),
            text(130, 1170, [("ЭФФЕКТИВНОСТЬ БРЕЙНМАКС® ОБУСЛОВЛЕНА ЕГО НЕЙРОПРОТЕКТОРНЫМ ДЕЙСТВИЕМ.", 800)], 27, fill="#FFFFFF", name="вывод_1"),
            text(130, 1206, [("Эффект сохранялся на протяжении 3 месяцев после окончания приёма препарата", 600)], 25, fill="#FFFFFF", name="вывод_2")]),
        img("psd_capsule.png", 1780, 1128, w=170, lid="10b_капсула")]))
    b.append(group("11_кнопка_дизайн_исследования", [
        rect(1662, 1252, 322, 36, WHITE, 18, name="кнопка", stroke=NAVY, sw=2),
        text(1823, 1277, [("ДИЗАЙН ИССЛЕДОВАНИЯ  ›", 800)], 17, anchor="middle", ls=1, name="текст")]))
    b.append(footer(["Живолупов С.А., Самарцев И.Н., Бутакова Ю.С., Литвиненко И.В. Эффективность и клинический профиль действия препарата Брейнмакс в терапии больных с цереброваскулярной патологией",
                     "(наблюдательное исследование ЭКВИЛИБРИСТ). Нервные болезни. 2022; 3: 42-50. DOI: 10.24412/2226-0757-2022-12909. ДЭ — дисциркуляторная энцефалопатия.",
                     "ВАШ-Н — визуальная аналоговая шкала неустойчивости."]))
    return b


SLIDES = [("01_menu", "01 Меню", slide_menu), ("02_mechanism", "02 Механизм действия", slide_mechanism),
          ("03_equilibrist", "03 Исследование ЭКВИЛИБРИСТ", slide_equilibrist)]

if __name__ == "__main__":
    out = os.path.abspath(sys.argv[2])
    os.makedirs(out, exist_ok=True)
    for i, (key, title, fn) in enumerate(SLIDES):
        spec = {"key": key, "title": title, "w": W, "h": H, "children": fn()}
        p = f"{out}/{key}.json"
        json.dump(spec, open(p, "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
        print(key, os.path.getsize(p) // 1024, "KB")
