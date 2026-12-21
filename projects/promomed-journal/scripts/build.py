import pymupdf as f, re, sys
from accent import draw, layout, SRC
from glyphs import glyphs_of
FD='/tmp/claude-0/s/050557660325/scratchpad/fonts/'
FR,FS,FB=FD+'Montserrat-400.ttf',FD+'Montserrat-600.ttf',FD+'Montserrat-700.ttf'
FONT={'MR':f.Font(fontfile=FR),'MS':f.Font(fontfile=FS),'MB':f.Font(fontfile=FB)}
WHITE=(1,1,1); OR=(1,0x6a/255,0x2b/255); FOOT=(0xd9/255,0xde/255,0xf5/255)
P2W1=180.51-40.4   # ширина «С 10 ДНЯ ТЕРАПИИ¹» на стр.2 (scale 1)
P2W2=331.1-220.0   # ширина «ЧЕРЕЗ 1 МЕСЯЦ»
OUT=sys.argv[1]
SWAP=len(sys.argv)>2 and sys.argv[2] in ('swap','swap11')
FIT=len(sys.argv)>2 and sys.argv[2] in ('swap11','print1')
PRINT1=len(sys.argv)>2 and sys.argv[2]=='print1'
if PRINT1: SWAP=True

def spans(page):
    r=[]
    for b in page.get_text('dict')['blocks']:
        if b['type']==0:
            for l in b['lines']:
                for s in l['spans']: r.append(s)
    return r
def sp(page,text,ymin=0,ymax=900,xmin=0,xmax=999):
    for s in spans(page):
        if s['text'].replace('\xa0',' ').strip()==text and ymin<=s['bbox'][1]<=ymax and xmin<=s['bbox'][0]<=xmax: return s
    raise KeyError(text)
def drw(page,rect):
    R=f.Rect(rect)+(-1.5,-1.5,1.5,1.5)
    for d in page.get_drawings():
        if d['rect'] in R and len(d['items'])>20: return d
    raise KeyError(rect)

def fonts(page):
    for n,fp in (('MR',FR),('MS',FS),('MB',FB)): page.insert_font(fontname=n,fontfile=fp)
def tw(t,fn,sz): return FONT[fn].text_length(t,fontsize=sz)
def text(page,x,y,t,fn,sz,col=WHITE,align='left',sup=None,supfn=None,supsz=None,suprise=None,supcol=WHITE):
    w=tw(t,fn,sz); sw=tw(sup,supfn or fn,supsz or sz*0.55) if sup else 0
    if align=='center': x=x-(w+sw)/2
    elif align=='right': x=x-(w+sw)
    page.insert_text((x,y),t,fontname=fn,fontsize=sz,color=col)
    if sup:
        page.insert_text((x+w+0.3,y-(suprise if suprise is not None else sz*0.35)),sup,fontname=supfn or fn,fontsize=supsz or sz*0.55,color=supcol)
def origin(s): return s['origin']

REFS=[('1','Курушина О.В., Думцев В.В. Астения у молодых пациентов и возможности ее коррекции. Журнал неврологии и психиатрии им. С.С. Корсакова. 2024;124(5):133–137.'),
 ('2','Екушева Е.В., Войтенков В.Б. Оценка клинической эффективности и безопасности препарата Брейнмакс в терапии пациентов с недементными когнитивными нарушениями. Журнал неврологии и психиатрии им. С.С. Корсакова. 2023;123(2):83–89. doi.org/10.17116/jnevro202312302183'),
 ('3','Инструкция по медицинскому применению препарата Брейнмакс®, ЛП-№(013143)-(РГ-RU) от 12.01.2026; раствор для внутривенного и внутримышечного введения, ЛП-№(010256)-(РГ-RU) от 21.05.2025.'),
 ('','ООО «ПРОМОМЕД ДМ». 129090, г. Москва, пр-т Мира, д. 13, стр. 1. Тел.: +7\xa0495\xa0640-25-28')]

