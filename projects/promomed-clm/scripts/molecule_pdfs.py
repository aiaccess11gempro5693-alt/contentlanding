"""Три PDF-варианта нвр. 04 с соединением молекул.

A — видео только в центре слайда, запуск по нажатию.
B — видео на весь слайд, запуск при открытии страницы (и повтор по нажатию).
C — раскадровка: 4 страницы, нажатие на центр переводит к следующему кадру.
Видео встраивается как RichMedia (видео H.264): проигрывается в Adobe Acrobat / Reader.
В других просмотрщиках вместо видео виден статичный кадр.
Запуск: python molecule_pdfs.py OUT_DIR_С_ВИДЕО DEST_DIR
"""
import io
import sys
from pathlib import Path

import pikepdf
from pikepdf import Array, Dictionary, Name, Pdf, Stream, String
from PIL import Image, ImageDraw

OUT, DEST = Path(sys.argv[1]), Path(sys.argv[2])
DEST.mkdir(parents=True, exist_ok=True)
PW, PH = 1024, 768          # страница в пунктах (слайд 2048×1536 → ½)
CROP = (712, 190, 1336, 810)  # как в molecule_video.py, пиксели слайда


def jpeg_xobj(pdf, img, q=90):
    buf = io.BytesIO()
    img.convert("RGB").save(buf, "JPEG", quality=q)
    return Stream(pdf, buf.getvalue(), Type=Name.XObject, Subtype=Name.Image, Width=img.width, Height=img.height,
                  ColorSpace=Name.DeviceRGB, BitsPerComponent=8, Filter=Name.DCTDecode)


def add_image_page(pdf, img):
    xo = jpeg_xobj(pdf, img)
    content = Stream(pdf, f"q {PW} 0 0 {PH} 0 0 cm /Im0 Do Q".encode())
    page = pikepdf.Page(Dictionary(Type=Name.Page, MediaBox=Array([0, 0, PW, PH]), Contents=content,
                                   Resources=Dictionary(XObject=Dictionary(Im0=xo))))
    pdf.pages.append(page)
    return pdf.pages[-1]


def px_rect(x0, y0, x1, y1):  # пиксели слайда (от верха) → прямоугольник PDF
    s = PW / 2048
    return [x0 * s, PH - y1 * s, x1 * s, PH - y0 * s]


def poster_form(pdf, img, w, h):
    xo = jpeg_xobj(pdf, img)
    return Stream(pdf, f"q {w} 0 0 {h} 0 0 cm /P Do Q".encode(), Type=Name.XObject, Subtype=Name.Form,
                  BBox=Array([0, 0, w, h]), Resources=Dictionary(XObject=Dictionary(P=xo)))


def play_badge(img):
    """Кнопка «запуск» поверх кадра — видна, пока видео не запущено."""
    im = img.copy().convert("RGBA")
    d = ImageDraw.Draw(im)
    cx, cy, r = im.width // 2, im.height // 2, max(36, im.width // 12)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(224, 94, 31, 215), outline=(255, 255, 255, 255), width=4)
    t = r * 0.45
    d.polygon([(cx - t * 0.7, cy - t), (cx - t * 0.7, cy + t), (cx + t, cy)], fill=(255, 255, 255, 255))
    return im


def add_video(pdf, page, rect, video, poster, activation):
    data = video.read_bytes()
    ef = Stream(pdf, data, Type=Name.EmbeddedFile, Subtype=Name("/video#2Fmp4"))
    ef.Params = Dictionary(Size=len(data))
    fname = video.name
    fs = pdf.make_indirect(Dictionary(Type=Name.Filespec, F=String(fname), UF=String(fname), EF=Dictionary(F=ef)))
    instance = Dictionary(Type=Name.RichMediaInstance, Subtype=Name.Video, Asset=fs)
    config = Dictionary(Type=Name.RichMediaConfiguration, Subtype=Name.Video, Instances=Array([instance]))
    content = Dictionary(Type=Name.RichMediaContent, Assets=Dictionary(Names=Array([String(fname), fs])),
                         Configurations=Array([pdf.make_indirect(config)]))
    settings = Dictionary(
        Type=Name.RichMediaSettings,
        Activation=Dictionary(Type=Name.RichMediaActivation, Condition=Name(activation),
                              Presentation=Dictionary(Type=Name.RichMediaPresentation, Style=Name.Embedded,
                                                      Toolbar=False, NavigationPane=False, Transparent=False)),
        Deactivation=Dictionary(Type=Name.RichMediaDeactivation, Condition=Name.PC))
    w, h = rect[2] - rect[0], rect[3] - rect[1]
    annot = Dictionary(Type=Name.Annot, Subtype=Name.RichMedia, Rect=Array(rect), F=4, P=page.obj,
                       NM=String("molecules"), Contents=String("Соединение молекул (видео)"),
                       AP=Dictionary(N=poster_form(pdf, poster, w, h)),
                       RichMediaContent=content, RichMediaSettings=settings)
    page.obj.Annots = pdf.make_indirect(Array([pdf.make_indirect(annot)]))


def finish(pdf, path, title):
    pdf.Root.Extensions = Dictionary(ADBE=Dictionary(BaseVersion=Name("/1.7"), ExtensionLevel=3))
    with pdf.open_metadata() as m:
        m["dc:title"] = title
    pdf.save(path, min_version="1.7")


first = Image.open(OUT / "first.png").convert("RGB")
last = Image.open(OUT / "last.png").convert("RGB")

# A — видео в центре, по нажатию
pdf = Pdf.new()
pg = add_image_page(pdf, first)
crop_img = first.crop(CROP)
add_video(pdf, pg, px_rect(*CROP), OUT / "center.mp4", play_badge(crop_img), "/XA")
finish(pdf, DEST / "нвр04_A_видео_в_центре.pdf", "Брейнмакс — механизм действия (видео в центре)")

# B — видео на весь слайд, при открытии страницы
pdf = Pdf.new()
pg = add_image_page(pdf, first)
add_video(pdf, pg, [0, 0, PW, PH], OUT / "full.mp4", first, "/PO")
finish(pdf, DEST / "нвр04_B_видео_весь_слайд.pdf", "Брейнмакс — механизм действия (видео на весь слайд)")

# C — раскадровка
pdf = Pdf.new()
frames = [Image.open(OUT / f"storyboard_{k}.png").convert("RGB") for k in range(1, 5)]
pages = [add_image_page(pdf, f) for f in frames]
for i, p in enumerate(pages):
    nxt = pages[(i + 1) % len(pages)]
    link = Dictionary(Type=Name.Annot, Subtype=Name.Link, Rect=Array(px_rect(*CROP)), Border=Array([0, 0, 0]),
                      Dest=Array([nxt.obj, Name.Fit]))
    p.obj.Annots = pdf.make_indirect(Array([pdf.make_indirect(link)]))
finish(pdf, DEST / "нвр04_C_раскадровка.pdf", "Брейнмакс — механизм действия (раскадровка)")
print("ok")
