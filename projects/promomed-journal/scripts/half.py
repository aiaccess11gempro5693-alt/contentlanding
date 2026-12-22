# 1/2 полосы РМЖ: горизонтальный 210x148.5 и вертикальный 105x297 мм из листа 1 (v11 + правки 21.12)
import pymupdf as f, re, sys
WK='/tmp/claude-0/s/050557660325/scratchpad/work/'
P1=WK+'p1print.pdf'                                                         # лист 1 с правками
V11='/home/user/contentlanding/projects/promomed-journal/out/promomed_brainmax_journal_modules_v11_A4.pdf'  # для ряда молекул (стр.2)
FD='/tmp/claude-0/s/050557660325/scratchpad/fonts/'
FR,FS,FB=FD+'Montserrat-400.ttf',FD+'Montserrat-600.ttf',FD+'Montserrat-700.ttf'
FONT={'R':f.Font(fontfile=FR),'S':f.Font(fontfile=FS),'B':f.Font(fontfile=FB)}
FF={'R':FR,'S':FS,'B':FB}
WHITE=(1,1,1); OR=(1,0x6a/255,0x2b/255); FOOT=(0xd9/255,0xde/255,0xf5/255); FBG=(.039215689,.047058826,.2)
SEP=(0.9686,0.9608,1.0)
REFS=[('1','Курушина О.В., Думцев В.В. Астения у молодых пациентов и возможности ее коррекции. Журнал неврологии и психиатрии им. С.С. Корсакова. 2024;124(5):133–137.'),
 ('2','Живолупов С.А., Самарцев И.Н., Бутакова Ю.С., Литвиненко И.В. Эффективность и клинический профиль действия препарата Брейнмакс в терапии больных с цереброваскулярной патологией (наблюдательное исследование ЭКВИЛИБРИСТ). Нервные болезни. 2022; 3: 42-50. DOI: 10.24412/2226-0757-2022-12909'),
 ('3','Инструкция по медицинскому применению препарата Брейнмакс, ЛП-№(010256)-(РГ-RU) от 21.05.2025.'),
 ('4','Инструкция по медицинскому применению препарата Брейнмакс, ЛП-№(013143)-(РГ-RU) от 12.01.2026.'),
 ('','ООО «ПРОМОМЕД ДМ». 129090, г. Москва, пр-т Мира, д. 13, стр. 1. Тел.: +7\xa0495\xa0640-25-28')]
LEGAL=['promomed.ru/catalog/original/breynmaks','Информация для медицинских и','фармацевтических работников','Имеются противопоказания, необходимо','ознакомиться с инструкцией','Реклама']
BEN=[(['Снижение усталости, дневной сонливости,','выраженности легких КН'],'с\xa010–15 дня терапии','1'),
     (['Значимое уменьшение выраженности','симптомов ХИГМ'],'через 1,5\xa0мес терапии','2'),
     (['Снижение тревожности','и эмоциональной лабильности'],None,'3')]
tw=lambda t,fn,sz: FONT[fn].text_length(t,fontsize=sz)

def strip(stream, keep_bg):
    m=re.search(rb'/Figure<</MCID 4>>BDC.*?EMC',stream,re.S); end=m.end()
    if keep_bg:
        pre=stream[:end]
        qn=len(re.findall(rb'(?<![^\s])q(?![^\s])',pre)); Qn=len(re.findall(rb'(?<![^\s])Q(?![^\s])',pre))
        return pre+b'\n'+b'Q\n'*(qn-Qn)
    head,body=stream[:end],stream[end:]
    head=re.sub(rb'(?:[\d.]+\s+){3}rg\s+[-\d.\s]+m\s+(?:[-\d.\s]+l\s+)+h\s+f\*',b'',head)
    head=re.sub(rb'(?<![^\s])[-\d.\s]+m\s+(?:[-\d.\s]+l\s+)+h\s+f\*',b'',head)
    head=re.sub(rb'q\s+[-\d.\s]+cm\s*/Im[1-4]\s+Do\s+Q',b'',head)
    return head+body
def split(path,keep):
    d=f.open(path)
    for p in d:
        xs=p.get_contents(); c=b'\n'.join(d.xref_stream(x) for x in xs)
        nx=d.get_new_xref(); d.update_object(nx,'<<>>'); d.update_stream(nx,strip(c,keep)); d.xref_set_key(p.xref,'Contents',f'{nx} 0 R')
    return d
