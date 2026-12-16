"""Слайд-сет «Брейнмакс_слайд-сет_неврологи»: описание слайдов для сборки в Figma.

Использует помощники scripts/figma_spec.py (тот же формат JSON → scripts/figma_runtime.js).
Картинки: design/showcase/layers (общие) + design/neuro/layers (из PSD ролика и ТЗ).
Запуск: python -I scripts/figma_neuro.py design/figma/spec_neuro
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.dirname(HERE)
sys.argv = [sys.argv[0], f"{PRJ}/design/showcase"] + sys.argv[1:]
sys.path.insert(0, HERE)
import figma_spec as F  # noqa: E402
from figma_spec import (W, H, NAVY, BLUE_D, BLUE_L, ORANGE, GREY_T, G_PILL, G_ORANGE, G_GLOW, G_GLOWO, SH_L, SH_S,  # noqa: E402
                        img, rect, ellipse, text, lines, svg, group, background, header, footer, pill, psd_group)

F.DIRS.append(f"{PRJ}/design/neuro/layers")
WHITE_CARD = {"solid": "#FFFFFF", "o": 0.86}
HEAD_MECH = [[("БРЕЙНМАКС® — ЗАПАТЕНТОВАННЫЙ НЕЙРОМЕТАБОЛИЧЕСКИЙ", True)],
             [("КОМПЛЕКС И АНТИОКСИДАНТ ", True), ("ДЛЯ УЛУЧШЕНИЯ КОГНИТИВНЫХ", False)],
             [("ФУНКЦИЙ И РАБОТОСПОСОБНОСТИ", False)]]


def card(x, y, w, h, name="карточка", fill=WHITE_CARD, r=34):
    return rect(x, y, w, h, fill, r, name=name, stroke="#FFFFFF", sw=3, sh=SH_L)


def icon_circle(cx, cy, r, icon, name="значок"):
    """Синий кружок с белой иконкой и оранжевым кантом — как в буллитах ролика."""
    return group(name, [ellipse(cx + 4, cy + 3, r, r, None, name="кант", stroke=ORANGE, sw=3),
                        ellipse(cx, cy, r, r, G_PILL, name="круг", sh=SH_S),
                        img(icon, cx - r * 0.58, cy - r * 0.58, h=r * 1.16, lid="иконка")])


# ---------- общая обложка блока ----------

def cover(label, title_rows, visual):
    size = min(128, int(900 / (0.5 * max(len(r) for r in title_rows))))
    lh = round(size * 1.07)
    b = [background(),
         group("02_логотип", [img("psd_logo.png", 1748, 58, w=250, lid="логотип_Промомед")]),
         group("03_название_блока", [
             text(120, 560, [(label, 800)], 28, fill=ORANGE, ls=4, name="надзаголовок"),
             rect(120, 584, 140, 7, {"solid": ORANGE}, 3.5, name="черта"),
             text(116, 640 + size * 0.92, [(("\n" if i else "") + r, 600) for i, r in enumerate(title_rows)], size, fam="HEAD",
                  ls=1, lh=lh if len(title_rows) > 1 else None, name="название")])]
    b.append(group("04_визуал", visual))
    b.append(footer([]))
    return b


def visual_molecule():
    return [ellipse(1500, 720, 440, 420, G_GLOW, name="свечение"),
            img("e5_hub_platform.png", 1110, 720, w=780, lid="платформа"),
            ellipse(1500, 600, 300, 290, G_GLOWO, name="свечение_оранжевое"),
            img("e1_molecule_complex.png", 1240, 330, w=520, lid="комплекс_молекул_3D")]


def slide_03():
    return cover("БРЕЙНМАКС®", ["УНИКАЛЬНОСТЬ", "МОЛЕКУЛЫ"], visual_molecule())


# ---------- 04: эффекты + формы выпуска ----------

def slide_04():
    b = [background(), header(HEAD_MECH, h_line=56, size=50, width=1560)]
    items = [("ic_battery.png", [("Снижение симптомов усталости и дневной\nсонливости с ", 600), ("10–15 дня терапии", 800)]),
             ("ic_bulb.png", [("Повышение когнитивных возможностей при\nлёгких и умеренных нарушениях ", 600),
                              ("через 1 месяц\nв условиях ишемии и гипоксии", 800)]),
             ("ic_shield.png", [("Снижение тревожности\nи эмоциональной лабильности", 600)])]
    cards = []
    for i, (ic, runs) in enumerate(items):
        y = 330 + i * 285
        nlines = "".join(r[0] for r in runs).count("\n") + 1
        cards.append(group(f"эффект_{i + 1}", [
            card(64, y, 1060, 210),
            rect(104, y, 200, 10, {"solid": ORANGE}, 5, name="язычок"),
            icon_circle(170, y + 105, 58, ic),
            text(270, y + 105 - (nlines - 1) * 19 + 11, runs, 30, lh=38 if nlines > 1 else None, name="текст")]))
    b.append(group("03_эффекты", cards))

    # упаковки на подиумах из кадра 25 ролика (отражения обрезаны)
    s = 0.62
    caps = psd_group("k25_", [("подиум_2", (50, 820, 745, 1029), "подиум"), ("упаковка_60_crop", (138, 525, 634, 1035), "упаковка_капсулы"),
                              ("капсула", (111, 811, 290, 915), "капсула")], (50, 379), 1150, 597, s, "капсулы")
    amps = psd_group("k25_", [("подиум", (1179, 820, 1874, 1029), "подиум"), ("упаковка_ампул_crop", (1301, 379, 1766, 1035), "упаковка_ампулы"),
                              ("ампула_crop", (1279, 614, 1340, 1035), "ампула")], (1179, 379), 1560, 597, s, "ампулы")
    b.append(group("04_формы_выпуска", [
        ellipse(1560, 860, 520, 380, G_GLOW, name="свечение"), caps, amps,
        text(1366, 1090, [("КАПСУЛЫ", 800), ("\n40 и 60 капсул", 600)], 28, anchor="middle", lh=38, name="подпись_капсулы"),
        text(1776, 1090, [("АМПУЛЫ", 800), ("\n2,5 мл и 5 мл", 600)], 28, anchor="middle", lh=38, name="подпись_ампулы")]))
    b.append(footer([]))
    return b


# ---------- 05: GMP, патент, две молекулы, видео ----------

def mol_card(x, y, w, h, lid, title, sub, formula, fw):
    out = [card(x, y, w, h), rect(x + 40, y, 230, 10, {"solid": ORANGE}, 5, name="язычок"),
           text(x + 36, y + 58, [(title, 600)], 30, fam="HEAD", fill=ORANGE, ls=0.5, name="название")]
    if sub:
        out.append(text(x + w - 36, y + 58, [(sub, 600)], 22, fill=GREY_T, anchor="end", name="пояснение"))
    out.append(img(formula, x + (w - fw) / 2, y + 82, w=fw, lid="формула"))
    return group(lid, out)


def slide_05():
    b = [background(), header([[("БРЕЙНМАКС® — ЗАПАТЕНТОВАННЫЙ НЕЙРОМЕТАБОЛИЧЕСКИЙ", True)],
                               [("КОМПЛЕКС И АНТИОКСИДАНТ", True)]], h_line=64, size=56, width=1560)]
    # документы
    b.append(group("03_GMP", [
        card(64, 270, 520, 380), rect(104, 270, 200, 10, {"solid": ORANGE}, 5, name="язычок"),
        img("tz_gmp_certificate.png", 100, 310, h=300, lid="сертификат_GMP"),
        text(322, 430, [("СООТВЕТСТВУЕТ\nСТАНДАРТАМ", 800), ("\nGMP", 800)], 25, lh=34, name="текст_GMP"),
        text(322, 548, [("GMP-сертификат¹", 600)], 18, fill=GREY_T, name="сноска_GMP")]))
    b.append(group("04_патент", [
        card(64, 680, 520, 440), rect(104, 680, 200, 10, {"solid": ORANGE}, 5, name="язычок"),
        img("tz_patent.png", 94, 720, w=460, lid="патент"),
        text(94, 1060, [("*Патент 020800 B1,\nЕвразийское патентное ведомство", 700)], 22, lh=30, name="текст_патента")]))
    # две молекулы
    b.append(mol_card(624, 270, 620, 270, "05_ЭМГПС", "ЭТИЛМЕТИЛГИДРОКСИПИРИДИНА СУКЦИНАТ", None, "psd_formula_emhps.png", 520))
    b.append(group("06_плюс", [rect(1257, 393, 54, 14, {"solid": ORANGE}, 7, name="гориз"),
                              rect(1277, 373, 14, 54, {"solid": ORANGE}, 7, name="верт")]))
    b.append(mol_card(1324, 270, 660, 270, "07_мельдоний", "МЕЛЬДОНИЙ", "в виде цвиттер-иона", "psd_formula_meldonium.png", 400))
    # видео соединения молекул (вставляется файл video_molecules_8s.mp4; в макете — его кадр)
    b.append(group("08_видео_молекулы", [
        rect(624, 580, 640, 640, {"solid": "#FDFDFD"}, 34, name="карточка_видео", stroke="#FFFFFF", sw=3, sh=SH_L),
        img("video_molecules_end.png", 654, 610, w=580, lid="видео_молекулы (video_molecules_8s.mp4)")]))
    # текст
    b.append(group("09_текст", [
        text(1324, 640, [("Компоненты комплекса связаны между\nсобой электростатическим\nвзаимодействием и приобретают\n"
                          "особое расположение в пространстве,\nкоторое позволяет ", 600),
                         ("наиболее эффективно\nсвязываться с рецепторами²,³", 800)], 28, lh=40, name="текст")]))
    b.append(group("10_вывод", [
        rect(1324, 1000, 660, 110, G_ORANGE, 55, name="плашка", sh=SH_S),
        text(1654, 1050, [("МЕЛЬДОНИЙ ПРОДЛЕВАЕТ\nДЕЙСТВИЕ ЭМГПС", 800)], 26, fill="#FFFFFF", anchor="middle", lh=34, name="вывод")]))
    b.append(group("11_кнопка_ролик", [
        rect(1584, 1236, 400, 40, {"solid": "#FFFFFF"}, 20, name="кнопка", stroke=NAVY, sw=2),
        text(1784, 1263, [("РОЛИК ПО ПРОИЗВОДСТВУ  ›", 800)], 17, anchor="middle", ls=1, name="текст")]))
    b.append(footer(["1. GMP-сертификат о соответствии производителя лекарственных средств для медицинского применения требованиям правил надлежащей производственной практики.",
                     "2. Toews ML, Bylund DB. Pharmacologic principles for combination therapy. Proc Am Thorac Soc. 2005;2(4):282-9; discussion 290-1. doi: 10.1513/pats.200504-037SR. PMID: 16267349.",
                     "3. Путилина М.В. Новые возможности комплексных препаратов в терапии цереброваскулярных заболеваний. Лечебное дело. 2022; 3/4: 44-51. DOI: 10.24412/2071-5315-2022-12817."]))
    return b


# ---------- 07: митохондрии ----------

def slide_07():
    b = [background(), header([[("БРЕЙНМАКС® ЭФФЕКТИВНЕЕ ЭТИЛМЕТИЛГИДРОКСИПИРИДИНА", True)],
                               [("СУКЦИНАТА И МЕЛЬДОНИЯ ВЛИЯЕТ НА ФУНКЦИЮ МИТОХОНДРИЙ", False)]], h_line=64, size=56, width=1640)]
    b.append(group("03_подзаголовок", [text(64, 300, [("увеличивая их «производительность» и улучшая выживаемость клеток", 800)], 34,
                                            fill=ORANGE, name="подзаголовок")]))
    # график: x 0–300 мкМ, y 0–10
    X0, X1, Y0, Y1 = 200, 1120, 1150, 520
    px = lambda v: X0 + (X1 - X0) * v / 300
    py = lambda v: Y0 - (Y0 - Y1) * v / 10
    base = [card(64, 340, 1180, 920, name="карточка"),
            text(110, 400, [("Скорость дыхания, нмоль O2/мин/мг белка", 600)], 20, fill=GREY_T, name="ось_Y_название"),
            text((X0 + X1) / 2, Y0 + 78, [("C (мкМ)", 600)], 20, fill=GREY_T, anchor="middle", name="ось_X_название")]
    grid = ""
    for v in range(0, 11, 2):
        grid += f'<path d="M{X0},{py(v):.1f} L{X1},{py(v):.1f}" stroke="#D3DAE6" stroke-width="{2 if v == 0 else 1}"/>'
        base.append(text(X0 - 18, py(v) + 8, [(str(v), 600)], 20, fill=GREY_T, anchor="end", name=f"y_{v}"))
    for v in (0, 100, 200, 300):
        base.append(text(px(v), Y0 + 38, [(str(v), 600)], 20, fill=GREY_T, anchor="middle", name=f"x_{v}"))
    grid += f'<path d="M{X0},{Y1 - 10} L{X0},{Y0}" stroke="#9AA6BC" stroke-width="2"/>'
    base.append(svg("сетка", grid))

    def series(name, color, pts, trend, err, marker):
        m = f'<path d="M{px(trend[0][0]):.1f},{py(trend[0][1]):.1f} L{px(trend[1][0]):.1f},{py(trend[1][1]):.1f}" stroke="{color}" stroke-width="5" stroke-linecap="round" fill="none"/>'
        for (x, y), e in zip(pts, err):
            m += f'<path d="M{px(x):.1f},{py(y - e):.1f} L{px(x):.1f},{py(y + e):.1f}" stroke="{color}" stroke-width="3" stroke-linecap="round"/>'
            if marker == "tri":
                m += f'<polygon points="{px(x):.1f},{py(y) - 13:.1f} {px(x) + 12:.1f},{py(y) + 9:.1f} {px(x) - 12:.1f},{py(y) + 9:.1f}" fill="{color}"/>'
            elif marker == "sq":
                m += f'<rect x="{px(x) - 10:.1f}" y="{py(y) - 10:.1f}" width="20" height="20" fill="{color}"/>'
            else:
                m += f'<circle cx="{px(x):.1f}" cy="{py(y):.1f}" r="11" fill="{color}"/>'
        return svg(name, m)

    GREY = "#A9B3C6"
    chart = [series("мельдоний", GREY, [(0, 2.6), (50, 2.9), (100, 1.75), (150, 1.5), (200, 1.8), (250, 2.05), (300, 2.2)],
                    [(0, 2.05), (300, 2.05)], [0.2, 0.2, 0.25, 0.25, 0.25, 0.3, 0.1], "circ"),
             series("ЭМГПС", NAVY, [(0, 2.2), (50, 3.2), (100, 2.9), (150, 3.55), (200, 3.4), (250, 3.25), (300, 3.55)],
                    [(0, 2.5), (300, 3.5)], [0.3, 0.3, 0.3, 0.45, 0.35, 0.3, 0.25], "sq"),
             series("Брейнмакс", ORANGE, [(0, 2.7), (50, 3.5), (150, 5.1), (200, 6.0), (250, 6.85)],
                    [(0, 2.5), (250, 6.7)], [0.3, 0.3, 0.9, 0.6, 1.0], "tri"),
             text(px(10), py(3.7), [("2,9", 800)], 34, fill=ORANGE, name="значение_2,9"),
             text(px(262), py(6.9), [("6,8", 800)], 34, fill=ORANGE, name="значение_6,8"),
             text(px(300), py(3.95), [("3,4", 800)], 34, anchor="middle", name="значение_3,4")]
    leg = []
    for i, (nm, col, mk) in enumerate([("Брейнмакс®", ORANGE, "tri"), ("ЭМГПС", NAVY, "sq"), ("Мельдоний", GREY, "circ")]):
        y = 470 + i * 44
        mm = (f'<polygon points="287,{y - 13} 299,{y + 9} 275,{y + 9}" fill="{col}"/>' if mk == "tri" else
              f'<rect x="277" y="{y - 10}" width="20" height="20" fill="{col}"/>' if mk == "sq" else
              f'<circle cx="287" cy="{y}" r="11" fill="{col}"/>')
        leg.append(svg(f"легенда_{nm}_знак", f'<path d="M252,{y} L322,{y}" stroke="{col}" stroke-width="5" stroke-linecap="round"/>' + mm))
        leg.append(text(340, y + 9, [(nm, 800)], 24, fill=col, name=f"легенда_{nm}"))
    b.append(group("04_график", [group("основа", base), group("серии", chart), group("легенда", leg)]))

    b.append(group("05_вывод", [
        text(1300, 420, [("БРЕЙНМАКС", 600), ("®", 600, 30, "sup")], 54, fam="HEAD", fill=ORANGE, ls=0.5, name="название"),
        text(1300, 480, [("обеспечивает быстроту наступления\nтерапевтического эффекта, как\n", 600),
                         ("антигипоксант, антиоксидант\nи энергокорректор", 800)], 28, lh=40, name="текст")]))
    b.append(pill(1300, 700, 684, 150, "06_синергизм", icon="ic_molecule.png",
                  rows=[[("СИНЕРГИЗМ ЭФФЕКТОВ", True)], [("И ПОТЕНЦИИРОВАНИЕ", False)], [("ДЕЙСТВИЯ ДВУХ КОМПОНЕНТОВ", False)]], size=24))
    b.append(group("07_митохондрия_3D", [ellipse(1660, 1060, 330, 200, G_GLOW, name="свечение"),
                                          img("e3_mitochondria_energy.png", 1350, 880, w=640, lid="митохондрия")]))
    b.append(footer(["Производительность митохондрий отражает работу дыхательной цепи и синтез АТФ. «Дыхание» митохондрий — процесс окисления органических в-в до CO2 и H2O с высвобождением АТФ."]))
    return b


# ---------- 02: меню (фото пациентов без «мозга», из кадров 19 и 14 ролика) ----------

def slide_02():
    sp = F.slide_menu()
    HEX_W, HEX_BOTTOM, MARGIN = 620, 850, 80
    s1 = HEX_W / (903 - 76)
    c1 = psd_group("k19_фото_", [("фон_фото", (78, 229, 901, 954), "фон_фото"), ("обводка_синяя", (76, 227, 903, 956), "обводка_синяя"),
                                  ("кружок_слева_снизу", (75, 199, 925, 950), "обводка_оранжевая_и_кружок"), ("фото", (78, 195, 861, 954), "фото_пациенты")],
                   (75, 195), MARGIN - (76 - 75) * s1, HEX_BOTTOM - (956 - 195) * s1, s1, "06_карточка_ХИГМ")
    s2 = HEX_W / (947 - 148)
    c2 = psd_group("k14_фото_", [("фон_фото", (150, 229, 945, 929), "фон_фото"), ("синяя_обводка", (148, 227, 947, 931), "обводка_синяя"),
                                  ("оранжевая_обводка", (153, 208, 968, 919), "обводка_оранжевая"), ("круг_сверху", (368, 198, 392, 222), "кружок_1"),
                                  ("кружок_слева_сверху", (146, 627, 162, 642), "кружок_2"), ("кружок_слева_снизу", (312, 913, 325, 926), "кружок_3"),
                                  ("фото", (164, 185, 908, 929), "фото_пациент")],
                   (146, 185), W - MARGIN - HEX_W - (148 - 146) * s2, HEX_BOTTOM - (931 - 185) * s2, s2, "07_карточка_переутомление")
    out = []
    for e in sp:
        if e.get("name") == "06_карточка_ХИГМ":
            out.append(c1)
        elif e.get("name") == "07_карточка_переутомление":
            out.append(c2)
        else:
            out.append(e)
    return out


# ---------- 39: «Спасибо, доктор» (картинка Ирины, одинаковая в обоих сетах) ----------

def slide_39():
    return [background(),
            group("02_логотип", [img("psd_logo.png", 1748, 58, w=250, lid="логотип_Промомед")]),
            group("03_картинка", [rect(484, 150, 1080, 1080, {"solid": "#FFFFFF"}, 40, name="рамка", sh=SH_L),
                                  img("cat_thanks_v3.png", 504, 170, w=1040, lid="спасибо_доктор")]),
            footer([])]


def visual_brain():
    return [ellipse(1500, 700, 440, 420, G_GLOW, name="свечение"),
            img("e5_hub_platform.png", 1110, 760, w=780, lid="платформа"),
            ellipse(1500, 560, 300, 280, G_GLOWO, name="свечение_оранжевое"),
            img("psd_brain.png", 1230, 290, w=540, lid="мозг")]


def packs(x0, y0, s, dx=None, name="упаковки"):
    caps = psd_group("k25_", [("подиум_2", (50, 820, 745, 1029), "подиум"), ("упаковка_60_crop", (138, 525, 634, 1035), "упаковка_капсулы"),
                              ("капсула", (111, 811, 290, 915), "капсула")], (50, 379), x0, y0, s, "капсулы")
    amps = psd_group("k25_", [("подиум", (1179, 820, 1874, 1029), "подиум"), ("упаковка_ампул_crop", (1301, 379, 1766, 1035), "упаковка_ампулы"),
                              ("ампула_crop", (1279, 614, 1340, 1035), "ампула")], (1179, 379), x0 + (dx if dx is not None else (1179 - 50) * s), y0, s, "ампулы")
    return group(name, [caps, amps])


def slide_08():
    return cover("БРЕЙНМАКС®", ["ПАЦИЕНТ С ХРОНИЧЕСКОЙ", "ИШЕМИЕЙ ГОЛОВНОГО", "МОЗГА"], visual_brain())


def slide_18():
    return cover("БРЕЙНМАКС®", ["КОНКУРЕНТЫ"], [ellipse(1500, 760, 500, 380, G_GLOW, name="свечение"), packs(1040, 520, 0.55, dx=470)])


def slide_24():
    s = 760 / (947 - 148)
    card = psd_group("k14_фото_", [("фон_фото", (150, 229, 945, 929), "фон_фото"), ("синяя_обводка", (148, 227, 947, 931), "обводка_синяя"),
                                    ("оранжевая_обводка", (153, 208, 968, 919), "обводка_оранжевая"), ("круг_сверху", (368, 198, 392, 222), "кружок_1"),
                                    ("кружок_слева_сверху", (146, 627, 162, 642), "кружок_2"), ("кружок_слева_снизу", (312, 913, 325, 926), "кружок_3"),
                                    ("фото", (164, 185, 908, 929), "фото_пациент")], (146, 185), 1240, 300, s, "фото_пациент")
    return cover("БРЕЙНМАКС®", ["ПАЦИЕНТ С ПЕРЕУТОМЛЕНИЕМ", "И ЛЁГКИМИ КОГНИТИВНЫМИ", "НАРУШЕНИЯМИ"], [card])


def slide_30():
    return cover("БРЕЙНМАКС®", ["РЕЖИМ", "ДОЗИРОВАНИЯ"], [ellipse(1500, 760, 500, 380, G_GLOW, name="свечение"), packs(1040, 520, 0.55, dx=470)])


def slide_34():
    return cover("БРЕЙНМАКС®", ["БЕЗОПАСНОСТЬ"], [ellipse(1500, 720, 500, 420, G_GLOW, name="свечение"),
                                                  img("e2_membrane_shield.png", 1060, 420, w=880, lid="мембрана_щит_3D")])


def pack_label(x, y, w, sub, name):
    return group(name, [rect(x, y, w + 60, 64, {"solid": "#FFFFFF", "o": 0.92}, 14, name="подложка", sh=SH_S),
                        text(x + 22, y + 43, [("БРЕЙН", 800), ("МАКС", 800), ("®", 800)], 26, fill=NAVY, name="бренд"),
                        text(x + 265, y + 30, [(sub, 600)], 17, fill=GREY_T, lh=21, name="состав")])


def final_like(title_rows, size, name_suffix):
    s = 0.7
    runs = []
    for i, r in enumerate(title_rows):
        r = ("\n" if i else "") + r
        if "®" in r:
            a, c = r.split("®", 1)
            runs += [[a, 600], ["®", 600, round(size * 0.5), "sup"]] + ([[c, 600]] if c else [])
        else:
            runs.append([r, 600])
    b = [background(),
         group("02_логотип", [img("psd_logo.png", 1748, 58, w=250, lid="логотип_Промомед")]),
         group("03_заголовок", [text(1024, 130 + size * 0.6, runs, size,
                                     fam="HEAD", anchor="middle", ls=1, lh=round(size * 1.08) if len(title_rows) > 1 else None, name="заголовок")]),
         group("04_мозг", [ellipse(1024, 720, 420, 380, G_GLOW, name="свечение"),
                          img("k25_мозг.png", 1024 - 748 * 0.78 / 2, 400, w=748 * 0.78, lid="мозг (кнопка → слайд 2)")]),
         group("05_упаковки", [packs(70, 560, s, dx=1440)]),
         pack_label(110, 470, 420, "60 капсул\n250 мг + 250 мг", "подпись_капсулы"),
         pack_label(1360, 400, 520, "10 ампул / 2,5 мл\n100 мг/мл + 100 мг/мл", "подпись_ампулы"),
         footer([])]
    return b


def slide_01():
    return final_like(["БРЕЙНМАКС®"], 150, "титул")


def slide_40():
    return final_like(["БРЕЙНМАКС®: СОЗДАЁМ ИННОВАЦИИ,", "ИСПОЛЬЗУЯ НАСЛЕДИЕ"], 84, "финал")


SLIDES = [("02_menu", "02 Меню", slide_02), ("03_cover_molecule", "03 Обложка — Уникальность молекулы", slide_03),
          ("04_effects", "04 Эффекты и формы выпуска", slide_04), ("05_gmp_molecules", "05 GMP, патент, две молекулы", slide_05),
          ("07_mitochondria", "07 Митохондрии", slide_07),
          ("39_thanks", "39 Спасибо, доктор", slide_39),
          ("01_title", "01 Титульный", slide_01), ("08_cover_chigm", "08 Обложка — Пациент с ХИГМ", slide_08),
          ("18_cover_competitors", "18 Обложка — Конкуренты", slide_18), ("24_cover_fatigue", "24 Обложка — Переутомление и лёгкие КН", slide_24),
          ("30_cover_dosing", "30 Обложка — Режим дозирования", slide_30), ("34_cover_safety", "34 Обложка — Безопасность", slide_34),
          ("40_final", "40 Финал", slide_40)]

if __name__ == "__main__":
    out = os.path.abspath(sys.argv[2])
    os.makedirs(out, exist_ok=True)
    for key, title, fn in SLIDES:
        spec = {"key": key, "title": title, "w": W, "h": H, "children": fn()}
        json.dump(spec, open(f"{out}/{key}.json", "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
        print(key, os.path.getsize(f"{out}/{key}.json") // 1024, "KB")
