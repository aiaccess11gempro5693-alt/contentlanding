"""Черновой полный сбор обоих сетов: все оставшиеся слайды ТЗ в нашем стиле.

Каждый слайд: наш фон, плашка-заголовок (редактируемый текст), содержимое ТЗ картинкой в белой карточке
(вырезано из ТЗ, служебные пометки закрашены), юр. строка. Где есть слои ролика — собираем из PSD.
Эти слайды потом перерисовываются вектором (графики, таблицы).
Запуск: python -I scripts/figma_drafts.py <pdf ТЗ неврологов> <pdf ТЗ терапевтов> <папка «исх» ролика>
"""
import json, os, sys
from PIL import Image, ImageDraw
from pptx import Presentation

HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.dirname(HERE)
NPDF, TPDF, PSDDIR = sys.argv[1:4]
sys.argv = [sys.argv[0], f"{PRJ}/design/showcase"]
sys.path.insert(0, HERE)
import figma_spec as F  # noqa: E402
import figma_neuro as FN  # noqa: E402
from figma_spec import NAVY, ORANGE, GREY_T, SH_L, img, rect, text, group, background, header, footer  # noqa: E402

DR = f"{PRJ}/design/drafts"
os.makedirs(DR, exist_ok=True)
F.DIRS.append(DR)
NPPT = Presentation(f"{PRJ}/source/CLM_2027_neuro_TZ.pptx")
TPPT = Presentation(f"{PRJ}/source/therapists/CLM_2027_therapists_TZ.pptx")
EW, EH = 12192000, 6858000


def page(pdf, n, width=2400):
    out = f"{DR}/_page_{os.path.basename(pdf)[0]}_{n}.png"
    if not os.path.exists(out):
        os.system(f'pdftoppm -r {width / 13.333:.0f} -png -f {n} -l {n} -singlefile "{pdf}" "{out[:-4]}"')
    return Image.open(out).convert("RGB")


def shape_boxes(prs, n, match):
    """bbox (в долях страницы) фигур, текст которых начинается с одной из строк match (или '#auto:<верх%>')."""
    res = []
    for sh in prs.slides[n - 1].shapes:
        t = sh.text_frame.text.strip() if sh.has_text_frame else ""
        for m in match:
            hit = (t and t.startswith(m)) or (m.startswith("#top:") and abs(sh.top / EH * 100 - float(m[5:])) < 1 and sh.width < EW * 0.2)
            if hit:
                res.append((sh.left / EW, sh.top / EH, (sh.left + sh.width) / EW, (sh.top + sh.height) / EH))
    return res


def crop(name, pdf, prs, n, y0, y1, erase=(), pad=0.0):
    im = page(pdf, n)
    W, H = im.size
    d = ImageDraw.Draw(im)
    for (a, b, c, e) in shape_boxes(prs, n, erase):
        d.rectangle([a * W - 4, b * H - 4, c * W + 4, (e + pad) * H + 4], fill=im.getpixel((5, 5)))
    im.crop((0, int(y0 / 100 * H), W, int(y1 / 100 * H))).save(f"{DR}/{name}.png", optimize=True)
    return f"{name}.png"


def psd_frame(name, frame, replace_photo=None):
    from psd_tools import PSDImage
    psd = PSDImage.open(f"{PSDDIR}/{frame} Layers/{frame}.psd")
    skip = {"фонъ", "заголовок", "подложка заголовка", "подложка заголовок"} | ({"фото"} if replace_photo else set())
    canvas = Image.new("RGBA", psd.size, (0, 0, 0, 0))
    for l in psd:
        if l.name in skip or not l.is_visible():
            continue
        li = l.composite()
        if li is None:
            continue
        li = li.convert("RGBA")
        ox, oy = l.bbox[0], l.bbox[1]
        li = li.crop((max(0, -ox), max(0, -oy), li.width, li.height))
        ox, oy = max(ox, 0), max(oy, 0)
        li = li.crop((0, 0, min(li.width, psd.width - ox), min(li.height, psd.height - oy)))
        canvas.alpha_composite(li, (ox, oy))
    if replace_photo:
        src, box = replace_photo
        ph = Image.open(src).convert("RGBA").resize((box[2] - box[0], box[3] - box[1]), Image.LANCZOS)
        canvas.alpha_composite(ph, (box[0], box[1]))
    canvas = canvas.crop((0, 190, canvas.width, canvas.height))
    canvas.save(f"{DR}/{name}.png", optimize=True)
    return f"{name}.png"


