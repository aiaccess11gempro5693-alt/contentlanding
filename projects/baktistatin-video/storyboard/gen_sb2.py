"""Раскадровка v2 — строго на системе согласованного кадра клиента (слайд 2 «Фирменный завиток»). python gen_sb2.py"""
import json, os, math
B = os.path.dirname(os.path.abspath(__file__))
F = '../styles/final/layers/'
SRC = 'Листок-вкладыш БАД «Бактистатин», СГР № RU.77.99.88.003.R.000832.03.26 от 19.03.2026'
BAD = '<div class="l" id="bad">БАД. НЕ ЯВЛЯЕТСЯ ЛЕКАРСТВЕННЫМ СРЕДСТВОМ</div>'
LOGO = f'<img class="l" id="logo" src="{F}logo_nizhpharm_white.png">'
LOGOS = LOGO.replace('id="logo"', 'id="logo" style="filter:drop-shadow(0 2px 10px rgba(0,30,80,.55))"')
def swirl(cx=760, cy=480, sc=1.0, op=1, extra=''):
    return f'<img class="l" src="{F}swirl_watermark.png" style="left:{cx-760*sc:.0f}px;top:{cy-480*sc:.0f}px;width:{1920*sc:.0f}px;height:{1080*sc:.0f}px;opacity:{op};{extra}">'
def bg(sw=0):
    s = f'<img class="l full" src="{F}bg_gradient.png"><img class="l full" src="{F}glow.png" style="opacity:.85">'
    if sw: s += swirl(op=sw)
    return s + f'<img class="l" src="{F}bottom_shade.png" style="left:0;top:720px;width:1920px;height:360px">'
def foot(src=SRC, bad=True, info=False):
    s = f'<div class="l" id="src">{src}</div>' if src else ''
    if info: s += f'<div class="l" id="info" style="top:{930 if bad else 990}px">Информация для медицинских и фармацевтических работников</div>'
    return s + (BAD if bad else '')
def T(x, y, t, fs=84, w=None, extra=''):
    return f'<div class="l T" style="left:{x}px;top:{y}px;font-size:{fs}px;{f"width:{w}px;" if w else ""}{extra}">{t}</div>'
def P(x, y, t, fs=40, w=None, extra=''):
    return f'<div class="l sub" style="left:{x}px;top:{y}px;font-size:{fs}px;{f"width:{w}px;" if w else ""}{extra}">{t}</div>'
def pack(x, y, w, n=20): return f'<img class="l pk" src="{F}pack{n}.png" style="left:{x}px;top:{y}px;width:{w}px">'
def packs2(x, y, w): return pack(x + int(w*.42), y - int(w*.14), w, 60) + pack(x, y, w, 20)
PK2 = (1000, 450, 560)
def win(src, x, y, w, h, pos='50% 40%'): return f'<div class="l win" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><img src="{src}" style="object-position:{pos}"></div>'
def full(src, pos='50% 40%'): return f'<img class="l full" src="{src}" style="object-fit:cover;object-position:{pos}">'
def ring(d, icon): return f'<div class="ring" style="width:{d}px;height:{d}px"><img src="layers/{icon}"></div>'
def ck(b, t, x, y, w=760, fs=42): return f'<div class="l row" style="left:{x}px;top:{y}px;width:{w}px"><div class="ck">✓</div><div class="cl" style="font-size:{fs}px"><b>{b}</b>{t}</div></div>'
def ic(icon, b, t, x, y, w=760, fs=42, d=128): return f'<div class="l row" style="left:{x}px;top:{y}px;width:{w}px">{ring(d, icon)}<div class="cl" style="font-size:{fs}px"><b>{b}</b>{t}</div></div>'
WINL = 'layers/'; WOW = 'wow/'

def t_opening(s):
    return bg() + swirl(760, 480, 1.0, 1) + swirl(760, 480, 1.0, .9, 'mix-blend-mode:screen;filter:brightness(2.4)') + LOGO + \
        T(110, 300, 'Бактистатин<sup style="font-size:.4em;vertical-align:top">®</sup>', 140) + P(116, 460, 'больше, чем пробиотик', 62) + \
        P(118, 560, 'Обучающее видео для фармацевтов', 36, extra='opacity:.9') + packs2(1040, 540, 520) + foot(src=None, info=True)

