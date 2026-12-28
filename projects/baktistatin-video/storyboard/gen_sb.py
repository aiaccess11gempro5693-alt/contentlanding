"""Раскадровка Бактистатин: генерация кадров 1920×1080 из shots.json. Запуск: python gen_sb.py"""
import json, os
B = os.path.dirname(os.path.abspath(__file__))
F = '../styles/final/layers/'
SRC_LV = 'Листок-вкладыш БАД «Бактистатин», СГР № RU.77.99.88.003.R.000832.03.26 от 19.03.2026'
BAD = '<div class="l" id="bad">БАД. НЕ ЯВЛЯЕТСЯ ЛЕКАРСТВЕННЫМ СРЕДСТВОМ</div>'

def bg(swirl=False, glow=True):
    s = f'<img class="l full" src="{F}bg_gradient.png">'
    if glow: s += f'<img class="l full" src="{F}glow.png" style="opacity:.85">'
    if swirl: s += f'<img class="l full" src="{F}swirl_watermark.png" style="opacity:{swirl if isinstance(swirl,float) else 1}">'
    s += f'<img class="l" src="{F}bottom_shade.png" style="left:0;top:720px;width:1920px;height:360px">'
    return s

def shade(): return f'<img class="l" src="{F}bottom_shade.png" style="left:0;top:720px;width:1920px;height:360px">'
LOGO = f'<img class="l" id="logo" src="{F}logo_nizhpharm_white.png">'
def foot(src=None, bad=True, info=False):
    s = ''
    if src: s += f'<div class="l" id="src">{src}</div>'
    if info: s += '<div class="l" id="info" style="top:%dpx">Информация для медицинских и фармацевтических работников</div>' % (1000 if not bad else 930)
    if bad: s += BAD
    return s
def pack(x, y, w, n=20): return f'<img class="l pk" src="{F}pack{n}.png" style="left:{x}px;top:{y}px;width:{w}px">'
def packs2(x, y, w): return pack(x + int(w*.42), y - int(w*.13), w, 60) + pack(x, y, w, 20)
def ring(x, y, d, icon): return f'<div class="l ring" style="left:{x}px;top:{y}px;width:{d}px;height:{d}px"><img src="layers/{icon}"></div>'
def txt(x, y, html, cls='h1', w=None, style=''):
    ws = f'width:{w}px;' if w else ''
    return f'<div class="l {cls}" style="left:{x}px;top:{y}px;{ws}{style}">{html}</div>'
def photo_full(p, pos='50% 40%'): return f'<img class="l full" src="layers/{p}.png" style="object-fit:cover;object-position:{pos}">'
def photo_win(p, x, y, w, h, pos='50% 40%'): return f'<div class="l photo" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><img src="layers/{p}.png" style="object-position:{pos}"></div>'

ICON = {'stress':'i_stress_cut.png','pills':'i_pills_cut.png','germ':'i_germ_cut.png','burger':'i_burger_cut.png','virus':'i_virus_cut.png',
        'chronic':'i_chronic_cut.png','shield':'i_shield_cut.png','clock':'i_clock_cut.png','person':'i_person_cut.png','child':'i_child_cut.png','meal':'i_meal_cut.png','leaf':'i_leaf_cut.png'}

def T_opening(s):
    return bg(swirl=True) + LOGO + txt(110, 330, 'БАКТИСТАТИН<sup style="font-size:.45em">®</sup>', 'h1', style='font-size:120px;letter-spacing:2px') + \
        txt(116, 490, 'больше, чем пробиотик', 'lead', style='font-size:52px') + txt(116, 600, 'Обучающее видео для фармацевтов', 'lead', style='font-size:34px;opacity:.85') + \
        packs2(1080, 470, 560) + foot(info=True)

def T_dialog(s):
    return photo_full(s['photo']) + f'<div class="l" style="left:0;top:880px;width:1920px;height:200px;background:linear-gradient(0deg,rgba(8,70,150,.92),rgba(8,70,150,0))"></div>' + \
        f'<div class="l bubble" style="left:560px;top:60px;width:760px">{s["bubble"]}</div>' + \
        '<div class="l" style="left:640px;top:236px;width:0;height:0;border:26px solid transparent;border-top:30px solid #fff;border-left:30px solid #fff;filter:drop-shadow(0 6px 6px rgba(0,0,0,.15))"></div>' + LOGO.replace('id="logo"', 'id="logo" style="filter:drop-shadow(0 2px 8px rgba(0,30,80,.6))"')