def k14_card():
    meta = json.load(open(f"{PRJ}/design/neuro/layers/layers_psd.json"))
    names = ["k14_фото_фон_фото.png", "k14_фото_синяя_обводка.png", "k14_фото_оранжевая_обводка.png", "k14_фото_круг_сверху.png",
             "k14_фото_кружок_слева_сверху.png", "k14_фото_кружок_слева_снизу.png", "k14_фото_фото.png"]
    c = Image.new("RGBA", (968 - 146, 931 - 185), (0, 0, 0, 0))
    for nm in names:
        b = meta[nm]["bbox"]
        c.alpha_composite(Image.open(f"{PRJ}/design/neuro/layers/{nm}").convert("RGBA"), (b[0] - 146, b[1] - 185))
    p = f"{DR}/_k14_card.png"
    c.save(p)
    return p


def overlay(b, r, prs, n, match, y0, y1, txt, size=None):
    x, y, w, h = r
    (a, bb, c, e) = shape_boxes(prs, n, [match])[0]
    size = size or max(16, round(h * 0.03))
    b.append(group("05_текст_поверх", [text(x + a * w, y + (bb - y0) / (y1 - y0) * h + size, [(txt, 600)], size, fill=NAVY,
                                            lh=round(size * 1.3), name="текст")]))


def card_slide(rows, image, size=50, h_line=58, footnotes=()):
    hd = header([[(r, True)] for r in rows], h_line=h_line, size=size, width=1640)
    top = 40 + 52 + h_line * len(rows) + 28
    bottom = 1280 - (22 * len(footnotes) + 10 if footnotes else 0)
    iw, ih = F.isize(image)
    aw, ah = 1920 - 40, bottom - top - 40
    s = min(aw / iw, ah / ih)
    w, h = iw * s, ih * s
    x, y = 64 + (1920 - w) / 2, top + 20
    body = group("03_содержание_ТЗ", [rect(x - 20, y - 20, w + 40, h + 40, {"solid": "#FFFFFF"}, 28, name="карточка", sh=SH_L),
                                      img(image, x, y, w, h, lid="содержание (из ТЗ, перерисовать)")])
    return [background(), hd, body, footer(list(footnotes))], (x, y, w, h)


def psd_slide(image, rows=None, size=50, h_line=58):
    iw, ih = F.isize(image)
    top = 40 + 52 + h_line * len(rows) + 10 if rows else 60
    s = min(1920 / iw, (1280 - top) / ih)
    w, h = iw * s, ih * s
    out = [background()]
    if rows:
        out.append(header([[(r, True)] for r in rows], h_line=h_line, size=size, width=1640))
    out += [group("03_кадр_ролика", [img(image, 64 + (1920 - w) / 2, top, w, h, lid="кадр ролика (слои PSD)")]), footer([])]
    return out