def t_dialog(s):
    return full(WOW + s['photo'] + '.png', '60% 30%') + LOGOS + \
        f'<div class="l bub" style="left:110px;top:240px;width:900px;font-size:64px;line-height:1.15">{s["bubble"]}<div style="position:absolute;right:80px;bottom:-60px;width:0;height:0;border-left:70px solid transparent;border-top:62px solid #fff"></div></div>' + \
        ''

def t_triptych(s):
    out = bg(.6) + LOGO + T(110, 80, 'Знакомые запросы —<br>каждый день', 72)
    for i, p in enumerate(s['photos']):
        out += win(WOW + p + '.png', 110 + i * 580, 290, 540, 560, '78% 30%')
        out += f'<div class="l" style="left:{110 + i * 580}px;top:880px;width:540px;font-size:40px;font-weight:700">{["Курс антибиотиков", "Дискомфорт в животе", "Поездки"][i]}</div>'
    return out

def t_shelf(s):
    return bg(.6) + LOGO + T(110, 200, 'Как выбрать<br>среди множества<br>биотиков?', 76, 760) + \
        P(114, 560, 'и предложить покупателю комплексную поддержку кишечника', 40, 700) + win(WINL + 'p4_shelf.png', 900, 150, 920, 740, '68% 40%')

def t_title(s):
    return bg() + swirl(760, 480, 1.0, 1) + LOGO + T(110, 300, 'Давайте<br>разберёмся<br>на примере<br>Бактистатина', 84, 900) + packs2(1010, 450, 560) + foot()

def t_dive(s):
    out = bg()
    for sc, op, bl, br in [(6.0, .5, 14, 3.4), (4.8, .7, 6, 3.6), (3.6, 1, 0, 3.8), (3.6, .8, 0, 3.8)]:
        out += swirl(960, 540, sc, op, f'mix-blend-mode:screen;filter:brightness({br}) blur({bl}px)')
    out += '<div class="l full" style="background:radial-gradient(circle at 50% 50%,rgba(170,235,255,.55) 0%,rgba(90,190,240,.15) 18%,rgba(5,60,140,0) 40%,rgba(5,50,130,.55) 85%)"></div>'
    return out + LOGO + T(0, 380, 'Кишечник —<br>больше, чем пищеварение', 96, extra='right:0;text-align:center;text-shadow:0 6px 30px rgba(0,30,90,.6)')

FACT = [('i_stress_cut.png', 'Стресс'), ('i_pills_cut.png', 'Антибиотики'), ('i_germ_cut.png', 'Кишечные<br>инфекции'), ('i_burger_cut.png', 'Неправильное<br>питание'), ('i_virus_cut.png', 'Частые ОРВИ'), ('i_chronic_cut.png', 'Хронические<br>заболевания')]
def t_intestine(s):
    st = s['stage']
    if st == 2:
        return bg() + LOGO + f'<img class="l glow" src="layers/g_intestine_cut.png" style="left:940px;top:120px;width:860px">' + \
            T(110, 90, 'Кишечник — больше,<br>чем пищеварение', 56, 900) + \
            f'<div class="l" style="left:110px;top:330px;font-size:230px;font-weight:800;letter-spacing:-4px;line-height:1">70–80%</div>' + \
            P(116, 580, 'иммунных клеток организма<br>связаны с кишечником', 52, extra='font-weight:600') + foot(src=s['src'], bad=False)
    out = bg() + LOGO + T(110, 80, s['title'], 56 if st == 3 else 52, 1400)
    cx, cy = 960, 590
    out += f'<img class="l glow" src="layers/g_intestine_cut.png" style="left:{cx-250}px;top:{cy-250}px;width:500px">'
    for i, (icn, lab) in enumerate(FACT):
        a = math.radians(-90 + i * 60 + 30); x, y = cx + 640 * math.cos(a), cy + 300 * math.sin(a)
        cls = 'l dim' if st == 4 else 'l'
        out += f'<div class="{cls}" style="left:{x-150:.0f}px;top:{y-110:.0f}px;width:300px;text-align:center"><div style="display:flex;justify-content:center;margin-bottom:14px">{ring(130, icn)}</div><div style="font-size:34px;font-weight:700;line-height:1.1">{lab}</div></div>'
    return out + '<div class="l" id="note" style="top:1020px">ОРВИ — острые респираторные вирусные инфекции</div>'

def people(n, hi, x, y, h, gap):
    return ''.join(f'<img class="l" src="layers/i_person_cut.png" style="left:{x+i*gap}px;top:{y}px;height:{h}px;opacity:{1 if i < hi else .3}">' for i in range(n))