def T_triptych(s):
    out = bg(glow=True) + txt(110, 70, s['title'], 'h2')
    xs = [90, 690, 1290]
    pos = ['22% 40%', '28% 40%', '24% 40%']
    for i, p in enumerate(s['photos']):
        out += photo_win(p, xs[i], 200, 540, 680, pos[i])
    out += f'<img class="l full" src="{F}swirl_watermark.png" style="opacity:.25">' + LOGO
    return out

def T_shelf(s):
    return photo_full(s['photo'], '70% 40%') + '<div class="l" style="left:0;top:0;width:860px;height:1080px;background:linear-gradient(90deg,rgba(8,80,165,.95) 0%,rgba(8,80,165,.85) 70%,rgba(8,80,165,0) 100%)"></div>' + \
        txt(110, 330, s['title'], 'h1', w=700, style='font-size:64px') + LOGO.replace('id="logo"', 'id="logo" style="filter:drop-shadow(0 2px 8px rgba(0,30,80,.6))"')

def T_title(s):
    return bg(swirl=True) + LOGO + txt(110, 330, s['title'], 'h1', w=880, style='font-size:76px') + packs2(1080, 440, 580) + foot(SRC_LV)

def T_intestine(s):
    st = s['stage']
    out = bg() + LOGO + txt(110, 70, s['title'], 'h2', w=1400)
    cx, cy, d = 960, 560, (480 if st in (3, 4) else 620)
    if st == 2: cx = 1180
    out += f'<img class="l glowimg" src="layers/g_intestine_cut.png" style="left:{cx-d//2}px;top:{cy-d//2}px;width:{d}px">'
    if st == 2:
        out += ring(cx - 120, cy - 120, 240, ICON['shield']).replace('class="l ring"', 'class="l ring" style0') if False else ''
        out += f'<img class="l" src="layers/i_shield_cut.png" style="left:{cx+170}px;top:{cy-300}px;width:170px;opacity:.95">'
        out += txt(110, 330, s['stat'], 'h1', style='font-size:150px;font-weight:800') + txt(116, 520, s['statText'], 'lead', style='font-size:40px')
        out += f'<div class="l" id="src">{s["src"]}</div>'
    if st in (3, 4):
        items = [('stress', 'Стресс'), ('pills', 'Антибиотики'), ('germ', 'Кишечные<br>инфекции'), ('burger', 'Неправильное<br>питание'), ('virus', 'Частые ОРВИ'), ('chronic', 'Хронические<br>заболевания')]
        import math
        R = 400
        for i, (ic, lab) in enumerate(items):
            a = math.radians(-90 + i * 60 + 30)
            x, y = cx + R * 1.62 * math.cos(a), cy + R * .80 * math.sin(a)
            op = ' dim' if st == 4 else ''
            out += f'<div class="l{op}" style="left:{x-80:.0f}px;top:{y-80:.0f}px;width:160px;text-align:center">' \
                   f'<div class="ring" style="width:128px;height:128px;margin:0 auto 12px"><img src="layers/{ICON[ic]}"></div>' \
                   f'<div style="font-size:28px;font-weight:600;line-height:1.15;width:260px;margin-left:-50px">{lab}</div></div>'
        out += '<div class="l" style="left:0;right:0;top:1030px;text-align:center;font-size:22px;opacity:.8">ОРВИ — острые респираторные вирусные инфекции</div>'
    return out

def people_row(n, hi, x, y, size):
    s = ''
    for i in range(n):
        op = 1 if i < hi else .35
        s += f'<img class="l" src="layers/i_person_cut.png" style="left:{x + i*size*0.72:.0f}px;top:{y}px;height:{size}px;opacity:{op}">'
    return s

