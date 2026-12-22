"""Подготовка слоёв: вырезка фона (зелёный хромакей / белый), обрезка по содержимому."""
import sys, numpy as np
from PIL import Image
def crop(im, pad=8):
    bb = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
    l,t,r,b = bb; return im.crop((max(0,l-pad),max(0,t-pad),min(im.width,r+pad),min(im.height,b+pad)))
def key_green(src, dst):
    a = np.asarray(Image.open(src).convert("RGB")).astype(float)
    r,g,b = a[...,0],a[...,1],a[...,2]
    greenness = g - np.maximum(r,b)
    alpha = np.clip(1 - (greenness-20)/90, 0, 1)
    g2 = np.minimum(g, np.maximum(r,b)+10)  # despill
    out = np.dstack([r,g2,b,alpha*255]).astype(np.uint8)
    crop(Image.fromarray(out,"RGBA")).save(dst)
def key_white(src, dst):
    """Цветной рисунок на белом → альфа по отличию от белого, цвет восстанавливается."""
    a = np.asarray(Image.open(src).convert("RGB")).astype(float)/255
    alpha = np.clip((1 - a.min(axis=2))*1.6, 0, 1)
    safe = np.maximum(alpha,1e-3)[...,None]
    col = np.clip((a - (1-alpha[...,None]))/safe, 0, 1)
    out = np.dstack([col*255, alpha*255]).astype(np.uint8)
    crop(Image.fromarray(out,"RGBA")).save(dst)
def alpha_crop(src, dst):
    crop(Image.open(src).convert("RGBA"), 2).save(dst)
if __name__ == "__main__":
    {"green": key_green, "white": key_white, "crop": alpha_crop}[sys.argv[1]](sys.argv[2], sys.argv[3])
