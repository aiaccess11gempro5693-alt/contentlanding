import numpy as np, potrace
from PIL import Image
im=Image.open('/home/user/contentlanding/projects/promomed-clm/design/full/f10_instr_logo.png').convert('RGB')
a=np.asarray(im).astype(float)
r,g,b=a[...,0],a[...,1],a[...,2]
navy=np.array([19,33,106.])
# white-ness: min channel relative to navy
white=np.clip((np.minimum(np.minimum(r,g),b)-60)/(230-60),0,1)
orange=np.clip(((r-b)-40)/(200-40),0,1)*(1-white)
X=np.arange(a.shape[1])[None,:].repeat(a.shape[0],0)
orange[X>373]=0
white[X>373]=0
S=10
def trace(m):
    from PIL import ImageFilter
    big=Image.fromarray((m*255).astype(np.uint8)).resize((m.shape[1]*S,m.shape[0]*S),Image.BICUBIC).filter(ImageFilter.GaussianBlur(S*0.5))
    bm=potrace.Bitmap(np.asarray(big)<=127)
    path=bm.trace(turdsize=50,alphamax=1.0,opttolerance=0.3)
    d=[]
    for c in path:
        s=c.start_point;d.append(f"M{s.x/S:.2f},{s.y/S:.2f}")
        for seg in c.segments:
            if seg.is_corner:d.append(f"L{seg.c.x/S:.2f},{seg.c.y/S:.2f}L{seg.end_point.x/S:.2f},{seg.end_point.y/S:.2f}")
            else:d.append(f"C{seg.c1.x/S:.2f},{seg.c1.y/S:.2f} {seg.c2.x/S:.2f},{seg.c2.y/S:.2f} {seg.end_point.x/S:.2f},{seg.end_point.y/S:.2f}")
        d.append("Z")
    return " ".join(d)
dw,do=trace(white),trace(orange)
# bbox of content
m=(white+orange)>0.5;ys,xs=np.where(m);x0,x1,y0,y1=xs.min()-2,xs.max()+2,ys.min()-2,ys.max()+2
print(x0,x1,y0,y1)
for name,cw in [('light','#253866'),('dark','#FFFFFF')]:
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {x1-x0} {y1-y0}" width="{(x1-x0)*4}" height="{(y1-y0)*4}"><path fill="{cw}" fill-rule="evenodd" d="{dw}"/><path fill="#DF5E1F" fill-rule="evenodd" d="{do}"/></svg>'
    open(f'brainmax_logo_{name}.svg','w').write(svg)