def T_stat(s):
    a, b = s['people']
    out = bg(swirl=.5) + LOGO + txt(110, 70, 'Почему спрос в категории гарантирован', 'h2', style='font-size:46px;opacity:.9')
    out += txt(110, 250, s['big'], 'h1', style='font-size:220px;font-weight:800;letter-spacing:-4px')
    out += txt(116, 520, s['text'], 'lead', style='font-size:44px;font-weight:500')
    if s.get('small'): out += txt(116, 660, s['small'], 'lead', style='font-size:34px;opacity:.85')
    if b <= 4: out += people_row(b, a, 1000, 300, 230)
    else: out += people_row(b, a, 116, 640, 190)
    if s.get('note'): out += '<div class="l" style="left:0;right:0;top:900px;text-align:center;font-size:24px;opacity:.85">%s</div>' % s['note']
    out += f'<div class="l" id="src">{s["src"]}</div>'
    return out

def T_growth(s):
    out = bg(swirl=.5) + LOGO + txt(110, 70, 'Почему спрос в категории гарантирован', 'h2', style='font-size:46px;opacity:.9')
    out += '''<svg class="l" style="left:860px;top:200px" width="960" height="620"><defs><linearGradient id="g" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>
    <path d="M20 560 C 220 520, 380 470, 520 380 S 760 180, 900 80 L900 600 L20 600Z" fill="url(#g)"/>
    <path d="M20 560 C 220 520, 380 470, 520 380 S 760 180, 900 80" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round"/>
    <circle cx="900" cy="80" r="20" fill="#fff"/></svg>'''
    out += txt(110, 280, s['big'], 'h1', style='font-size:220px;font-weight:800') + txt(116, 540, s['text'], 'lead', w=700, style='font-size:44px;font-weight:500')
    out += '<div class="l" style="left:0;right:0;top:900px;text-align:center;font-size:24px;opacity:.85">%s</div>' % s['note']
    return out

def T_word(s):
    return bg() + LOGO + f'<img class="l glowimg" src="layers/g_microbiota_cut.png" style="left:560px;top:140px;width:800px;opacity:.55">' + \
        f'<div class="l" style="left:0;right:0;top:420px;text-align:center;font-size:190px;font-weight:800;letter-spacing:18px">{s["word"]}</div>'

def T_branches(s):
    out = bg() + LOGO + txt(110, 70, s['title'], 'h2', w=1300, style='font-size:48px')
    out += '<img class="l glowimg" src="layers/g_microbiota_cut.png" style="left:735px;top:320px;width:450px">'
    out += '''<svg class="l" style="left:0;top:0" width="1920" height="1080"><g fill="none" stroke="#fff" stroke-width="3" stroke-opacity=".8">
    <path d="M820 520 C 600 470, 450 420, 330 380"/><path d="M820 640 C 600 700, 450 760, 330 800"/><path d="M1100 520 C 1320 470, 1470 420, 1590 380"/><path d="M1100 640 C 1320 700, 1470 760, 1590 800"/></g>
    <g fill="none" stroke="#fff" stroke-width="3"><circle cx="270" cy="370" r="60"/><circle cx="270" cy="810" r="60"/><circle cx="1650" cy="370" r="60"/><circle cx="1650" cy="810" r="60"/></g></svg>'''
    return out

CARDS = [('Пробиотики', 'живые микроорганизмы'), ('Пребиотики', 'условия для роста собственной полезной микробиоты'),
         ('Синбиотики', 'пробиотики + пребиотики'), ('Метабиотики', 'готовые продукты жизнедеятельности бактерий')]
def T_cards4(s):
    out = bg() + LOGO + txt(110, 70, 'Биотики — в чём разница', 'h2')
    for i, (h, t) in enumerate(CARDS):
        x = 90 + i * 445
        act = i == s['active']
        sty = 'background:rgba(255,255,255,.22);border-color:#fff;transform:scale(1.06)' if act else 'opacity:.45'
        out += f'<div class="l card" style="left:{x}px;top:300px;width:405px;height:480px;padding:40px 34px;{sty}">' \
               f'<div style="font-size:42px;font-weight:700;margin-bottom:24px">{h}</div><div style="font-size:32px;line-height:1.3">{t}</div></div>'
    return out