# ---------------------------------------------------------------- неврологи
def neuro():
    S = {}
    P = lambda n, y0, y1, er=(), pad=0.0: crop(f"n{n:02d}", NPDF, NPPT, n, y0, y1, er, pad)
    S[9] = ("09 Симптомы ХИГМ", psd_slide(psd_frame("n09_k15", "Кадр 15"), ["ВОЗРАСТНЫЕ ПАЦИЕНТЫ С ХРОНИЧЕСКОЙ ИШЕМИЕЙ", "ГОЛОВНОГО МОЗГА С ЖАЛОБАМИ НА:"]))
    S[10] = ("10 Клинические рекомендации", card_slide(["О ЧЁМ ГОВОРЯТ КЛИНИЧЕСКИЕ РЕКОМЕНДАЦИИ?"],
                                                       P(10, 12, 100, ["В тексте жирно", "Обвести", "#top:67"], 0.04))[0])
    S[11] = ("11 Когнитивные функции и астения при ХИМ", card_slide(
        ["КОМБИНАЦИЯ МЕТАБОЛИЧЕСКОЙ И АНТИОКСИДАНТНОЙ ПОДДЕРЖКИ ДЕЛАЕТ БРЕЙНМАКС®",
         "ЛОГИЧЕСКИ ОБОСНОВАННЫМ СРЕДСТВОМ ОДНОВРЕМЕННО ДЛЯ УЛУЧШЕНИЯ КОГНИТИВНЫХ",
         "ФУНКЦИЙ И УМЕНЬШЕНИЯ АСТЕНИИ ПРИ ХИМ"], P(11, 6, 100, ["Комбинация метаболической"]), size=40, h_line=48)[0])
    S[13] = ("13 Дизайн исследования ЭКВИЛИБРИСТ", card_slide(["ДИЗАЙН ИССЛЕДОВАНИЯ «ЭКВИЛИБРИСТ»"], P(13, 14, 100))[0])
    ttl = ["ПРОСПЕКТИВНОЕ НАБЛЮДАТЕЛЬНОЕ ИССЛЕДОВАНИЕ ЭФФЕКТИВНОСТИ И БЕЗОПАСНОСТИ",
           "ПРЕПАРАТА БРЕЙНМАКС® У ПАЦИЕНТОВ С ЦВЗ И ДКН"]
    S[14] = ("14 Наблюдательное исследование: дизайн", card_slide(ttl, P(14, 17, 100), size=44, h_line=52)[0])
    S[15] = ("15 Наблюдательное исследование: MoCA, Шульте", card_slide(ttl, P(15, 21, 100), size=44, h_line=52)[0])
    S[16] = ("16 Наблюдательное исследование: Струп, оценка", card_slide(ttl, P(16, 15, 100), size=44, h_line=52)[0])
    S[17] = ("17 Step-терапия", psd_slide(P(17, 0, 100)))
    S[19] = ("19 Конкуренты: Мексидол", card_slide(["КОНКУРЕНТЫ: МЕКСИДОЛ И МЕКСИДОЛ ФОРТЕ"], P(19, 16, 92))[0])
    S[20] = ("20 Конкуренты: ЭМГПС + мельдоний", card_slide(["КОНКУРЕНТЫ: ОДНОМОМЕНТНЫЙ ПРИЁМ ЭМГПС И МЕЛЬДОНИЯ"], P(20, 14, 100))[0])
    S[21] = ("21 Конкуренты: Цитофлавин", card_slide(["КОНКУРЕНТЫ: ЦИТОФЛАВИН"], P(21, 11, 98))[0])
    S[23] = ("23 Брейнмакс + цитиколин", slide_23())
    S[25] = ("25 Пациент молодого возраста: жалобы", psd_slide(psd_frame("n25_k9", "Кадр 9", (k14_card(), (173, 188, 975, 908))), ["ПАЦИЕНТ МОЛОДОГО ИЛИ СРЕДНЕГО ВОЗРАСТА", "С ЖАЛОБАМИ НА:"]))
    S[26] = ("26 Лёгкие КН и астения", card_slide(["ЛЁГКИЕ КОГНИТИВНЫЕ РАССТРОЙСТВА И АСТЕНИЯ"], P(26, 4, 100))[0])
    S[27] = ("27 Эффективность у молодых", card_slide(
        ["БРЕЙНМАКС® ПОКАЗАЛ ВЫСОКУЮ ЭФФЕКТИВНОСТЬ ПРИ ДОДЕМЕНТНЫХ КОГНИТИВНЫХ",
         "НАРУШЕНИЯХ И АСТЕНИИ У ПАЦИЕНТОВ МОЛОДОГО ВОЗРАСТА"], P(27, 12, 100), size=44, h_line=52)[0])
    S[28] = ("28 фМРТ, НМИЦ неврологии", card_slide(
        ["КЛИНИЧЕСКОЕ УЛУЧШЕНИЕ ПОСЛЕ ТЕРАПИИ БРЕЙНМАКС® СОПРОВОЖДАЛОСЬ ОБЪЕКТИВНО",
         "РЕГИСТРИРУЕМЫМИ ИЗМЕНЕНИЯМИ ФУНКЦИОНАЛЬНОЙ АКТИВНОСТИ МОЗГА,",
         "А ТАКЖЕ ПОДТВЕРЖДЕНО ТЕСТАМИ"], P(28, 12, 100, ["Исследование проведено"]), size=40, h_line=48)[0])
    b28, r28 = card_slide(["КЛИНИЧЕСКОЕ УЛУЧШЕНИЕ ПОСЛЕ ТЕРАПИИ БРЕЙНМАКС® СОПРОВОЖДАЛОСЬ ОБЪЕКТИВНО",
                           "РЕГИСТРИРУЕМЫМИ ИЗМЕНЕНИЯМИ ФУНКЦИОНАЛЬНОЙ АКТИВНОСТИ МОЗГА,", "А ТАКЖЕ ПОДТВЕРЖДЕНО ТЕСТАМИ"],
                          "n28.png", size=40, h_line=48)
    overlay(b28, r28, NPPT, 28, "Исследование проведено", 0.12, 1.0, "Исследование проведено\nв НМИЦ неврологии,\nг. Москва")
    S[28] = ("28 фМРТ, НМИЦ неврологии", b28)
    s29 = psd_frame("n29_k14", "Кадр 14")
    strip = P(29, 74, 92)
    S[29] = ("29 Сниженная работоспособность: режим", psd_strip_slide(s29, strip, ["РЕЖИМ ДОЗИРОВАНИЯ ПРЕПАРАТА ПРИ ЛЁГКИХ КОГНИТИВНЫХ", "РАССТРОЙСТВАХ И СНИЖЕННОЙ РАБОТОСПОСОБНОСТИ"]))
    S[31] = ("31 Режим дозирования: схемы", card_slide(["РЕЖИМ ДОЗИРОВАНИЯ: СХЕМЫ ПРИМЕНЕНИЯ"], P(31, 2, 92, ["#top:6"]))[0])
    S[35] = ("35 Сочетания ЛП у пожилых", card_slide(
        ["КАКИЕ СОЧЕТАНИЯ ЛП ТРЕБУЮТ ВНИМАНИЯ У ПОЖИЛОГО ПАЦИЕНТА", "ПРИ НАЗНАЧЕНИИ БРЕЙНМАКС®"], P(35, 17, 96), size=50, h_line=58)[0])
    S[37] = ("37 Нет НЯ, приведших к отмене", card_slide(
        ["ПРИМЕНЕНИЕ БРЕЙНМАКС® НЕ СОПРОВОЖДАЛОСЬ РАЗВИТИЕМ НЕЖЕЛАТЕЛЬНЫХ ЯВЛЕНИЙ,",
         "КОТОРЫЕ БЫ СТАЛИ ПРИЧИНОЙ ОТКАЗА ОТ ЛЕЧЕНИЯ"], P(37, 10, 100), size=44, h_line=52,
        footnotes=["*р≤0,05 между группами. Живолупов С.А., Самарцев И.Н., Бутакова Ю.С., Литвиненко И.В. Эффективность и клинический профиль действия препарата Брейнмакс",
                   "в терапии больных с цереброваскулярной патологией (наблюдательное исследование ЭКВИЛИБРИСТ). Нервные болезни. 2022; 3: 42-50. DOI: 10.24412/2226-0757-2022-12909"])[0])
    b, (x, y, w, h) = card_slide(["БРЕЙНМАКС®: ДОКАЗАННАЯ БЕЗОПАСНОСТЬ У ПОЖИЛЫХ ПРИ ХИГМ"],
                                 P(38, 13, 100, ["Все пациенты получали"]))
    # исправленная дозировка (ответ Ирины 16.12) — поверх закрашенной строки
    (a, bb, c, e) = shape_boxes(NPPT, 38, ["Все пациенты получали"])[0]
    y0, y1 = 0.13, 1.0
    tx, ty = x + a * w, y + (bb - y0) / (y1 - y0) * h
    b.append(group("04_дозировка_исправлено", [text(tx, ty + 22, [("Все пациенты получали Брейнмакс® капсулы, внутрь\nпо 1 капсуле 2 раза в сутки – 1,5 мес.", 600)],
                                                     max(16, round(h * 0.024)), fill=NAVY, lh=round(max(16, h * 0.024) * 1.3), name="дозировка")]))
    S[38] = ("38 Безопасность у пожилых при ХИГМ", b)
    return S


