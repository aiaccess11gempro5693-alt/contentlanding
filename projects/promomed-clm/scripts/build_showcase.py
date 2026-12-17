"""Сборка 3 слайдов на согласование Брейнмакс (4:3, 2048×1536) по слоям.

Каждый слайд — SVG с именованными группами (id = имя слоя), картинки встроены,
поэтому файл импортируется в Figma со структурой слоёв. PNG рендерится Chromium.
Запуск: python -I scripts/build_showcase.py design/showcase
"""
import base64, io, os, sys
from PIL import Image

D = os.path.abspath(sys.argv[1])
LY = f"{D}/layers"
W, H = 2048, 1536

NAVY = "#253866"
BLUE_D, BLUE_L = "#263C69", "#37A1D7"
ORANGE = "#DF5E1F"
GREY_T = "#4A5878"

_cache = {}


def img(name, max_w=None):
    """data-URI слоя + исходный размер."""
    key = (name, max_w)
    if key in _cache:
        return _cache[key]
    p = f"{LY}/{name}"
    im = Image.open(p)
    w, h = im.size
    if max_w and w > max_w:
        im = im.resize((max_w, round(h * max_w / w)), Image.LANCZOS)
    buf = io.BytesIO()
    if p.endswith(".jpg"):
        im.convert("RGB").save(buf, "JPEG", quality=90); mime = "image/jpeg"
    else:
        im.save(buf, "PNG", optimize=True); mime = "image/png"
    r = (f"data:{mime};base64," + base64.b64encode(buf.getvalue()).decode(), w, h)
    _cache[key] = r
    return r


def place(name, x, y, w=None, h=None, lid=None, extra="", max_w=1600):
    uri, iw, ih = img(name, max_w)
    if w and not h:
        h = w * ih / iw
    if h and not w:
        w = h * iw / ih
    if not w:
        w, h = iw, ih
    lid = lid or name.rsplit(".", 1)[0]
    return f'<image id="{lid}" href="{uri}" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" preserveAspectRatio="xMidYMid meet" {extra}/>'


def fonts_css():
    css = []
    for fam, pref, weights in [("Oswald", "oswald", [400, 500, 600]), ("Montserrat", "montserrat", [500, 600, 700, 800])]:
        for wt in weights:
            for sub in ["cyrillic", "latin"]:
                b = base64.b64encode(open(f"{D}/fonts/{pref}-{sub}-{wt}-normal.woff2", "rb").read()).decode()
                css.append(f"@font-face{{font-family:'{fam}';font-weight:{wt};src:url(data:font/woff2;base64,{b}) format('woff2');}}")
    return "\n".join(css)


DEFS = f"""
<linearGradient id="gHead" x1="0" x2="1" y1="0" y2="0">
  <stop offset="0" stop-color="#DF5E1F"/><stop offset="0.35" stop-color="#E4834F"/>
  <stop offset="0.75" stop-color="#E9C2AE"/><stop offset="1" stop-color="#ECE3DE" stop-opacity="0.35"/></linearGradient>
<linearGradient id="gPill" x1="0" x2="1" y1="0" y2="0">
  <stop offset="0" stop-color="{BLUE_D}"/><stop offset="1" stop-color="{BLUE_L}"/></linearGradient>
<linearGradient id="gPillV" x1="0" x2="0" y1="0" y2="1">
  <stop offset="0" stop-color="{BLUE_L}"/><stop offset="1" stop-color="{BLUE_D}"/></linearGradient>
<linearGradient id="gBar" x1="0" x2="0" y1="0" y2="1">
  <stop offset="0" stop-color="#3BA6DC"/><stop offset="1" stop-color="#243B6A"/></linearGradient>
<linearGradient id="gBarO" x1="0" x2="0" y1="0" y2="1">
  <stop offset="0" stop-color="#F29A5C"/><stop offset="1" stop-color="#DF5E1F"/></linearGradient>
<linearGradient id="gOrange" x1="0" x2="1" y1="0" y2="0">
  <stop offset="0" stop-color="#DF5E1F"/><stop offset="1" stop-color="#F0955A"/></linearGradient>
<linearGradient id="gLine" x1="0" x2="1">
  <stop offset="0" stop-color="#9AA6BC" stop-opacity="0.9"/><stop offset="1" stop-color="#9AA6BC" stop-opacity="0"/></linearGradient>
<radialGradient id="gGlow"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0.95"/>
  <stop offset="0.55" stop-color="#E6F3FB" stop-opacity="0.55"/><stop offset="1" stop-color="#E6F3FB" stop-opacity="0"/></radialGradient>
<radialGradient id="gGlowO"><stop offset="0" stop-color="#F7B37F" stop-opacity="0.55"/>
  <stop offset="1" stop-color="#F7B37F" stop-opacity="0"/></radialGradient>
<filter id="fShadow" x="-20%" y="-20%" width="140%" height="160%">
  <feDropShadow dx="0" dy="14" stdDeviation="18" flood-color="#1D2F5A" flood-opacity="0.18"/></filter>
<filter id="fShadowS" x="-20%" y="-20%" width="140%" height="160%">
  <feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="#1D2F5A" flood-opacity="0.22"/></filter>
<marker id="mArrow" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
  <path d="M0,0 L10,5 L0,10 z" fill="{ORANGE}"/></marker>
"""


