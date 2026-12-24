"""Файл для отправки: один html со встроенными записями (96 кбит/с, моно), без служебных пометок и ролей, + zip."""
import re, base64, json, zipfile, os, subprocess
os.makedirs('scratch/lite', exist_ok=True)
NEUTRAL = {'M09': 'зрелый, 60–70, неторопливый, мудрый', 'F09': 'зрелый тёплый, 55–65, спокойный, неторопливый',
           'F05': 'мягкий средний, 25–30, разговорный, непринуждённый'}
p = open('site/index.html').read()
p = re.sub(r'<meta name="claude:search"[^>]*>\n?', '', p)
p = p.replace('<p class="note">Пометка рядом с голосом — что стоит проверить на слух перед отправкой клиенту.</p>\n', '')
p = p.replace('В каждой строке одна роль в двух вариантах: мужском и женском. Клиент выбирает пол и роль.',
              'В каждой строке два голоса: мужской и женский.')
p = p.replace('<div class="cols"><div>Роль</div>', '<div class="cols"><div></div>')
p = p.replace('minmax(0,180px)', 'minmax(0,48px)')
p = p.replace('<div class="role"><small>Роль ${r.n}</small>${r.role}</div>', '<div class="role">${r.n}</div>')
m = re.search(r'const D=(\[.*?\]);', p, re.S); D = json.loads(m.group(1))
for r in D:
    r.pop('role', None)
    for g, ru in (('m', 'М'), ('f', 'Ж')):
        x = r[g]; x['chk'] = ''
        lite = f"scratch/lite/{x['id']}.mp3"
        if not os.path.exists(lite):
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f"audio/{x['id']}.mp3", '-ac', '1', '-b:a', '96k', lite], check=True)
        x['src'] = 'data:audio/mpeg;base64,' + base64.b64encode(open(lite, 'rb').read()).decode()
        x['ru'] = NEUTRAL.get(x['id'], x['ru'])
        x['id'] = ru + x['id'][1:]
p = p.replace(m.group(0), 'const D=' + json.dumps(D, ensure_ascii=False) + ';')
p = p.replace('src="audio/${x.id}.mp3"', 'src="${x.src}"').replace('preload="none" ', 'preload="metadata" ')
name = 'Пакет_дикторских_голосов'
open(f'export/{name}.html', 'w').write(p)
with zipfile.ZipFile(f'export/{name}.zip', 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    z.write(f'export/{name}.html', f'{name}.html')
print('ok')