def t_stat(s):
    a, b = s['people']
    out = bg(.6) + LOGO + T(110, 80, 'Почему спрос гарантирован', 48, extra='opacity:.9')
    if b <= 4:
        out += f'<div class="l" style="left:110px;top:200px;font-size:300px;font-weight:800;letter-spacing:-6px;line-height:1">{s["big"].replace(" ", "&nbsp;")}</div>'
        out += P(116, 540, s['text'], 50, 900, 'font-weight:600') + people(b, a, 1150 if b == 2 else 1060, 210 if b == 2 else 320, 620 if b == 2 else 400, 330 if b == 2 else 190)
    else:
        out += f'<div class="l" style="left:110px;top:180px;font-size:260px;font-weight:800;letter-spacing:-6px;line-height:1">{s["big"].replace(" ", "&nbsp;")}</div>'
        out += P(116, 490, s['text'], 50, 1500, 'font-weight:600') + people(b, a, 116, 610, 250, 168)
    if s.get('small'): out += P(116, 700, s['small'], 38, extra='opacity:.9')
    if s.get('chip'): out += f'<div class="l card" style="left:110px;top:{745 if b <= 4 else 880}px;width:880px;padding:26px 34px;font-size:36px;font-weight:600;line-height:1.25">{s["chip"]}</div>'
    if s.get('note'): out += f'<div class="l" id="note">{s["note"]}</div>'
    return out + foot(src=s['src'], bad=False)

def t_growth(s):
    out = bg(.6) + LOGO + T(110, 80, 'Почему спрос гарантирован', 48, extra='opacity:.9')
    out += '''<svg class="l chart" style="left:900px;top:150px" width="920" height="480" viewBox="0 0 1000 640" preserveAspectRatio="none"><defs><linearGradient id="g" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>
    <path d="M20 600 C 240 560, 400 500, 540 400 S 800 180, 940 70 L940 640 L20 640Z" fill="url(#g)"/><path d="M20 600 C 240 560, 400 500, 540 400 S 800 180, 940 70" fill="none" stroke="#fff" stroke-width="10" stroke-linecap="round"/><circle cx="940" cy="70" r="24" fill="#fff"/></svg>'''
    out += f'<div class="l" style="left:110px;top:200px;font-size:300px;font-weight:800;letter-spacing:-6px;line-height:1">+13%</div>'
    out += P(116, 540, 'рост заболеваемости органов ЖКТ в России', 46, 720, 'font-weight:600')
    for i, (b, t) in enumerate([('1 из 2', 'функциональные расстройства ЖКТ'), ('1 из 4', 'диарея на фоне антибиотиков'), ('1 из 10', 'синдром раздражённого кишечника')]):
        out += f'<div class="l card" style="left:{110+i*580}px;top:720px;width:540px;height:150px;padding:20px 28px;display:flex;gap:22px;align-items:center;background:rgba(10,60,140,.35)"><div style="font-size:52px;font-weight:800;white-space:nowrap">{b}</div><div style="font-size:28px;line-height:1.2">{t}</div></div>'
    return out + f'<div class="l" id="note">{s["note"]}</div>'

def t_word(s):
    return bg() + LOGO + '<img class="l glow" src="layers/g_microbiota_cut.png" style="left:460px;top:40px;width:1000px;opacity:.6">' + \
        '<div class="l" style="left:0;right:0;top:400px;text-align:center;font-size:230px;font-weight:800;letter-spacing:22px">БИОТИКИ</div>'

def t_branches(s):
    out = bg() + LOGO + T(110, 70, 'Биотики —', 72) + P(114, 160, 'инструменты поддержки микробиоты и связанных с ней функций организма', 42, 1400, 'font-weight:600')
    out += '<img class="l glow" src="layers/g_microbiota_cut.png" style="left:710px;top:390px;width:500px">'
    out += '''<svg class="l deco" style="left:0;top:0" width="1920" height="1080"><g fill="none" stroke="#fff" stroke-width="4" stroke-opacity=".85"><path d="M830 560 C 770 520, 730 470, 680 430"/><path d="M830 720 C 770 760, 730 790, 680 810"/><path d="M1090 560 C 1150 520, 1190 470, 1240 430"/><path d="M1090 720 C 1150 760, 1190 790, 1240 810"/></g></svg>'''
    nodes = [(560, 400, 'g_probio_cut', 'Пробиотики', 'r'), (560, 800, 'g_prebio_cut', 'Пребиотики', 'r'), (1360, 400, 'g_synbio_cut', 'Синбиотики', 'l'), (1360, 800, 'g_metab_cut', 'Метабиотики', 'l')]
    for cx, cy, img, lab, side in nodes:
        out += f'<div class="l" style="left:{cx-120}px;top:{cy-120}px;width:240px;height:240px;border-radius:50%;border:4px solid #fff;background:rgba(255,255,255,.12);display:flex;align-items:center;justify-content:center"><img src="layers/{img}.png" style="width:190px;height:190px;object-fit:contain"></div>'
        lx = cx - 140 - 340 if side == 'r' else cx + 140
        out += f'<div class="l T" style="left:{lx}px;top:{cy-24}px;width:340px;font-size:38px;text-align:{"right" if side == "r" else "left"}">{lab}</div>'
    return out

