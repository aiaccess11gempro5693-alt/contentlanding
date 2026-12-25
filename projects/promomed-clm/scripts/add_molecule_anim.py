"""Встраивает видео соединения молекул в готовый PDF слайд-сета: только центр слайда, запуск по кнопке.
Запуск: python add_molecule_anim.py PDF НОМЕР_СТРАНИЦЫ(с 1) PNG_СЛАЙДА VIDEO
Видео (RichMedia, H.264) играет в Adobe Acrobat / Reader; в других просмотрщиках виден кадр с кнопкой."""
import io, sys
from pathlib import Path
import pikepdf
from pikepdf import Array, Dictionary, Name, Stream, String
from PIL import Image, ImageDraw
pdf_path, pno, png, video = Path(sys.argv[1]), int(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
CROP = (712, 190, 1336, 810)
pdf = pikepdf.open(pdf_path, allow_overwriting_input=True)
page = pdf.pages[pno - 1]
mb = [float(x) for x in page.mediabox]; PW, PH = mb[2] - mb[0], mb[3] - mb[1]
s = PW / 2048
rect = [CROP[0] * s, PH - CROP[3] * s, CROP[2] * s, PH - CROP[1] * s]
def jpeg(img):
    b = io.BytesIO(); img.convert("RGB").save(b, "JPEG", quality=90)
    return Stream(pdf, b.getvalue(), Type=Name.XObject, Subtype=Name.Image, Width=img.width, Height=img.height,
                  ColorSpace=Name.DeviceRGB, BitsPerComponent=8, Filter=Name.DCTDecode)
crop = Image.open(png).convert("RGB").crop(CROP)
im = crop.convert("RGBA"); d = ImageDraw.Draw(im)
cx, cy, r = im.width // 2, im.height // 2, 52
d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(224, 94, 31, 225), outline=(255, 255, 255, 255), width=5)
t = r * 0.45; d.polygon([(cx - t * 0.7, cy - t), (cx - t * 0.7, cy + t), (cx + t, cy)], fill=(255, 255, 255, 255))
w, h = rect[2] - rect[0], rect[3] - rect[1]
ap = Stream(pdf, f"q {w} 0 0 {h} 0 0 cm /P Do Q".encode(), Type=Name.XObject, Subtype=Name.Form,
            BBox=Array([0, 0, w, h]), Resources=Dictionary(XObject=Dictionary(P=jpeg(im))))
data = video.read_bytes()
ef = Stream(pdf, data, Type=Name.EmbeddedFile, Subtype=Name("/video#2Fmp4")); ef.Params = Dictionary(Size=len(data))
fs = pdf.make_indirect(Dictionary(Type=Name.Filespec, F=String(video.name), UF=String(video.name), EF=Dictionary(F=ef)))
inst = Dictionary(Type=Name.RichMediaInstance, Subtype=Name.Video, Asset=fs)
conf = pdf.make_indirect(Dictionary(Type=Name.RichMediaConfiguration, Subtype=Name.Video, Instances=Array([inst])))
content = Dictionary(Type=Name.RichMediaContent, Assets=Dictionary(Names=Array([String(video.name), fs])), Configurations=Array([conf]))
settings = Dictionary(Type=Name.RichMediaSettings,
    Activation=Dictionary(Type=Name.RichMediaActivation, Condition=Name.XA,
        Presentation=Dictionary(Type=Name.RichMediaPresentation, Style=Name.Embedded, Toolbar=False, NavigationPane=False, Transparent=False)),
    Deactivation=Dictionary(Type=Name.RichMediaDeactivation, Condition=Name.PC))
annot = pdf.make_indirect(Dictionary(Type=Name.Annot, Subtype=Name.RichMedia, Rect=Array(rect), F=4, P=page.obj,
    NM=String("molecules"), Contents=String("Соединение молекул: нажмите, чтобы запустить"), AP=Dictionary(N=ap),
    RichMediaContent=content, RichMediaSettings=settings))
ann = page.obj.get("/Annots")
if ann is None: page.obj.Annots = pdf.make_indirect(Array([annot]))
else: ann.append(annot)
pdf.Root.Extensions = Dictionary(ADBE=Dictionary(BaseVersion=Name("/1.7"), ExtensionLevel=3))
pdf.save(pdf_path, min_version="1.7")
print("ok", pdf_path.name, len(pdf.pages), [round(x) for x in rect])