def T_metabio(s):
    out = bg(swirl=.6) + LOGO + '<div class="l card" style="left:110px;top:200px;width:980px;height:620px;padding:60px 60px;background:rgba(255,255,255,.18);border-color:#fff">' \
        '<div style="font-size:72px;font-weight:800;margin-bottom:30px">Метабиотики</div>' \
        '<div style="font-size:40px;line-height:1.3;margin-bottom:40px">содержат готовые продукты<br>жизнедеятельности бактерий</div>' \
        '<div style="display:flex;gap:24px;align-items:center"><div class="ck">✓</div><div style="font-size:40px;font-weight:700">готовы действовать сразу</div></div></div>'
    out += '<img class="l glowimg" src="layers/g_microbiota_cut.png" style="left:1150px;top:200px;width:620px;opacity:.6">'
    if s.get('pack'):
        out += pack(1170, 380, 620) + '<div class="l" style="left:1240px;top:300px;background:#fff;color:#0A63B3;font-weight:800;font-size:34px;padding:12px 28px;border-radius:40px">МЕТАБИОТИК</div>' + foot(SRC_LV)
    return out

def T_clocks(s):
    out = bg() + LOGO + txt(110, 70, 'Метабиотик начинает действовать сразу', 'h2')
    for i, (h, t, op) in enumerate([('Метабиотик', 'сразу', 1), ('Пробиотик', 'через 8–10 часов<br>после активации', .6)]):
        x = 260 + i * 760
        out += f'<div class="l" style="left:{x}px;top:250px;width:620px;text-align:center;opacity:{op}">' \
               f'<div class="ring" style="width:330px;height:330px;margin:0 auto 40px"><img src="layers/i_clock_cut.png"></div>' \
               f'<div style="font-size:48px;font-weight:700">{h}</div><div style="font-size:38px;margin-top:10px">{t}</div></div>'
    out += '<div class="l" id="src">Ардатская М. Д. и др. // Трудный пациент. 2017. № 6–7; Аджигайтканова С. К. // РМЖ. 2007. № 2. С. 73</div>'
    return out

def T_table(s):
    rows = [('Доходит до толстого кишечника', '95–97%<br><small>в неизменном виде</small>', 'только 1 из 1 000 000<br><small>живых клеток</small>'),
            ('Взаимодействие с микробиотой', 'Не конфликтует', 'Конфликтует'),
            ('Начало действия', 'Сразу<br><small>готовые метаболиты</small>', 'Через 8–10 часов<br><small>после активации</small>'),
            ('С антибиотиками', 'Можно использовать*', 'Чувствительны<br><small>к большинству антибиотиков</small>')]
    out = bg() + LOGO + txt(110, 60, 'Метабиотик или пробиотик', 'h2')
    out += '<div class="l card" style="left:700px;top:170px;width:560px;height:730px;background:rgba(255,255,255,.2);border-color:#fff"></div>'
    out += '<div class="l" style="left:700px;top:190px;width:560px;text-align:center;font-size:36px;font-weight:800">МЕТАБИОТИК</div>'
    out += '<div class="l" style="left:1300px;top:190px;width:520px;text-align:center;font-size:36px;font-weight:600;opacity:.75">ПРОБИОТИК</div>'
    for i, (a, b, c) in enumerate(rows):
        y = 280 + i * 150
        out += f'<div class="l" style="left:110px;top:{y}px;width:560px;font-size:32px;line-height:1.2;font-weight:500">{a}</div>'
        out += f'<div class="l" style="left:700px;top:{y}px;width:560px;text-align:center;font-size:36px;font-weight:700;line-height:1.2">{b}</div>'
        out += f'<div class="l" style="left:1300px;top:{y}px;width:520px;text-align:center;font-size:32px;line-height:1.2;opacity:.75">{c}</div>'
        if i: out += f'<div class="l" style="left:110px;top:{y-22}px;width:1710px;height:2px;background:rgba(255,255,255,.25)"></div>'
    out += '<style>small{font-size:.72em;font-weight:400}</style>'
    out += '<div class="l" style="left:110px;top:900px;width:1700px;font-size:22px;opacity:.85">* действие метабиотиков не зависит от жизнеспособности бактерий — могут применяться одновременно с антибиотикотерапией</div>'
    out += '<div class="l" id="src" style="top:946px">Ардатская М. Д. и др. // Трудный пациент. 2017; Успенский Ю. П. и др. // Фарматека. 2015. № 2; Аджигайтканова С. К. // РМЖ. 2007</div>'
    return out