CARDS = [('Пробиотики', 'живые микроорганизмы'), ('Пребиотики', 'условия для роста собственной полезной микробиоты'), ('Синбиотики', 'пробиотики + пребиотики'), ('Метабиотики', 'готовые продукты жизнедеятельности бактерий')]
def t_cards4(s):
    imgs = ['g_probio_cut', 'g_prebio_cut', 'g_synbio_cut', 'g_metab_cut']
    out = bg() + LOGO + T(110, 70, 'Биотики — в чём разница', 64)
    for i, (h, t) in enumerate(CARDS):
        act = i == s['active']; x = 110 + i * 435
        sty = 'background:rgba(255,255,255,.24);border-color:#fff;transform:scale(1.05);box-shadow:0 0 60px rgba(160,230,255,.45)' if act else 'opacity:.45'
        out += f'<div class="l card" style="left:{x}px;top:200px;width:400px;height:700px;padding:30px 34px;{sty}">' \
               f'<img src="layers/{imgs[i]}.png" style="display:block;width:300px;height:300px;object-fit:contain;margin:0 auto 26px;filter:drop-shadow(0 20px 24px rgba(0,20,60,.4))">' \
               f'<div style="font-size:44px;font-weight:800;margin-bottom:18px">{h}</div><div style="font-size:31px;line-height:1.3">{t}</div></div>'
    return out + foot(src='Ардатская М. Д. и др. Метабиотики как естественное развитие пробиотической концепции // Трудный пациент. 2017. № 6–7', bad=False)

def t_metabio(s):
    out = bg(.6) + LOGO + '<div class="l card" style="left:110px;top:150px;width:1000px;height:500px;padding:54px 60px;background:rgba(255,255,255,.2);border-color:#fff">' \
        '<div class="T" style="font-size:80px;margin-bottom:26px">Метабиотики</div><div style="font-size:44px;line-height:1.3;margin-bottom:36px">содержат готовые продукты<br>жизнедеятельности бактерий</div>' \
        '<div class="row"><div class="ck">✓</div><div style="font-size:46px;font-weight:700">готовы действовать сразу</div></div></div>'
    if s.get('pack'):
        out += '<div class="l deco" style="left:1170px;top:110px;width:680px;height:560px;border-radius:50%;background:radial-gradient(circle,rgba(255,255,255,.3),rgba(255,255,255,0) 65%)"></div>' + pack(1250, 250, 560) + \
               '<div class="l" style="left:1250px;top:150px;width:560px;text-align:center"><span style="display:inline-block;background:#fff;color:#0A63B3;font-weight:800;font-size:38px;padding:14px 32px;border-radius:44px">МЕТАБИОТИК</span></div>'
    else:
        out += '<div class="l deco" style="left:1140px;top:110px;width:720px;height:620px;border-radius:50%;background:radial-gradient(circle,rgba(255,255,255,.3),rgba(255,255,255,0) 65%)"></div><img class="l pk" src="layers/g_metab_cut.png" style="left:1240px;top:150px;width:540px">'
    chips = [('95–97%', 'доходят до толстого кишечника'), ('Не конфликтуют', 'с микробиотой кишечника'), ('Сразу', 'начало действия'), ('Можно', 'вместе с антибиотиками*')]
    for i, (b, t) in enumerate(chips):
        x = 110 + i * 435
        out += f'<div class="l card" style="left:{x}px;top:680px;width:400px;height:230px;padding:24px 28px"><div style="font-size:42px;font-weight:800;line-height:1.05;margin-bottom:10px">{b}</div><div style="font-size:30px;line-height:1.2">{t}</div></div>'
    src = 'Ардатская М. Д. и др. // Трудный пациент. 2017. № 6–7; * действие не зависит от жизнеспособности бактерий'
    return out + (foot(src=src) if s.get('pack') else foot(src=src, bad=False))

