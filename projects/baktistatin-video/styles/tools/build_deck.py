"""Собирает стили в pptx по образцу «стили_но-шпа»: слайд «Стиль N» → слайд с кадром 1920×1080."""
import sys, os
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = sys.argv[1]
names = {1:"Фото в карточке и плашки",2:"Синий фон и контурный рисунок",3:"Фото на весь кадр и диагональ",
 4:"Микромир: компоненты и цеолит",5:"Плоская иллюстрация, персонаж в центре",6:"Море: пачки на камне, крупный текст",
 7:"Фото-лента сверху, белый низ",8:"Минимализм и пунктирные связи",9:"Бумажная аппликация",10:"Диалог в аптеке"}
p = Presentation(); p.slide_width, p.slide_height = Emu(12192000), Emu(6858000)
blank = p.slide_layouts[6]
for n in range(1, 11):
    s = p.slides.add_slide(blank)
    s.background.fill.solid(); s.background.fill.fore_color.rgb = RGBColor(0x2E,0x57,0xAD)
    tb = s.shapes.add_textbox(Emu(600000), Emu(2200000), Emu(11000000), Emu(2400000)); tf = tb.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    r = tf.paragraphs[0].add_run(); r.text = f"Стиль {n}"; r.font.size = Pt(66); r.font.bold = True
    r.font.color.rgb = RGBColor(255,255,255); r.font.name = "Montserrat"
    para = tf.add_paragraph(); r2 = para.add_run(); r2.text = names[n]; r2.font.size = Pt(30)
    r2.font.color.rgb = RGBColor(0xDC,0xEB,0xFA); r2.font.name = "Montserrat"
    s2 = p.slides.add_slide(blank)
    s2.shapes.add_picture(os.path.join(base, f"style{n:02d}", f"style{n:02d}.png"), 0, 0, p.slide_width, p.slide_height)
p.save(out)
