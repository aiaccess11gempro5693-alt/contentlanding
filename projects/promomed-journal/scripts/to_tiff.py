import pymupdf as f, numpy as np, sys
from PIL import Image, ImageCms
SRC,OUT=sys.argv[1],sys.argv[2]
ICC='/tmp/claude-0/s/050557660325/scratchpad/icc/ext/usr/share/color/icc/ISOcoated_v2_300_eci.icc'
B=59                          # вылет 5 мм = 59 px при 300 ppi
p=f.open(SRC)[0]
TW,TH=round(p.rect.width/72*300),round(p.rect.height/72*300)   # обрезной формат
pix=p.get_pixmap(matrix=f.Matrix(TW/p.rect.width, TH/p.rect.height), alpha=False, colorspace=f.csRGB)
assert (pix.width,pix.height)==(TW,TH),(pix.width,pix.height)
a=np.frombuffer(pix.samples,dtype=np.uint8).reshape(TH,TW,3)
a=np.pad(a,((B,B),(B,B),(0,0)),mode='reflect')    # вылеты: зеркальное продолжение фона
rgb=Image.fromarray(a,'RGB')
tr=ImageCms.buildTransform(ImageCms.createProfile('sRGB'),ImageCms.getOpenProfile(ICC),'RGB','CMYK',
    renderingIntent=ImageCms.Intent.PERCEPTUAL, flags=ImageCms.Flags.BLACKPOINTCOMPENSATION)
cmyk=ImageCms.applyTransform(rgb,tr)
c=np.asarray(cmyk).astype(int); tac=c.sum(axis=2)/255*100
print('size px',cmyk.size,'mm',[round(v/300*25.4,1) for v in cmyk.size],'TAC max %.1f%%  p99.9 %.1f%%'%(tac.max(),np.percentile(tac,99.9)))
cmyk.info.pop('icc_profile',None); cmyk.save(OUT,compression='tiff_lzw',dpi=(300,300),icc_profile=None)