def t_clocks(s):
    out = bg() + LOGO + T(110, 70, 'Метабиотик начинает<br>действовать сразу', 64)
    out += f'<div class="l" style="left:1420px;top:170px">{ring(300, "i_clock_cut.png")}</div>'
    x0, x1 = 520, 1800; hx = lambda h: x0 + (x1 - x0) * h / 12
    out += f'<div class="l" style="left:{x0}px;top:820px;width:{x1-x0}px;height:3px;background:rgba(255,255,255,.6)"></div>'
    for h in range(0, 13, 2):
        out += f'<div class="l" style="left:{hx(h)-40:.0f}px;top:836px;width:80px;text-align:center;font-size:30px;font-weight:600">{h} ч</div><div class="l" style="left:{hx(h)-1:.0f}px;top:810px;width:3px;height:22px;background:#fff"></div>'
    out += f'<div class="l T" style="left:110px;top:520px;width:380px;font-size:44px">Метабиотик</div><div class="l deco" style="left:{x0}px;top:510px;width:{x1-x0}px;height:76px;border-radius:38px;background:linear-gradient(90deg,#fff,rgba(255,255,255,.75))"></div>'
    out += f'<div class="l" style="left:{x0+30}px;top:522px;font-size:40px;font-weight:800;color:#0A63B3">действует сразу ✓</div>'
    out += f'<div class="l T" style="left:110px;top:660px;width:380px;font-size:44px;opacity:.8">Пробиотик</div><div class="l deco" style="left:{x0}px;top:650px;width:{hx(8)-x0-14:.0f}px;height:76px;border-radius:38px;border:3px dashed rgba(255,255,255,.6)"></div>'
    out += f'<div class="l" style="left:{x0+30}px;top:664px;font-size:34px;font-weight:600;opacity:.85">активация…</div><div class="l deco" style="left:{hx(8):.0f}px;top:650px;width:{hx(12)-hx(8):.0f}px;height:76px;border-radius:38px;background:rgba(255,255,255,.45)"></div>'
    out += f'<div class="l" style="left:{hx(8)+24:.0f}px;top:664px;font-size:34px;font-weight:700">через 8–10 ч</div>'
    return out + foot(src='Ардатская М. Д. и др. // Трудный пациент. 2017. № 6–7; Аджигайтканова С. К. // РМЖ. 2007. № 2. С. 73', bad=False).replace('top:946px', 'top:950px')

def t_table(s):
    rows = [('Доходит до толстого кишечника', '95–97%<br><small>в неизменном виде</small>', 'только 1 из 1 000 000<br><small>живых клеток</small>'), ('Взаимодействие с микробиотой', 'Не конфликтует', 'Конфликтует'),
            ('Начало действия', 'Сразу<br><small>готовые метаболиты</small>', 'Через 8–10 часов<br><small>после активации</small>'), ('С антибиотиками', 'Можно использовать*', 'Чувствительны<br><small>к большинству антибиотиков</small>')]
    out = bg() + LOGO + T(110, 60, 'Метабиотик или пробиотик', 56) + '<style>small{font-size:.75em;font-weight:500}</style>'
    out += '<div class="l card deco" style="left:720px;top:160px;width:560px;height:740px;background:rgba(255,255,255,.22);border-color:#fff"></div>'
    out += '<div class="l T" style="left:720px;top:180px;width:560px;text-align:center;font-size:40px">Метабиотик</div><div class="l T" style="left:1310px;top:180px;width:520px;text-align:center;font-size:40px;opacity:.7">Пробиотик</div>'
    for i, (a, b, c) in enumerate(rows):
        y = 270 + i * 152
        if i: out += f'<div class="l" style="left:110px;top:{y-20}px;width:1720px;height:2px;background:rgba(255,255,255,.28)"></div>'
        out += f'<div class="l" style="left:110px;top:{y}px;width:580px;font-size:36px;font-weight:600;line-height:1.2">{a}</div><div class="l" style="left:720px;top:{y}px;width:560px;text-align:center;font-size:40px;font-weight:800;line-height:1.15">{b}</div><div class="l" style="left:1310px;top:{y}px;width:520px;text-align:center;font-size:36px;line-height:1.15;opacity:.75">{c}</div>'
    out += '<div class="l" style="left:110px;top:900px;width:1720px;font-size:24px">* действие метабиотиков не зависит от жизнеспособности бактерий — могут применяться одновременно с антибиотикотерапией</div>'
    return out + foot(src='Ардатская М. Д. и др. // Трудный пациент. 2017; Успенский Ю. П. и др. // Фарматека. 2015. № 2; Аджигайтканова С. К. // РМЖ. 2007', bad=False).replace('top:946px', 'top:950px')