BG=split(P1,True); CT=split(P1,False); CT2=split(V11,False)

LOG=[]
def put(pg,doc,pn,clip,x,y,scale=None,w=None,align='left',name='clip'):
    clip=f.Rect(clip); s=scale or w/clip.width
    W_,H_=clip.width*s,clip.height*s
    if align=='center': x=x-W_/2
    elif align=='right': x=x-W_
    pg.show_pdf_page(f.Rect(x,y,x+W_,y+H_),doc,pn,clip=clip); r=f.Rect(x,y,x+W_,y+H_); LOG.append((name,clip,r,s)); return r
def text(pg,x,y,t,fn,sz,col=WHITE,align='left',sup=None,supsz=None,suprise=None,supfn='R'):
    w=tw(t,fn,sz); ss=supsz or sz*0.58; sw=tw(sup,supfn,ss)+0.3 if sup else 0
    if align=='center': x-= (w+sw)/2
    elif align=='right': x-= (w+sw)
    pg.insert_text((x,y),t,fontname='F'+fn,fontfile=FF[fn],fontsize=sz,color=col); LOG.append(('text:'+t[:18],None,f.Rect(x,y-sz*0.75,x+w+sw,y+sz*0.22),1))
    if sup: pg.insert_text((x+w+0.3,y-(suprise if suprise is not None else sz*0.35)),sup,fontname='F'+supfn,fontfile=FF[supfn],fontsize=ss,color=WHITE)
def wrap_refs(sz,width):
    supsz=sz*0.575; out=[]
    for sup,t in REFS:
        cur='';first=True
        for w_ in t.split(' '):
            cand=(cur+' '+w_).strip(); lim=width-(tw(sup,'R',supsz)+0.3 if first and sup else 0)
            if tw(cand,'R',sz)>lim and cur: out.append((sup if first else '',cur)); first=False; cur=w_
            else: cur=cand
        out.append((sup if first else '',cur))
    return out
def footnotes(pg,x0,width,top_base,sz,lead=None):
    lead=lead or sz*1.26; supsz=sz*0.575; y=top_base
    for sup,t in wrap_refs(sz,width):
        x=x0
        if sup: pg.insert_text((x,y-sz*0.38),sup,fontname='FR',fontfile=FR,fontsize=supsz,color=FOOT); x+=tw(sup,'R',supsz)+0.3
        pg.insert_text((x,y),t,fontname='FR',fontfile=FR,fontsize=sz,color=FOOT); LOG.append(('foot:'+t[:14],None,f.Rect(x,y-sz*0.75,x+tw(t,'R',sz),y+sz*0.22),1)); y+=lead
    return y-lead
def benefits(pg,x0,x1,y,sz,gap):
    lead=sz*1.48
    for i,(lab,acc,sup) in enumerate(BEN):
        for j,l in enumerate(lab):
            last=(j==len(lab)-1 and acc is None)
            text(pg,x0,y,l,'R',sz,sup=sup if last else None,supsz=sz*0.58); y+=lead
        if acc: text(pg,x0,y,acc,'B',sz,col=OR,sup=sup,supsz=sz*0.58); y+=lead
        if i<2:
            y+=gap*0.5-lead*0.55
            pg.draw_rect(f.Rect(x0,y,x1,y+0.6),color=None,fill=SEP,fill_opacity=0.35); y+=gap*0.5+lead*0.55
    return y
def legal(pg,xr,y,sz,lead):
    for t in LEGAL: text(pg,xr,y,t,'R',sz,col=FOOT,align='right'); y+=lead
    return y

# --- куски листа 1 (координаты A4, pt) ---
TITLE=(100,30,498,120)
PACKS=(84,182,488,398)
SPHERE_COL=(399,444,560,656)      # «Уникальная технология создания» + сфера + подписи (вертикально)
QR=(39.6,679.8,100.6,740.6)
QRLBL=(105,680,175,703)
LOGO=(466,680.5,556.3,705.6)
MOLROW=(28,436,340,521)           # стр.2: сфера + МЕЛЬДОНИЙ / ЭТИЛМЕТИЛ…
MOLLBL=(428,450,558,500)          # стр.2: «УНИКАЛЬНАЯ ТЕХНОЛОГИЯ СОЗДАНИЯ»

