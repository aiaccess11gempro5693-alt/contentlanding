"""Экспорт нужных слоёв из PSD ролика в design/neuro/layers (+ координаты в layers_psd.json).
Запуск: python -I scripts/export_psd_layers.py <папка «исх» распакованного архива ролика> design/neuro/layers
"""
import json, os, sys
from psd_tools import PSDImage

SRC, OUT = sys.argv[1], sys.argv[2]
JOBS = {
    "Кадр 19": {"k19": ["фото"]},          # пожилая пара в шестиугольнике (без мозга)
    "Кадр 14": {"k14": ["фото"]},          # мужчина за ноутбуком в шестиугольнике (без мозга)
    "Кадр 25": {"k25": ["подиум", "упаковка ампул", "ампула", "упаковка 60", "капсула", "мозг"]},
}
meta = {}
for frame, spec in JOBS.items():
    psd = PSDImage.open(f"{SRC}/{frame} Layers/{frame}.psd")
    for prefix, groups in spec.items():
        cnt = {}
        for top in psd:
            if top.name not in groups:
                continue
            layers = list(top.descendants()) if top.is_group() else [top]
            for l in layers:
                if l.is_group():
                    continue
                im = l.composite()
                if im is None:
                    continue
                base = f"{prefix}_{top.name}" + (f"_{l.name}" if top.is_group() else "")
                base = base.replace(" ", "_")
                cnt[base] = cnt.get(base, 0) + 1
                name = base + (f"_{cnt[base]}" if cnt[base] > 1 else "") + ".png"
                im.save(f"{OUT}/{name}")
                meta[name] = {"frame": frame, "layer": l.name, "bbox": list(l.bbox), "opacity": round(l.opacity / 255, 2)}
json.dump(meta, open(f"{OUT}/layers_psd.json", "w"), ensure_ascii=False, indent=1)
for k, v in meta.items():
    print(k, v["bbox"])
