"""PPTX 4:3 (2048×1536 px) из слоёв + встроенная анимация PowerPoint по сценарию.

Анимация стартует сама при открытии слайда (всё «с предыдущим» с задержками),
у мозга/сферы/вестибулярного аппарата — бесконечная мягкая пульсация.
Запуск: python -I scripts/build_pptx.py design/showcase_pptx
"""
import json, os, sys
from lxml import etree
from pptx import Presentation
from pptx.util import Emu

D = os.path.abspath(sys.argv[1])
PX = 9525  # EMU в пикселе при 96 dpi
NS = 'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'

TITLES = {"01_menu": "Меню", "02_mechanism": "Механизм действия", "03_equilibrist": "ЭКВИЛИБРИСТ"}


class Ids:
    def __init__(self):
        self.n = 2

    def __call__(self):
        self.n += 1
        return self.n


def tgt(spid):
    return f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'


def set_visible(nid, spid):
    return (f'<p:set><p:cBhvr><p:cTn id="{nid()}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
            f'{tgt(spid)}<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>'
            f'<p:to><p:strVal val="visible"/></p:to></p:set>')


def anim(nid, spid, attr, v0, v1, dur):
    return (f'<p:anim calcmode="lin" valueType="num"><p:cBhvr additive="base"><p:cTn id="{nid()}" dur="{dur}" fill="hold"/>'
            f'{tgt(spid)}<p:attrNameLst><p:attrName>{attr}</p:attrName></p:attrNameLst></p:cBhvr>'
            f'<p:tavLst><p:tav tm="0"><p:val><p:strVal val="{v0}"/></p:val></p:tav>'
            f'<p:tav tm="100000"><p:val><p:strVal val="{v1}"/></p:val></p:tav></p:tavLst></p:anim>')


def effect_filter(nid, spid, flt, dur):
    return (f'<p:animEffect transition="in" filter="{flt}"><p:cBhvr><p:cTn id="{nid()}" dur="{dur}"/>{tgt(spid)}</p:cBhvr></p:animEffect>')


# пресеты PowerPoint (для панели «Анимация»): id, подтип
SIDE_SUB = {"up": 1, "right": 2, "down": 4, "left": 8}


def entrance(nid, spid, eff, start, dur):
    kind, _, side = eff.partition("-")
    beh = [set_visible(nid, spid)]
    if kind == "fade":
        pid, sub = 10, 0
        beh.append(effect_filter(nid, spid, "fade", dur))
    elif kind == "wipe":
        # «Вытеснение»: wipe(left) открывает слева направо, wipe(down) — снизу вверх
        pid, sub = 22, SIDE_SUB[side]
        beh.append(effect_filter(nid, spid, f"wipe({side})", dur))
    elif kind == "float":
        # «Выплывание»: короткий сдвиг + проявление
        pid, sub = 42, 0
        off = {"left": ("ppt_x", "#ppt_x-0.06"), "right": ("ppt_x", "#ppt_x+0.06"),
               "down": ("ppt_y", "#ppt_y+0.06"), "up": ("ppt_y", "#ppt_y-0.06")}[side]
        beh.append(effect_filter(nid, spid, "fade", dur))
        beh.append(anim(nid, spid, off[0], off[1], "#" + off[0], dur))
    elif kind == "zoom":
        # «Масштабирование» из центра + проявление
        pid, sub = 53, 16
        beh.append(effect_filter(nid, spid, "fade", dur))
        beh.append(anim(nid, spid, "ppt_w", "#ppt_w*0.4", "#ppt_w", dur))
        beh.append(anim(nid, spid, "ppt_h", "#ppt_h*0.4", "#ppt_h", dur))
    else:
        raise ValueError(eff)
    return (f'<p:par><p:cTn id="{nid()}" presetID="{pid}" presetClass="entr" presetSubtype="{sub}" fill="hold" nodeType="withEffect">'
            f'<p:stCondLst><p:cond delay="{start}"/></p:stCondLst><p:childTnLst>{"".join(beh)}</p:childTnLst></p:cTn></p:par>')


def pulse(nid, spid, start, period):
    return (f'<p:par><p:cTn id="{nid()}" presetID="6" presetClass="emph" presetSubtype="0" repeatCount="indefinite" fill="hold" nodeType="withEffect">'
            f'<p:stCondLst><p:cond delay="{start}"/></p:stCondLst><p:childTnLst>'
            f'<p:animScale><p:cBhvr><p:cTn id="{nid()}" dur="{period // 2}" autoRev="1" fill="hold"/>{tgt(spid)}</p:cBhvr>'
            f'<p:by x="104000" y="104000"/></p:animScale></p:childTnLst></p:cTn></p:par>')


def timing_xml(items):
    nid = Ids()
    effs = []
    for spid, row in items:
        if row["effect"] != "none":
            effs.append(entrance(nid, spid, row["effect"], row["start"], row["dur"]))
        if row.get("pulse"):
            effs.append(pulse(nid, spid, row["pulse"][0], row["pulse"][1]))
    body = "".join(effs)
    return (f'<p:timing {NS}><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
            f'<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>'
            f'<p:par><p:cTn id="{nid()}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/>'
            f'<p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond></p:stCondLst><p:childTnLst>'
            f'<p:par><p:cTn id="{nid()}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>'
            f'{body}</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>'
            f'</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
            f'<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq>'
            f'</p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>')


def main():
    L = json.load(open(f"{D}/layers/layers.json", encoding="utf8"))
    prs = Presentation()
    prs.slide_width, prs.slide_height = Emu(2048 * PX), Emu(1536 * PX)
    blank = prs.slide_layouts[6]
    for slide_name, rows in L.items():
        s = prs.slides.add_slide(blank)
        items = []
        for r in rows:
            pic = s.shapes.add_picture(f"{D}/layers/{slide_name}/{r['file']}", Emu(r["x"] * PX), Emu(r["y"] * PX),
                                       Emu(r["w"] * PX), Emu(r["h"] * PX))
            pic.name = r["id"]
            items.append((pic.shape_id, r))
        sld = s._element
        trans = etree.fromstring(f'<p:transition {NS} spd="med"><p:fade/></p:transition>')
        timing = etree.fromstring(timing_xml(items))
        ext = sld.find("{http://schemas.openxmlformats.org/presentationml/2006/main}extLst")
        if ext is not None:
            ext.addprevious(trans); ext.addprevious(timing)
        else:
            sld.append(trans); sld.append(timing)
        # заметки докладчика: что и в каком порядке появляется
        s.notes_slide.notes_text_frame.text = (f"{TITLES[slide_name]}. Анимация запускается автоматически при открытии слайда. "
                                               "Слои подписаны в «Области выделения», эффекты — в «Области анимации».")
    out = f"{D}/Brainmax_CLM_showcase_animated.pptx"
    prs.save(out)
    print(out, os.path.getsize(out) // 1024, "KB")


if __name__ == "__main__":
    main()
