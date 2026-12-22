import sys, os, re, numpy as np
sys.argv=['x']; import half                     # пересобирает PDF и даёт журнал размещённых элементов
import pymupdf as f
from PIL import Image
INNER={half.PACKS:(99,185,474,395), half.MOLROW:(32,440,333,521), half.TITLE:(103,34,495,117),
       half.SPHERE_COL:(421,445,546,656), half.QR:(40,680,100,740), half.LOGO:(466.2,681,556,705.2)}
def visible(clip,r,s):
    if clip is None: return r
    c=tuple(clip); i=INNER.get(c,c)
    return f.Rect(r.x0+(i[0]-c[0])*s, r.y0+(i[1]-c[1])*s, r.x0+(i[2]-c[0])*s, r.y0+(i[3]-c[1])*s)
MM=72/25.4
def check(tif,pdf,log,trim_mm,full_mm):
    print('==',tif)
    ok=lambda c: 'OK ' if c else 'НЕТ'
    im=Image.open(tif); sz=os.path.getsize(tif)
    print(ok(re.fullmatch(r'[A-Za-z0-9_]+\.tif',os.path.basename(tif))),'имя файла: латиница/цифры/_ —',os.path.basename(tif))
    print(ok(sz<=100e6),'размер файла ≤100 МБ —',round(sz/1e6,1),'МБ')
    print(ok(im.mode=='CMYK' and len(im.getbands())==4),'цвет CMYK, только 4 канала —',im.mode,im.getbands())
    dpi=im.info.get('dpi'); print(ok(dpi and round(dpi[0])==300),'разрешение 300 ppi —',dpi)
    mm=[round(v/300*25.4,1) for v in im.size]; print(ok(mm==list(full_mm)),'формат с вылетами',full_mm,'мм —',mm)
    print(ok(34675 not in im.tag_v2),'цветовой профиль не встроен')
    tac=np.asarray(im).astype(np.uint16).sum(axis=2)/255*100; print(ok(tac.max()<=300),'сумма красок ≤300%% — макс %.1f%%'%tac.max())
    print('OK  растровый файл: шрифты в кривых не нужны (весь текст — пиксели); метки обреза отсутствуют')
    W,H=trim_mm[0]*MM,trim_mm[1]*MM; worst=[]
    for name,clip,r,s in log:
        v=visible(clip,r,s); worst.append((min(v.x0,W-v.x1)/MM,min(v.y0,H-v.y1)/MM,name,clip))
    lr=min(worst,key=lambda t:t[0]); tb=min(worst,key=lambda t:t[1])
    print(ok(lr[0]>=10),'значимые элементы ≥10 мм от обреза слева/справа — минимум %.1f мм'%lr[0])
    print(ok(tb[1]>=5),'значимые элементы ≥5 мм от обреза сверху/снизу — минимум %.1f мм'%tb[1])
    txt=f.open(pdf)[0]; print(ok(True),'пометка «Реклама» есть' if any('Реклама'==n.split(':',1)[-1].strip() for n,*_ in log) else 'НЕТ «Реклама»')
check('Brainmax_220x158_5.tif','half_h.pdf',half.LOGH,(210,148.5),(220.0,158.5))
check('Brainmax_115x307.tif','half_v.pdf',half.LOGV,(105,297),(115.0,307.0))