def svg(body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{W}" height="{H}" viewBox="0 0 {W} {H}"><title>{title}</title>'
            f'<defs><style>{fonts_css()}</style>{DEFS}</defs>{body}</svg>')


def t(x, y, s, size, fam="Montserrat", wt=600, fill=NAVY, anchor="start", ls=0, extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{fam}" font-weight="{wt}" font-size="{size}" '
            f'fill="{fill}" text-anchor="{anchor}" letter-spacing="{ls}" {extra}>{s}</text>')


def lines(x, y, rows, size, lh, **kw):
    return "".join(t(x, y + i * lh, r, size, **kw) for i, r in enumerate(rows))


def group(lid, inner, extra=""):
    return f'<g id="{lid}" {extra}>{inner}</g>'


# ---------- общие слои ----------

def background():
    return group("01_фон", place("e0_bg_4x3.jpg", 0, 0, W, H, lid="фон_гексагоны", max_w=2048))


def header(rows, h_line=78, size=70, width=1640):
    """rows: список строк; каждая строка — список (текст, жирный?)."""
    h = 52 + h_line * len(rows)
    out = [f'<rect id="плашка_заголовка" x="64" y="40" width="{width}" height="{h}" fill="url(#gHead)"/>']
    for i, row in enumerate(rows):
        spans = "".join(f'<tspan font-weight="{600 if b else 400}">{s}</tspan>' for s, b in row)
        spans = spans.replace("®", '<tspan font-size="55%" baseline-shift="70%">®</tspan>')
        out.append(f'<text x="104" y="{40 + 26 + h_line * (i + 1) - 14}" font-family="Oswald" font-size="{size}" '
                   f'fill="{NAVY}" letter-spacing="0.5">{spans}</text>')
    out.append(place("psd_logo.png", 1748, 58, w=250, lid="логотип_Промомед"))
    return group("02_заголовок", "".join(out)), 40 + h


def footer(notes):
    out = ['<rect id="линия_сносок" x="0" y="1296" width="1840" height="3" fill="url(#gLine)"/>']
    for i, n in enumerate(notes):
        out.append(t(64, 1326 + i * 22, n, 15, wt=500, fill=GREY_T))
    out.append(t(64, 1398, "Информация для медицинских и фармацевтических работников", 17, wt=700, fill=NAVY))
    out.append(t(1984, 1398, "RUS-XXXXXX", 17, wt=700, fill=NAVY, anchor="end"))
    # зона 1420–1536 оставлена свободной под навигацию CLM (её добавляет агентство-программист)
    return group("90_сноски_и_юр_элементы", "".join(out))