def psd_strip_slide(psd_img, strip_img, rows):
    top = 40 + 52 + 58 * len(rows) + 10
    sw, sh = F.isize(strip_img)
    hs = 1600 * sh / sw
    iw, ih = F.isize(psd_img)
    h = 1280 - top - hs - 50
    w = h * iw / ih
    return [background(), header([[(r, True)] for r in rows], h_line=58, size=50, width=1640),
            group("03_кадр_ролика", [img(psd_img, 64 + (1920 - w) / 2, top, w, h, lid="кадр ролика (слои PSD)")]),
            group("04_схема_из_ТЗ", [rect(204, top + h + 10, 1640, hs + 30, {"solid": "#FFFFFF"}, 24, name="карточка", sh=SH_L),
                                    img(strip_img, 224, top + h + 25, 1600, hs, lid="схема (из ТЗ, перерисовать)")]), footer([])]


def slide_23():
    paras = [
        ("ЦИТИКОЛИН", "Цитиколин — природное эндогенное соединение, которое является промежуточным\nметаболитом в синтезе фосфатидилхолина — одного из основных структурных\nкомпонентов клеточной мембраны, обладает ноотропным действием."),
        ("БРЕЙНМАКС®", "Брейнмакс — является нейрометаболическим комплексом и антиоксидантом, то есть\nуменьшает перекисное окисление липидов, что способствует стабилизации мембран\nклеток в дополнение к нейрометаболическим эффектам."),
    ]
    out = [background(), header([[("СОВМЕСТНОЕ ПРИМЕНЕНИЕ БРЕЙНМАКС® И ЦИТИКОЛИНА (РЕКОГНАН)", True)]], h_line=60, size=52, width=1640)]
    cards = []
    for i, (t, p) in enumerate(paras):
        x = 64 + i * 970
        cards.append(group(f"карточка_{i + 1}", [FN.card(x, 250, 950, 300), rect(x + 40, 250, 200, 10, {"solid": ORANGE}, 5, name="язычок"),
                                                 text(x + 40, 315, [(t, 600)], 36, fam="HEAD", fill=ORANGE, name="название"),
                                                 text(x + 40, 375, [(p, 600)], 21, lh=30, name="текст")]))
    out.append(group("03_препараты", cards))
    steps = [("1", "ПОЛ", "В условиях ишемии и гипоксии происходит активация перекисного окисления\nи соответственно окисление и разрушение мембран клеток"),
             ("2", "БРЕЙНМАКС®", "Первостепенная задача — «загасить»/инактивировать активные формы кислорода,\nвызывающие ПОЛ (вырабатывает собственные антиоксидантные ферменты)"),
             ("3", "ЦИТИКОЛИН", "Далее восстановить повреждённые мембраны клеток"),
             ("4", "БРЕЙНМАКС®", "«Зафиксировать» эффект — стабилизация мембран")]
    st = []
    for i, (n, who, t) in enumerate(steps):
        y = 590 + i * 120
        st.append(group(f"этап_{n}", [FN.card(64, y, 1920, 104, r=52),
                                       FN.ellipse(124, y + 52, 34, 34, F.G_PILL, name="номер_круг"),
                                       text(124, y + 64, [(n, 800)], 30, fill="#FFFFFF", anchor="middle", name="номер"),
                                       text(184, y + 62, [(who, 800)], 24, fill=ORANGE, name="кто"),
                                       text(420, y + 52 - (t.count("\n")) * 14 + 8, [(t, 600)], 21, lh=28, name="текст")]))
    out.append(group("04_схема_действия", st))
    out.append(group("05_эффекты", [text(64, 1100, [("Ноотропное действие — ", 800), ("усиление восстановления когнитивных расстройств за счёт обоих препаратов", 600)], 22, name="ноотропное"),
                                     text(64, 1140, [("Метаболический эффект, антиишемический эффект — ", 800), ("задача Брейнмакса", 600)], 22, name="метаболический")]))
    out.append(group("06_вывод", [rect(64, 1170, 1920, 96, F.G_ORANGE, 48, name="плашка", sh=F.SH_S),
                                  text(1024, 1228, [("БРЕЙНМАКС® + ЦИТИКОЛИН = КОМПЛЕКСНОЕ ДЕЙСТВИЕ В УСЛОВИЯХ ГИПОКСИИ И ИШЕМИИ ГОЛОВНОГО МОЗГА", 800)], 24,
                                       fill="#FFFFFF", anchor="middle", name="вывод")]))
    out.append(footer([]))
    return out


