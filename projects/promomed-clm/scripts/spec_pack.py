"""Сжатие JSON-описания слайда перед отправкой в Figma: убираем значения по умолчанию.
Обратное восполнение — в начале кода use_figma (см. UNPACK_JS)."""
import json
DEF_T = {"anchor": "start", "ls": 0, "lh": None, "fam": "Montserrat", "fill": "#253866"}
def pack(e):
    if isinstance(e, list):
        return [pack(x) for x in e]
    if not isinstance(e, dict):
        return e
    d = {}
    for k, v in e.items():
        if e.get("t") == "text" and k in DEF_T and DEF_T[k] == v:
            continue
        if k in ("r", "sw") and v == 0:
            continue
        if k in ("stroke", "sh") and v is None:
            continue
        if isinstance(v, float):
            v = round(v, 1)
            if v == int(v): v = int(v)
        if k == "runs":
            v = [[x for x in r] for r in v]
            for r in v:
                while len(r) > 2 and r[-1] is None: r.pop()
        d[k] = pack(v) if k != "runs" else v
    return d
UNPACK_JS = "const _DT={anchor:'start',ls:0,lh:null,fam:'Montserrat',fill:'#253866'};function _u(e){if(Array.isArray(e))return e.map(_u);if(e&&typeof e==='object'){if(e.t==='text')for(const k in _DT)if(!(k in e))e[k]=_DT[k];if(e.children)e.children=e.children.map(_u);}return e;}\n"
def dumps(spec):
    return json.dumps(pack(spec), ensure_ascii=False, separators=(",", ":"))