def T_capsule(s):
    st = s['stage']
    out = bg(swirl=.5 if st == 3 else False) + LOGO
    if st == 1:
        out += '<div class="l" style="left:560px;top:120px;width:800px;height:800px;border-radius:50%;background:radial-gradient(circle,rgba(255,255,255,.35),rgba(255,255,255,0) 65%)"></div>'
        out += '<img class="l pk" src="layers/g_capsule_cut.png" style="left:700px;top:240px;width:520px">'
        out += txt(110, 760, 'Больше, чем пробиотик', 'h1', style='font-size:64px') + foot(SRC_LV)
    elif st == 2:
        out += '<img class="l pk" src="layers/g_capsule_open_cut.png" style="left:410px;top:260px;width:1100px">'
        for x, y, t in [(330, 230, 'МЕТАБОЛИТЫ<br><span style="font-weight:400">Bacillus subtilis</span>'), (1250, 330, 'ПРЕБИОТИК'), (790, 790, 'СОРБЕНТ <span style="font-weight:400">цеолит</span>')]:
            out += f'<div class="l" style="left:{x}px;top:{y}px;width:340px;text-align:center;font-size:36px;font-weight:700;line-height:1.2">{t}</div>'
        out += txt(110, 70, 'Три компонента в одной капсуле', 'h2')
    else:
        out += txt(110, 70, 'Комплексный подход к поддержке кишечника', 'h2')
        out += '<svg class="l" style="left:0;top:0" width="1920" height="1080"><path d="M300 620 C 600 380, 1300 380, 1620 620" fill="none" stroke="#fff" stroke-width="3" stroke-dasharray="2 14" stroke-linecap="round"/></svg>'
        for x, y, img, t in [(170, 470, 'g_metab_cut', 'Метаболиты'), (760, 300, 'g_prebio_cut', 'Пребиотик'), (1350, 470, 'g_zeolite_cut', 'Сорбент')]:
            out += f'<img class="l pk" src="layers/{img}.png" style="left:{x}px;top:{y}px;width:400px">'
            out += f'<div class="l" style="left:{x}px;top:{y+410}px;width:400px;text-align:center;font-size:38px;font-weight:700">{t}</div>'
    return out

COMP = {'metab': ('g_metab_cut', 'Активные метаболиты', 'Bacillus subtilis', ['обеспечивают восстановление нормальной микрофлоры кишечника', 'угнетают патогенные и условно-патогенные микроорганизмы', 'обладают иммуномодулирующим действием']),
        'prebio': ('g_prebio_cut', 'Пребиотик', 'гидролизат соевой муки', ['обеспечивает благоприятные условия для роста собственной нормальной микробиоты кишечника']),
        'zeo': ('g_zeolite_cut', 'Природный сорбент', 'цеолит', ['сорбирует и выводит шлаки и токсины, не взаимодействуя с витаминами, аминокислотами, белками', 'адсорбирует избыточное количество воды'])}
def T_component(s):
    img, h, sub, pts = COMP[s['c']]
    n = {'metab': 1, 'prebio': 2, 'zeo': 3}[s['c']]
    out = bg(swirl=.4) + LOGO + f'<div class="l" style="left:180px;top:180px;width:640px;height:640px;border-radius:50%;background:radial-gradient(circle,rgba(255,255,255,.28),rgba(255,255,255,0) 68%)"></div>'
    out += f'<img class="l pk" src="layers/{img}.png" style="left:230px;top:230px;width:540px">'
    out += txt(960, 170, f'<span style="font-size:34px;opacity:.8;font-weight:600">Компонент {n} из 3</span>', 'lead')
    out += txt(960, 230, h, 'h1', w=860, style='font-size:64px') + txt(962, 310 + (0 if len(h) < 18 else 70), sub, 'lead', style='font-size:40px;font-style:italic;opacity:.9')
    y = 440
    for p in pts:
        out += f'<div class="l it" style="left:960px;top:{y}px;width:860px"><div class="ck" style="flex-basis:64px;height:64px;font-size:38px">✓</div><p style="font-size:34px">{p}</p></div>'
        y += 150
    out += '<div class="l" id="src">Плотникова Е. Ю. // РМЖ. Медицинское обозрение. 2018. № 3. С. 39–44; Павленко В. В. и др. // Современные проблемы науки и образования. 2015. № 5</div>'
    return out

