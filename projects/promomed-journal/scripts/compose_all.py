# v09: фон на месте, всё ниже упаковок (молекулы + преимущества) опущено на D; подвал компактный:
# лого | юр.текст + «Инструкция по применению» + QR; сноски строкой внизу
import pymupdf as f, re, sys
SRC='/home/user/contentlanding/projects/promomed-journal/out/promomed_brainmax_journal_modules_v08_A4.pdf'
FD='/tmp/claude-0/s/050557660325/scratchpad/fonts/'
FR=FD+'Montserrat-400.ttf'; FONT=f.Font(fontfile=FR)
FOOT=(0xd9/255,0xde/255,0xf5/255); FBG=(.039215689,.047058826,.2)
SZ=float(sys.argv[1]); OUT=sys.argv[2]; CUT=400.0
from compose import REFS, LEGAL, wrap, put_foot, tw   # noqa (compose.py: функции; запуск кода там ниже защищён)

def strip(stream, keep_bg):
    m=re.search(rb'/Figure<</MCID 4>>BDC.*?EMC',stream,re.S); end=m.end()
    if keep_bg:
        pre=stream[:end]
        qn=len(re.findall(rb'(?<![^\s])q(?![^\s])',pre)); Qn=len(re.findall(rb'(?<![^\s])Q(?![^\s])',pre))
        return pre+b'\n'+b'Q\n'*(qn-Qn)
    head,body=stream[:end],stream[end:]
    # из «шапки» выкидываем заливки фона и фоновые картинки, оставляем q/BMC-структуру
    head=re.sub(rb'(?:[\d.]+\s+){3}rg\s+[-\d.\s]+m\s+(?:[-\d.\s]+l\s+)+h\s+f\*',b'',head)
    head=re.sub(rb'(?<![^\s])[-\d.\s]+m\s+(?:[-\d.\s]+l\s+)+h\s+f\*',b'',head)
    head=re.sub(rb'q\s+[-\d.\s]+cm\s*/Im[1-4]\s+Do\s+Q',b'',head)
    FORM=rb'q\s+((?:[\d.]+\s+){3})rg\s*/EGS\d+\s+gs\s*/Fm\d+\s+Do\s+Q'
    ms=list(re.finditer(FORM,body)); cut=[]
    for i,m in enumerate(ms):
        if m.group(1).split()[:2]==[b'.039215689',b'.047058826']:
            cut.append(m)
            if i+1<len(ms) and ms[i+1].group(1).split()==[b'1',b'1',b'1'] and ms[i+1].start()-m.end()<80: cut.append(ms[i+1])
    assert len(cut)==2, len(cut)
    for m in reversed(cut): body=body[:m.start()]+body[m.end():]
    return head+body

src=f.open(SRC)
bgdoc=f.open(SRC); ctdoc=f.open(SRC)
for doc,keep in ((bgdoc,True),(ctdoc,False)):
    for p in doc:
        xs=p.get_contents(); c=b'\n'.join(doc.xref_stream(x) for x in xs)
        nx=doc.get_new_xref(); doc.update_object(nx,'<<>>'); doc.update_stream(nx,strip(c,keep))
        doc.xref_set_key(p.xref,'Contents',f'{nx} 0 R')
lines=wrap(SZ,40,556); fh=(len(lines)-1)*SZ*1.26+SZ
BOTTOM=811.0; ROW=60.0
fT=BOTTOM-fh-12-ROW-21; D=fT-660.0
out=f.open(); W,H=595.276,841.89
for pn in range(len(src)):
    pg=out.new_page(width=W,height=H)
    pg.show_pdf_page(pg.rect,bgdoc,pn)
    pg.show_pdf_page(f.Rect(0,0,W,CUT),ctdoc,pn,clip=f.Rect(0,0,W,CUT))
    pg.show_pdf_page(f.Rect(0,CUT+D,W,660+D),ctdoc,pn,clip=f.Rect(0,CUT,W,660))
    pg.draw_rect(f.Rect(-9,fT,W+9,H+9),color=None,fill=FBG)
    pg.draw_rect(f.Rect(40,fT+9.2,556,fT+9.9),color=None,fill=(1,1,1))
    r1=fT+21
    pg.show_pdf_page(f.Rect(40,r1+ROW/2-12.1,40+89.9,r1+ROW/2+12.1),src,pn,clip=f.Rect(40,681,129.9,705.2))
    pg.show_pdf_page(f.Rect(410,r1-2,557,r1+62),src,pn,clip=f.Rect(410,679,557,743))
    y=r1+7.0
    for t in LEGAL: pg.insert_text((406-tw(t,8),y),t,fontname='FootR',fontfile=FR,fontsize=8,color=FOOT); y+=10.1
    put_foot(pg,lines,SZ,40,BOTTOM)
out.subset_fonts(); out.save(OUT,garbage=4,deflate=True)
print('fT',round(fT,1),'D',round(D,1))