def t_capsule(s):
    st = s['stage']
    if st == 1:
        return bg() + LOGO + '<div class="l deco" style="left:460px;top:60px;width:1000px;height:1000px;border-radius:50%;background:radial-gradient(circle,rgba(255,255,255,.4),rgba(255,255,255,0) 62%)"></div>' + \
            '<img class="l pk" src="layers/g_capsule_cut.png" style="left:680px;top:90px;width:560px">' + T(0, 760, 'Больше, чем пробиотик', 84, extra='right:0;text-align:center') + foot()
    if st == 2:
        out = bg() + LOGO + T(110, 70, 'Три компонента в одной капсуле', 60)
        out += '<img class="l pk" src="layers/g_capsule_open_cut.png" style="left:410px;top:150px;width:1100px">'
        leg = [('#2F55C8', 'Метаболиты', ' <i style="font-weight:400">Bacillus subtilis</i>'), ('#F2A51C', 'Пребиотик', ''), ('#E8EDF2', 'Сорбент', ' <span style="font-weight:400">цеолит</span>')]
        out += '<div class="l" style="left:110px;right:110px;top:800px;display:flex;justify-content:center;gap:70px">' + ''.join(
            f'<div style="display:flex;align-items:center;gap:18px;font-size:42px;font-weight:700"><span style="width:40px;height:40px;border-radius:50%;background:{c};border:4px solid #fff;display:inline-block"></span>{a}{b}</div>' for c, a, b in leg) + '</div>'
        return out + foot()
    out = bg(.6) + LOGO + T(110, 70, 'Комплексный подход', 64)
    out += '<svg class="l deco" style="left:0;top:0" width="1920" height="1080"><path d="M330 640 C 640 360, 1280 360, 1590 640" fill="none" stroke="#fff" stroke-width="4" stroke-dasharray="2 16" stroke-linecap="round"/></svg>'
    for x, y, img, t in [(130, 430, 'g_metab_cut', 'Метаболиты'), (735, 230, 'g_prebio_cut', 'Пребиотик'), (1340, 430, 'g_zeolite_cut', 'Сорбент')]:
        out += f'<img class="l pk" src="layers/{img}.png" style="left:{x}px;top:{y}px;width:450px"><div class="l T" style="left:{x}px;top:{y+460}px;width:450px;text-align:center;font-size:44px">{t}</div>'
    return out

COMP = {'metab': ('g_metab_cut', 'Активные метаболиты', 'Bacillus subtilis', ['восстанавливают нормальную микрофлору кишечника', 'угнетают патогенные и условно-патогенные микроорганизмы', 'обладают иммуномодулирующим действием']),
        'prebio': ('g_prebio_cut', 'Пребиотик', 'гидролизат соевой муки', ['создаёт благоприятные условия для роста собственной нормальной микробиоты кишечника']),
        'zeo': ('g_zeolite_cut', 'Природный сорбент', 'цеолит', ['сорбирует и выводит шлаки и токсины, не взаимодействуя с витаминами, аминокислотами, белками', 'адсорбирует избыточное количество воды'])}
def t_component(s):
    img, h, sub, pts = COMP[s['c']]; n = {'metab': 1, 'prebio': 2, 'zeo': 3}[s['c']]
    out = bg(.5) + LOGO + '<div class="l deco" style="left:110px;top:140px;width:760px;height:760px;border-radius:50%;background:radial-gradient(circle,rgba(255,255,255,.3),rgba(255,255,255,0) 66%)"></div>'
    out += f'<img class="l pk" src="layers/{img}.png" style="left:170px;top:200px;width:640px">'
    out += P(940, 150, f'Компонент {n} из 3', 34, extra='opacity:.85;font-weight:700') + T(940, 210, h, 70, 900) + P(944, 300 + (78 if len(h) > 16 else 0), sub, 44, extra='font-style:italic')
    y = 440 + (60 if len(h) > 16 else 0)
    for p in pts:
        out += f'<div class="l row" style="left:940px;top:{y}px;width:900px;gap:24px"><div class="ck" style="flex-basis:70px;height:70px;font-size:42px">✓</div><div style="font-size:38px;line-height:1.22">{p}</div></div>'; y += 150
    return out + foot(src='Плотникова Е. Ю. // РМЖ. Медицинское обозрение. 2018. № 3. С. 39–44; Павленко В. В. и др. // Современные проблемы науки и образования. 2015. № 5', bad=False)