def T_three(s):
    out = bg(swirl=.5) + LOGO + txt(110, 70, 'Три направления поддержки кишечника', 'h2')
    for i, (img, t) in enumerate([('g_metab_cut', 'Нормализуют<br>микрофлору'), ('g_prebio_cut', 'Питают собственную<br>микробиоту'), ('g_zeolite_cut', 'Связывают и выводят<br>нежелательное')]):
        x = 170 + i * 560
        out += f'<img class="l pk" src="layers/{img}.png" style="left:{x+60}px;top:220px;width:300px">'
        out += f'<div class="l" style="left:{x-30}px;top:540px;width:480px;text-align:center;font-size:36px;font-weight:600;line-height:1.2">{t}</div>'
    return out + pack(720, 680, 400) + foot(SRC_LV)

STEPS = [('Доставка полезных компонентов', 'цеолит — носитель метаболитов и пребиотика'), ('Постепенное высвобождение', 'компоненты высвобождаются по ходу кишечника'), ('Вывод нежелательных веществ', 'освобождённые поры связывают и выводят лишнее')]
def T_zeolite(s):
    out = bg() + LOGO + txt(110, 60, 'Как работает Бактистатин', 'h2')
    out += f'<div class="l photo" style="left:110px;top:170px;width:1700px;height:420px;background:#fff"><img src="layers/{s["frame"]}.png" style="object-fit:cover;object-position:50% 50%"></div>'
    for i, (h, t) in enumerate(STEPS):
        x = 110 + i * 580
        act = i + 1 == s['step']
        out += f'<div class="l" style="left:{x}px;top:640px;width:540px;opacity:{1 if act else .45}"><div style="display:flex;gap:20px;align-items:center">' \
               f'<div style="flex:0 0 70px;height:70px;border-radius:50%;border:3px solid #fff;font-size:38px;font-weight:800;display:flex;align-items:center;justify-content:center;{"background:#fff;color:#0A63B3" if act else ""}">{i+1}</div>' \
               f'<div style="font-size:34px;font-weight:700;line-height:1.15">{h}</div></div><div style="font-size:28px;line-height:1.3;margin-top:14px;margin-left:90px">{t}</div></div>'
    out += '<div class="l" id="src">Листок-вкладыш БАД «Бактистатин», СГР № RU.77.99.88.003.R.000832.03.26 от 19.03.2026; патент RU2287335C1</div>'
    return out