REFS_P1=[REFS[0],
 ('2','Живолупов С.А., Самарцев И.Н., Бутакова Ю.С., Литвиненко И.В. Эффективность и клинический профиль действия препарата Брейнмакс в терапии больных с цереброваскулярной патологией (наблюдательное исследование ЭКВИЛИБРИСТ). Нервные болезни. 2022; 3: 42-50. DOI: 10.24412/2226-0757-2022-12909'),
 ('3','Инструкция по медицинскому применению препарата Брейнмакс, ЛП-№(010256)-(РГ-RU) от 21.05.2025.'),
 ('4','Инструкция по медицинскому применению препарата Брейнмакс, ЛП-№(013143)-(РГ-RU) от 12.01.2026.'),
 REFS[3]]
if PRINT1: REFS=REFS_P1
def footnotes(page, x0=40, x1=366, bottom=811.0, sz=4.0, lead=None, count=False):
    lead=lead or sz*1.26; supsz=sz*0.575
    lines=[]   # (sup, text) per line
    for sup,t in REFS:
        words=t.split(' '); cur=''; first=True
        for w in words:
            cand=(cur+' '+w).strip()
            lim=(x1-x0)-(tw(sup,'MR',supsz)+0.3 if first and sup else 0)
            if tw(cand,'MR',sz)>lim and cur:
                lines.append((sup if first else '',cur)); first=False; cur=w
            else: cur=cand
        lines.append((sup if first else '',cur))
    if count: return len(lines)
    y=bottom-(len(lines)-1)*lead
    top=y-sz
    for sup,t in lines:
        x=x0
        if sup:
            page.insert_text((x,y-sz*0.38),sup,fontname='MR',fontsize=supsz,color=FOOT); x+=tw(sup,'MR',supsz)+0.3
        if '®' in t:
            a,b=t.split('®',1)
            page.insert_text((x,y),a,fontname='MR',fontsize=sz,color=FOOT); x+=tw(a,'MR',sz)
            page.insert_text((x,y-sz*0.38),'®',fontname='MR',fontsize=supsz,color=FOOT); x+=tw('®','MR',supsz)
            page.insert_text((x,y),b,fontname='MR',fontsize=sz,color=FOOT)
        else:
            page.insert_text((x,y),t,fontname='MR',fontsize=sz,color=FOOT)
        y+=lead
    return top

def remove_logo(doc,page):
    for x in page.get_contents():
        c=doc.xref_stream(x)
        c2,n=re.subn(rb'q\s+[-\d.\s]+cm\s*/Im29\s+Do\s+Q',b'',c)
        if SWAP: c2,m=re.subn(rb'q\s+[-\d.\s]+cm\s*/Im76\s+Do\s+Q',b'',c2); assert m==1
        if n: doc.update_stream(x,c2); return True
    raise RuntimeError('logo not found')

def vector_headline(page):
    """стр. 2,3,5: заголовок «ЗАПАТЕНТОВАННЫЙ* …» в кривых — убираем звёздочку и центрируем строку"""
    W=drw(page,(98,139,498,155)); O=drw(page,(210,139,401,153))
    gl=glyphs_of(W)
    ast=[g for g in gl if g[0].height<5]; assert len(ast)==1, [g[0] for g in gl]
    ar=ast[0][0]
    left=[g for g in gl if g[0].x1<=ar.x0]; right=[g for g in gl if g[0].x0>=ar.x1]
    word_gap=min(right[0][0].x0, 999)-max(g[0].x1 for g in gl if g[0].x1< right[0][0].x0 and g[0].x0>O['rect'].x0) if False else 3.8
    jlast=max(g[0].x1 for g in left)
    gap_now=O['rect'].x0-jlast; shift=(gap_now-word_gap)/2
    return dict(W=W,O=O,left=left,right=right,shift=shift)
def draw_items(page,items,dx,col,eo=True):
    sh=page.new_shape()
    for it in items:
        pts=[q+(dx,0) for q in it[1:]]
        if it[0]=='l': sh.draw_line(*pts)
        elif it[0]=='c': sh.draw_bezier(*pts)
        elif it[0]=='re': sh.draw_rect(it[1].rect if hasattr(it[1],'rect') else it[1])
        elif it[0]=='qu': sh.draw_quad(it[1])
    sh.finish(fill=col,color=None,even_odd=eo,closePath=False); sh.commit()