def t_three(s):
    out = bg(.5) + LOGO + T(110, 70, 'Три направления поддержки', 64)
    for i, (img, t) in enumerate([('g_metab_cut', 'Нормализуют<br>микрофлору'), ('g_prebio_cut', 'Питают<br>собственную<br>микробиоту'), ('g_zeolite_cut', 'Связывают<br>и выводят<br>нежелательное')]):
        x = 140 + i * 560
        out += f'<img class="l pk" src="layers/{img}.png" style="left:{x+20}px;top:190px;width:440px"><div class="l" style="left:{x}px;top:660px;width:480px;text-align:center;font-size:42px;font-weight:700;line-height:1.15">{t}</div>'
    return out + foot()

STEPS = [('Доставка', 'цеолит несёт метаболиты и пребиотик'), ('Высвобождение', 'компоненты постепенно отделяются по ходу кишечника'), ('Сорбция', 'освободившиеся поры связывают и выводят лишнее')]
def t_zeolite(s):
    out = bg() + LOGO + T(110, 60, 'Как работает Бактистатин', 60)
    out += f'<div class="l win" style="left:110px;top:170px;width:1700px;height:460px;background:#fff"><img src="layers/{s["frame"]}.png" style="object-position:50% 50%"></div>'
    for i, (h, t) in enumerate(STEPS):
        x = 110 + i * 580; act = i + 1 == s['step']
        out += f'<div class="l" style="left:{x}px;top:670px;width:550px;opacity:{1 if act else .4}"><div class="row" style="gap:22px"><div style="flex:0 0 84px;height:84px;border-radius:50%;border:4px solid #fff;font-size:46px;font-weight:800;display:flex;align-items:center;justify-content:center;{"background:#fff;color:#0A63B3" if act else ""}">{i+1}</div><div class="T" style="font-size:36px">{h}</div></div><div style="font-size:34px;line-height:1.25;margin-top:14px">{t}</div></div>'
    return out + foot(src='Листок-вкладыш БАД «Бактистатин», СГР № RU.77.99.88.003.R.000832.03.26 от 19.03.2026; патент RU2287335C1')