CARD=(0.0431,0.0549,0.2353)
def card(pg,r):
    pg.draw_rect(f.Rect(r),color=WHITE,fill=CARD,fill_opacity=0.82,stroke_opacity=0.35,width=0.5,radius=0.06)
def ben_height(sz,gap):
    lead=sz*1.48; n=sum(len(l)+(1 if a else 0) for l,a,_ in BEN); return n*lead+2*gap-lead*0.3

def horizontal(out):
    W,H=595.276,420.945; M=28.35; pg=out.new_page(width=W,height=H)
    pg.show_pdf_page(f.Rect(0,0,W,H),BG,0,clip=f.Rect(0,118,595.276,118+420.945))
    r=put(pg,CT,0,TITLE,W/2,14.5,scale=0.50,align='center')
    text(pg,W/2,r.y1+9,'Запатентованный нейрометаболический комплекс и антиоксидант','S',8.6,align='center')
    text(pg,W/2,r.y1+20,'для улучшения когнитивных функций и работоспособности','S',8.6,align='center')
    top=r.y1+30; fT=H-84
    # слева: упаковки (реальные границы коробок в A4: x 99..474), подпись и ряд молекул
    s=0.66; rp=put(pg,CT,0,PACKS,M-(99-84)*s,top,scale=s)
    sm=0.66
    WL=(434.6,465.5,555.6,479.5); OL=(507.6,481.5,555.6,496.5)     # стр.2: «УНИКАЛЬНАЯ ТЕХНОЛОГИЯ» / «СОЗДАНИЯ»
    cx0m=M-8; cx1m=M-(32-28)*sm+(330-28)*sm+10
    inner=(cx1m-cx0m)-2*12; gapw=3.8
    hs=0.78                                         # заголовок блока: заметно меньше логотипа БРЕЙНМАКС
    ly0=rp.y1+4
    hh=(WL[3]-WL[1])*hs
    rm_h=(521-436)*sm
    molcard=f.Rect(cx0m,ly0-4,cx1m,ly0+8+hh+4+rm_h+2); card(pg,molcard)
    rw=put(pg,CT2,1,WL,cx0m+12,ly0+7,scale=hs)
    put(pg,CT2,1,OL,rw.x1+gapw*hs,ly0+7+((WL[3]-WL[1])-(OL[3]-OL[1]))/2*hs,scale=hs)
    rm=put(pg,CT2,1,MOLROW,M-(32-28)*sm,rw.y1+3,scale=sm)
    # справа: карточка с преимуществами
    cx0,cx1=316,W-M+8; zone0,zone1=top+2,fT-14
    sz,gap=10.2,18; h=ben_height(sz,gap); pad=14
    ch=h+2*pad+2; cy0=zone0+(zone1-zone0-ch)/2; cy1=cy0+ch
    card(pg,(cx0,cy0,cx1,cy1))
    benefits(pg,cx0+14,cx1-14,cy0+pad+sz,sz,gap)
    # подвал
    pg.draw_rect(f.Rect(-9,fT,W+9,H+9),color=None,fill=FBG)
    pg.draw_rect(f.Rect(M,fT+6,W-M,fT+6.6),color=None,fill=WHITE)
    put(pg,CT,0,QR,M,fT+13,scale=0.56)
    text(pg,M+39,fT+20,'Инструкция по','S',6.2); text(pg,M+39,fT+27.5,'применению','S',6.2)
    put(pg,CT,0,LOGO,M,fT+53,scale=0.6)
    footnotes(pg,M+100,292,fT+16.5,4.6,lead=5.75)
    legal(pg,W-M,fT+16.5,5.8,7.2)
    return {'bottom_logo':fT+53+25.1*0.6,'H':H,'mol_bottom':rm.y1,'fT':fT}