def accent_scale(page,rect,refw):
    d=drw(page,rect); return d, d['rect'].width/refw
def baseline_of(d,s): return d['rect'].y0+(607.0-590.4)*s

doc=f.open(SRC)
for pn in ([0] if PRINT1 else range(5)):
    page=doc[pn]; P=pn+1
    remove_logo(doc,page)
    red=[]; todo=[]
    # --- подвал: сноски
    for s in spans(page):
        b=f.Rect(s['bbox'])
        if b.x0<372 and b.y0>676: red.append(b)
    # --- заголовок
    if P in (1,4):
        hs=[sp(page,'Запатентованный',130,140),sp(page,'*',130,145),sp(page,'нейрометаболический комплекс и антиоксидант',130,140)]
        y=origin(hs[0])[1]
        red+= [f.Rect(h['bbox']) for h in hs]
        todo.append(lambda page=page,y=y: text(page,297.64,y,'Запатентованный нейрометаболический комплекс и антиоксидант','MS',12.5,align='center'))
        hv=None
    else:
        hv=vector_headline(page)
        red.append(f.Rect(97,137,499,156))
    # --- преимущества
    if P==1:
        L=[sp(page,'Снижение симптомов усталости',450,470),sp(page,'и дневной сонливости',470,490),
           sp(page,'Повышение когнитивных возможностей',530,540),sp(page,'при легких и умеренных нарушениях',548,560)]
        red+=[f.Rect(s['bbox']) for s in L]
        for s in spans(page):
            b=f.Rect(s['bbox'])
            if 494<b.y0<500 or 569<b.y0<575: red.append(b)   # строки-акценты целиком
        y1,y2,y3=[origin(L[i])[1] for i in (0,1)]+[origin(sp(page,'дня',490,500))[1] if False else origin(L[1])[1]+18.0]
        y4,y5=origin(L[2])[1],origin(L[3])[1]; y6=y5+18.0
        def t1(page=page):
            text(page,40,y1,'Снижение усталости, дневной сонливости,','MR',12.2)
            text(page,40,y2,'выраженности легких КН','MR',12.2)
            text(page,40,y3,'с\xa010–15 дня терапии','MB',12.2,col=OR,sup='1',supfn='MR',supsz=7.1,suprise=4.2)
            text(page,40,y4,'Значимое уменьшение выраженности','MR',12.2)
            text(page,40,y5,'симптомов ХИГМ','MR',12.2)
            text(page,40,y6,'через 1,5\xa0мес терапии','MB',12.2,col=OR,sup='2',supfn='MR',supsz=7.1,suprise=4.2)
        todo.append(t1)
    if P==2:
        a=[sp(page,'Снижение симптомов',530,540),sp(page,'усталости и дневной',545,555),sp(page,'сонливости',560,570),
           sp(page,'Повышение когнитивных',530,540),sp(page,'возможностей при легких',545,555),sp(page,'и умеренных нарушениях',560,570),
           sp(page,'в условиях ишемии и',610,620),sp(page,'гипоксии',620,630),sp(page,'2',625,632,260,280)]
        red+=[f.Rect(s['bbox']) for s in a]
        ys=[origin(a[i])[1] for i in range(3)]; ysub=origin(a[6])[1]
        d1=drw(page,(40,590,178,609)); d2=drw(page,(220,590,331,609)); red+=[d1['rect']+(-.5,-.5,.5,.5),d2['rect']+(-.5,-.5,.5,.5)]
        def t2(page=page):
            for y,t in zip(ys,['Снижение усталости,','дневной сонливости,','выраженности легких КН']): text(page,40,y,t,'MS',10.5)
            for y,t in zip(ys,['Значимое уменьшение','выраженности','симптомов ХИГМ']): text(page,219.5,y,t,'MS',10.5)
            _,mn,mx=layout('С 10-15 ДНЯ ТЕРАПИИ¹',1.0); s=min(1.0,162/(mx-mn))
            draw(page,'С 10-15 ДНЯ ТЕРАПИИ¹',s,OR,baseline=607.0,anchor_x=40.4)
            draw(page,'ЧЕРЕЗ 1,5 МЕС',1.0,OR,baseline=607.0,anchor_x=220.0)
            text(page,219.5,ysub,'терапии','MB',9.4,sup='2',supsz=5.5,suprise=3.2)
        todo.append(t2)
    if P==3:
        a=[sp(page,x,520,600) for x in ['СНИЖЕНИЕ СИМПТОМОВ','УСТАЛОСТИ И ДНЕВНОЙ','СОНЛИВОСТИ','ПОВЫШЕНИЕ','КОГНИТИВНЫХ','ВОЗМОЖНОСТЕЙ ПРИ','ЛЕГКИХ И УМЕРЕННЫХ','НАРУШЕНИЯХ']]
        b=[sp(page,'В УСЛОВИЯХ ИШЕМИИ И',620,640),sp(page,'ГИПОКСИИ',630,645),sp(page,'2',635,645,300,330)]
        red+=[f.Rect(s['bbox']) for s in a+b]
        ys=[origin(a[i])[1] for i in range(3)]; ysub=origin(b[0])[1]
        d1,s1=accent_scale(page,(62,606,179,622),P2W1); d2,s2=accent_scale(page,(248,606,342,622),P2W2)
        red+=[d1['rect']+(-.5,-.5,.5,.5),d2['rect']+(-.5,-.5,.5,.5)]
        def t3(page=page):
            for y,t in zip(ys,['СНИЖЕНИЕ УСТАЛОСТИ,','ДНЕВНОЙ СОНЛИВОСТИ,','ВЫРАЖЕННОСТИ ЛЕГКИХ КН']): text(page,121,y,t,'MB',8.8,align='center')
            for y,t in zip(ys,['ЗНАЧИМОЕ УМЕНЬШЕНИЕ','ВЫРАЖЕННОСТИ','СИМПТОМОВ ХИГМ']): text(page,295,y,t,'MB',8.8,align='center')
            _,mn,mx=layout('С 10-15 ДНЯ ТЕРАПИИ¹',s1); s=s1*min(1.0,148/(mx-mn))
            draw(page,'С 10-15 ДНЯ ТЕРАПИИ¹',s,OR,baseline=baseline_of(d1,s1),anchor_x=121,align='center')
            draw(page,'ЧЕРЕЗ 1,5 МЕС',s2,OR,baseline=baseline_of(d2,s2),anchor_x=295,align='center')
            text(page,295,ysub,'ТЕРАПИИ','MB',7.9,align='center',sup='2',supsz=4.6,suprise=2.8)
        todo.append(t3)
    if P==4:
        a=[sp(page,x,450,580,220,240) for x in ['Снижение симптомов','усталости и дневной','сонливости','Повышение когнитивных','возможностей при легких и','умеренных нарушениях']]
        b=[sp(page,'в условиях ишемии и гипоксии',550,565),sp(page,'2',555,565,530,540)]
        red+=[f.Rect(s['bbox']) for s in a+b]
        ys1=[origin(a[i])[1] for i in range(3)]; ys2=[origin(a[i])[1] for i in range(3,6)]; ysub=origin(b[0])[1]
        d1,s1=accent_scale(page,(423,470,535,485),P2W1); d2,s2=accent_scale(page,(445,540,535,556),P2W2)
        red+=[d1['rect']+(-.5,-.5,.5,.5),d2['rect']+(-.5,-.5,.5,.5)]
        R1=d1['rect'].x1; R2=d2['rect'].x1
        def t4(page=page):
            for y,t in zip(ys1,['Снижение усталости,','дневной сонливости,','выраженности легких КН']): text(page,232,y,t,'MS',9.8)
            for y,t in zip(ys2,['Значимое уменьшение','выраженности','симптомов ХИГМ']): text(page,232,y,t,'MS',9.8)
            draw(page,'С 10-15 ДНЯ ТЕРАПИИ¹',s1,WHITE,baseline=baseline_of(d1,s1),anchor_x=R1,align='right')
            draw(page,'ЧЕРЕЗ 1,5 МЕС',s2,WHITE,baseline=baseline_of(d2,s2),anchor_x=R2,align='right')
            text(page,536,ysub,'терапии','MB',7.5,align='right',sup='2',supsz=4.3,suprise=2.6)
        todo.append(t4)
    if P==5:
        a=[sp(page,x,440,545,55,70) for x in ['Снижение симптомов усталости и дневной','сонливости','Повышение когнитивных возможностей при','легких и умеренных нарушениях']]
        b=[sp(page,'в условиях ишемии и гипоксии',520,530),sp(page,'2',525,535,525,540)]
        red+=[f.Rect(s['bbox']) for s in a+b]
        ys=[origin(s)[1] for s in a]; ysub=origin(b[0])[1]
        d1,s1=accent_scale(page,(410,460,516,475),P2W1); d2,s2=accent_scale(page,(421,510,506,524),P2W2)
        red+=[d1['rect']+(-.5,-.5,.5,.5),d2['rect']+(-.5,-.5,.5,.5)]
        C=(375+551)/2
        def t5(page=page):
            text(page,62,ys[0],'Снижение усталости, дневной сонливости,','MS',10.8); text(page,62,ys[1],'выраженности легких КН','MS',10.8)
            text(page,62,ys[2],'Значимое уменьшение выраженности','MS',10.8); text(page,62,ys[3],'симптомов ХИГМ','MS',10.8)
            draw(page,'С 10-15 ДНЯ ТЕРАПИИ¹',s1,WHITE,baseline=baseline_of(d1,s1),anchor_x=C,align='center')
            draw(page,'ЧЕРЕЗ 1,5 МЕС',s2,WHITE,baseline=baseline_of(d2,s2),anchor_x=C,align='center')
            text(page,C,ysub,'терапии','MB',8.0,align='center',sup='2',supsz=4.6,suprise=2.8)
        todo.append(t5)
    # --- применяем удаление
    if PRINT1:
        for s_ in spans(page):
            if s_['text'].strip() in ('Комплексный нейрометаболический','препарат и антиоксидант') and 185<s_['bbox'][1]<222: red.append(f.Rect(s_['bbox']))
    if SWAP:
        for s_ in spans(page):
            if s_['text'].strip() in ('Инструкция по','применению') and s_['bbox'][1]>676: red.append(f.Rect(s_['bbox']))
    for r in red: page.add_redact_annot(r,fill=False)
    page.apply_redactions(images=f.PDF_REDACT_IMAGE_NONE,graphics=f.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED,text=f.PDF_REDACT_TEXT_REMOVE)
    fonts(page)
    if hv:
        sh=hv['shift']
        draw_items(page,[it for g in hv['left'] for it in g[1]],+sh,WHITE,hv['W'].get('even_odd',True))
        draw_items(page,[it for g in hv['right'] for it in g[1]],-sh,WHITE,hv['W'].get('even_odd',True))
        draw_items(page,hv['O']['items'],-sh,hv['O']['fill'],hv['O'].get('even_odd',True))
    for t in todo: t()
    if FIT:
        Y0,Y1=756.91,807.79; best=None; sz=4.0
        while sz<=8.0:
            n=footnotes(page,sz=sz,count=True); ld=(Y1-Y0)/(n-1)
            if 1.18<=ld/sz<=1.32: best=(sz,ld,n)
            sz=round(sz+0.05,2)
        top=footnotes(page,sz=best[0],lead=best[1],bottom=Y1); print('fit',best)
    else:
        top=footnotes(page)
    if SWAP:
        page.insert_image(f.Rect(40,680.2,100,740.2),xref=76)
        page.insert_text((108,688.5),'Инструкция по',fontname='MS',fontsize=8.5,color=WHITE)
        page.insert_text((108,698.8),'применению',fontname='MS',fontsize=8.5,color=WHITE)
        page.insert_image(f.Rect(556-89.83,681.0,556,681.0+24.151),xref=29)
    else:
        page.insert_image(f.Rect(40,681.0,40+89.83,681.0+24.151),xref=29)
    print(P,'footnotes top',round(top,1))
(doc.select([0]) if PRINT1 else None); doc.subset_fonts(); doc.save(OUT,garbage=4,deflate=True)
print('saved',OUT)
