"""Документ раскадровки: страницы 1920×1080 (обложка, концепция, карта, кадры, вопросы) -> doc/*.html"""
import json, os, html
B = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(B, 'shots2.json')))
CSS = '''*{margin:0;padding:0;box-sizing:border-box}body{width:1920px;height:1080px;overflow:hidden;font-family:Montserrat,sans-serif;color:#0B3E7A;background:#F4F8FD}
.l{position:absolute}.top{left:60px;right:60px;top:36px;display:flex;justify-content:space-between;font-size:24px;font-weight:600;color:#5B7FB0}
.sc{left:60px;top:84px;font-size:36px;font-weight:800;color:#0A63B3}
.fr{left:60px;top:150px;width:1240px;height:698px;border-radius:20px;overflow:hidden;box-shadow:0 16px 40px rgba(10,60,130,.18)}.fr img{width:100%;height:100%}
.col{left:1340px;top:150px;width:520px}.lab{font-size:20px;font-weight:800;letter-spacing:2px;color:#2E8BD8;margin:0 0 8px}
.txt{font-size:25px;line-height:1.38;margin-bottom:26px;color:#0B3E7A}.gzk{font-style:italic}
.bar{left:60px;right:60px;top:880px;height:6px;border-radius:3px;background:#DCE8F6}.prog{height:6px;border-radius:3px;background:#0A63B3}
.num{left:60px;top:906px;font-size:22px;color:#5B7FB0}'''
def page(body): return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{body}</body></html>'
def esc(t): return t
pages = []
# обложка
pages.append(('00_cover', page('''<img class="l" src="../../styles/final/layers/bg_gradient.png" style="left:0;top:0;width:1920px;height:1080px"><img class="l" src="../../styles/final/layers/glow.png" style="left:0;top:0;width:1920px;height:1080px">
<img class="l" src="../../styles/final/layers/swirl_watermark.png" style="left:0;top:0;width:1920px;height:1080px"><img class="l" src="../../styles/final/layers/bottom_shade.png" style="left:0;top:720px;width:1920px;height:360px">
<img class="l" src="../../styles/final/layers/logo_nizhpharm_white.png" style="right:80px;top:56px;width:300px">
<img class="l" src="../../styles/final/layers/pack60.png" style="left:1350px;top:360px;width:520px;filter:drop-shadow(0 28px 30px rgba(0,20,60,.45))"><img class="l" src="../../styles/final/layers/pack20.png" style="left:1130px;top:440px;width:520px;filter:drop-shadow(0 28px 30px rgba(0,20,60,.45))">
<div class="l" style="left:110px;top:300px;color:#fff;font-size:96px;font-weight:800">Раскадровка</div>
<div class="l" style="left:114px;top:430px;color:#fff;font-size:44px;font-weight:500">Обучающее видео «Бактистатин»<br>для фармацевтов</div>
<div class="l" style="left:114px;top:600px;color:#DCEBFA;font-size:30px">43 кадра · ~4 минуты · на основе согласованного стиля</div>''')))
# концепция
pages.append(('01_concept', page('''<div class="l sc" style="top:60px;font-size:56px">Идея ролика: путь по завитку</div>
<div class="l" style="left:60px;top:170px;width:1000px;font-size:30px;line-height:1.5">
Фирменный завиток с упаковки — это путь камеры. Ролик построен в три акта:<br><br>
<b>1. Первый стол.</b> Реальные покупатели с реальными вопросами. Наш герой — провизор, один и тот же человек во всех кадрах: зритель-фармацевт узнаёт в нём себя.<br><br>
<b>2. Внутрь.</b> Через завиток камера «ныряет» в синий мир знаний: кишечник, цифры, биотики, капсула, движение цеолита.<br><br>
<b>3. Ответ.</b> Возвращаемся к тем же покупателям — теперь провизор уверенно отвечает каждому. Финал: завиток закручивается в пачку.</div>
<div class="l" style="left:1100px;top:150px;width:780px;font-size:23px;line-height:1.42;background:#fff;border-radius:24px;padding:30px 36px;box-shadow:0 10px 30px rgba(10,60,130,.1)">
<b style="color:#0A63B3">Основа — согласованный кадр клиента 01 «Фирменный завиток»</b><br>
• все кадры собраны из его слоёв: фон, завиток, заголовки капсом, иконки в кольцах, пачки, нижнее поле<br>
• фон — глубокий синий с бирюзовым свечением справа (слайд 2 выбранного файла)<br>
• завиток — только где он работает на смысл<br>
• без мелких белых линий внизу<br>
• люди — только фото, кадры ЦА — с первостольником; людей ничем не перекрываем (ни плашками, ни градиентом, ни репликами)<br>
• капсула — как настоящая: тёмно-синяя + серебристо-серая<br>
• белый логотип «Нижфарм» справа вверху<br>
• внизу — источник и «БАД. Не является лекарственным средством» на кадрах с названием или пачкой; «Информация для мед. и фарм. работников» — первый и последний кадр<br>
• переходы между сценами — шторка-завиток</div>''')))
# карта
cells = ''
for k, s in enumerate(S):
    x, y = 60 + (k % 8) * 228, 140 + (k // 8) * 150
    cells += f'<div class="l" style="left:{x}px;top:{y}px;width:216px"><img src="../frames2/v2_{s["id"].replace(".","_")}.png" style="width:216px;height:122px;border-radius:8px;display:block"><div style="font-size:16px;font-weight:700;margin-top:3px">{s["id"]}</div></div>'
pages.append(('02_map', page('<div class="l sc" style="top:50px;font-size:48px">Карта ролика</div>' + cells)))
# кадры
total = len(S)
for k, s in enumerate(S, 1):
    onscreen = s.get('bubble') or s.get('title') or s.get('onscreen') or s.get('word') or ''
    if s.get('claims'): onscreen = (s.get('title', '') + ': ' + '; '.join(b + ' ' + t for b, t in s['claims']))
    onscreen = onscreen.replace('<br>', ' ')
    body = f'''<div class="l top"><span>Бактистатин · Раскадровка</span><span>Кадр {s["id"]} · {s["t"]}</span></div>
<div class="l sc">{s["scene"]}</div>
<div class="l fr"><img src="../frames2/v2_{s["id"].replace(".","_")}.png"></div>
<div class="l col"><div class="lab">ГОЛОС ЗА КАДРОМ</div><div class="txt gzk">{s["gzk"]}</div>
{f'<div class="lab">ТЕКСТ НА ЭКРАНЕ</div><div class="txt">{onscreen}</div>' if onscreen else ''}
<div class="lab">АНИМАЦИЯ И ПЕРЕХОД</div><div class="txt">{s["anim"]}</div></div>
<div class="l bar"><div class="prog" style="width:{k/total*100:.1f}%"></div></div><div class="l num">{k} / {total}</div>'''
    pages.append((f'10_shot_{k:02d}', page(body)))
# вопросы
pages.append(('90_questions', page('''<div class="l sc" style="top:60px;font-size:56px">Вопросы к клиенту по ТЗ</div>
<div class="l" style="left:60px;top:170px;width:1800px;font-size:30px;line-height:1.55">
1. Сцена 2: в списке факторов «Антибиотики» указаны дважды. В раскадровке оставили один раз — верно?<br>
2. Сцена 3: для «почти каждый второй» и «+13%» нужен точный источник (на слайде ТЗ они без номера ссылки). Подставили Rome Foundation по списку литературы — подтвердите.<br>
3. Сцена 11: в ГЗК «способствовать профилактике Антибиотик-ассоциированной диарее» — предлагаем «…антибиотик-ассоциированной диареи».<br>
4. Сцены 11–14: тексты на экране для «ОРВИ» и «кожи» сократили до двух коротких утверждений — согласуйте формулировки.<br>
5. Капсула нарисована по буклету: тёмно-синяя и серебристо-серая половинки — подтвердите цвет.<br>
6. Хронометраж ориентировочный (~4 мин), уточнится после записи диктора.</div>''')))
for name, h in pages: open(os.path.join(B, 'doc2', name + '.html'), 'w').write(h)
print(len(pages))