# ---------------------------------------------------------------- терапевты (новые слайды)
def therapists():
    S = {}
    P = lambda n, y0, y1, er=(): crop(f"t{n:02d}", TPDF, TPPT, n, y0, y1, er)
    orvi = ["ПАЦИЕНТ СО СЛАБОСТЬЮ ПОСЛЕ ОРВИ"]
    S[6] = ("06 Слабость после ОРВИ", card_slide(orvi, P(6, 2, 100))[0])
    S[7] = ("07 Симптомы постинфекционной астении", card_slide(orvi, P(7, 10, 93))[0])
    S[8] = ("08 Постинфекционная астения: исследование", card_slide(["БРЕЙНМАКС® В ТЕРАПИИ ПОСТИНФЕКЦИОННОЙ АСТЕНИИ"], P(8, 18.9, 97, ["Отрисовать"]))[0])
    S[9] = ("09 Восстановление физической активности", card_slide(["БРЕЙНМАКС® СПОСОБСТВУЕТ ВОССТАНОВЛЕНИЮ ФИЗИЧЕСКОЙ АКТИВНОСТИ"], P(9, 22, 96, ["Отрисовать"]))[0])
    S[10] = ("10 Эмоционально-волевая сфера и сон", card_slide(["БРЕЙНМАКС® СПОСОБСТВУЕТ НОРМАЛИЗАЦИИ ЭМОЦИОНАЛЬНО-ВОЛЕВОЙ", "СФЕРЫ И КАЧЕСТВУ СНА"], P(10, 25.9, 94), size=50, h_line=58)[0])
    S[11] = ("11 Головная боль и головокружение", card_slide(["БРЕЙНМАКС® УМЕНЬШАЕТ ВЫРАЖЕННОСТЬ ГОЛОВНОЙ БОЛИ", "И ГОЛОВОКРУЖЕНИЯ"], P(11, 24.1, 96), size=50, h_line=58)[0])
    S[13] = ("13 Режим дозирования при астении после COVID", card_slide(["РЕЖИМ ДОЗИРОВАНИЯ"], P(13, 38, 78))[0])
    return S


if __name__ == "__main__":
    out = f"{PRJ}/design/figma/spec_drafts"
    os.makedirs(out, exist_ok=True)
    for pref, fn in [("n", neuro), ("t", therapists)]:
        for n, (title, ch) in fn().items():
            spec = {"key": f"{pref}{n:02d}", "title": title, "w": 2048, "h": 1536, "children": ch}
            json.dump(spec, open(f"{out}/{pref}{n:02d}.json", "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
            print(pref, n, title)