def pill(x, y, w, h, lid, icon=None, rows=(), size=30, tab=True, wt_rows=None):
    """Синяя плашка-таблетка ролика: градиент, оранжевый кант справа снизу, оранжевый язычок сверху."""
    r = h / 2
    out = [f'<rect x="{x + 7}" y="{y + 5}" width="{w}" height="{h}" rx="{r}" fill="none" stroke="{ORANGE}" stroke-width="4"/>',
           f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="url(#gPill)" filter="url(#fShadowS)"/>']
    if tab:
        out.append(f'<rect x="{x + w * 0.42}" y="{y - 6}" width="{w * 0.36}" height="12" rx="6" fill="{ORANGE}"/>')
    tx = x + 48
    if icon:
        ih = h * 0.62
        out.append(place(icon, x + 30, y + (h - ih) / 2, h=ih, lid="иконка"))
        tx = x + 30 + ih * 1.25 + 18
    n = len(rows)
    lh = size * 1.18
    y0 = y + h / 2 - (n - 1) * lh / 2 + size * 0.36
    for i, row in enumerate(rows):
        spans = "".join(f'<tspan font-weight="{800 if b else 600}">{s}</tspan>' for s, b in row)
        out.append(f'<text x="{tx}" y="{y0 + i * lh}" font-family="Montserrat" font-size="{size}" fill="#FFFFFF">{spans}</text>')
    return group(lid, "".join(out))


def hexagon(cx, cy, r, flat=True):
    import math
    pts = []
    for k in range(6):
        a = math.radians(60 * k + (0 if flat else 30))
        pts.append(f"{cx + r * math.cos(a):.1f},{cy + r * math.sin(a):.1f}")
    return " ".join(pts)


def psd_group(prefix, layers, bbox_origin, x, y, scale, lid):
    """Ставит группу слоёв PSD с сохранением взаимного расположения."""
    ox, oy = bbox_origin
    out = []
    for name, (bx, by, bx2, by2), nm in layers:
        out.append(place(f"{prefix}{name}.png", x + (bx - ox) * scale, y + (by - oy) * scale,
                         w=(bx2 - bx) * scale, lid=nm))
    return group(lid, "".join(out))


# ---------- слайд 1: меню ----------

def slide_menu():
    b = [background()]
    hd, hy = header([[("КАКИМ ПАЦИЕНТАМ МОЖЕТ ПОДОЙТИ ", True), ("БРЕЙНМАКС®?", True)]])
    b.append(hd)

    # подсказка
    b.append(group("03_подсказка", t(1024, 250, "ВЫБЕРИТЕ КЛИНИЧЕСКУЮ СИТУАЦИЮ", 26, wt=800, fill=ORANGE, anchor="middle", ls=3)
                   + f'<rect x="884" y="266" width="280" height="4" rx="2" fill="{ORANGE}"/>'))

    # центр: платформа + мозг
    c = [f'<g id="05a_свечение"><ellipse cx="1024" cy="640" rx="360" ry="330" fill="url(#gGlow)"/></g>',
         place("e5_hub_platform.png", 694, 548, w=660, lid="05b_платформа_гекс"),
         f'<g id="05c_мозг"><ellipse cx="1024" cy="520" rx="230" ry="210" fill="url(#gGlowO)"/>',
         place("psd_brain.png", 816, 282, w=416, lid="мозг") + '</g>']
    b.append(group("05_центр_мозг", "".join(c)))

    # линии-связи от мозга к карточкам
    ln = []
    for (x1, y1, x2, y2) in [(860, 520, 700, 520), (1188, 520, 1348, 520)]:
        ln.append(f'<path d="M{x1},{y1} L{x2},{y2}" stroke="{NAVY}" stroke-width="3" stroke-dasharray="2 10" stroke-linecap="round" fill="none"/>')
        ln.append(f'<circle cx="{x2}" cy="{y2}" r="9" fill="{ORANGE}"/><circle cx="{x1}" cy="{y1}" r="7" fill="{BLUE_L}"/>')
    b.append(group("04_линии_связи", "".join(ln)))

    # карточка 1 — пожилой пациент (ХИГМ), слои из PSD «Кадр 23_1»
    HEX_W, HEX_BOTTOM, MARGIN = 620, 850, 80
    s1 = HEX_W / (1859 - 1146)
    b.append(psd_group("p1_", [("bg", (1148, 152, 1857, 777), "фон_фото"), ("blue", (1146, 150, 1859, 779), "обводка_синяя"),
                               ("orange", (1129, 125, 1860, 770), "обводка_оранжевая_и_кружки"), ("photo", (1165, 198, 1851, 776), "фото_пациенты")],
                       (1129, 125), MARGIN - (1146 - 1129) * s1, HEX_BOTTOM - (779 - 125) * s1, s1, "06_карточка_ХИГМ"))
    # карточка 2 — пациент с переутомлением, слои из PSD «Кадр 9»
    s2 = HEX_W / (954 - 175)
    b.append(psd_group("p2_", [("bg", (177, 223, 952, 906), "фон_фото"), ("blue", (175, 221, 954, 908), "обводка_синяя"),
                               ("orange", (180, 202, 975, 896), "обводка_оранжевая"), ("c1", (390, 193, 413, 216), "кружок_1"),
                               ("c2", (173, 611, 189, 626), "кружок_2"), ("c3", (335, 890, 348, 903), "кружок_3"),
                               ("photo", (177, 188, 941, 906), "фото_пациент")],
                       (173, 188), 2048 - MARGIN - HEX_W - (175 - 173) * s2, HEX_BOTTOM - (908 - 188) * s2, s2, "07_карточка_переутомление"))

    # подписи-кнопки пациентов
    b.append(pill(70, 880, 640, 138, "08_кнопка_ХИГМ", icon="ic_elderly.png",
                  rows=[[("ПАЦИЕНТ С ", False), ("ХРОНИЧЕСКОЙ", True)], [("ИШЕМИЕЙ ГОЛОВНОГО МОЗГА", True)]], size=25))
    b.append(pill(1338, 880, 640, 138, "09_кнопка_переутомление", icon="ic_battery.png",
                  rows=[[("ПАЦИЕНТ С ", False), ("ПЕРЕУТОМЛЕНИЕМ", True)], [("И ", False), ("ЛЁГКИМИ КОГНИТИВНЫМИ", True)], [("НАРУШЕНИЯМИ", True)]], size=23))

    # подпись разделов
    b.append(group("10_подпись_разделов", t(1024, 1088, "РАЗДЕЛЫ ПРЕЗЕНТАЦИИ", 26, wt=800, fill=NAVY, anchor="middle", ls=3)
                   + f'<rect x="64" y="1078" width="680" height="3" fill="url(#gLine)" transform="rotate(180 404 1079.5)"/>'
                   + f'<rect x="1304" y="1078" width="680" height="3" fill="url(#gLine)"/>'))

    # 5 кнопок-разделов
    items = [("ic_molecule.png", ["УНИКАЛЬНОСТЬ", "МОЛЕКУЛЫ"]), ("ic_target.png", ["ЭФФЕКТИВНОСТЬ"]),
             ("ic_shield.png", ["БЕЗОПАСНОСТЬ"]), ("ic_compare.png", ["КОНКУРЕНТЫ"]), ("ic_capsules.png", ["РЕЖИМ", "ДОЗИРОВАНИЯ"])]
    tiles = []
    tw, gap, x0, y0, th = 360, 22, 70, 1120, 150
    for i, (ic, rows) in enumerate(items):
        x = x0 + i * (tw + gap)
        tiles.append(f'<g id="раздел_{i + 1}">'
                     f'<rect x="{x}" y="{y0}" width="{tw}" height="{th}" rx="30" fill="url(#gPill)" filter="url(#fShadowS)"/>'
                     f'<rect x="{x + 30}" y="{y0 + th - 7}" width="{tw - 60}" height="7" rx="3.5" fill="{ORANGE}"/>'
                     f'<circle cx="{x + 62}" cy="{y0 + th / 2}" r="38" fill="none" stroke="#FFFFFF" stroke-opacity="0.45" stroke-width="2"/>'
                     + place(ic, x + 40, y0 + th / 2 - 22, h=44, lid="иконка")
                     + lines(x + 114, y0 + th / 2 + 8 - (len(rows) - 1) * 14, rows, 21, 28, wt=800, fill="#FFFFFF")
                     + '</g>')
    b.append(group("11_кнопки_разделов", "".join(tiles)))
    b.append(footer([]))
    return svg("".join(b), "Брейнмакс — меню")


# ---------- слайд 2: механизм ----------

def slide_mechanism():
    b = [background()]
    hd, hy = header([[("БРЕЙНМАКС® — ЗАПАТЕНТОВАННЫЙ НЕЙРОМЕТАБОЛИЧЕСКИЙ", True)],
                     [("КОМПЛЕКС И АНТИОКСИДАНТ ", True), ("ДЛЯ УЛУЧШЕНИЯ КОГНИТИВНЫХ", False)],
                     [("ФУНКЦИЙ И РАБОТОСПОСОБНОСТИ", False)]], h_line=56, size=50, width=1560)
    b.append(hd)

    # карточки молекул
    def mol_card(x, lid, title, sub, formula, fw):
        out = [f'<rect x="{x}" y="330" width="640" height="290" rx="34" fill="#FFFFFF" fill-opacity="0.82" stroke="#FFFFFF" stroke-width="3" filter="url(#fShadow)"/>',
               f'<rect x="{x + 40}" y="330" width="230" height="10" rx="5" fill="{ORANGE}"/>',
               t(x + 40, 390, title, 30, fam="Oswald", wt=600, fill=ORANGE, ls=0.5)]
        if sub:
            out.append(t(x + 40, 428, sub, 24, wt=600, fill=GREY_T))
        out.append(place(formula, x + (640 - fw) / 2, 448, w=fw, lid="формула"))
        return group(lid, "".join(out))

    b.append(mol_card(64, "03_молекула_ЭМГПС", "ЭТИЛМЕТИЛГИДРОКСИПИРИДИНА СУКЦИНАТ", "250 мг", "psd_formula_emhps.png", 560))
    b.append(mol_card(1344, "04_молекула_мельдоний", "МЕЛЬДОНИЙ", "250 мг, в виде цвиттер-иона", "psd_formula_meldonium.png", 430))

    # центр: комплекс в сфере
    c = [f'<g id="05a_свечение"><circle cx="1024" cy="500" r="310" fill="url(#gGlow)"/>',
         f'<circle cx="1024" cy="500" r="230" fill="url(#gGlowO)"/></g>',
         place("e1_molecule_complex.png", 814, 294, w=420, lid="05b_комплекс_молекул_3D"),
         f'<g id="05c_стрелка_слева"><path d="M712,475 L790,475" stroke="{ORANGE}" stroke-width="6" marker-end="url(#mArrow)" stroke-linecap="round"/></g>',
         f'<g id="05d_стрелка_справа"><path d="M1336,475 L1258,475" stroke="{ORANGE}" stroke-width="6" marker-end="url(#mArrow)" stroke-linecap="round"/></g>',
         f'<g id="05e_патент"><rect x="874" y="716" width="300" height="52" rx="26" fill="{ORANGE}" filter="url(#fShadowS)"/>',
         t(1024, 751, "ПАТЕНТ 020800 B1*", 24, wt=800, fill="#FFFFFF", anchor="middle", ls=1) + '</g>']
    b.append(group("05_центр_комплекс", "".join(c)))

    # линии от центра к блокам эффектов
    b.append(group("06_связи", f'<path d="M1024,770 L1024,800 M536,830 L536,800 L1512,800 L1512,830" stroke="{NAVY}" stroke-width="3" fill="none" stroke-dasharray="2 9" stroke-linecap="round"/>'
                   f'<circle cx="536" cy="834" r="8" fill="{ORANGE}"/><circle cx="1512" cy="834" r="8" fill="{ORANGE}"/>'))

    # блоки эффектов
    def effect(x, lid, icon, head, bullets, visual, vw, vy):
        Y, Hh, VX = 846, 290, 540
        out = [f'<rect x="{x}" y="{Y}" width="944" height="{Hh}" rx="34" fill="#FFFFFF" fill-opacity="0.85" stroke="#FFFFFF" stroke-width="3" filter="url(#fShadow)"/>',
               f'<linearGradient id="gm_{lid}" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.42" stop-color="#fff" stop-opacity="0.9"/></linearGradient>',
               f'<mask id="m_{lid}"><rect x="{x + VX}" y="{Y}" width="{944 - VX}" height="{Hh}" rx="34" fill="url(#gm_{lid})"/></mask>',
               f'<g mask="url(#m_{lid})">' + place(visual, x + VX + (944 - VX - vw) / 2 + 40, Y + vy, w=vw, lid="визуал_3D") + '</g>']
        out.append(pill(x + 28, Y + 26, 560, 80, "плашка_" + lid, icon=icon, rows=[[(head, True)]], size=24, tab=False))
        yy = Y + 150
        for s in bullets:
            out.append(f'<circle cx="{x + 52}" cy="{yy - 8}" r="7" fill="{ORANGE}"/>')
            out.append(lines(x + 72, yy, s, 23, 29, wt=600, fill=NAVY))
            yy += 29 * len(s) + 16
        return group(lid, "".join(out))

    b.append(effect(64, "07_защита", "ic_shield.png", "ЗАЩИТА И ВОССТАНОВЛЕНИЕ",
                    [["«Ловушка» для свободных радикалов"], ["Ингибирование перекисного", "окисления липидов"], ["Мембранопротекция"]],
                    "e2_membrane_shield.png", 520, 0))
    b.append(effect(1040, "08_энергия", "ic_bulb.png", "ЭНЕРГИЯ ДЛЯ МОЗГА И ТЕЛА",
                    [["Подавление энергозатратного", "β-окисления жирных кислот"], ["Переключение на более", "экономичный гликолиз"]],
                    "e3_mitochondria_energy.png", 470, 10))
    # поправка: вторые строки буллитов «энергии» сдвинуты, поэтому шаг больше
    # итог
    res = [f'<g id="09a_плашка_итога"><rect x="300" y="1166" width="1448" height="92" rx="46" fill="url(#gOrange)" filter="url(#fShadowS)"/>',
           t(1024, 1205, "УМЕНЬШЕНИЕ ПОВРЕЖДЕНИЯ И ГИБЕЛИ КЛЕТОК, СОХРАНЕНИЕ ИХ ФУНКЦИИ", 26, wt=800, fill="#FFFFFF", anchor="middle"),
           t(1024, 1239, "ПОВЫШЕНИЕ УМСТВЕННОЙ И ФИЗИЧЕСКОЙ ВЫНОСЛИВОСТИ", 24, wt=600, fill="#FFFFFF", anchor="middle") + '</g>',
           place("psd_pack60.png", 120, 1146, w=104, lid="09b_упаковка"),
           place("psd_capsules.png", 1752, 1200, w=96, lid="09c_капсулы")]
    b.append(group("09_итог", "".join(res)))
    b.append(footer(["* Патент 020800 B1, Евразийское патентное ведомство. 1. Журавлева М.В., Грановская М.В., Заславская К.Я. и соавт. Синергическое действие препарата с координационным комплексом триметилгидразиния",
                     "пропионата и этилметилгидроксипиридина сукцината на энергетический обмен и дыхание клетки. Фармация и фармакология. 2022;10(4):387-399. DOI: 10.19163/2307-9266-2022-10-4-387-399.",
                     "2. Инструкция по медицинскому применению препарата Брейнмакс®, капсулы ЛП-007854; раствор для инъекций ЛП-007988."]))
    return svg("".join(b), "Брейнмакс — механизм действия")


# ---------- слайд 3: ЭКВИЛИБРИСТ ----------

def bar_chart(x, y, w, h, lid, title, sub, vals, vmax, badge, fmt="{:.1f}"):
    out = [f'<g id="{lid}_основа"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="34" fill="#FFFFFF" fill-opacity="0.88" stroke="#FFFFFF" stroke-width="3" filter="url(#fShadow)"/>',
           t(x + 40, y + 62, title, 34, fam="Oswald", wt=600, fill=NAVY, ls=0.3)]
    bars, vls = [], []
    out.append(lines(x + 40, y + 98, sub, 18, 23, wt=500, fill=GREY_T))
    cx0, cy0, ch = x + 60, y + h - 84, h - 330
    out.append(f'<line x1="{cx0}" y1="{cy0}" x2="{x + w - 40}" y2="{cy0}" stroke="#9AA6BC" stroke-width="2"/>')
    labels = [("До", "лечения"), ("Через", "30 дней"), ("Через", "60 дней"), ("Через", "90 дней")]
    n = len(vals); slot = (w - 110) / n; bw = slot * 0.5
    tops = []
    for i, v in enumerate(vals):
        bh = ch * v / vmax
        bx = cx0 + i * slot + (slot - bw) / 2
        out.append(t(bx + bw / 2, cy0 + 30, labels[i][0], 18, wt=600, fill=GREY_T, anchor="middle"))
        out.append(t(bx + bw / 2, cy0 + 53, labels[i][1], 18, wt=600, fill=GREY_T, anchor="middle"))
    out.append('</g>')
    for i, v in enumerate(vals):
        bh = ch * v / vmax
        bx = cx0 + i * slot + (slot - bw) / 2
        fill = "url(#gBar)" if i < n - 1 else "url(#gBarO)"
        r = bw / 2; top = cy0 - bh
        bars.append(f'<g id="{lid}_столбец_{i + 1}"><path d="M{bx:.1f},{cy0} V{top + r:.1f} A{r:.1f},{r:.1f} 0 0 1 {bx + bw:.1f},{top + r:.1f} V{cy0} Z" fill="{fill}"/></g>')
        vls.append(f'<g id="{lid}_значение_{i + 1}">' + t(bx + bw / 2, cy0 - bh - 18, fmt.format(v).replace(".", ","), 30, wt=800, fill=NAVY if i < n - 1 else ORANGE, anchor="middle") + '</g>')
        tops.append((bx + bw / 2, cy0 - bh - 58))
    # стрелка снижения и бейдж
    out += bars + vls
    (ax, ay), (bx_, by_) = tops[0], tops[-1]
    byb = by_ - 86
    out.append(f'<g id="{lid}_бейдж"><rect x="{bx_ - 80}" y="{byb}" width="160" height="66" rx="33" fill="url(#gOrange)" filter="url(#fShadowS)"/>')
    out.append(t(bx_, byb + 47, badge, 40, fam="Oswald", wt=600, fill="#FFFFFF", anchor="middle") + '</g>')
    out.append(f'<g id="{lid}_стрелка"><path d="M{ax + 30},{ay + 10} Q{(ax + bx_) / 2 - 20},{min(ay, byb) - 30} {bx_ - 96},{byb + 30}" stroke="{ORANGE}" stroke-width="5" fill="none" stroke-linecap="round" stroke-dasharray="1 0" marker-end="url(#mArrow)"/></g>')
    return group(lid, "".join(out))


def slide_equilibrist():
    b = [background()]
    hd, hy = header([[("БРЕЙНМАКС® ", True), ("НА ТРЕТЬ УМЕНЬШАЛ", True)],
                     [("ВЕСТИБУЛО-АТАКТИЧЕСКИЕ РАССТРОЙСТВА", False)]], h_line=74, size=66, width=1640)
    b.append(hd)
    b.append(group("03_подзаголовок", t(64, 306, "уже через 1,5 месяца терапии", 38, wt=800, fill=ORANGE)
                   + f'<rect x="1380" y="266" width="604" height="56" rx="10" fill="url(#gOrange)"/>'
                   + t(1682, 305, "ИССЛЕДОВАНИЕ «ЭКВИЛИБРИСТ»", 30, fam="Oswald", wt=500, fill="#FFFFFF", anchor="middle", ls=0.5)))

    # фото пациентки в гексагоне
    hx, hy_, hr = 340, 640, 280
    poly = hexagon(hx, hy_, hr)
    ph = [f'<clipPath id="clipHex"><polygon points="{poly}"/></clipPath>',
          f'<polygon points="{hexagon(hx + 14, hy_ + 10, hr + 6)}" fill="none" stroke="{ORANGE}" stroke-width="5"/>',
          f'<g clip-path="url(#clipHex)">' + place("e6_elderly_balance.png", hx - hr - 20, hy_ - hr - 40, w=2 * hr + 40, lid="фото_пациентка", max_w=1200) + '</g>',
          f'<polygon points="{poly}" fill="none" stroke="{BLUE_D}" stroke-width="5"/>',
          f'<circle cx="{hx - hr / 2 - 6}" cy="{hy_ - hr * 0.87 - 22}" r="11" fill="{BLUE_L}"/><circle cx="{hx + hr}" cy="{hy_ + 40}" r="8" fill="{ORANGE}"/>',
          f'<circle cx="{hx + 150}" cy="{hy_ + hr - 12}" r="7" fill="{BLUE_D}"/>']
    b.append(group("04_фото_пациентки", "".join(ph)))
    b.append(group("05_вестибулярный_аппарат_3D", f'<ellipse cx="590" cy="870" rx="150" ry="120" fill="url(#gGlow)"/>'
                   + place("e4_vestibular_balance.png", 476, 742, w=230, lid="вестибулярный_аппарат")))

    # профиль пациентов
    stats = [("ic_team.png", [("40", True), (" пациентов", False)]),
             ("ic_elderly.png", [("ср. возраст ", False), ("68,9 лет", True)]),
             ("ic_stairs.png", [("ДЭ II–III ст. ", True), ("и постуральные нарушения", False)])]
    st = [f'<rect x="700" y="346" width="1284" height="104" rx="52" fill="url(#gPill)" filter="url(#fShadowS)"/>']
    xs = [740, 1016, 1376]
    for (ic, row), xx in zip(stats, xs):
        st.append(place(ic, xx, 370, h=56, lid="иконка"))
        spans = "".join(f'<tspan font-weight="{800 if bb else 600}">{s}</tspan>' for s, bb in row)
        st.append(f'<text x="{xx + 66}" y="407" font-family="Montserrat" font-size="23" fill="#FFFFFF">{spans}</text>')
    b.append(group("06_профиль_пациентов", "".join(st)))

    b.append(bar_chart(700, 474, 628, 620, "07_график_ВАШ-Н", "ШКАЛА ВАШ-Н",
                       ["Баллы: самооценка неустойчивости", "и головокружения"], [54.3, 47.4, 40.2, 39.5], 62, "−30%"))
    b.append(bar_chart(1356, 474, 628, 620, "08_график_опора", "ТЕСТ НА УСТРАНЕНИЕ ОПОРЫ",
                       ["Баллы: удержание позы, шаги коррекции,", "время стояния, падения"], [2.7, 2.5, 2.1, 1.8], 3.1, "−33%"))

    # курс терапии
    b.append(pill(64, 978, 604, 112, "09_курс_терапии", icon="ic_capsules.png",
                  rows=[[("2 капсулы 2 раза в сутки", True)], [("45 дней, наблюдение 3 мес.", False)]], size=25))

    # вывод
    con = [f'<g id="10a_плашка_вывода"><rect x="64" y="1126" width="1920" height="106" rx="53" fill="url(#gOrange)" filter="url(#fShadowS)"/>',
           t(130, 1170, "ЭФФЕКТИВНОСТЬ БРЕЙНМАКС® ОБУСЛОВЛЕНА ЕГО НЕЙРОПРОТЕКТОРНЫМ ДЕЙСТВИЕМ.", 27, wt=800, fill="#FFFFFF"),
           t(130, 1206, "Эффект сохранялся на протяжении 3 месяцев после окончания приёма препарата", 25, wt=600, fill="#FFFFFF") + '</g>',
           place("psd_capsule.png", 1780, 1128, w=170, lid="10b_капсула")]
    b.append(group("10_вывод", "".join(con)))
    b.append(group("11_кнопка_дизайн_исследования",
                   f'<rect x="1662" y="1252" width="322" height="36" rx="18" fill="#FFFFFF" stroke="{NAVY}" stroke-width="2"/>'
                   + t(1823, 1277, "ДИЗАЙН ИССЛЕДОВАНИЯ  ›", 17, wt=800, fill=NAVY, anchor="middle", ls=1)))
    b.append(footer(["Живолупов С.А., Самарцев И.Н., Бутакова Ю.С., Литвиненко И.В. Эффективность и клинический профиль действия препарата Брейнмакс в терапии больных с цереброваскулярной патологией",
                     "(наблюдательное исследование ЭКВИЛИБРИСТ). Нервные болезни. 2022; 3: 42-50. DOI: 10.24412/2226-0757-2022-12909. ДЭ — дисциркуляторная энцефалопатия.",
                     "ВАШ-Н — визуальная аналоговая шкала неустойчивости."]))
    return svg("".join(b), "Брейнмакс — исследование ЭКВИЛИБРИСТ")


if __name__ == "__main__":
    out = f"{D}/slides"
    os.makedirs(out, exist_ok=True)
    for name, fn in [("01_menu", slide_menu), ("02_mechanism", slide_mechanism), ("03_equilibrist", slide_equilibrist)]:
        open(f"{out}/{name}.svg", "w", encoding="utf8").write(fn())
        print(name, os.path.getsize(f"{out}/{name}.svg") // 1024, "KB")
