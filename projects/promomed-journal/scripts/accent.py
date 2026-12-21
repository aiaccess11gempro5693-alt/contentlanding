# Сборка акцентных надписей (Bebas Neue Cyrillic) из контуров v07 + латинского Bebas Neue Bold
import pymupdf as f
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from glyphs import SRC, glyphs_of, find
TTF='/tmp/claude-0/s/050557660325/scratchpad/tp/package/TypoPRO-BebasNeue-Bold.ttf'
BASE=607.0; CAP=16.4  # p2: базовая линия и высота прописных
SB=0.8                # боковой отступ контурных букв (pt при CAP=16.4)

class ItemPen(BasePen):
    def __init__(s,gs,sc,dx,dy):
        super().__init__(gs); s.items=[]; s.sc=sc; s.dx=dx; s.dy=dy; s.cur=None; s.start=None
    def P(s,pt): return f.Point(s.dx+pt[0]*s.sc, s.dy-pt[1]*s.sc)
    def _moveTo(s,p): s.cur=s.P(p); s.start=s.cur
    def _lineTo(s,p): q=s.P(p); s.items.append(('l',s.cur,q)); s.cur=q
    def _curveToOne(s,a,b,c):
        A,B,C=s.P(a),s.P(b),s.P(c); s.items.append(('c',s.cur,A,B,C)); s.cur=C
    def _qCurveToOne(s,a,b):
        p0=s.cur; A=s.P(a); B=s.P(b)
        c1=p0+(A-p0)*(2/3); c2=B+(A-B)*(2/3); s.items.append(('c',p0,c1,c2,B)); s.cur=B
    def _closePath(s):
        if s.cur and s.start and (s.cur.x!=s.start.x or s.cur.y!=s.start.y): s.items.append(('l',s.cur,s.start))
        s.cur=s.start

_tt=TTFont(TTF); _gs=_tt.getGlyphSet(); _cm=_tt.getBestCmap(); _upm=_tt['head'].unitsPerEm
_hm=_tt['hmtx']
_ttR=TTFont(TTF.replace('Bold','Regular')); _gsR=_ttR.getGlyphSet(); _hmR=_ttR['hmtx']
SC=CAP/700.0

def tt_glyph(ch, scale=1.0, sup=False, regular=False):
    g=_cm[ord(ch)]; sc=SC*scale
    gs,hm=(_gsR,_hmR) if regular else (_gs,_hm)
    pen=ItemPen(gs,sc,0,0); gs[g].draw(pen)
    adv,lsb=hm[g]
    return dict(items=pen.items, adv=adv*sc, sup=sup)

def build_lib():
    doc=f.open(SRC); p=doc[1]
    lib={}
    for rect,chars in [((40,590,178,609),'С10ДНЯТЕРАПИИ¹'),((220,590,331,609),'ЧЕРЕЗ1МЕСЯЦ')]:
        gl=glyphs_of(find(p,rect))
        assert len(gl)==len(chars),(len(gl),chars)
        for (r,items),ch in zip(gl,chars):
            if ch in lib or ch in '10': continue
            x0=r.x0
            its=[tuple([it[0]]+[f.Point(q.x-x0,q.y-BASE) for q in it[1:]]) for it in items]
            lib[ch]=dict(items=its, adv=r.width+2*SB, lsb=SB)
    return lib

LIB=build_lib()

def layout(text, scale):
    """возвращает список (items_abs_rel, x) и общую ширину; координаты относительно (x=0, baseline=0)"""
    out=[]; x=0.0
    for ch in text:
        if ch==' ':
            x+= _hm[_cm[32]][0]*SC*scale; continue
        if ch=='²':
            g=tt_glyph('2',0.5*scale,regular=True); top=-CAP*scale  # верх надстрочника = верх прописных
            its=[tuple([it[0]]+[f.Point(q.x+x+0.6*scale, q.y+top+CAP*0.5*scale) for q in it[1:]]) for it in g['items']]
            out+=its; x+=g['adv']; continue
        if ch in LIB and ch not in '0123456789,–-':
            g=LIB[ch]
            its=[tuple([it[0]]+[f.Point(q.x*scale+x+g['lsb']*scale, q.y*scale) for q in it[1:]]) for it in g['items']]
            out+=its; x+=g['adv']*scale
        else:
            g=tt_glyph(ch,scale)
            its=[tuple([it[0]]+[f.Point(q.x+x, q.y) for q in it[1:]]) for it in g['items']]
            out+=its; x+=g['adv']
    # реальные границы
    xs=[q.x for it in out for q in it[1:]]
    return out, min(xs), max(xs)

def draw(page, text, scale, color, x=None, baseline=None, align='left', anchor_x=None):
    items, mn, mx = layout(text, scale)
    if align=='left': dx=anchor_x-mn
    elif align=='right': dx=anchor_x-mx
    else: dx=anchor_x-(mn+mx)/2
    sh=page.new_shape()
    for it in items:
        pts=[q+(dx,baseline) for q in it[1:]]
        if it[0]=='l': sh.draw_line(*pts)
        elif it[0]=='c': sh.draw_bezier(*pts)
    sh.finish(fill=color, color=None, even_odd=True, closePath=False)
    sh.commit()
    return (mn+dx, mx+dx)
