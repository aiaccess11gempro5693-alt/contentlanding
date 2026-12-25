import pymupdf, textwrap
from PIL import Image, ImageDraw, ImageFont
S='/tmp/claude-0/s/782993741052/scratchpad/'
SRC='/home/user/contentlanding/projects/promomed-clm/source/2026-12-25_client_comments/'
IMG='/tmp/claude-0/-home-user-contentlanding/eebd506d-d42f-53df-b047-aef2a7f9dd63/images/'
FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';FR='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
NAVY=(37,56,102);OR=(223,94,31);GR=(90,100,125)
def page_img(pdf,n):
    d=pymupdf.open(SRC+pdf);pm=d[n-1].get_pixmap(dpi=150);return Image.frombytes('RGB',(pm.width,pm.height),pm.samples)
def chat(name,box=None):
    im=Image.open(IMG+name).convert('RGB');return im.crop(box) if box else im
def fit(im,w,h):
    im=im.copy();im.thumbnail((w,h),Image.LANCZOS);return im
def wrap(d,text,font,width):
    out=[]
    for para in text.split('\n'):
        line=''
        for w in para.split(' '):
            t=(line+' '+w).strip()
            if d.textlength(t,font=font)<=width: line=t
            else: out.append(line); line=w
        out.append(line)
    return out
def make(items,title,out):
    pages=[]
    # cover
    pg=Image.new('RGB',(2048,1536),'white');d=ImageDraw.Draw(pg)
    d.rectangle((0,0,2048,16),fill=OR)
    d.text((120,420),title,font=ImageFont.truetype(FB,72),fill=NAVY)
    d.text((120,540),'Все правки клиента в одном месте: комментарии в файле и сообщения',font=ImageFont.truetype(FR,40),fill=GR)
    y=680;f=ImageFont.truetype(FR,34)
    for i,it in enumerate(items):
        d.text((140,y),f'{i+1}. {it["slide"]}',font=f,fill=NAVY);y+=50
    pages.append(pg)
    for i,it in enumerate(items):
        pg=Image.new('RGB',(2048,1536),'white');d=ImageDraw.Draw(pg)
        d.rectangle((0,0,2048,16),fill=OR)
        d.text((80,50),f'Правка {i+1}. {it["slide"]}',font=ImageFont.truetype(FB,52),fill=NAVY)
        d.text((80,130),'Комментарий клиента:',font=ImageFont.truetype(FB,32),fill=OR)
        fc=ImageFont.truetype(FR,32);y=180
        for c in it['comments']:
            for k,l in enumerate(wrap(d,c,fc,1860)):
                d.text((80 if k==0 else 110,y),('— ' if k==0 else '')+l,font=fc,fill=NAVY);y+=44
            y+=8
        if it.get('done'):
            fd=ImageFont.truetype(FR,28);y+=6
            for k,l in enumerate(wrap(d,'Как внесено: '+it['done'],fd,1860)):
                d.text((80,y),l,font=fd,fill=GR);y+=38
        top=max(y+70,430);H=1536-top-60
        imgs=[('Было (файл клиента)',it['before']),('Стало',it.get('after'))]
        for j,(lab,im) in enumerate(imgs):
            x=80+j*960
            d.text((x,top-46),lab,font=ImageFont.truetype(FB,30),fill=OR if j else GR)
            if im is None:
                d.rectangle((x,top,x+900,top+H),outline=(200,205,215),width=3);d.text((x+40,top+H//2-20),it.get('after_text','—'),font=ImageFont.truetype(FB,36),fill=NAVY)
            else:
                t=fit(im,900,H);pg.paste(t,(x,top));d.rectangle((x,top,x+t.width,top+t.height),outline=(200,205,215),width=2)
        pages.append(pg)
    pages[0].save(out,save_all=True,append_images=pages[1:],resolution=144,quality=85)
    return len(pages)
