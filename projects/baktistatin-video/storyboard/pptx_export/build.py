# python3 build.py <layers_dir> — собирает редактируемые PPTX из слоёв extract.js
# Кадры: каждый элемент — отдельный объект (картинка с прозрачностью или живой текст).
import json, os, sys, re, glob, io, hashlib
from PIL import Image
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.oxml.ns import qn
from lxml import etree

L = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
SB = os.path.dirname(HERE)
OUT = os.path.join(SB, '..', 'export')
PX = 6350  # EMU в 1 px при слайде 1920×1080
DY = float(os.environ.get('DY', '0'))

NAMES = {'bg_gradient': 'Фон — градиент', 'glow': 'Фон — свечение', 'swirl_watermark': 'Завиток (согласованный)', 'bottom_shade': 'Фон — затемнение снизу',
         'logo_nizhpharm_white': 'Логотип Нижфарм', 'pack20': 'Пачка 20 капсул', 'pack60': 'Пачка 60 капсул'}

def lname(Lr):
    if Lr['srcs']:
        s = Lr['srcs'][0]; return NAMES.get(s, 'Картинка — ' + s)
    c = Lr['cls'] if isinstance(Lr['cls'], str) else ('svg ' + str(Lr['cls'].get('baseVal', '')) if isinstance(Lr['cls'], dict) else 'svg')
    if Lr['tag'].lower() == 'svg': return 'Графика (линии/диаграмма)'
    c = c.replace('l ', '').strip()
    return {'card': 'Плашка', 'row': 'Галочка', 'win': 'Окно с фото', 'bub': 'Реплика — облачко', 'deco': 'Декор'}.get(c.split(' ')[0] if c else '', 'Элемент' + (' ' + c if c else ''))

def font_of(w):
    ff, fw = w['ff'], w['fw']
    if ff.startswith('Montserrat'):
        return {400: ('Montserrat', False), 500: ('Montserrat Medium', False), 600: ('Montserrat SemiBold', False), 700: ('Montserrat', True), 800: ('Montserrat ExtraBold', False), 900: ('Montserrat Black', False)}.get(fw, ('Montserrat', fw >= 600))
    return (ff, fw >= 600)

def rgba(c):
    m = re.findall(r'[\d.]+', c); r, g, b = [int(float(v)) for v in m[:3]]; a = float(m[3]) if len(m) > 3 else 1
    return '%02X%02X%02X' % (r, g, b), a

def style_key(w): return (w['ff'], w['fw'], w['it'], w['col'], round(w['op'], 3), w['fs'], w['ls'], w['sup'])

def add_run(p, text, w, s):
    r = p.add_run(); r.text = text
    fam, bold = font_of(w); f = r.font; f.name = fam; f.bold = bold; f.italic = bool(w['it']); f.size = Pt(w['fs'] * 0.5 * s)
    hexc, a = rgba(w['col']); a *= w['op']
    ls = w['ls']
    if ls and a < 0.999:  # полупрозрачный текст с разрядкой обрезается в LibreOffice/Keynote
        if ls < 1.5: ls = 0  # мелкую разрядку убираем, прозрачность оставляем
        else:  # крупную оставляем, цвет смешиваем с фоном под текстом
            bg = w.get('_bg', (0x0A, 0x63, 0xB3)); fg = [int(hexc[i:i+2], 16) for i in (0, 2, 4)]
            hexc = '%02X%02X%02X' % tuple(int(fg[k] * a + bg[k] * (1 - a)) for k in range(3)); a = 1
    rPr = r._r.get_or_add_rPr()
    for tag in ('a:latin', 'a:cs', 'a:ea'):
        pass
    sf = etree.SubElement(rPr, qn('a:solidFill')); clr = etree.SubElement(sf, qn('a:srgbClr')); clr.set('val', hexc)
    if a < 0.999: etree.SubElement(clr, qn('a:alpha')).set('val', str(int(a * 100000)))
    # порядок элементов rPr: solidFill должен идти до latin
    lat = rPr.find(qn('a:latin'))
    if lat is not None: rPr.remove(sf); lat.addprevious(sf)
    for t in ('a:ea', 'a:cs'):
        e = rPr.find(qn(t))
        if e is None: e = etree.SubElement(rPr, qn(t))
        e.set('typeface', fam)
    if ls: rPr.set('spc', str(int(ls * 0.5 * s * 100)))

