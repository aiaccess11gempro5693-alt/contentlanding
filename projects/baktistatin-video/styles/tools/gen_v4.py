"""Генерация 20 стилевых кадров v4 (по промостойке клиента). Запуск: python gen_v4.py"""
import os, json
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'v4')
SW_W, SW_H = 2400, 1847          # размер картинки завитка
CORE = (0.329, 0.595)            # ядро спирали (доля ширины/высоты)
PACK_CORE = (0.30, 0.379)        # ядро спирали на пачке pack20.png

PATS = {
 'none': '',
 'grid': "<svg xmlns='http://www.w3.org/2000/svg' width='56' height='56'><path d='M56 0H0V56' fill='none' stroke='white' stroke-width='1.5'/></svg>",
 'rhomb': "<svg xmlns='http://www.w3.org/2000/svg' width='96' height='96'><path d='M48 10L86 48L48 86L10 48Z' fill='none' stroke='white' stroke-width='2'/><path d='M0 -6L6 0L0 6L-6 0Z M96 -6L102 0L96 6L90 0Z M0 90L6 96L0 102L-6 96Z M96 90L102 96L96 102L90 96Z' fill='white'/></svg>",
 'wave': "<svg xmlns='http://www.w3.org/2000/svg' width='240' height='44'><path d='M0 22 C40 4 80 4 120 22 S200 40 240 22' fill='none' stroke='white' stroke-width='1.6'/></svg>",
 'star': "<svg xmlns='http://www.w3.org/2000/svg' width='260' height='260'><g fill='white'><path d='M40 24 L42 34 L52 36 L42 38 L40 48 L38 38 L28 36 L38 34Z'/><path d='M170 120 L171.3 126 L177 127.3 L171.3 128.6 L170 134 L168.7 128.6 L163 127.3 L168.7 126Z'/><circle cx='100' cy='200' r='1.8'/><circle cx='220' cy='40' r='1.6'/><circle cx='20' cy='150' r='1.4'/></g></svg>",
}
PAT_OP = {'grid': .16, 'rhomb': .22, 'wave': .22, 'star': .22, 'none': 0}

def pat_css(p, fade):
    if p == 'none': return ''
    import urllib.parse
    uri = "data:image/svg+xml," + urllib.parse.quote(PATS[p])
    m = {'right': 'linear-gradient(90deg,transparent 30%,#000 75%)', 'left': 'linear-gradient(270deg,transparent 30%,#000 75%)',
         'all': 'linear-gradient(#000,#000)', 'top': 'linear-gradient(180deg,#000 0%,transparent 70%)'}[fade]
    return f"#pat{{inset:0;opacity:{PAT_OP[p]};background-image:url(\"{uri}\");-webkit-mask-image:{m}}}"

def swirl(pos, tone, h=1080):
    w = h * SW_W / SW_H
    if pos == 'center':  x, y = 0.314 * 1920, 0
    elif pos == 'right': x, y = 1920 * 0.62, 0
    elif pos == 'left':  x, y = -w * 0.33, 0
    elif pos == 'corner': h = 620; w = h * SW_W / SW_H; x, y = 1920 - w * 0.62, 1080 - h + 40
    return f"#sw{{left:{x:.0f}px;top:{y:.0f}px;height:{h:.0f}px}}", (x + w * CORE[0], y + h * CORE[1])

CHECK = lambda b, t: f'<div class="ck">✓</div><p><b>{b}</b>{t}</p>'
ICON = lambda img, b, t: f'<div class="ic"><img src="layers/{img}"></div><p><b>{b}</b>{t}</p>'
T1 = ('Разрешён с 1-го дня', 'приёма антибиотиков')
T2 = ('Восстанавливает', 'нормальную микрофлору<br>кишечника')

def items(kind, x, y, gap=190):
    if kind == 'K':
        a, b = CHECK(*T1), CHECK(*T2)
    else:
        a, b = ICON('icon_day1_white.png', *T1), ICON('icon_flora2_white.png', *T2)
    return (f'<div class="l it" style="left:{x}px;top:{y}px">{a}</div>'
            f'<div class="l it" style="left:{x}px;top:{y+gap}px">{b}</div>')