def T_grid6(s):
    items = [('p1_antibiotics', '22% 35%', 'Курс антибиотиков'), ('p2_bloating', '25% 35%', 'Дискомфорт в животе'), ('p9_diet', '50% 30%', 'Несбалансированное питание'),
             ('p3_travel', '24% 35%', 'Поездки, смена воды и питания'), ('p7_skin', '18% 35%', 'Несовершенства кожи'), ('p6_cold', '24% 35%', 'Контакт с заболевшими ОРВИ')]
    out = bg() + LOGO + txt(110, 60, 'Разные запросы — одна поддержка', 'h2')
    for i, (p, pos, lab) in enumerate(items):
        x, y = 110 + (i % 3) * 580, 170 + (i // 3) * 380
        out += photo_win(p, x, y, 540, 290, pos) + f'<div class="l" style="left:{x}px;top:{y+300}px;width:540px;font-size:30px;font-weight:600">{lab}</div>'
    return out + foot(SRC_LV)

def T_answer(s):
    out = bg(swirl=.5) + LOGO + txt(110, 80, s['title'], 'h1', w=720, style='font-size:62px')
    y = 290
    for b, t in s['claims']:
        out += f'<div class="l it" style="left:110px;top:{y}px;width:680px"><div class="ck">✓</div><p style="font-size:34px"><b>{b}</b>{t}</p></div>'
        y += 175
    out += photo_win(s['photo'], 830, 170, 1000, 640, '50% 40%')
    if s.get('tag'): out += f'<div class="l" style="left:860px;top:720px;background:#fff;color:#0A63B3;font-weight:700;font-size:28px;padding:14px 26px;border-radius:40px">{s["tag"]}</div>'
    out += pack(120, 700, 340) + foot(SRC_LV)
    return out

def T_receipt(s):
    lines = ['Антибиотики', 'Энтеросорбенты', 'Средства для пищеварения', 'Противодиарейные', 'Слабительные', 'Ферменты', 'Дерматологические средства', 'Успокоительные', 'Аптечка путешественника']
    out = bg(swirl=.5) + LOGO + txt(1000, 160, 'К чему предложить<br>Бактистатин?', 'h1', style='font-size:64px')
    out += '<div class="l" style="left:160px;top:60px;width:640px;height:860px;background:#fff;border-radius:6px 6px 0 0;box-shadow:0 30px 60px rgba(0,20,60,.4);color:#0A4E95;padding:40px 46px;font-family:\'JetBrains Mono\',monospace">'
    out += '<div style="text-align:center;font-size:30px;font-weight:700;letter-spacing:4px;margin-bottom:24px">АПТЕКА · ЧЕК</div><div style="border-top:3px dashed #9BB7D9;margin-bottom:20px"></div>'
    for l in lines: out += f'<div style="font-size:30px;line-height:1.55">{l}</div>'
    if s.get('plus'):
        out += '<div style="border-top:3px dashed #9BB7D9;margin:16px 0 14px"></div><div style="font-size:34px;font-weight:800;color:#fff;background:#0A63B3;padding:10px 16px;border-radius:10px">+ БАКТИСТАТИН</div>'
    out += '</div>'
    if s.get('plus'): out += txt(1000, 420, 'Выявите дополнительную потребность и предложите комплексную поддержку кишечника', 'lead', w=820, style='font-size:38px') + pack(1180, 600, 480) + foot(SRC_LV)
    else: out += txt(1000, 420, 'Запрос на поддержку кишечника не всегда звучит напрямую', 'lead', w=820, style='font-size:38px')
    return out

def T_dosage(s):
    out = bg(swirl=.5) + LOGO + txt(110, 70, 'Способ применения', 'h1')
    cols = [('person', 'Взрослым', '1–2 капсулы', '2–3 раза в день<br>во время еды', 2), ('child', 'Детям с 6 лет', '1 капсула', '2 раза в день<br>во время еды', 1), ('clock', 'Курс', '2–3 недели', 'рекомендуемая<br>продолжительность', 0)]
    for i, (ic, h, big, t, caps) in enumerate(cols):
        x = 110 + i * 580
        out += f'<div class="l card" style="left:{x}px;top:230px;width:540px;height:640px;padding:44px 40px">' \
               f'<div class="ring" style="width:130px;height:130px;margin-bottom:30px"><img src="layers/{"i_meal_cut.png" if ic=="clock" else ICON[ic]}"></div>' \
               f'<div style="font-size:40px;font-weight:700;margin-bottom:16px">{h}</div><div style="font-size:64px;font-weight:800;margin-bottom:16px">{big}</div><div style="font-size:32px;line-height:1.3">{t}</div></div>'
        for c in range(caps):
            out += f'<img class="l" src="layers/g_capsule_cut.png" style="left:{x+330+c*90}px;top:300px;width:120px;transform:rotate({20-c*25}deg)">'
    return out + foot(SRC_LV)

def T_final(s):
    out = bg(swirl=True) + LOGO + txt(110, 250, 'БАКТИСТАТИН<sup style="font-size:.45em">®</sup>', 'h1', style='font-size:110px')
    out += txt(116, 400, 'больше, чем пробиотик!', 'lead', style='font-size:52px;font-weight:600')
    out += txt(116, 500, 'Активные метаболиты, сорбент и пребиотик<br>в одной капсуле', 'lead', w=820, style='font-size:34px')
    out += txt(116, 650, 'Будьте уверены в своих планах<br>с Бактистатином!', 'lead', style='font-size:40px;font-weight:700')
    out += packs2(1040, 430, 600) + foot(info=True)
    return out

def render(s):
    body = globals()['T_' + s['tpl']](s)
    return f'<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="sb.css"></head><body>{body}</body></html>'

if __name__ == '__main__':
    shots = json.load(open(os.path.join(B, 'shots.json')))
    for s in shots:
        name = 'shot_' + s['id'].replace('.', '_')
        open(os.path.join(B, name + '.html'), 'w').write(render(s))
    print(len(shots))