def add_text(shapes, t, s=1.0, ox=0, oy=0, name='Текст'):
    # надстрочные знаки (®) — отдельным маленьким полем точно на своём месте
    sups = [w for l in t['lines'] for w in l if w['sup']]
    if sups:
        t = dict(t, lines=[[w for w in l if not w['sup']] for l in t['lines']])
        t['lines'] = [l for l in t['lines'] if l]
        for w in sups:
            add_text(shapes, {'align': 'left', 'x': w['x'], 'r': w['r'], 'bx': w['x'], 'bw': w['r'] - w['x'], 'y': w['y'] + w['h'] / 2, 'lh': w['h'], 'fs0': w['fs'], 'lines': [[dict(w, sup=0, spBefore=False)]]}, s, ox, oy, 'Знак')
        if not t['lines']: return
    lh = t['lh']; fs0 = t['fs0']
    top = t['y'] - lh / 2 + DY * fs0
    if t['align'] in ('center', 'right', 'end'):
        x, w = t['bx'], t['bw']
    else:
        x, w = t['x'] - 2, t['r'] - t['x'] + 40
    h = lh * len(t['lines']) if len(t['lines']) < 2 else (max(min(w['y'] for w in l) for l in t['lines']) - min(w['y'] for w in t['lines'][0]) + lh)
    tb = shapes.add_textbox(Emu(int((ox + x * s) * PX)), Emu(int((oy + top * s) * PX)), Emu(int(w * s * PX)), Emu(int(h * s * PX)))
    first = ' '.join(wd['w'] for wd in t['lines'][0])
    tb.name = (name + ': ' + first)[:60]
    tf = tb.text_frame; tf.word_wrap = False; tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0; tf.vertical_anchor = MSO_ANCHOR.TOP
    ys = [min(wd['y'] for wd in l) for l in t['lines']]
    nblank = 0
    for li, line in enumerate(t['lines']):
        if li > 0:
            k = int(round((ys[li] - ys[li - 1]) / lh)) - 1
            for _ in range(max(0, min(k, 3))):
                bp = tf.add_paragraph(); bp.line_spacing = Pt(lh * 0.5 * s); r = bp.add_run(); r.text = ''; r.font.size = Pt(line[0]['fs'] * 0.5 * s); nblank += 1
        p = tf.paragraphs[0] if li == 0 else tf.add_paragraph()
        p.alignment = {'center': PP_ALIGN.CENTER, 'right': PP_ALIGN.RIGHT, 'end': PP_ALIGN.RIGHT}.get(t['align'], PP_ALIGN.LEFT)
        p.line_spacing = Pt(lh * 0.5 * s)
        buf, cur = '', None
        for k, wd in enumerate(line):
            sep = ' ' if k > 0 and wd['spBefore'] else ''
            if cur is not None and style_key(wd) != style_key(cur):
                add_run(p, buf + sep, cur, s); buf, sep = '', ''
                cur = wd; buf = wd['w']
            else:
                if cur is None: cur = wd
                buf += sep + wd['w']
        add_run(p, buf, cur, s)
    return tb

_cache = {}
def layer_img(png):
    if png in _cache: return _cache[png]
    im = Image.open(png).convert('RGBA'); a = im.getchannel('A'); bb = a.getbbox()
    if not bb: _cache[png] = None; return None
    c = im.crop(bb); bio = io.BytesIO()
    if c.getchannel('A').getextrema()[0] == 255: c.convert('RGB').save(bio, 'JPEG', quality=90)
    else: c.save(bio, 'PNG', optimize=True)
    bio.seek(0); _cache[png] = (bio.getvalue(), bb); return _cache[png]

BGIMG = {}
def bg_at(key, x, y):
    if key not in BGIMG:
        f = os.path.join(SB, 'frames2', key + '.png') if key.startswith('v2_') else os.path.join(SB, 'doc2', key.replace('doc__', '') + '.png')
        BGIMG[key] = Image.open(f).convert('RGB') if os.path.exists(f) else None
    im = BGIMG[key]
    if im is None: return (0x0A, 0x63, 0xB3)
    x = min(max(int(x), 0), 1919); y = min(max(int(y), 0), 1079); return im.getpixel((x, y))

def add_layers(shapes, key, s=1.0, ox=0, oy=0, frame_cb=None):
    info = json.load(open(os.path.join(L, key + '.json')))
    for Lr in info:
        for t in Lr['texts']:
            for l in t['lines']:
                for w in l:
                    if w['ls'] >= 1.5: w['_bg'] = bg_at(key, w['x'] - 6, w['y'] - 8)
    for Lr in info:
        im = layer_img(os.path.join(L, f"{key}__{Lr['i']:02d}.png"))
        if im:
            data, (x0, y0, x1, y1) = im
            pic = shapes.add_picture(io.BytesIO(data), Emu(int((ox + x0 * s) * PX)), Emu(int((oy + y0 * s) * PX)), Emu(int((x1 - x0) * s * PX)), Emu(int((y1 - y0) * s * PX)))
            pic.name = lname(Lr)
        for t in Lr['texts']:
            add_text(shapes, t, s, ox, oy)
        for fr in Lr['frames']:
            if frame_cb: frame_cb(shapes, fr)

def new_prs():
    pr = Presentation(); pr.slide_width = Emu(1920 * PX); pr.slide_height = Emu(1080 * PX); return pr

shots = json.load(open(os.path.join(SB, 'shots2.json')))
byid = {s['id'].replace('.', '_'): s for s in shots}

# 1) кадры 1:1 — 43 слайда, голос за кадром и анимация в заметках
pr = new_prs()
for s in shots:
    k = 'v2_' + s['id'].replace('.', '_')
    sl = pr.slides.add_slide(pr.slide_layouts[6]); add_layers(sl.shapes, k)
    nt = sl.notes_slide.notes_text_frame
    nt.text = f"Кадр {s['id']} · {s.get('t', '')}\nГолос за кадром: {s.get('gzk', '')}\nАнимация: {s.get('anim', '')}"
pr.save(os.path.join(OUT, 'Бактистатин_кадры_v4_редактируемые.pptx'))

# 2) документ раскадровки — кадр на странице собран из тех же слоёв (группа «Кадр …»)
def frame_cb(shapes, fr):
    k = os.path.basename(fr['src']).replace('.png', '')
    g = shapes.add_group_shape(); g.name = 'Кадр ' + k.replace('v2_', '').replace('_', '.')
    add_layers(g.shapes, k, fr['w'] / 1920, fr['x'], fr['y'])
pr = new_prs()
for f in sorted(glob.glob(os.path.join(L, 'doc__*.json'))):
    k = os.path.basename(f)[:-5]
    sl = pr.slides.add_slide(pr.slide_layouts[6]); add_layers(sl.shapes, k, frame_cb=frame_cb)
pr.save(os.path.join(OUT, 'Бактистатин_раскадровка_v4_редактируемая.pptx'))
print('ok')