def big_molecule(pg,x0,y0,width,ss):
    """сфера крупно слева, подписи справа; «ЭТИЛМЕТИЛГИДРОКСИПИРИДИНА / СУКЦИНАТ» в две строки"""
    S=(31.5,439.5,113.0,521.2); CY=(130.5,456.5,179.5,469.5); O1=(130.5,491.5,261.3,502.5); O2=(262.8,491.5,304.5,502.5)
    CYAN=(0.247,0.8235,0.9686); ORG=(1.0,0.4157,0.1686)
    rs=put(pg,CT2,1,S,x0,y0,scale=ss)
    gapl=12; lx=rs.x1+gapl; ls=(x0+width-lx)/(O1[2]-O1[0])
    for yy,col in ((463.45,CYAN),(496.05,ORG)):
        ly=y0+(yy-S[1])*ss
        th=1.1*ss/2; pg.draw_rect(f.Rect(rs.x1-1.0,ly-th,lx-3,ly+th),color=None,fill=col)
    ycy=y0+(463.45-S[1])*ss; put(pg,CT2,1,CY,lx,ycy-(463.0-CY[1])*ls,scale=ls)
    yor=y0+(496.05-S[1])*ss; top1=yor-(497.0-O1[1])*ls
    r1=put(pg,CT2,1,O1,lx,top1,scale=ls); put(pg,CT2,1,O2,lx,r1.y1+1.5*ls-(O2[1]-O1[1])*ls+0,scale=ls)
    return rs

def vertical(out):
    W,H=297.638,841.89; M=28.35; pg=out.new_page(width=W,height=H)
    pg.show_pdf_page(f.Rect(0,0,W,H),BG,0,clip=f.Rect(148.8,0,148.8+W,H))
    r=put(pg,CT,0,TITLE,W/2,20,scale=0.60,align='center')
    y=r.y1+14
    for t in ['Запатентованный нейрометаболический','комплекс и антиоксидант','для улучшения когнитивных функций','и работоспособности']:
        text(pg,W/2,y,t,'S',9.0,align='center'); y+=11.6
    # --- компактный подвал: высота по содержимому
    FN=4.6; FL=5.6; nfoot=len(wrap_refs(FN,W-2*M))
    foot_first=86; fT=H-20-(foot_first+(nfoot-1)*FL)
    # --- блоки
    sp=0.64; packs_h=(PACKS[3]-PACKS[1])*sp
    sz,gap=10.0,20; bh=ben_height(sz,gap)+30
    WL=(434.6,465.5,555.6,479.5); OL=(507.6,481.5,555.6,496.5); hs=0.9; gapw=3.8
    cx0,cx1=M-9,W-M+9; ss=1.32
    hh=(WL[3]-WL[1])*hs; sph=(521.2-439.5)*ss
    mh=10+hh+8+sph+8
    g=(fT-(y+2)-packs_h-bh-mh)/3
    rp=put(pg,CT,0,PACKS,W/2,y+2,scale=sp,align='center')
    cy0=rp.y1+g*0.7; cy1=cy0+bh
    card(pg,(cx0,cy0,cx1,cy1))
    benefits(pg,M+3,W-M-3,cy0+15+sz,sz,gap)
    my0=cy1+g*1.0
    card(pg,(cx0,my0,cx1,my0+mh))
    rw=put(pg,CT2,1,WL,cx0+10,my0+10,scale=hs)
    put(pg,CT2,1,OL,rw.x1+gapw*hs,my0+10+((WL[3]-WL[1])-(OL[3]-OL[1]))/2*hs,scale=hs)
    rs=big_molecule(pg,M+1,rw.y1+8,W-2*M-2,ss)
    # --- подвал
    pg.draw_rect(f.Rect(-9,fT,W+9,H+9),color=None,fill=FBG)
    pg.draw_rect(f.Rect(M,fT+7,W-M,fT+7.6),color=None,fill=WHITE)
    put(pg,CT,0,QR,M,fT+15,scale=0.64)
    text(pg,M+44,fT+22,'Инструкция по','S',6.8); text(pg,M+44,fT+30.5,'применению','S',6.8)
    put(pg,CT,0,LOGO,W-M,fT+15,scale=0.72,align='right')
    legal(pg,W-M,fT+40,6.2,7.4)
    last=footnotes(pg,M,W-2*M,fT+foot_first,FN,lead=FL)
    return {'mol':(round(rs.y0),round(rs.y1)),'gap':round(g,1),'fT':round(fT,1),'footer_h_mm':round((H-fT)/72*25.4,1),'last_foot':round(last,1),'H':H}

LOG.clear(); out=f.open(); print('H',horizontal(out)); LOGH=list(LOG); out.subset_fonts(); out.save(WK+'half_h.pdf',garbage=4,deflate=True)
LOG.clear(); out=f.open(); print('V',vertical(out)); LOGV=list(LOG); out.subset_fonts(); out.save(WK+'half_v.pdf',garbage=4,deflate=True)
