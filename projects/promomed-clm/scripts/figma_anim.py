"""План анимации-прототипа Figma по сценарию scripts/anim_spec.py.

Слои, которые стартуют почти одновременно (окно 300 мс), объединяются в один шаг.
Кадр k прототипа — слайд, где видны шаги < k; переход k → k+1 — Smart Animate.
Запуск: python -I scripts/figma_anim.py > design/figma/anim_plan.json
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anim_spec import SPEC  # noqa: E402

WINDOW = 300


def plan(rows):
    anim = [r for r in rows if r[1] != "none"]
    anim.sort(key=lambda r: r[2])
    steps = []
    for name, eff, start, dur, *rest in anim:
        if steps and start - steps[-1]["t"] < WINDOW:
            steps[-1]["layers"].append([name, eff])
            steps[-1]["dur"] = max(steps[-1]["dur"], dur)
        else:
            steps.append({"t": start, "dur": dur, "layers": [[name, eff]]})
    ends = [s["t"] + s["dur"] for s in steps]
    for i, s in enumerate(steps):
        # пауза перед шагом = его старт минус конец предыдущего перехода (не меньше 50 мс)
        s["delay"] = round(max(s["t"] - ends[i - 1], 50) / 1000, 3) if i else 0.4
        s["dur"] = round(s["dur"] / 1000, 3)
    pulse = [[r[0], r[4][1] / 2000] for r in rows if len(r) > 4 and r[4]]
    return {"steps": steps, "pulse": pulse}


if __name__ == "__main__":
    json.dump({k: plan(v) for k, v in SPEC.items()}, sys.stdout, ensure_ascii=False, indent=1)