def rings(x, y, size=380, gap=40):
    r = lambda img, b, t, xx: (f'<div class="l ring" style="left:{xx}px;top:{y}px;width:{size}px;height:{size}px">'
                               f'<img src="layers/{img}"><p><b>{b}</b>{t}</p></div>')
    return r('icon_day1_white.png', 'Разрешён<br>с 1-го дня', 'приёма антибиотиков', x) + \
           r('icon_flora2_white.png', 'Восстанавливает', 'нормальную микрофлору кишечника', x + size + gap)

def frame(n, spec):
    tone, pat, pos, kind, note = spec['tone'], spec['pat'], spec['pos'], spec['kind'], spec['note']
    css, body = [], []
    css.append(pat_css(pat, spec.get('fade', 'all')))
    core = None
    if spec.get('split'):
        body.append('<div class="l" style="left:%dpx;top:0;right:0;bottom:0;background:linear-gradient(100deg,#4692DD,#3479CB)"></div>' % spec['split'])
    if pos != 'none':
        c, core = swirl(pos, tone, spec.get('sh', 1080))
        css.append(c)
        body.append(f'<img class="l" id="sw" src="layers/swirl_{tone}.png">')
    if pat != 'none': body.append('<div class="l" id="pat"></div>')
    lay = spec['lay']
    title = spec.get('title', 'ПРИ ПРИЁМЕ<br>АНТИБИОТИКОВ')
    body.append(f'<div class="l" id="title" style="left:{lay["tx"]}px;top:{lay.get("ty",80)}px">{title}</div>')
    # контент
    if kind in ('K', 'I'): body.append(items(kind, lay['ix'], lay.get('iy', 300)))
    if kind == 'R': body.append(rings(lay['ix'], lay.get('iy', 320)))
    # фото
    if 'win' in spec:
        wx, wy, wh = spec['winpos']
        body.insert(1, f'<img class="l" src="layers/win_{spec["win"]}.png" style="left:{wx}px;top:{wy}px;height:{wh}px">')
        body.insert(2, '<div class="l" style="left:0;right:0;bottom:0;height:230px;background:linear-gradient(0deg,%s 0%%,%s 45%%,rgba(0,0,0,0) 100%%)"></div>' % (('rgba(60,130,205,.97)','rgba(60,130,205,.8)') if tone=='L' else ('rgba(45,110,195,.97)','rgba(45,110,195,.8)')))
    if 'card' in spec:
        cx, cy, cw, ch = spec['card']
        body.append(f'<div class="l card" style="left:{cx}px;top:{cy}px;width:{cw}px;height:{ch}px"><img src="layers/portrait.png"></div>')
    # пачка
    pk = spec['pack']
    if pk == 'core' and core:
        pw = spec.get('pw', 600); ph = pw * 1352 / 2053
        px, py = core[0] - pw * PACK_CORE[0], core[1] - ph * PACK_CORE[1]
    else:
        px, py, pw = pk
    two = spec.get('two', False)
    if two:
        body.append(f'<img class="l pk" src="../common/pack60.png" style="left:{px+pw*0.38:.0f}px;top:{py-pw*0.12:.0f}px;width:{pw}px">')
    body.append(f'<img class="l pk" src="../common/pack20.png" style="left:{px:.0f}px;top:{py:.0f}px;width:{pw}px">')
    html = f'''<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="v4.css"><style>
{chr(10).join(css)}
</style></head><body class="{tone}">
{chr(10).join(body)}
<div class="l" id="nz"{' style="background:rgba(40,110,190,.8);padding:12px 16px;border-radius:14px"' if spec.get('nzbg') else ''}><img src="../common/nizhpharm_ru_white.png"></div>
<div class="l" id="src">Листок-вкладыш БАД «Бактистатин», СГР № RU.77.99.88.003.R.000832.03.26 от 19.03.2026</div>
<div class="l" id="bad">БАД. НЕ ЯВЛЯЕТСЯ ЛЕКАРСТВЕННЫМ СРЕДСТВОМ</div>
</body></html>'''
    open(os.path.join(BASE, f'D{n:02d}.html'), 'w').write(html)

SPECS = json.load(open(os.path.join(BASE, 'specs.json')))
for i, s in enumerate(SPECS, 1): frame(i, s)
print(len(SPECS))
