import pymupdf as f
SRC='/home/user/contentlanding/projects/promomed-journal/source/promomed_brainmax_journal_modules_v07_A4.pdf'

def subpaths(items):
    subs=[];cur=[];last=None
    for it in items:
        start=it[1]
        if cur and last is not None and (abs(start.x-last.x)>0.01 or abs(start.y-last.y)>0.01):
            subs.append(cur);cur=[]
        cur.append(it); last=it[-1]
    if cur: subs.append(cur)
    return subs

def bbox(items):
    xs=[];ys=[]
    for it in items:
        for p in it[1:]:
            if isinstance(p,f.Point): xs.append(p.x);ys.append(p.y)
    return f.Rect(min(xs),min(ys),max(xs),max(ys))

def glyphs_of(drawing):
    subs=[(bbox(s),s) for s in subpaths(drawing['items'])]
    subs.sort(key=lambda t:t[0].x0)
    gl=[]
    for r,s in subs:
        if gl and r.x0 < gl[-1][0].x1-0.05:
            gl[-1][0]|=r; gl[-1][1].extend(s)
        else: gl.append([f.Rect(r),list(s)])
    return gl

def find(page,rect):
    for d in page.get_drawings():
        if d['rect'] in f.Rect(rect)+(-1,-1,1,1) and len(d['items'])>20: return d
if __name__=='__main__':
    doc=f.open(SRC)
    for rect in [(40,590,178,609),(220,590,331,609),(98,139,498,155),(210,139,401,153)]:
        d=find(doc[1],rect); g=glyphs_of(d)
        print(rect,len(g),d.get('even_odd'),d.get('closePath'))
        print('  ',[(round(r.x0,1),round(r.x1,1),round(r.y0,1),round(r.y1,1)) for r,_ in g])