def t_grid6(s):
    items = [('wow/w_cu_customer.png', '78% 30%', 'Курс антибиотиков'), ('wow/w_cu_man.png', '78% 30%', 'Дискомфорт в животе'), ('layers/p9_diet.png', '50% 30%', 'Несбалансированное питание'),
             ('wow/w_cu_travel.png', '78% 30%', 'Поездки'), ('layers/p7_skin.png', '18% 35%', 'Несовершенства кожи'), ('layers/p6_cold.png', '24% 35%', 'Контакт с заболевшими ОРВИ')]
    out = bg() + LOGO + T(110, 60, 'Разные запросы', 60)
    for i, (p, pos, lab) in enumerate(items):
        x, y = 110 + (i % 3) * 580, 160 + (i // 3) * 385
        out += win(p, x, y, 540, 290, pos).replace('border-radius:40px', 'border-radius:28px') if False else win(p, x, y, 540, 290, pos)
        out += f'<div class="l" style="left:{x}px;top:{y+298}px;width:540px;font-size:32px;font-weight:700">{lab}</div>'
    return out + foot()

def t_answer(s):
    out = bg(.5) + LOGO + T(110, 120, s['title'], 64, 680)
    y = 360
    for b, t in s['claims']:
        out += ck(b, t, 110, y, 640, 38); y += 180
    out += win(WINL + s['photo'] + '.png', 800, 150, 1020, 700, '50% 42%')
    out += pack(110, 730, 300)
    if s.get('tag'): out += f'<div class="l" style="left:800px;top:868px;background:#fff;color:#0A63B3;font-weight:700;font-size:28px;padding:10px 26px;border-radius:40px">{s["tag"]}</div>'
    return out + foot()

def t_receipt(s):
    lines = ['Антибиотики', 'Энтеросорбенты', 'Средства для пищеварения', 'Противодиарейные', 'Слабительные', 'Ферменты', 'Дерматологические средства', 'Успокоительные', 'Аптечка путешественника']
    out = bg(.5) + LOGO + T(1000, 170, 'К чему<br>предложить?', 84)
    out += '<div class="l" style="left:150px;top:50px;width:700px;height:880px;background:#fff;border-radius:8px 8px 0 0;box-shadow:0 30px 60px rgba(0,20,60,.4);color:#0A4E95;padding:40px 50px;font-family:\'JetBrains Mono\',monospace">'
    out += '<div style="text-align:center;font-size:34px;font-weight:800;letter-spacing:6px;margin-bottom:24px">ЧЕК</div><div style="border-top:3px dashed #9BB7D9;margin-bottom:18px"></div>'
    out += ''.join(f'<div style="font-size:33px;line-height:1.55">{l}</div>' for l in lines)
    if s.get('plus'): out += '<div style="border-top:3px dashed #9BB7D9;margin:14px 0 12px"></div><div style="font-size:38px;font-weight:800;color:#fff;background:#0A63B3;padding:10px 18px;border-radius:12px">+ БАКТИСТАТИН</div>'
    out += '</div>'
    if s.get('plus'): return out + P(1004, 430, 'Выявите дополнительную потребность и предложите комплексную поддержку кишечника', 40, 820) + pack(1200, 640, 440) + foot()
    return out + P(1004, 430, 'Запрос на поддержку кишечника не всегда звучит напрямую', 40, 820) + win('wow/w_cu_customer.png', 1004, 600, 820, 300, '78% 30%')

def t_dosage(s):
    out = bg(.5) + LOGO + T(110, 70, 'Способ применения', 72)
    cols = [('i_person_cut.png', 'Взрослым', '1–2 капсулы', '2–3 раза в день во время еды', 2), ('i_child_cut.png', 'Детям с 6 лет', '1 капсула', '2 раза в день во время еды', 1), ('i_meal_cut.png', 'Курс', '2–3 недели', 'рекомендуемая продолжительность', 0)]
    for i, (icn, h, big, t, caps) in enumerate(cols):
        x = 110 + i * 580
        out += f'<div class="l card" style="left:{x}px;top:200px;width:540px;height:700px;padding:40px 42px">{ring(120, icn)}<div style="font-size:44px;font-weight:700;margin:30px 0 10px">{h}</div><div style="font-size:60px;font-weight:800;margin-bottom:12px;white-space:nowrap">{big}</div><div style="font-size:34px;line-height:1.3">{t}</div></div>'
        if caps:
            for c in range(caps):
                out += f'<img class="l pk" src="layers/g_capsule_cut.png" style="left:{x+50+c*150}px;top:700px;width:160px;transform:rotate({-30+c*14}deg)">'
            out += f'<div class="l" style="left:{x+50+caps*150+40}px;top:745px;font-size:52px;font-weight:800">× {"2–3" if caps == 2 else "2"}</div>'
        else:
            for d in range(21):
                cx, cy = x + 52 + (d % 7) * 64, 650 + (d // 7) * 64
                fill = '#fff' if d < 14 else 'rgba(255,255,255,.35)'
                out += f'<div class="l" style="left:{cx}px;top:{cy}px;width:46px;height:46px;border-radius:12px;background:{fill}"></div>'
            out += f'<div class="l" style="left:{x+52}px;top:850px;font-size:26px;opacity:.9">14–21 день</div>'
    return out + foot()

def t_final(s):
    return bg() + swirl(760, 480, 1.0, 1) + swirl(760, 480, 1.0, .9, 'mix-blend-mode:screen;filter:brightness(2.4)') + LOGO + \
        T(110, 220, 'Бактистатин<sup style="font-size:.4em;vertical-align:top">®</sup>', 120) + P(116, 360, 'больше, чем пробиотик!', 60, extra='font-weight:700') + \
        P(116, 470, 'Активные метаболиты, сорбент и пребиотик в одной капсуле', 38, 860) + P(116, 620, 'Будьте уверены в своих планах<br>с Бактистатином!', 46, extra='font-weight:700') + \
        packs2(1010, 450, 560) + foot(info=True).replace('id="src"', 'id="src" style="top:888px"')

def render(s): return f'<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="sb2.css"></head><body>{globals()["t_" + s["tpl"]](s)}</body></html>'
if __name__ == '__main__':
    S = json.load(open(os.path.join(B, 'shots2.json')))
    for s in S: open(os.path.join(B, 'v2_' + s['id'].replace('.', '_') + '.html'), 'w').write(render(s))
    print(len(S))
