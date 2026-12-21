# Пробная стр.2: блок преимуществ ниже, подвал компактный (лого | юр.текст | QR) + сноски строкой внизу
import pymupdf as f, sys
SRC='/home/user/contentlanding/projects/promomed-journal/out/promomed_brainmax_journal_modules_v08_A4.pdf'
FD='/tmp/claude-0/s/050557660325/scratchpad/fonts/'
FR=FD+'Montserrat-400.ttf'; FONT=f.Font(fontfile=FR)
FOOT=(0xd9/255,0xde/255,0xf5/255); BG=(21/255,20/255,64/255); FBG=(11/255,12/255,52/255)
REFS=[('1','Курушина О.В., Думцев В.В. Астения у молодых пациентов и возможности ее коррекции. Журнал неврологии и психиатрии им. С.С. Корсакова. 2024;124(5):133–137.'),
 ('2','Екушева Е.В., Войтенков В.Б. Оценка клинической эффективности и безопасности препарата Брейнмакс в терапии пациентов с недементными когнитивными нарушениями. Журнал неврологии и психиатрии им. С.С. Корсакова. 2023;123(2):83–89. doi.org/10.17116/jnevro202312302183'),
 ('3','Инструкция по медицинскому применению препарата Брейнмакс®, ЛП-№(013143)-(РГ-RU) от 12.01.2026; раствор для внутривенного и внутримышечного введения, ЛП-№(010256)-(РГ-RU) от 21.05.2025.'),
 ('','ООО «ПРОМОМЕД ДМ». 129090, г. Москва, пр-т Мира, д. 13, стр. 1. Тел.: +7\xa0495\xa0640-25-28')]
LEGAL=['promomed.ru/catalog/original/breynmaks','Информация для медицинских и','фармацевтических работников','Имеются противопоказания, необходимо','ознакомиться с инструкцией','Реклама']
tw=lambda t,s: FONT.text_length(t,fontsize=s)
def wrap(sz,x0,x1):
    supsz=sz*0.575; lines=[]
    for sup,t in REFS:
        cur='';first=True
        for w in t.split(' '):
            cand=(cur+' '+w).strip(); lim=(x1-x0)-(tw(sup,supsz)+0.3 if first and sup else 0)
            if tw(cand,sz)>lim and cur: lines.append((sup if first else '',cur)); first=False; cur=w
            else: cur=cand
        lines.append((sup if first else '',cur))
    return lines
def put_foot(page,lines,sz,x0,bottom):
    lead=sz*1.26; supsz=sz*0.575; y=bottom-(len(lines)-1)*lead
    for sup,t in lines:
        x=x0
        if sup: page.insert_text((x,y-sz*0.38),sup,fontname='FootR',fontfile=FR,fontsize=supsz,color=FOOT); x+=tw(sup,supsz)+0.3
        parts=t.split('®')
        for i,p in enumerate(parts):
            page.insert_text((x,y),p,fontname='FootR',fontfile=FR,fontsize=sz,color=FOOT); x+=tw(p,sz)
            if i<len(parts)-1: page.insert_text((x,y-sz*0.38),'®',fontname='FootR',fontfile=FR,fontsize=supsz,color=FOOT); x+=tw('®',supsz)
        y+=lead

if __name__=='__main__':
    PN=int(sys.argv[1]); SZ=float(sys.argv[2]); OUT=sys.argv[3]
    src=f.open(SRC); out=f.open(); W,H=595.276,841.89
    lines=wrap(SZ,40,556); fh=(len(lines)-1)*SZ*1.26+SZ
    BOTTOM=811.0; ROW=60.0
    fT=BOTTOM-fh-12-ROW-21        # верх подвала
    D=fT-660.0                    # на сколько опускаем блок преимуществ
    CUT=522.0                     # над линией-разделителем преимуществ
    pg=out.new_page(width=W,height=H)
    # 1) верх как есть
    pg.show_pdf_page(f.Rect(0,0,W,CUT),src,PN,clip=f.Rect(0,0,W,CUT))
    # 2) зазор — ровный фон
    pg.draw_rect(f.Rect(-9,CUT,W+9,CUT+D+0.5),color=None,fill=BG)
    # 3) блок преимуществ, сдвинутый вниз
    pg.show_pdf_page(f.Rect(0,CUT+D,W,660+D),src,PN,clip=f.Rect(0,CUT,W,660))
    # 4) подвал
    pg.draw_rect(f.Rect(-9,fT,W+9,H+9),color=None,fill=FBG)
    pg.draw_line((40,fT+9.5),(556,fT+9.5),color=(1,1,1),width=0.5)
    r1=fT+21
    pg.show_pdf_page(f.Rect(40,r1+ROW/2-12.1,40+89.9,r1+ROW/2+12.1),src,PN,clip=f.Rect(40,681,129.9,705.2))   # лого
    pg.show_pdf_page(f.Rect(410,r1-2,557,r1+62),src,PN,clip=f.Rect(410,679,557,743))                         # «Инструкция…» + QR
    pg.insert_font(fontname='FootR',fontfile=FR)
    y=r1+7.0
    for t in LEGAL: pg.insert_text((406-tw(t,8),y),t,fontname='FootR',fontfile=FR,fontsize=8,color=FOOT); y+=10.1
    put_foot(pg,lines,SZ,40,BOTTOM)
    out.save(OUT,garbage=4,deflate=True)
    print('footer top',round(fT,1),'shift D',round(D,1),'lines',len(lines))
