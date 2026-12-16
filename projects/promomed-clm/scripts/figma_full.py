"""Чистовая отрисовка слайдов, которые раньше были черновиками (содержимое ТЗ картинкой).

Графики, таблицы и тексты — нативные слои Figma (через scripts/figma_runtime.js).
Фото и документы — вырезки из ТЗ (scripts/full_assets.py → design/full/).
Тексты — строго по ТЗ (исправлены только опечатки); решения Ирины учтены (см. STATUS.md).
Запуск: python -I scripts/figma_full.py → design/figma/spec_full/*.json
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.dirname(HERE)
sys.argv = [sys.argv[0], f"{PRJ}/design/showcase"]
sys.path.insert(0, HERE)
import figma_spec as F  # noqa: E402
import figma_neuro as FN  # noqa: E402
from figma_spec import NAVY, ORANGE, GREY_T, SH_L, SH_S, G_PILL, G_BAR, G_BARO, G_ORANGE, img, rect, ellipse, text, svg, group, background, header, footer  # noqa: E402

for d in ("design/neuro/layers", "design/drafts", "design/full"):
    if f"{PRJ}/{d}/" not in F.DIRS:
        F.DIRS.append(f"{PRJ}/{d}/")

GREEN, RED = "#1E9E5A", "#E0302C"
BLUE_M, LIGHT, GRID = "#3BA6DC", "#DCE6F2", "#D5DCE8"
SOFT_BLUE, SOFT_OR = "#DCEAF7", "#FBE3D3"
WHITE = "#FFFFFF"

SRC_EQ = ["Живолупов С.А., Самарцев И.Н., Бутакова Ю.С., Литвиненко И.В. Эффективность и клинический профиль действия препарата Брейнмакс в терапии больных",
          "с цереброваскулярной патологией (наблюдательное исследование ЭКВИЛИБРИСТ). Нервные болезни. 2022; 3: 42-50. DOI: 10.24412/2226-0757-2022-12909"]
INSTR = ["¹ Инструкция по медицинскому применению препарата Брейнмакс®, ЛП-№=(013143)-(РГ-RU) от 12.01.2026.",
         "² Инструкция по медицинскому применению препарата Брейнмакс®, раствор для внутривенного и внутримышечного введения, ЛП-№=(010256)-(РГ-RU) от 21.05.2025."]
ABBR = ["ЦВЗ — цереброваскулярные заболевания", "КН — додементные когнитивные нарушения"]


# ------------------------------------------------------------------ базовые
def T(x, y, runs, size, fill=NAVY, anchor="start", lh=None, w=None, fam="Montserrat", name=None, wt=600):
    if isinstance(runs, str):
        runs = [(runs, wt)]
    e = text(x, y, runs, size, fam=fam, fill=fill, anchor=anchor, lh=lh, name=name)
    if w:
        e["w"] = w
    return e


def R(s, wt=600, color=None, size=None):
    """run с цветом: [текст, вес, размер, None, цвет]"""
    return [s, wt, size, None, color]


def hdr(rows, size=50, h_line=58):
    return header([[(r, True)] for r in rows], h_line=h_line, size=size, width=1640), 40 + 52 + h_line * len(rows)


def logo_only():
    return group("02_логотип", [img("psd_logo.png", 1748, 58, w=250, lid="логотип_Промомед")])


def card(x, y, w, h, name="карточка", r=34, fill=None):
    return FN.card(x, y, w, h, name=name, r=r, **({"fill": fill} if fill else {}))


def htitle(x, y, s, size=34, fill=NAVY, anchor="start", lh=None):
    return T(x, y, [(s, 600)], size, fill=fill, anchor=anchor, lh=lh or round(size * 1.15), fam="HEAD", name="название")


def badge(cx, y, s, w=None, h=64, fill=G_ORANGE, color=WHITE, size=38):
    w = w or max(130, 26 * len(s) + 40)
    return group("бейдж", [rect(cx - w / 2, y, w, h, fill, h / 2, name="плашка", sh=SH_S),
                           T(cx, y + h / 2 + size * 0.36, [(s, 600)], size, fill=color, anchor="middle", fam="HEAD", name="значение")])


def button(x, y, w, h, s, name):
    return group(name, [rect(x + 5, y + 4, w, h, None, h / 2, name="кант", stroke=ORANGE, sw=3),
                        rect(x, y, w, h, G_PILL, h / 2, name="плашка", sh=SH_S),
                        T(x + w / 2, y + h / 2 + 8, [(s, 800)], 22, fill=WHITE, anchor="middle", name="текст")])


def caption_pill(cx, y, s, w):
    return group("подпись_графика", [rect(cx - w / 2, y, w, 52, G_ORANGE, 26, name="плашка", sh=SH_S),
                                      T(cx, y + 34, [(s, 700)], 20, fill=WHITE, anchor="middle", name="текст")])


def legend(x, y, items, size=20, gap=46, horizontal=True):
    out, cx = [], x
    for i, (fill, s) in enumerate(items):
        fx = fill if isinstance(fill, dict) else {"solid": fill}
        if horizontal:
            out += [rect(cx, y - 18, 34, 22, fx, 7, name="образец"), T(cx + 46, y, [(s, 600)], size, fill=GREY_T, name="подпись")]
            cx += 46 + len(s) * size * 0.58 + gap
        else:
            yy = y + i * (size * 1.5 + 8)
            n = s.count("\n")
            out += [rect(x, yy - 18, 34, 22, fx, 7, name="образец"), T(x + 46, yy, [(s, 600)], size, fill=GREY_T, lh=round(size * 1.3), name="подпись")]
            y += n * size * 1.3
    return group("легенда", out)


def check_circle(cx, cy, r, ok=True):
    col = GREEN if ok else RED
    mark = (f'<path d="M{cx - r * .45:.1f},{cy:.1f} L{cx - r * .1:.1f},{cy + r * .35:.1f} L{cx + r * .5:.1f},{cy - r * .35:.1f}" stroke="{col}" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            if ok else
            f'<path d="M{cx - r * .35:.1f},{cy - r * .35:.1f} L{cx + r * .35:.1f},{cy + r * .35:.1f} M{cx + r * .35:.1f},{cy - r * .35:.1f} L{cx - r * .35:.1f},{cy + r * .35:.1f}" stroke="{col}" stroke-width="4" fill="none" stroke-linecap="round"/>')
    return group("значок_" + ("да" if ok else "нет"), [ellipse(cx, cy, r, r, {"solid": WHITE}, name="круг", stroke=col, sw=3), svg("знак", mark)])


def fmt(v):
    s = f"{v:.1f}" if abs(v - round(v)) > 1e-6 else f"{int(round(v))}"
    return s.replace(".", ",")


# ------------------------------------------------------------------ графики
def axes(x, y, w, h, vmin, vmax, step, unit="", lab_size=18, decimals=None):
    """сетка + подписи оси Y. Возвращает (элементы, функция значение→y)."""
    Y = lambda v: y + h - (v - vmin) / (vmax - vmin) * h
    path, labs = [], []
    n = int(round((vmax - vmin) / step))
    for i in range(n + 1):
        v = vmin + i * step
        yy = Y(v)
        path.append(f"M{x:.1f},{yy:.1f} H{x + w:.1f}")
        s = (f"{v:.{decimals}f}" if decimals is not None else fmt(v)).replace(".", ",") + unit
        labs.append(T(x - 14, yy + lab_size * 0.36, [(s, 500)], lab_size, fill=GREY_T, anchor="end", name="метка"))
    el = [svg("сетка", f'<path d="{" ".join(path)}" stroke="{GRID}" stroke-width="2" fill="none"/>'),
          svg("ось", f'<path d="M{x:.1f},{y + h:.1f} H{x + w:.1f}" stroke="#9AA6BC" stroke-width="3" fill="none"/>'),
          group("подписи_оси", labs)]
    return el, Y


def xlabels(xs, y, labels, size=18, lh=None):
    return group("подписи_X", [T(cx, y, [(s, 600)], size, fill=GREY_T, anchor="middle", lh=lh or round(size * 1.25), name="подпись")
                               for cx, s in zip(xs, labels)])


def line_chart(x, y, w, h, vmin, vmax, step, series, labels, name, dot_values=True, decimals=None, lab_size=18):
    """series: [(значения, цвет, подпись_значений_сверху?)]"""
    el, Y = axes(x, y, w, h, vmin, vmax, step, decimals=decimals, lab_size=lab_size)
    n = len(labels)
    xs = [x + w * (i + 0.5) / n for i in range(n)]
    out = el + [xlabels(xs, y + h + 34, labels, size=lab_size)]
    for si, (vals, col, above) in enumerate(series):
        pts = [(xs[i], Y(v)) for i, v in enumerate(vals) if v is not None]
        d = "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts)
        parts = [svg("линия", f'<path d="{d}" stroke="{col}" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')]
        for i, (px, py) in enumerate(pts):
            parts.append(ellipse(px, py, 11, 11, {"solid": col}, name="точка", stroke=WHITE, sw=3))
            if dot_values:
                parts.append(T(px, py + (-26 if above else 44), [(fmt(vals[i]), 800)], 24, fill=col, anchor="middle", name="значение"))
        out.append(group(f"ряд_{si + 1}", parts))
    return group(name, out), xs, Y


def bar_pair(x, y, w, h, vmin, vmax, step, vals, labels, name, fills=(G_BAR, G_BARO), bw=None, values_inside=False,
             err=None, decimals=None, lab_size=18, show_vals=True, group_label=None):
    el, Y = axes(x, y, w, h, vmin, vmax, step, decimals=decimals, lab_size=lab_size)
    n = len(vals)
    slot = w / n
    bw = bw or slot * 0.5
    xs = [x + slot * (i + 0.5) for i in range(n)]
    out = el + ([xlabels(xs, y + h + 34, labels, size=lab_size)] if labels else [])
    if group_label:
        out.append(T(x + w / 2, y + h + 34, [(group_label, 800)], 19, fill=ORANGE, anchor="middle", name="подпись_группы"))
    for i, v in enumerate(vals):
        top = Y(v)
        parts = [rect(xs[i] - bw / 2, top, bw, y + h - top, fills[i % len(fills)], [14, 14, 0, 0], name="столбец")]
        if err:
            lo, hi = err[i]
            parts.append(svg("разброс", f'<path d="M{xs[i]:.1f},{Y(hi):.1f} V{Y(lo):.1f} M{xs[i] - 14:.1f},{Y(hi):.1f} H{xs[i] + 14:.1f} M{xs[i] - 14:.1f},{Y(lo):.1f} H{xs[i] + 14:.1f}" stroke="#5B6785" stroke-width="3" fill="none"/>'))
        if show_vals:
            if values_inside:
                parts.append(T(xs[i], y + h - 24, [(fmt(v), 800)], 26, fill=WHITE, anchor="middle", name="значение"))
            else:
                parts.append(T(xs[i], top - 18, [(fmt(v), 800)], 28, fill=NAVY if i == 0 else ORANGE, anchor="middle", name="значение"))
        out.append(group(f"столбец_{i + 1}", parts))
    return group(name, out), xs, Y


def hbars(x, y, w, h, vmax, step, cats, vals, name, fill=G_BAR, unit="", label_w=260, bh=34, lab_size=19):
    """горизонтальные столбики: cats сверху вниз"""
    X = lambda v: x + label_w + v / vmax * (w - label_w)
    grid, labs = [], []
    for i in range(int(vmax / step) + 1):
        v = i * step
        grid.append(f"M{X(v):.1f},{y:.1f} V{y + h:.1f}")
        labs.append(T(X(v), y + h + 30, [(fmt(v) + unit, 500)], 17, fill=GREY_T, anchor="middle", name="метка"))
    out = [svg("сетка", f'<path d="{" ".join(grid)}" stroke="{GRID}" stroke-width="2" fill="none"/>'), group("подписи_оси", labs)]
    slot = h / len(cats)
    for i, (c, v) in enumerate(zip(cats, vals)):
        cy = y + slot * (i + 0.5)
        out.append(group(f"строка_{i + 1}", [
            T(x + label_w - 18, cy + lab_size * 0.36, [(c, 600)], lab_size, anchor="end", name="категория"),
            rect(X(0), cy - bh / 2, X(v) - X(0), bh, fill, [0, bh / 2, bh / 2, 0], name="столбец"),
            T(X(v) + 12, cy + 7, [(fmt(v) + unit, 800)], 20, name="значение")]))
    return group(name, out)


def stack100(x, y, w, h, cols, colors, name, labels):
    """cols: [[(n, pct), ...снизу вверх], ...]"""
    el, Y = axes(x, y, w, h, 0, 100, 20, unit="%")
    n = len(cols)
    slot = w / n
    bw = slot * 0.55
    xs = [x + slot * (i + 0.5) for i in range(n)]
    out = el + [xlabels(xs, y + h + 34, labels)]
    for i, segs in enumerate(cols):
        acc, parts = 0, []
        for j, (cnt, pct) in enumerate(segs):
            y0, y1 = Y(acc + pct), Y(acc)
            parts.append(rect(xs[i] - bw / 2, y0, bw, y1 - y0, {"solid": colors[j]}, 0, name=f"сегмент_{j + 1}", stroke=WHITE, sw=2))
            dark = colors[j] in (NAVY, "#2B4C8C", BLUE_M, "#5B6785")
            parts.append(T(xs[i], (y0 + y1) / 2 - 2, [(f"{pct}%", 800), (f"\n{cnt}", 500, 17)], 22, fill=WHITE if dark else NAVY,
                           anchor="middle", lh=24, name="значение"))
            acc += pct
        out.append(group(f"столбец_{i + 1}", parts))
    return group(name, out)


def pie(cx, cy, r, parts, name):
    """parts: [(pct, цвет, подпись_внутри/снаружи)] — от 12 часов по часовой"""
    out, a, k = [], -90.0, 0
    for i, (pct, col, lab) in enumerate(parts):
        if pct <= 0:
            continue
        sweep = max(pct, 0.6) * 3.6
        a0, a1 = math.radians(a), math.radians(a + sweep)
        x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0)
        x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
        big = 1 if sweep > 180 else 0
        out.append(svg(f"сектор_{i + 1}", f'<path d="M{cx:.1f},{cy:.1f} L{x0:.1f},{y0:.1f} A{r},{r} 0 {big} 1 {x1:.1f},{y1:.1f} Z" fill="{col}" stroke="#FFFFFF" stroke-width="3"/>'))
        mid = math.radians(a + sweep / 2)
        if pct >= 30:
            out.append(T(cx + r * 0.45 * math.cos(mid), cy + r * 0.45 * math.sin(mid) + 4, [(f"{pct}%", 600, None), (f"\n{lab}", 600, 22)], 64,
                         fill=WHITE, anchor="middle", lh=40, fam="HEAD", name="подпись"))
        else:
            lx, ly = cx + (r + 34) * math.cos(mid), cy + (r + 34) * math.sin(mid)
            if pct < 3:
                lx, ly = cx + 30, cy - r - 16 - k * 26
                k += 1
            out.append(T(lx, ly + 8, [(lab, 700)], 19, fill=NAVY, anchor="start" if math.cos(mid) >= -0.2 else "end", name="подпись"))
        a += sweep
    return group(name, out)


def table(x, y, colw, rowh, rows, name, head_fill=G_PILL, size=21, first_bold=True, zebra=True, align0="start"):
    """rows[i][j]: str | runs-list | dict(t=..., span=2, color=, wt=, size=, fill=) | None (занято span)."""
    out = []
    W = sum(colw)
    out.append(rect(x, y, W, sum(rowh), {"solid": WHITE, "o": 0.94}, 26, name="подложка", sh=SH_L))
    yy = y
    for i, row in enumerate(rows):
        h = rowh[i]
        rr = [26, 26, 0, 0] if i == 0 else ([0, 0, 26, 26] if i == len(rows) - 1 else 0)
        if i == 0:
            out.append(rect(x, yy, W, h, head_fill, rr, name="шапка"))
        elif zebra and i % 2 == 0:
            out.append(rect(x, yy, W, h, {"solid": "#EEF3FA"}, rr, name="полоса"))
        cells, xx = [], x
        for j, c in enumerate(row):
            if c is None:
                xx += colw[j]
                continue
            d = c if isinstance(c, dict) else {"t": c}
            span = d.get("span", 1)
            cw = sum(colw[j:j + span])
            if d.get("fill"):
                cells.append(rect(xx + 4, yy + 4, cw - 8, h - 8, d["fill"], 12, name="заливка"))
            t = d["t"]
            sz = d.get("size", size)
            col = d.get("color", WHITE if i == 0 else NAVY)
            wt = d.get("wt", 800 if (i == 0 or (j == 0 and first_bold)) else 600)
            runs = t if isinstance(t, list) else [(t, wt)]
            nl = "".join(r[0] for r in runs).count("\n")
            lh = round(sz * 1.3)
            by = yy + h / 2 - nl * lh / 2 + sz * 0.36
            if j == 0 and align0 == "start" and i > 0:
                cells.append(T(xx + 24, by, runs, sz, fill=col, lh=lh if nl else None, name="ячейка"))
            else:
                cells.append(T(xx + cw / 2, by, runs, sz, fill=col, anchor="middle", lh=lh if nl else None, name="ячейка"))
            if d.get("extra"):
                cells += d["extra"](xx, yy, cw, h)
            xx += cw
        out.append(group(f"строка_{i}", cells))
        if i > 0:
            out.append(rect(x + 16, yy, W - 32, 1.5, {"solid": GRID}, name="разделитель"))
        yy += h
    if len(colw) > 1:
        vx, vl = x, []
        for cw in colw[:-1]:
            vx += cw
            vl.append(f"M{vx:.1f},{y + rowh[0]:.1f} V{y + sum(rowh) - 10:.1f}")
        out.append(svg("вертикальные_линии", f'<path d="{" ".join(vl)}" stroke="{GRID}" stroke-width="2" fill="none"/>'))
    return group(name, out)


def chart_card(x, y, w, h, name, children):
    return group(name, [card(x, y, w, h)] + children)


def pack_img(name, x, y, h):
    return img(name, x, y, h=h, lid=name.replace(".png", ""))


# ------------------------------------------------------------------ НЕВРОЛОГИ
def n10():
    hd, top = hdr(["О ЧЁМ ГОВОРЯТ КЛИНИЧЕСКИЕ РЕКОМЕНДАЦИИ?"])
    y, h = 200, 1060
    kr = group("03_клинические_рекомендации", [card(64, y, 600, h), img("f10_kr.png", 84, y + (h - 528) / 2, w=560, lid="обложка КР")])
    q = [R("Кроме того, при лечении КР различного генеза возможно использование и других средств – ноотропных метаболических, вазоактивных препаратов (N06BX: Другие психостимуляторы и ноотропные препараты, N07AX – Прочие парасимпатомиметики, ", 500),
         R("N07XX", 800, ORANGE),
         R(" Прочие препараты для лечения заболеваний нервной системы, C04AD, C04AE Периферические вазодилататоры, C08CA – Дигидропиридиновые производные) будет рассмотрено в соответствующих разделах по конкретным нозологическим формам.", 500)]
    quote = group("04_цитата", [card(684, y, 680, h), rect(724, y + 60, 10, h - 120, G_ORANGE, 5, name="акцент"),
                                T(764, y + 150, q, 29, lh=46, w=560, name="цитата")])
    iw = 560
    ih = iw * 729 / 622
    iy = y + (h - ih) / 2
    ins = group("05_инструкция", [card(1384, y, 600, h), img("f10_instr.png", 1404, iy, w=iw, lid="инструкция Брейнмакс"),
                                  rect(1399, iy + 664 * iw / 622, 258, 47, None, 23, name="обводка_N07XX", stroke=ORANGE, sw=4)])
    return [background(), hd, kr, quote, ins, footer([])]


def n11():
    hd, top = hdr(["КОМБИНАЦИЯ МЕТАБОЛИЧЕСКОЙ И АНТИОКСИДАНТНОЙ ПОДДЕРЖКИ ДЕЛАЕТ БРЕЙНМАКС®",
                   "ЛОГИЧЕСКИ ОБОСНОВАННЫМ СРЕДСТВОМ ОДНОВРЕМЕННО ДЛЯ УЛУЧШЕНИЯ КОГНИТИВНЫХ",
                   "ФУНКЦИЙ И УМЕНЬШЕНИЯ АСТЕНИИ ПРИ ХИМ"], size=40, h_line=48)
    lead = T(64, 290, [R("60 пациентов ", 800, ORANGE), R("с верифицированными ишемическими повреждениями структур головного мозга и полиморфной клинической картиной ДЭ", 500)],
             24, name="пациенты")
    y, h, w = 330, 840, 620
    cards = []
    # 1 — MoCA
    x = 64
    ch, xs, Y = line_chart(x + 100, y + 250, w - 150, 400, 24.5, 28.5, 0.5, [([25.9, 26.1, 27.3, 27.8], ORANGE, True)],
                           ["До\nтерапии", "Через\n30 дней\nтерапии", "Через\n45 дней\nтерапии", "Через 45 дней\nпосле\nокончания\nтерапии"],
                           "график_MoCA", lab_size=15)
    band = [rect(x + 100, Y(28.5), w - 150, Y(26) - Y(28.5), {"solid": "#E3F2EA"}, 0, name="зона_нормы"),
            T(x + 112, Y(28.5) + 26, [("26–30 баллов — норма", 700)], 17, fill=GREEN, name="норма")]
    cards.append(chart_card(x, y, w, h, "06_когнитивные_функции", [
        htitle(x + 36, y + 64, "УЛУЧШЕНИЕ\nКОГНИТИВНЫХ ФУНКЦИЙ", 36, lh=42),
        T(x + 36, y + 160, "ШКАЛА MoCA", 20, fill=GREY_T), group("норма", band), ch,
        badge(xs[3] - 20, Y(27.8) - 120, "+2 БАЛЛА", w=170, h=56, size=32),
        T(x + 36, y + h - 48, [("Брейнмакс® уменьшал выраженность\nкогнитивных нарушений", 700)], 19, lh=25),
        T(x + w - 36, y + h - 22, "p < 0,05", 19, fill=GREY_T, anchor="end")]))
    # 2 — ESS
    x = 714
    ch, xs, Y = line_chart(x + 100, y + 250, w - 150, 400, 6, 9, 0.5, [([8.9, 7.7, 7.0, 6.3], NAVY, True)],
                           ["До\nлечения", "Через\n30 дней", "Через\n60 дней", "Через\n90 дней"], "график_ESS", lab_size=16)
    cards.append(chart_card(x, y, w, h, "07_дневная_сонливость", [
        htitle(x + 36, y + 64, "УМЕНЬШЕНИЕ ДНЕВНОЙ СОНЛИВОСТИ\nДО ПОКАЗАТЕЛЕЙ НОРМЫ", 36, lh=42),
        T(x + 36, y + 160, "Баллы по шкале ESS", 20, fill=GREY_T), ch,
        badge(xs[2] + 40, y + 300, "−30%", w=150), T(x + w - 36, y + h - 45, "p < 0,05", 19, fill=GREY_T, anchor="end")]))
    # 3 — ШАС
    x = 1364
    ch, xs, Y = bar_pair(x + 110, y + 250, w - 170, 400, 0, 90, 10, [79.7, 61.8], ["До\nлечения", "После\nлечения"], "график_ШАС", bw=120)
    cards.append(chart_card(x, y, w, h, "08_усталость", [
        htitle(x + 36, y + 64, "СНИЖЕНИЕ\nУРОВНЯ УСТАЛОСТИ", 36, lh=42), T(x + 36, y + 160, "Баллы по шкале ШАС", 20, fill=GREY_T), ch]))
    btn = button(1584, 1196, 400, 64, "ДИЗАЙН ИССЛЕДОВАНИЯ", "кнопка → дизайн исследования (сл. 13)")
    return [background(), hd, lead] + cards + [btn, footer(SRC_EQ)]


def n13():
    hd, top = hdr(["ДИЗАЙН ИССЛЕДОВАНИЯ"])
    a = group("03_пациенты", [card(64, 190, 600, 250), FN.icon_circle(128, 262, 38, "ic_team.png"),
                              T(190, 250, [R("60 пациентов,", 800, ORANGE), R("\nс ДЭ II–III ст., разделённых на группы\nпо признаку наличия/отсутствия\nвестибуло-атактических расстройств", 500)], 22, lh=32)])
    b = group("04_оценка", [card(684, 190, 610, 250),
                            T(724, 250, [R("Всем пациентам проводилась оценка\nневрологического статуса, включая тест\nТевенара для определения постуральной\nустойчивости, и МРТ головного мозга", 500)], 22, lh=32)])
    g = [card(64, 470, 1230, 480)]
    for i, (n, age, txt) in enumerate([("40", "68,9", "с постуральными нарушениями"), ("20", "60,8", "без постуральных нарушений")]):
        gx = 104 + i * 600
        g.append(group(f"группа_{i + 1}", [rect(gx, 500, 540, 58, G_ORANGE, 29, name="плашка"),
                                            T(gx + 270, 540, [(f"{i + 1} ГРУППА", 600)], 32, fill=WHITE, anchor="middle", fam="HEAD"),
                                            T(gx, 650, [R("n = ", 600, NAVY, 40), R(n, 800, ORANGE, 64)], 40),
                                            T(gx + 220, 650, [R(f"ср. возраст — {age} лет", 700)], 24),
                                            T(gx, 715, [R(f"пациенты с когнитивными\nрасстройствами {txt}\n(по тесту Тевенара)", 500)], 22, lh=31)]))
    g.append(rect(694, 520, 2, 300, {"solid": GRID}, name="разделитель"))
    g.append(T(104, 905, [R("В 1 группе когнитивные и другие нарушения были более выражены", 700, ORANGE)], 22))
    grp = group("05_группы", g)
    dose = group("06_схема_приёма", [rect(64, 980, 1230, 200, G_PILL, 40, name="плашка", sh=SH_S),
                                     T(679, 1052, [R("Все пациенты получали Брейнмакс® по 1 капсуле 2 раза в сут.\nв дополнение к базовой терапии в течение 1,5 месяца;\nнаблюдение — 3 месяца", 700)],
                                       26, fill=WHITE, anchor="middle", lh=38)])
    mrt = group("07_МРТ", [card(1324, 190, 660, 990), img("f13_mrt.png", 1354, 230, w=600, lid="МРТ"),
                           T(1354, 630, [R("МРТ головного мозга (режим Т1)\nпациента 1-й группы, 72 года.\nСтрелкой указаны лакуны\nв области базальных ганглиев", 800)], 24, lh=34),
                           T(1354, 820, [R("Число лакун коррелировало\nс выраженностью постуральной\nнеустойчивости по ВАШ‑Н*\n(r = 0,507; p = 0,022)", 500)], 22, lh=32)])
    return [background(), hd, a, b, grp, dose, mrt, footer(SRC_EQ)]


TITLE_OBS = ["ПРОСПЕКТИВНОЕ НАБЛЮДАТЕЛЬНОЕ ИССЛЕДОВАНИЕ ЭФФЕКТИВНОСТИ И БЕЗОПАСНОСТИ",
             "ПРЕПАРАТА БРЕЙНМАКС® У ПАЦИЕНТОВ С ЦВЗ И ДКН"]


def n14():
    hd, top = hdr(TITLE_OBS, size=40, h_line=48)
    s1 = group("03_пациенты", [card(64, 236, 420, 260), T(104, 370, [("1668", 600)], 110, fill=ORANGE, fam="HEAD"),
                               T(104, 430, [("пациентов", 700)], 28)])
    comp = group("04_жалобы", [card(504, 236, 1480, 260), T(544, 300, [R("С жалобами на когнитивные нарушения", 800)], 30),
                               T(544, 350, [R("(снижение памяти, забывчивость, трудность концентрации внимания и сосредоточения, снижение умственной работоспособности, повышенную утомляемость при выполнении умственной и физической работы по сравнению с имеющимися ранее возможностями)", 500)],
                                 22, lh=32, w=1400)])
    s2 = group("05_врачи", [card(64, 516, 420, 300), T(104, 650, [("190", 600)], 110, fill=ORANGE, fam="HEAD"),
                            T(104, 708, [R("врачей РФ\n(неврологи, терапевты)", 700)], 26, lh=34)])
    ep = group("06_конечные_точки", [card(504, 516, 980, 300),
                                     T(544, 572, [("ПЕРВИЧНАЯ КОНЕЧНАЯ ТОЧКА", 600)], 28, fill=ORANGE, fam="HEAD"),
                                     T(544, 612, [R("1. Шкала MoCA (динамика среднего балла)", 700)], 22),
                                     T(544, 672, [("ВТОРИЧНЫЕ КОНЕЧНЫЕ ТОЧКИ", 600)], 28, fill=ORANGE, fam="HEAD"),
                                     T(544, 712, [R("2. Тест Шульте\n3. Тест Струпа\n4. Индекс удовлетворённости терапией", 700)], 22, lh=32)])
    dt = group("07_сроки", [card(1504, 516, 480, 300), FN.icon_circle(1744, 606, 46, "ic_clock.png"),
                            T(1744, 730, [R("январь 2026 – май 2026", 800)], 28, anchor="middle")])
    tl = [card(64, 846, 1920, 400)]
    for i, cx in enumerate([300, 1748]):
        tl += [ellipse(cx + 5, 1000 + 4, 62, 62, None, name="кант", stroke=ORANGE, sw=3),
               ellipse(cx, 1000, 62, 62, G_PILL, name="круг", sh=SH_S),
               T(cx, 1000 + 24, [(str(i + 1), 600)], 64, fill=WHITE, anchor="middle", fam="HEAD"),
               T(cx, 1120, [(f"ВИЗИТ {i + 1}", 600)], 34, anchor="middle", fam="HEAD")]
    tl += [svg("стрелка", f'<path d="M380,1000 H1660" stroke="{ORANGE}" stroke-width="6" fill="none" stroke-linecap="round"/>'
                         + F.arrow_head(1676, 1000, 1, 0, size=36)),
           T(1024, 960, [("2 КАПС УТРОМ – 4 НЕДЕЛИ", 600)], 44, anchor="middle", fam="HEAD"),
           T(1024, 1060, [R("электронную индивидуальную регистрационную карту", 600)], 24, fill=GREY_T, anchor="middle")]
    return [background(), hd, s1, comp, s2, ep, dt, group("08_схема_визитов", tl), footer(ABBR)]


def mean_chart(x, y, w, h, vmin, vmax, step, v1, v2, name, unit_note):
    ch, xs, Y = line_chart(x, y, w, h, vmin, vmax, step, [([v1, v2], NAVY, True)], ["Визит 1\n(n = 1668)", "Визит 2\n(n = 1668)"], name)
    return ch


def n15():
    hd, top = hdr(TITLE_OBS, size=40, h_line=48)
    out = [background(), hd]
    for k, (x, title, txt, vr, v, stat, cols, colors, legend_items) in enumerate([
        (64, "ТЕСТ MoCA", [R("Статистически значимое снижение выраженности КН (p<0,001).\nУ 40,5% — улучшение (2,5 балла по MoCA).", 500)],
         (15, 30, 5), (23.5, 26.1), "V Wilcoxon = 41000, p < 0,0001, n пар = 1668",
         [[(1291, 77), (377, 23)], [(625, 37), (1043, 63)]], [NAVY, LIGHT], [(NAVY, "Когнитивные нарушения"), (LIGHT, "Норма")]),
        (1034, "ТЕСТ ШУЛЬТЕ", [R("Статистически значимое снижение среднего времени реакции\n(повышение концентрации внимания) на 6 сек (p<0,001) у 46%.\nОбщая доля пациентов с нормальным уровнем концентрации\nна 2 визите составила 54%.", 500)],
         (30, 80, 10), (55.7, 49.3), "V Wilcoxon = 1260000, p < 0,0001, n пар = 1668",
         [[(678, 41), (339, 20), (651, 39)], [(420, 25), (352, 21), (896, 54)]], [NAVY, BLUE_M, LIGHT],
         [(NAVY, "Выраженное снижение внимания и темпа"), (BLUE_M, "Сниженная концентрация внимания"), (LIGHT, "Допустимая норма")])]):
        y, w = 236, 950
        mc = mean_chart(x + 110, y + 330, 320, 430, vr[0], vr[1], vr[2], v[0], v[1], "среднее", "")
        st = stack100(x + 560, y + 330, 330, 430, cols, colors, "доли_пациентов", ["Визит 1", "Визит 2"])
        out.append(group(f"0{3 + k}_{title}", [
            card(x, y, w, 1030), htitle(x + 40, y + 66, title, 44, fill=ORANGE),
            T(x + 40, y + 120, txt, 22, lh=31),
            T(x + 520, y + 300, [("Доля пациентов", 700)], 20, fill=GREY_T),
            mc, st, T(x + 40, y + 870, [(stat, 500)], 16, fill=GREY_T, name="статистика"),
            legend(x + 40, y + 925, legend_items, size=19, horizontal=False)]))
    out.append(footer(ABBR))
    return out


def n16():
    hd, top = hdr(TITLE_OBS, size=40, h_line=48)
    y = 236
    x, w = 64, 760
    left = group("03_тест_Струпа", [
        card(x, y, w, 1030), htitle(x + 40, y + 66, "ТЕСТ СТРУПА", 44, fill=ORANGE),
        mean_chart(x + 110, y + 150, 600, 400, 20, 45, 5, 33.2, 29.4, "среднее", ""),
        T(x + 40, y + 655, [("V Wilcoxon = 1210000, p < 0,0001, n пар = 1668", 500)], 16, fill=GREY_T, name="статистика"),
        T(x + 40, y + 720, [R("Статистически значимое повышение ингибиторного\nконтроля, т.е. способности подавлять\nавтоматический ответ, на 3,8 сек (p<0,001).\nПовышение селективного внимания и когнитивного\nконтроля, и отчасти — когнитивной гибкости\nу 21% пациентов.", 500)], 22, lh=32)])
    x, w = 844, 1140
    cols = ["#2B4C8C", BLUE_M, ORANGE, "#9AA6BC"]
    pies = []
    for k, (cx, ttl, parts) in enumerate([(x + 290, "Впечатление врача\nо переносимости терапии", [(86, "1 433"), (13, "220 (13%)"), (1, "15 (1%)")]),
                                          (x + 850, "Впечатление пациента\nо переносимости терапии", [(84, "1 393"), (15, "252 (15%)"), (1, "22 (1%)"), (0.06, "1 (0%)")])]):
        pp = [(p, cols[i], lab) for i, (p, lab) in enumerate(parts)]
        pies.append(group(f"круговая_{k + 1}", [T(cx, y + 70, [(ttl, 700)], 22, anchor="middle", lh=29, name="название"),
                                                pie(cx, y + 375, 185, pp, "диаграмма")]))
    lg = legend(x + 60, y + 620, [(cols[0], "Отличная"), (cols[1], "Хорошая"), (cols[2], "Удовлетворительная"), (cols[3], "Неудовлетворительная")], size=19, gap=34)
    res = [T(x + 60, y + 760, [("94,7%", 600)], 72, fill=ORANGE, fam="HEAD"),
           T(x + 300, y + 728, [R("врачей и пациентов оценивают\nэффективность как хорошую/отличную", 700)], 24, lh=32),
           T(x + 60, y + 900, [("95,1%", 600)], 72, fill=ORANGE, fam="HEAD"),
           T(x + 300, y + 852, [R("доля совпадающих результатов оценки терапии\n(взвешенный коэффициент Каппа Коэна 0,84,\np<0,0001)", 600)], 22, lh=30)]
    right = group("04_оценка_терапии", [card(x, y, w, 1030)] + pies + [lg] + res)
    return [background(), hd, left, right, footer(ABBR)]


def n17():
    hd, top = hdr(["ДЛЯ ПАЦИЕНТОВ С ХРОНИЧЕСКОЙ ИШЕМИЕЙ ГОЛОВНОГО МОЗГА", "ПРЕДУСМОТРЕНА STEP-ТЕРАПИЯ"])
    photo = group("03_фото_пациенты", [img("f_k19_card.png", 40, 236, w=800, lid="фото_пациенты")])
    pk = group("04_упаковки", [
        img("k25_упаковка_ампул_crop.png", 520, 720, h=470, lid="упаковка_ампул"),
        img("k25_ампула_crop.png", 470, 900, h=290, lid="ампула"),
        img("k25_упаковка_60_crop.png", 820, 860, h=330, lid="упаковка_капсулы"),
        img("k25_капсула.png", 1050, 1110, h=70, lid="капсула"),
        FN.pack_label(700, 620, 440, "10 ампул / 2,5 мл\n100 мг/мл + 100 мг/мл", "подпись_ампулы"),
        FN.pack_label(930, 760, 400, "60 капсул\n250 мг + 250 мг", "подпись_капсулы")])
    st = []
    for i, (yy, tag, l1, l2) in enumerate([(300, "1 ЭТАП\nИНЪЕКЦИОННАЯ ФОРМА", "БРЕЙНМАКС® В РАСТВОРЕ:", "ПО 2,5 МЛ В/В КАПЕЛЬНО ИЛИ В/М\nДВА РАЗА В СУТКИ В ТЕЧЕНИЕ 10 ДНЕЙ"),
                                           (740, "2 ЭТАП\nПЕРОРАЛЬНАЯ ФОРМА", "ПО 1 КАПСУЛЕ ДВА РАЗА В ДЕНЬ", "В ТЕЧЕНИЕ 30 ДНЕЙ")]):
        st.append(group(f"этап_{i + 1}", [
            rect(1187, yy + 85, 790, 250, None, 70, name="кант", stroke=ORANGE, sw=4),
            rect(1180, yy + 80, 790, 250, G_PILL, 70, name="плашка", sh=SH_S),
            rect(1620, yy, 330, 92, G_ORANGE, 14, name="ярлык", sh=SH_S),
            T(1785, yy + 38, [(tag, 800)], 22, fill=WHITE, anchor="middle", lh=30, name="ярлык_текст"),
            T(1575, yy + 180 + (0 if i == 0 else 10), [R(l1, 800)], 30, fill=WHITE, anchor="middle", name="текст_1"),
            T(1575, yy + 232 + (0 if i == 0 else 10), [R(l2, 600)], 28, fill=WHITE, anchor="middle", lh=38, name="текст_2")]))
    return [background(), hd, photo, pk, group("05_этапы", st), footer(INSTR)]


def pack_head(x, y, w, h):
    return [img("k25_упаковка_60_crop.png", x + w / 2 - 170, y + h / 2 - 50, h=100, lid="упаковка"),
            T(x + w / 2 + 40, y + h / 2 + 12, [("БРЕЙН", 800), ("МАКС®", 800)], 30, fill=WHITE, name="бренд")]


def chip(x, cy, s, w=150):
    return group("метка_" + s, [rect(x, cy - 20, w, 40, G_ORANGE, 20, name="плашка", sh=SH_S),
                                T(x + w / 2, cy + 7, [(s, 800)], 17, fill=WHITE, anchor="middle")])


def n19():
    hd, top = hdr(["КОНКУРЕНТЫ"])
    colw = [300, 490, 490, 490]
    x0, y0 = 214, 180
    rowh = [120, 110, 110, 66, 92, 66, 66, 66, 66, 66]
    E = "Этилметилгидроксипиридина\nсукцинат "
    rows = [[{"t": ""}, {"t": "", "extra": pack_head}, "МЕКСИДОЛ", "МЕКСИДОЛ ФОРТЕ"],
            ["Состав", E + "250 мг\nМельдоний 250 мг", E + "125 мг", E + "250 мг"],
            ["Отличие\nв эффекте", {"t": "Двухкомпонентный комплекс\nдля устранения КН и повышения\nвыносливости и работоспособности", "color": ORANGE, "wt": 700},
             {"t": "Однокомпонентный препарат", "span": 2}, None],
            ["Эффект", {"t": "3 мес. после приёма", "color": ORANGE, "wt": 700}, "Нет данных", "Нет данных"],
            ["Приём", {"t": "По 2 капсулы\n1 раз в день", "color": ORANGE, "wt": 800}, "По 1–2 таблетки (125–250 мг)\n3 раза в день", "По 1 таблетке (250 мг)\n3 раза в день"],
            ["Длительность\nлечения", {"t": "4 недели", "color": ORANGE, "wt": 800}, "6 недель", "6 недель"],
            ["Титрация дозы", {"t": "Не требуется", "color": ORANGE, "wt": 800}, "Требуется", "—"],
            ["Кол-во уп./курс", {"t": "1", "color": ORANGE, "wt": 800}, "6", "4"],
            ["Стоимость уп.³", {"t": "2000 ₽", "color": ORANGE, "wt": 800}, "500 ₽", "900 ₽"],
            ["Стоимость курса", {"t": "2000 ₽", "color": ORANGE, "wt": 800, "size": 24}, "3000 ₽", "3600 ₽"]]
    tb = table(x0, y0, colw, rowh, rows, "03_таблица", size=20)
    cy = lambda i: y0 + sum(rowh[:i]) + rowh[i] / 2
    chips = group("04_метки", [chip(56, cy(2), "ЭФФЕКТИВНО"), chip(56, cy(4), "УДОБНО"), chip(56, cy(9), "ВЫГОДНО")])
    by, bh = 1050, 210
    blocks = [(64, 340, "ОБЩЕЕ:", "Показаны при ХИМ"),
              (420, 1564, "ОТЛИЧИЯ:", "1. Эффективность: 2 компонента для устранения когнитивных нарушений, повышения выносливости\n    и работоспособности. Брейнмакс обеспечивает более выраженную защиту клеток мозга в условиях гипоксии\n2. Удобно принимать – 2 капсулы 1 раз в день\n3. Эффект последействия 3 мес. после приема")]
    bl = [group(f"блок_{i + 1}", [card(bx, by, bw, bh), htitle(bx + 30, by + 52, t, 30, fill=ORANGE),
                                  T(bx + 30, by + 96, [R(s, 600)], 20, lh=27)]) for i, (bx, bw, t, s) in enumerate(blocks)]
    return [background(), hd, tb, chips, group("05_выводы", bl), footer([])]


def n20():
    hd = logo_only()
    colw = [360, 520, 520, 520]
    rowh = [218, 110, 110, 134, 134, 152, 196]

    def ok(s, good):
        return {"t": [(s, 800)], "color": GREEN if good else RED, "size": 26,
                "extra": (lambda xx, yy, cw, h: [check_circle(xx + cw / 2 - 110, yy + h / 2, 24, good)])}

    rows = [[{"t": ""}, {"t": [("\nКапс. №60", 700)], "extra": lambda xx, yy, cw, h: [img("k25_упаковка_60_crop.png", xx + 30, yy + 35, h=120, lid="упаковка"),
                                                                                          T(xx + 300, yy + 85, [("БРЕЙН", 800), ("МАКС®", 800)], 30, fill=WHITE, anchor="middle", name="бренд")]},
             "Одномоментный приём:\nЭМГПС 125 мг (№50) +\nМельдоний 500 мг (№60)", "Одномоментный приём:\nЭМГПС форте 250 мг (№40)\n+ Мельдоний 500 мг (№60)"],
            ["Длительность\nкурса терапии", "4 недели", "6 недель", "6 недель"],
            ["Количество упаковок\nна курс", "1", "6+1", "4+1"],
            ["Стоимость\n1 упаковки", "2000 ₽", "ЭМГПС 500 ₽\nМельдоний 1900 ₽", "ЭМГПС 900 ₽\nМельдоний 1900 ₽"],
            ["Стоимость\nкурса терапии", ok("     2000 ₽", True), ok("     4900 ₽", False), ok("     5500 ₽", False)],
            ["Режим\nприёма", {"t": [("1 капс / 2 раза в день*", 800, None, None, GREEN)]},
             {"t": [("6 таб / 3 раза в день + 1 таб / 1 раз в день\n", 600), ("ИТОГО 7 таб / 3 раза в день**", 800, None, None, RED)]},
             {"t": [("3 таб / 3 раза в день + 1 таб / 1 раз в день\n", 600), ("ИТОГО 4 таб / 3 раза в день**", 800, None, None, RED)]}],
            ["Выводы", {"t": [("Выгодный курс приёма\nВысокий комплаенс", 800, None, None, GREEN)]},
             {"t": [("Выше стоимость терапии\nНизкий комплаенс\nНеобходима титрация дозы ЭМГПС", 800, None, None, RED)]},
             {"t": [("Выше стоимость терапии\nНизкий комплаенс", 800, None, None, RED)]}]]
    tb = table(64, 180, colw, rowh, rows, "03_таблица", size=21, align0="middle")
    return [background(), hd, tb, footer([])]


def n21():
    hd = logo_only()
    colw = [290, 570, 570]
    rowh = [161, 248, 186, 112, 149, 223]
    O = lambda s, wt=700: {"t": s, "color": ORANGE, "wt": wt}
    rows = [[{"t": ""}, {"t": "", "extra": pack_head}, "ЦИТОФЛАВИН"],
            ["Состав", "Этилметилгидроксипиридина\nсукцинат 250 мг\nМельдоний 250 мг", "Инозин 0,05 г\nНикотинамид 0,025 г\nРибофлавин\nЯнтарная кислота 0,3 г"],
            ["Отличие\nв эффекте", O("Двухкомпонентный комплекс\nдля устранения КН и повышения\nвыносливости и работоспособности"),
             "Нет данных, как отдельные\nкомпоненты соединены в комплекс\nдля совместного проникновения в клетку"],
            ["Эффект\nпоследействия", O("3 месяца после приёма"), "Нет данных"],
            ["Безопасность", O("Низкий риск\nаллергических реакций"), "В составе витамины, которые могут\nвызывать аллергические реакции"],
            ["Приём", O("По 2 капсулы\n1 раз в день (утром)", 800), "По 2 таблетки 2 раза в сутки\nза 30 мин до еды. Таблетка\nкишечнорастворимая, поэтому нельзя\nразжёвывать, делить, разламывать."]]
    tb = table(64, 180, colw, rowh, rows, "03_таблица", size=20)
    side = [card(1514, 180, 470, 1079), htitle(1554, 270, "ОБЩЕЕ:", 34, fill=ORANGE),
            T(1554, 325, [R("Показаны для лечения\nзаболеваний нервной системы", 600)], 24, lh=32),
            htitle(1554, 500, "РАЗЛИЧИЯ:", 34, fill=ORANGE), T(1554, 555, [R("У Брейнмакс", 800)], 24)]
    for i, s in enumerate(["Более выраженное действие\nв условиях гипоксии", "Эффект последействия\n(3 месяца после приёма)",
                           "Низкий риск аллергических\nреакций", "Более удобный приём"]):
        yy = 640 + i * 150
        side += [ellipse(1566, yy - 8, 9, 9, G_ORANGE, name="маркер"), T(1590, yy, [R(s, 600)], 24, lh=32)]
    return [background(), hd, tb, group("04_выводы", side), footer([])]


def n26():
    hd = logo_only()
    out = [background(), hd]
    for i, (ttl, pct, photo, txt) in enumerate([
        ("ЛЁГКИЕ КОГНИТИВНЫЕ РАССТРОЙСТВА", "69%", "f26_photo1.png",
         [R("людей с жалобами на лёгкие ", 500), R("расстройства памяти и внимания", 800), R(", в т. ч. связанные с учёбой или работой", 500)]),
        ("АСТЕНИЯ, СНИЖЕННАЯ РАБОТОСПОСОБНОСТЬ", "60%", "f26_photo2.png",
         [R("населения, в т.ч. молодого трудоспособного возраста страдают ", 500), R("астенией", 800)])]):
        x = 64 + i * 970
        out.append(group(f"0{3 + i}_карточка", [
            card(x, 200, 950, 1000),
            rect(x + 30, 230, 890, 120, G_PILL, 40, name="плашка", sh=SH_S),
            T(x + 475, 305, [(ttl, 600)], 44, fill=WHITE, anchor="middle", fam="HEAD"),
            ellipse(x + 270, 700, 232, 232, None, name="кант", stroke=ORANGE, sw=5),
            img(photo, x + 50, 480, w=440, lid="фото"),
            T(x + 530, 600, [("до", 600)], 44, name="до"),
            T(x + 600, 600, [(pct, 800)], 120, fill=ORANGE, name="цифра"),
            T(x + 530, 680, txt, 28, lh=40, w=390, name="текст")]))
    out.append(footer(["Захаров В.В., Искра Д.А., Янишевский С.Н. с соавт. Когнитивные нарушения и астения. Новые стратегии терапии (резолюция совета экспертов, 18 декабря 2023 г.).",
                       "Поведенческая неврология. 2024; 1: 52-56. Jessen F., Amariglio R.E., van Boxtel M. et al. A conceptual framework for research on subjective cognitive decline",
                       "in preclinical Alzheimer’s disease. Alzheimers Dement. 2014; 10 (6): 844–852."]))
    return out


def n27():
    hd, top = hdr(["БРЕЙНМАКС® ПОКАЗАЛ ВЫСОКУЮ ЭФФЕКТИВНОСТЬ ПРИ ДОДЕМЕНТНЫХ КОГНИТИВНЫХ",
                   "НАРУШЕНИЯХ И АСТЕНИИ У ПАЦИЕНТОВ МОЛОДОГО ВОЗРАСТА"], size=40, h_line=48)
    a = group("03_пациенты", [card(64, 226, 800, 170), FN.icon_circle(128, 311, 38, "ic_team.png"),
                              T(190, 282, [("наблюдательное открытое исследование", 600)], 20, fill=GREY_T),
                              T(190, 322, [R("30 пациентов (М/Ж),", 800)], 30),
                              T(190, 362, [R("средний возраст 34,2±7,4", 500)], 26)])
    b = group("04_схема", [rect(884, 226, 1100, 170, G_PILL, 34, name="плашка", sh=SH_S),
                           T(924, 290, [R("Брейнмакс® по 2 капсулы утром, 15 дней", 800)], 26, fill=WHITE),
                           T(924, 350, [R("Группа сравнения — ", 800), R("комплексное лечение (НПВП, немедикаментозные методы)", 500)], 24, fill=WHITE)])
    lg = legend(64, 450, [(G_BAR, "До лечения"), (G_BARO, "Через 15 дней применения препарата Брейнмакс®")], size=21)
    charts = []
    data = [("ОБЩАЯ ОЦЕНКА\nВЫРАЖЕННОСТИ АСТЕНИИ", 70, 10, 56.7, 38.5, (50, 63.5), (31, 46), "−33%"),
            ("ВЫРАЖЕННОСТЬ\nТРЕВОГИ", 12, 2, 7.2, 4.4, (3.4, 11), (2, 6.8), "−30%"),
            ("ДЕПРЕССИВНАЯ\nСИМПТОМАТИКА", 9, 1, 4.7, 2.7, (1.5, 7.9), (0.7, 4.7), "−38%"),
            ("СОНЛИВОСТЬ", 14, 2, 7.3, 3.7, (2.4, 12.2), (1, 6.5), "−50%")]
    for i, (ttl, vmax, step, v1, v2, e1, e2, bd) in enumerate(data):
        x, y, w, h = 64 + i * 485, 490, 465, 770
        ch, xs, Y = bar_pair(x + 90, y + 250, w - 130, 400, 0, vmax, step, [v1, v2], None, "график", bw=100,
                             values_inside=True, err=[e1, e2])
        charts.append(chart_card(x, y, w, h, f"0{5 + i}_график", [
            htitle(x + 30, y + 62, ttl, 32, lh=38), T(x + 30, y + 150, "Баллы по шкале ШАС", 18, fill=GREY_T), ch,
            badge(x + w - 110, y + 190, bd, w=150, h=58, size=34)]))
    return [background(), hd, a, b, lg] + charts + [footer(["Курушина О.В., Думцев В.В. Астения у молодых пациентов и возможности её коррекции. Журнал неврологии и психиатрии им. С.С. Корсакова.",
                                                            "2024;124(5):133–137. https://doi.org/10.17116/jnevro2024124051133"])]


def n28():
    hd, top = hdr(["КЛИНИЧЕСКОЕ УЛУЧШЕНИЕ ПОСЛЕ ТЕРАПИИ БРЕЙНМАКС® СОПРОВОЖДАЛОСЬ ОБЪЕКТИВНО",
                   "РЕГИСТРИРУЕМЫМИ ИЗМЕНЕНИЯМИ ФУНКЦИОНАЛЬНОЙ АКТИВНОСТИ МОЗГА,", "А ТАКЖЕ ПОДТВЕРЖДЕНО ТЕСТАМИ"], size=40, h_line=48)
    caps = ["После лечения некоторые области мозга\nактивировались меньше при выполнении\nодинакового задания. Это может\nсвидетельствовать о более экономном\nиспользовании мозгом своих ресурсов.",
            "Функциональная коннективность —\nулучшение", "Когнитивный резерв мозга —\nувеличение"]
    br = [card(64, 266, 1920, 650)]
    for i, (f, c) in enumerate(zip(["f28_b1.png", "f28_b2.png", "f28_b3.png"], caps)):
        x = 104 + i * 627
        br += [img(f, x, 296, w=586, h=382, lid=f"фМРТ_{i + 1}"),
               T(x + 293, 730, [R(c, 700 if i else 600)], 22 if i == 0 else 26, anchor="middle", lh=30 if i == 0 else 36)]
    cl = [card(64, 940, 1560, 320), rect(64, 940, 1560, 70, G_PILL, [34, 34, 0, 0], name="шапка"),
          T(104, 988, [("КЛИНИЧЕСКИЕ ИЗМЕНЕНИЯ", 600)], 34, fill=WHITE, fam="HEAD"),
          button(1380, 950, 220, 50, "ПОДРОБНЕЕ", "кнопка → подробнее")]
    for i, (k, v) in enumerate([("MFI-20:", " −20 vs −12"), ("MoCA:", " +2 vs +1"), ("FAS-10:", " −7 vs −4")]):
        x = 94 + i * 505
        cl += [rect(x, 1030, 485, 110, {"solid": SOFT_BLUE}, 22, name="плитка"),
               T(x + 30, 1076, [R(k, 800, ORANGE), R(v, 800)], 30), T(x + 30, 1116, [("(плацебо)", 500)], 22, fill=GREY_T)]
    cl.append(T(844, 1200, [R("Снижение выраженности астении и умеренное улучшение когнитивных функций", 800)], 24, anchor="middle"))
    nm = [card(1644, 940, 340, 320),
          rect(1664, 960, 300, 170, {"solid": "#EEF3FA"}, 18, name="место_под_фото_НМИЦ", stroke="#9AA6BC", sw=2),
          T(1814, 1052, [("фото НМИЦ неврологии", 600)], 18, fill=GREY_T, anchor="middle"),
          T(1664, 1172, [R("Исследование проведено\nв НМИЦ неврологии, г. Москва", 700)], 19, lh=26)]
    return [background(), hd, group("03_фМРТ", br), group("04_клинические_изменения", cl), group("05_НМИЦ", nm),
            footer(["Tanashyan M, Morozova S, Raskurazhev A, Kuznetsova P. A prospective randomized, double-blind placebo-controlled study to evaluate the effectiveness of neuroprotective therapy",
                    "using functional brain MRI in patients with post-covid chronic fatigue syndrome. Biomed Pharmacother. 2023 Dec;168:115723."])]


def sched_rows(x, y, label, rows, label_w=330, cols=(190, 300, 210), rh=130, chip_or=True, step=False, label_size=22):
    """блок схемы приёма: ячейка показания + строки (форма, схема, длительность)"""
    W = label_w + sum(cols)
    H = rh * len(rows)
    out = [rect(x, y, W, H, {"solid": WHITE, "o": 0.94}, 26, name="подложка", sh=SH_L),
           rect(x, y, label_w, H, G_PILL, [26, 0, 0, 26], name="показание")]
    nl = label.count("\n")
    ly = y + H / 2 - nl * 15 + 8
    if step:
        out.append(T(x + 24, y + 34, [("СТУПЕНЧАТАЯ ТЕРАПИЯ", 700)], 15, fill="#BFD8F0"))
    out.append(T(x + 24, ly, [(label, 800)], label_size, fill=WHITE, lh=30))
    cx = x + label_w
    for i, (form, scheme, dur, stage) in enumerate(rows):
        yy = y + i * rh
        out += [rect(cx + 4, yy + 6, cols[0] - 8, rh - 12, {"solid": SOFT_BLUE}, 14, name="форма"),
                T(cx + cols[0] / 2 + (18 if stage else 0), yy + rh / 2 + 8 - form.count("\n") * 13, [(form, 700)], 20, anchor="middle", lh=26),
                T(cx + cols[0] + cols[1] / 2, yy + rh / 2 + 8, [(scheme, 700)], 22, anchor="middle"),
                rect(cx + cols[0] + cols[1] + 4, yy + 6, cols[2] - 8, rh - 12, {"solid": SOFT_OR}, 14, name="длительность"),
                T(cx + cols[0] + cols[1] + cols[2] / 2, yy + rh / 2 + 9, [(dur, 800)], 26, fill=ORANGE, anchor="middle")]
        if stage:
            out += [rect(cx - 38, yy + rh / 2 - 17, 76, 34, G_ORANGE, 17, name="этап"),
                    T(cx, yy + rh / 2 + 6, [(stage, 800)], 15, fill=WHITE, anchor="middle")]
        if i:
            out.append(rect(cx + 10, yy, sum(cols) - 20, 1.5, {"solid": GRID}, name="разделитель"))
    if chip_or and not rows[0][3]:
        out += [rect(cx + cols[0] / 2 - 34, y + rh - 16, 68, 32, {"solid": WHITE}, 16, name="или", stroke=ORANGE, sw=2),
                T(cx + cols[0] / 2, y + rh + 6, [("или", 700)], 17, fill=ORANGE, anchor="middle")]
    return out


def n29():
    hd, top = hdr(["РЕЖИМ ДОЗИРОВАНИЯ ПРЕПАРАТА ПРИ ЛЁГКИХ КОГНИТИВНЫХ", "РАССТРОЙСТВАХ И СНИЖЕННОЙ РАБОТОСПОСОБНОСТИ"])
    ph = group("03_фото", [img("_k14_card.png", 40, 236, w=800, lid="фото_пациент"),
                           img("k25_упаковка_60_crop.png", 60, 820, h=360, lid="упаковка_капсулы"),
                           img("k25_капсула.png", 380, 1120, h=70, lid="капсула")])
    pl = group("04_показания", [F.pill(940, 250, 1040, 140, "показание_1", icon="ic_battery.png", rows=[[("ПРИ СНИЖЕННОЙ", False)], [("РАБОТОСПОСОБНОСТИ", True)]], size=30),
                                F.pill(940, 420, 1040, 140, "показание_2", icon="ic_bulb.png", rows=[[("ПРИ УМСТВЕННЫХ И ФИЗИЧЕСКИХ", False)], [("ПЕРЕГРУЗКАХ", True)]], size=30),
                                F.pill(940, 590, 1040, 140, "схема_из_ролика", icon="ic_capsules.png", rows=[[("ПО ", False), ("2", True), (" КАПСУЛЫ ", False), ("1", True), (" РАЗ В ДЕНЬ", False)], [("ОТ ", False), ("10-14", True), (" ДНЕЙ", False)]], size=30)])
    sc = group("05_схема_приёма¹,²", sched_rows(940, 790, "Сниженная\nработоспособность,\nастенические\nсостояния",
                                                [("капсулы", "По 1 капсуле – 2 р/д", "10–14 дней", None),
                                                 ("инъекции", "5 мл в/м 1 раз в сутки", "10–14 дней", None)],
                                                label_w=300, cols=(200, 330, 210), rh=200))
    return [background(), hd, ph, pl, sc, footer(INSTR)]


def n31():
    hd = group("02_заголовок", [rect(64, 40, 1640, 110, F.G_HEAD, name="плашка_заголовка"),
                                text(104, 110, [["СХЕМЫ ПРИМЕНЕНИЯ", 600], ["1,2", 600, 28, "sup"]], 50, fam="HEAD", ls=0.5, name="текст_заголовка"),
                                img("psd_logo.png", 1748, 58, w=250, lid="логотип_Промомед")])
    cols = (380, 560, 364)
    lw = 616
    xh = 64 + lw
    heads = group("03_шапка", [T(xh + cols[0] / 2, 205, [("Форма выпуска/\nспособ введения", 700)], 20, fill=GREY_T, anchor="middle", lh=26),
                               T(xh + cols[0] + cols[1] / 2, 218, [("Схема приёма", 700)], 20, fill=GREY_T, anchor="middle"),
                               T(xh + sum(cols[:2]) + cols[2] / 2, 218, [("Длительность", 700)], 20, fill=GREY_T, anchor="middle")])
    blocks = [("Когнитивные нарушения", [("капсулы", "По 1 капсуле – 2 р/д", "10–14 дней", None), ("инъекции", "2,5 мл в/м 1 раз в сутки", "14–30 дней", None)], False),
              ("Сниженная работоспособность,\nастенические состояния", [("капсулы", "По 1 капсуле – 2 р/д", "10–14 дней", None), ("инъекции", "5 мл в/м 1 раз в сутки", "10–14 дней", None)], False),
              ("Хронические нарушения\nмозгового кровообращения", [("внутривенно капельно\nили внутримышечно", "2,5 мл – 2 р/д", "10 дней", "I ЭТАП"), ("перорально", "По 1 капсуле – 2 р/д", "30 дней", "II ЭТАП")], True),
              ("Острые нарушения мозгового\nкровообращения (ишемический\nинсульт, транзиторная\nишемическая атака)", [("внутривенно\nкапельно", "5 мл – 1 р/д", "10 дней", "I ЭТАП"), ("внутримышечно", "5 мл – 2 р/д", "14 дней", "II ЭТАП")], True)]
    out = [background(), hd, heads]
    for i, (lab, rows, step) in enumerate(blocks):
        out.append(group(f"0{4 + i}_блок", sched_rows(64, 262 + i * 254, lab, rows, label_w=lw, cols=cols, rh=118, step=step)))
    out.append(footer(INSTR))
    return out


def n35():
    hd, top = hdr(["КАКИЕ СОЧЕТАНИЯ ЛП ТРЕБУЮТ ВНИМАНИЯ У ПОЖИЛОГО ПАЦИЕНТА", "ПРИ НАЗНАЧЕНИИ БРЕЙНМАКСА"])
    ph = group("03_фото", [card(64, 250, 620, 760), img("f35_photo.png", 84, 270, w=580, h=720, lid="фото")])
    rows = [("Нитраты\nи гипотензивные\nсредства", "Подъязычный нитроглицерин, α-адреноблокаторы и короткодействующий нифедипин могут повышать риск гипотензии и тахикардии."),
            ("Сердечные\nгликозиды", "Мельдоний может усиливать их действие. При оценке терапии учитывают препарат, дозу и клинический ответ."),
            ("Другие препараты\nмельдония", "ОХЛП исключает одновременное применение из-за возможного увеличения риска нежелательных реакций.")]
    rr = [card(714, 250, 1270, 760)]
    for i, (a, b) in enumerate(rows):
        y = 250 + i * 253
        if i:
            rr.append(rect(744, y, 1210, 2, {"solid": GRID}, name="разделитель"))
        rr += [ellipse(766, y + 126, 12, 12, G_ORANGE, name="маркер"),
               T(800, y + 126 - a.count("\n") * 18 + 10, [(a, 800)], 28, fill="#2B4C8C", lh=36),
               T(1140, y + 100, [R(b, 500)], 26, lh=38, w=810)]
    note = group("05_вывод", [rect(64, 1050, 1920, 180, {"solid": SOFT_BLUE}, 24, name="плашка"), rect(64, 1050, 14, 180, G_ORANGE, [24, 0, 0, 24], name="акцент"),
                             T(114, 1150, [R("Инструкция допускает сочетание с антиагрегантами, антикоагулянтами, диуретиками и пролонгированными нитратами.", 800)], 26)])
    return [background(), hd, ph, group("04_сочетания", rr), note, footer(["Брейнмакс®, капсулы. ОХЛП, 12.01.2026, ЛП-№(013143)-(РГ-RU)."])]


ROWS_37 = [("Количество больных", "40", "20"), ("Средний возраст, годы", "68,9 [65,6; 73,3]*", "60,8 [56,9; 65,2]"),
           ("Пол, n (%)", "", ""), ("   мужской", "8 (20)", "9 (45)"), ("   женский", "32 (80)", "11 (55)"),
           ("Индекс массы тела, кг/м²", "24,6 [22,2–26,8]", "23,5 [21,4–26,6]"), ("Курение в настоящем\nили прошлом, n (%)", "12 (30)", "4 (20)"),
           ("Коморбидная патология, n (%)", "", ""), ("   Артериальная гипертония", "40 (100)", "20 (100)"),
           ("   Гиперхолестеринемия", "28 (70)", "10 (50)"), ("   Дорсопатия", "26 (65)", "12 (60)"), ("   ИБС", "12 (30)", "4 (20)")]


def n37():
    hd, top = hdr(["ПРИМЕНЕНИЕ БРЕЙНМАКС® НЕ СОПРОВОЖДАЛОСЬ РАЗВИТИЕМ НЕЖЕЛАТЕЛЬНЫХ ЯВЛЕНИЙ,",
                   "КОТОРЫЕ БЫ СТАЛИ ПРИЧИНОЙ ОТКАЗА ОТ ЛЕЧЕНИЯ"], size=40, h_line=48)
    rows = [["Параметр", "1-я группа", "2-я группа"]] + [[a, b, c] for a, b, c in ROWS_37] + \
           [["Наличие синдрома гиперрефлекторного\nмочевого пузыря, n (%)", "14 (35)*", "1 (5)"]]
    rowh = [62] + [74 if "\n" in r[0] else 62 for r in rows[1:]]
    x0, y0 = 64, 226
    tb = table(x0, y0, [520, 290, 290], rowh, rows, "03_таблица", size=20)
    yA = y0 + sum(rowh[:8])
    fr = svg("рамка_коморбидность", f'<rect x="{x0 - 8}" y="{yA:.1f}" width="1116" height="{sum(rowh[8:12]):.1f}" rx="18" fill="none" stroke="{ORANGE}" stroke-width="4" stroke-dasharray="14 10"/>')
    cats = ["АГ", "гиперхолестеринемия", "ИБС", "дорсопатия"]
    ch = group("04_коморбидность", [card(1194, 226, 790, 1040), htitle(1589, 290, "РАЗРЕЗ ПО КОМОРБИДНОЙ ПАТОЛОГИИ", 32, anchor="middle"),
                                    T(1234, 350, [("1 группа", 800)], 22, fill="#2B4C8C"),
                                    hbars(1234, 370, 700, 340, 100, 20, cats, [100, 70, 30, 65], "1_группа", fill={"lin": [[0, "#BFE3F5", 1], [1, "#2B4C8C", 1]]}),
                                    T(1234, 800, [("2 группа", 800)], 22, fill=ORANGE),
                                    hbars(1234, 820, 700, 340, 100, 20, cats, [100, 50, 20, 60], "2_группа", fill={"lin": [[0, "#F8C9A8", 1], [1, ORANGE, 1]]})])
    return [background(), hd, tb, fr, ch, footer(["*р≤0,05 между группами."] + SRC_EQ)]


def n38():
    hd, top = hdr(["БРЕЙНМАКС®: ДОКАЗАННАЯ БЕЗОПАСНОСТЬ У ПОЖИЛЫХ ПРИ ХИГМ"])
    a = group("03_пациенты", [card(64, 190, 900, 160), FN.icon_circle(128, 270, 38, "ic_team.png"),
                              T(190, 250, [("открытое наблюдательное исследование", 600)], 20, fill=GREY_T),
                              T(190, 296, [R("60 пациентов ", 800, ORANGE), R("с ДЭ 2–3 ст.", 800)], 30)])
    d = group("04_схема_приёма", [rect(984, 190, 1000, 160, G_PILL, 34, name="плашка", sh=SH_S),
                                  T(1024, 258, [R("Все пациенты получали Брейнмакс® капсулы, внутрь\nпо 1 капсуле 2 раза в сутки – 1,5 мес.", 700)], 26, fill=WHITE, lh=38)])
    R38 = [("Количество больных, n", "40", "20"), ("Средний возраст, годы", "68,9 [65,6; 73,3]*", "60,8 [56,9; 65,2]"),
           ("Пол, n (%)", "", ""), ("   мужской", "8 (20)", "9 (45)"), ("   женский", "32 (80)", "11 (55)"),
           ("Индекс массы тела, кг/м²", "24,6 [22,2–26,8]", "23,5 [21,4–26,6]"), ("Курение в настоящее время\nили в прошлом, n (%)", "12 (30)", "4 (20)"),
           ("Коморбидная патология, n (%)", "", ""), ("   артериальная гипертония", "40 (100)", "20 (100)"),
           ("   гиперхолестеринемия", "28 (70)", "10 (50)"), ("   дорсопатия", "26 (65)", "12 (60)"), ("   ИБС", "12 (30)", "4 (20)")]
    rows = [["Параметр", "1-я группа", "2-я группа"]] + [[a_, b_, c_] for a_, b_, c_ in R38]
    rowh = [58] + [70 if "\n" in r[0] else 58 for r in rows[1:]]
    x0, y0 = 64, 430
    tb = table(x0, y0, [500, 300, 300], rowh, rows, "06_таблица", size=19)
    yAge = y0 + sum(rowh[:2])
    yC = y0 + sum(rowh[:8])
    frames = svg("рамки", f'<rect x="{x0 - 6}" y="{yAge:.1f}" width="1112" height="{rowh[2]}" rx="14" fill="none" stroke="{ORANGE}" stroke-width="4"/>'
                          f'<rect x="{x0 - 6}" y="{yC:.1f}" width="1112" height="{sum(rowh[8:13]):.1f}" rx="14" fill="none" stroke="{ORANGE}" stroke-width="4"/>')
    ttl = T(64, 410, [("ОБЩЕКЛИНИЧЕСКИЕ ХАРАКТЕРИСТИКИ ПАЦИЕНТОВ", 600)], 30, fam="HEAD", name="название_таблицы")
    concl = group("07_вывод", [card(1194, 430, 790, 600),
                               ellipse(1264, 520, 40, 40, None, name="кант", stroke=ORANGE, sw=5),
                               T(1264, 540, [("!", 600)], 56, fill=ORANGE, anchor="middle", fam="HEAD"),
                               T(1234, 620, [R("Применение препарата Брейнмакс® ", 500), R("не сопровождалось развитием каких-либо нежелательных явлений, которые бы стали причиной отказа от лечения", 800),
                                             R(", что свидетельствует о благоприятном профиле безопасности препарата.", 500)], 30, lh=44, w=710)])
    return [background(), hd, a, d, ttl, tb, frames, concl, footer(["*р≤0,05 между группами."] + SRC_EQ)]


# ------------------------------------------------------------------ ТЕРАПЕВТЫ
def t07():
    hd = logo_only()
    items = ["Повышенная утомляемость,\nв том числе с утра", "Низкая переносимость умственной\nи физической нагрузки",
             "Эмоциональная лабильность", "Перенесённое инфекционное\nзаболевание в анамнезе"]
    left = [card(64, 200, 1100, 1060)]
    for i, s in enumerate(items):
        y = 320 + i * 175
        left += [ellipse(150, y, 42, 42, G_ORANGE, name="галочка_круг", sh=SH_S),
                 svg("галочка", f'<path d="M130,{y} L146,{y + 16} L172,{y - 14}" stroke="#FFFFFF" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'),
                 T(230, y + 12 - s.count("\n") * 21, [R(s, 600)], 32, lh=42)]
    left += [rect(114, 1050, 1000, 160, {"solid": WHITE}, 40, name="рамка", stroke=RED, sw=3),
             T(164, 1118, [R("Симптомы не исчезают после отдыха:\nмогут усложнять диагностику других заболеваний", 600)], 28, lh=40)]
    right = [rect(1194, 200, 790, 360, G_ORANGE, 60, name="плашка", sh=SH_S),
             T(1589, 285, [R("Важно уделить внимание подбору\n", 500), R("эффективной и быстрой\nфармакопротекции", 800), R(", чтобы вернуть\nтрудоспособность и снизить риск\nхронизации", 500)],
               30, fill=WHITE, anchor="middle", lh=42),
             img("ft07_photo.png", 1289, 600, w=600, lid="фото_пациентка")]
    return [background(), hd, group("03_симптомы", left), group("04_вывод", right), footer([])]


def t08():
    hd, top = hdr(["БРЕЙНМАКС® В ТЕРАПИИ ПОСТИНФЕКЦИОННОЙ АСТЕНИИ"])
    lead = group("03_исследование", [rect(64, 190, 12, 130, G_ORANGE, 6, name="акцент"),
                                     T(104, 220, [R("Многоцентровое рандомизированное двойное слепое плацебо-контролируемое исследование последовательной терапии препаратами БРЕЙНМАКС® для лечения пациентов с астенией после перенесённой новой коронавирусной инфекции (COVID-19)", 600)],
                                       26, lh=38, w=1860)])
    cen = T(1024, 400, [R("Центры проведения: ", 800, ORANGE), R("6 центров по всей России", 800)], 38, anchor="middle", name="центры")
    gr = []
    for i, (x, w, ttl, body) in enumerate([(64, 1000, "БРЕЙНМАКС®", "10 дней — по 5 мл в/м 1 раз в день\nДалее 30 дней — по 2 капсулы 2 раза в день"),
                                          (1084, 900, "ПЛАЦЕБО", "")]):
        gr.append(group(f"группа_{i + 1}", [
            card(x, 450, w, 300),
            ellipse(x + 10, 460, 46, 46, G_PILL, name="номер_круг", sh=SH_S),
            T(x + 10, 480, [(str(i + 1), 600)], 52, fill=WHITE, anchor="middle", fam="HEAD"),
            T(x + 80, 520, [(f"Группа {i + 1}", 600)], 26, fill=GREY_T),
            T(x + 150, 660, [("80", 600)], 140, fill=ORANGE, anchor="middle", fam="HEAD"),
            T(x + 150, 710, [("участников", 600)], 24, anchor="middle"),
            rect(x + 290, 560, 3, 160, {"solid": ORANGE}, name="разделитель"),
            T(x + 330, 620, [(ttl, 600)], 52, fill=NAVY if i == 0 else GREY_T, fam="HEAD"),
            T(x + 330, 680, [R(body, 600)], 22, lh=32)]))
    ev = group("05_оценка", [rect(64, 800, 1560, 420, G_ORANGE, 40, name="плашка", sh=SH_S),
                             T(114, 880, [("ОЦЕНКА:", 600)], 44, fill=WHITE, fam="HEAD"),
                             T(114, 940, [R("шкала астении MFI-20, MoCA, ВАШ, шкала Бека,\nшкала FAS-10, опросник DHI, опросник PSQI,\nвегетативный индекс Кердо", 600)], 26, fill=WHITE, lh=38),
                             T(860, 880, [("ОЦЕНКА ТЕРАПИИ:", 600)], 44, fill=WHITE, fam="HEAD"),
                             T(860, 940, [R("5-й день, 11-й день, 27-й день, 41-й день\n(окончание терапии), 55-й день —\nоценка последействия", 600)], 26, fill=WHITE, lh=38)])
    jr = group("06_журнал", [img("ft08_journal.png", 1664, 770, w=320, lid="журнал «Терапевтический архив»")])
    return [background(), hd, lead, cen, group("04_группы", gr), ev, jr, footer([])]


def two_col(hd, texts, charts, notes=()):
    out = [background(), hd]
    for i, (txt, ch) in enumerate(zip(texts, charts)):
        x = 64 + i * 970
        out.append(group(f"0{3 + i}_колонка", [T(x + 10, 250, txt, 24, lh=34, w=920, name="текст")] + ch(x)))
    out.append(footer(list(notes)))
    return out


def t09():
    hd, top = hdr(["БРЕЙНМАКС® СПОСОБСТВУЕТ ВОССТАНОВЛЕНИЮ ФИЗИЧЕСКОЙ АКТИВНОСТИ"], size=46)
    t1 = [R("Более чем ", 500), R("в 6 раз", 800, ORANGE), R(" снижение симптомов астении у пациентов из группы ", 500), R("Брейнмакс® уже через 10 дней терапии.", 800),
          R("\nК концу терапии (41-й день) ", 500), R("4-кратное превосходство", 800, ORANGE), R(" в группе Брейнмакс®", 500)]
    t2 = [R("Более выраженное уменьшение усталости в группе ", 500), R("Брейнмакс®", 800), R(" (снижение балла по FAS-10 на −9 [−13,5; −4] по сравнению с −4 [−7; 0] в группе плацебо, p<0,001)", 500)]

    def c1(x):
        y = 480
        out = [card(x, y, 950, 780)]
        X = lambda v: x + 230 + v / 70 * 640
        grid = " ".join(f"M{X(v):.1f},{y + 60} V{y + 520}" for v in range(0, 71, 10))
        out += [svg("сетка", f'<path d="{grid}" stroke="{GRID}" stroke-width="2" fill="none"/>')]
        out += [T(X(v), y + 556, [(str(v), 500)], 17, fill=GREY_T, anchor="middle", name="метка") for v in range(0, 71, 10)]
        for k, (lab, a, b, bd) in enumerate([("Брейнмакс®", 60, 48, "−12 БАЛЛОВ"), ("Плацебо", 60, 57.7, "−2,3 БАЛЛА")]):
            cy = y + 150 + k * 220
            out.append(group(f"группа_{k + 1}", [
                T(x + 210, cy + 30, [(lab, 800)], 22, fill=ORANGE if k == 0 else GREY_T, anchor="end"),
                rect(X(0), cy - 20, X(a) - X(0), 46, G_PILL, [0, 23, 23, 0], name="до"),
                rect(X(0), cy + 34, X(b) - X(0), 46, G_ORANGE, [0, 23, 23, 0], name="после"),
                badge(X(30), cy - 2, bd, w=210, h=58, fill={"solid": WHITE}, color=NAVY, size=30)]))
        out += [T(x + 910, y + 290, [("p<0,001", 600)], 19, fill=GREY_T, anchor="end"),
                legend(x + 120, y + 620, [(G_PILL, "До лечения"), (G_ORANGE, "Через 10 дней терапии")]),
                caption_pill(x + 475, y + 690, "Динамика выраженности астении по шкале MFI-20, баллы", 760)]
        return out

    def c2(x):
        y = 480
        ch, xs, Y = bar_pair(x + 160, y + 80, 520, 460, 0, 35, 5, [29, 20], None, "график", bw=150, group_label="Брейнмакс®", show_vals=True)
        return [card(x, y, 950, 780), ch, badge(xs[1], Y(20) + 60, "−31%", w=150, fill={"solid": WHITE}, color=NAVY),
                T(x + 910, y + 300, [("p<0,001", 600)], 19, fill=GREY_T, anchor="end"),
                legend(x + 120, y + 620, [(G_BAR, "До лечения"), (G_BARO, "После 6 недель терапии")]),
                caption_pill(x + 475, y + 690, "Динамика выраженности усталости по шкале FAS-10", 700)]
    return two_col(hd, [t1, t2], [c1, c2])


def t10():
    hd, top = hdr(["БРЕЙНМАКС® СПОСОБСТВУЕТ НОРМАЛИЗАЦИИ ЭМОЦИОНАЛЬНО-ВОЛЕВОЙ", "СФЕРЫ И КАЧЕСТВУ СНА"])
    t1 = [R("Значимое уменьшение уровня тревоги по шкале Бека (p<0,001). При этом основная амплитуда изменений происходила за период инъекционного курса препарата (т.е. с 1 по 10-й день).\n", 500),
          R("На фоне последовательной терапии в группе ", 500), R("Брейнмакс®", 800), R(" продемонстрировано ", 500), R("уменьшение тревожности на 67%", 800, ORANGE), R(" по сравнению с 20% в группе плацебо", 500)]
    t2 = [R("Значимое снижение индекса PSQI в группе ", 500), R("Брейнмакс®", 800), R(": на −2,5 [−4; −1] балла (на 40% от исходного уровня) по сравнению с отсутствием такового в группе плацебо (0 [−3; 0], p<0,001)", 500)]

    def c1(x):
        y = 560
        ch, xs, Y = line_chart(x + 110, y + 70, 780, 420, 4, 12, 2, [([10.5, 8.3, 7.5], NAVY, True), ([11.5, 6.4, 4.9], ORANGE, False)],
                               ["До лечения", "Через 10 дней", "После лечения"], "график", dot_values=False)
        return [card(x, y, 950, 700), ch, badge(xs[1], Y(6.4) + 30, "−45%", w=150, fill={"solid": WHITE}, color=NAVY),
                badge(xs[2] - 40, Y(4.9) - 90, "−67%", w=150, fill={"solid": WHITE}, color=NAVY),
                legend(x + 200, y + 590, [(NAVY, "Плацебо"), (ORANGE, "Брейнмакс®")]),
                caption_pill(x + 475, y + 620, "Динамика оценки тревоги по шкале Бека", 560)]

    def c2(x):
        y = 560
        ch, xs, Y = bar_pair(x + 160, y + 70, 520, 420, 0, 8, 2, [7.1, 4.3], None, "график", bw=150, group_label="Брейнмакс®", show_vals=False)
        return [card(x, y, 950, 700), ch, badge(xs[1], Y(4.3) + 40, "−40%", w=150, fill={"solid": WHITE}, color=NAVY),
                T(x + 910, y + 280, [("p<0,001", 600)], 19, fill=GREY_T, anchor="end"),
                legend(x + 110, y + 590, [(G_BAR, "До лечения"), (G_BARO, "После окончания курса лечения")]),
                caption_pill(x + 475, y + 620, "Динамика оценки качества сна по индексу PSQI", 640)]
    return two_col(hd, [t1, t2], [c1, c2])


def t11():
    hd, top = hdr(["БРЕЙНМАКС® УМЕНЬШАЕТ ВЫРАЖЕННОСТЬ ГОЛОВНОЙ БОЛИ", "И ГОЛОВОКРУЖЕНИЯ"])
    t1 = [R("Уже через 10 дней терапии парентеральной формой препарата ", 500), R("Брейнмакс® в 2 раза", 800, ORANGE),
          R(" больше пациентов избавились от головной боли, чем в группе плацебо", 500)]
    t2 = [R("Снижение выраженности головокружения: динамика оценки по шкале DHI −6 [−12; 0] vs. −2 [−6; 0] в группе плацебо, p = 0,001", 500)]

    def c1(x):
        y = 480
        ch, xs, Y = bar_pair(x + 160, y + 80, 520, 460, 0, 3, 0.5, [2.8, 1.6], None, "график", bw=150, group_label="Брейнмакс®", show_vals=False)
        return [card(x, y, 950, 780), ch, badge(xs[1], Y(1.6) + 50, "−43%", w=150, fill={"solid": WHITE}, color=NAVY),
                legend(x + 150, y + 650, [(G_BAR, "До лечения"), (G_BARO, "Через 10 дней терапии")]),
                caption_pill(x + 475, y + 700, "Динамика выраженности головной боли по ВАШ", 640)]

    def c2(x):
        y = 480
        ch, xs, Y = line_chart(x + 110, y + 80, 780, 460, 0, 30, 5, [([25.8, 25], NAVY, True), ([25.8, 14], ORANGE, False)],
                               ["До лечения", "Через 10 дней терапии"], "график", dot_values=False)
        return [card(x, y, 950, 780), ch,
                legend(x + 280, y + 650, [(NAVY, "Плацебо"), (ORANGE, "Брейнмакс®")]),
                caption_pill(x + 475, y + 700, "Динамика выраженности головной боли по ВАШ", 640)]
    return two_col(hd, [t1, t2], [c1, c2])


SLIDES = {
    "n10": ("10 Клинические рекомендации", n10), "n11": ("11 Когнитивные функции и астения при ХИМ", n11),
    "n13": ("13 Дизайн исследования ЭКВИЛИБРИСТ", n13), "n14": ("14 Наблюдательное исследование: дизайн", n14),
    "n15": ("15 Наблюдательное исследование: MoCA, Шульте", n15), "n16": ("16 Наблюдательное исследование: Струп, оценка", n16),
    "n17": ("17 Step-терапия", n17), "n19": ("19 Конкуренты: Мексидол", n19), "n20": ("20 Конкуренты: ЭМГПС + мельдоний", n20),
    "n21": ("21 Конкуренты: Цитофлавин", n21), "n26": ("26 Лёгкие КН и астения", n26), "n27": ("27 Эффективность у молодых", n27),
    "n28": ("28 фМРТ, НМИЦ неврологии", n28), "n29": ("29 Сниженная работоспособность: режим", n29),
    "n31": ("31 Режим дозирования: схемы", n31), "n35": ("35 Сочетания ЛП у пожилых", n35),
    "n37": ("37 Нет НЯ, приведших к отмене", n37), "n38": ("38 Безопасность у пожилых при ХИГМ", n38),
    "t07": ("07 Симптомы постинфекционной астении", t07), "t08": ("08 Постинфекционная астения: исследование", t08),
    "t09": ("09 Восстановление физической активности", t09), "t10": ("10 Эмоционально-волевая сфера и сон", t10),
    "t11": ("11 Головная боль и головокружение", t11),
}

if __name__ == "__main__":
    out = f"{PRJ}/design/figma/spec_full"
    os.makedirs(out, exist_ok=True)
    keys = sys.argv[1:] or list(SLIDES)
    for k in SLIDES:
        title, fn = SLIDES[k]
        spec = {"key": k, "title": title, "w": 2048, "h": 1536, "children": fn()}
        s = json.dumps(spec, ensure_ascii=False, separators=(",", ":"))
        open(f"{out}/{k}.json", "w", encoding="utf8").write(s)
        print(k, len(s))
