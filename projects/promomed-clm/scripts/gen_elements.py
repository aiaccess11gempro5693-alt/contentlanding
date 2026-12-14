"""Генерация элементов по jobs.json. Запуск: COMETAPI=proxy-injected python -I scripts/gen_elements.py design/showcase [id ...]"""
import json, os, sys, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(__file__))
import comet

d = sys.argv[1]; only = set(sys.argv[2:])
cfg = json.load(open(f"{d}/jobs.json", encoding="utf8"))
refs = {"brain": os.environ.get("REF_BRAIN"), "photo": os.environ.get("REF_PHOTO")}
os.makedirs(f"{d}/gen", exist_ok=True)

def run(j):
    out = f"{d}/gen/{j['id']}.png"
    r = [refs[j["ref"]]] if j.get("ref") and refs.get(j["ref"]) else []
    try:
        comet.gemini_image(j.get("model", cfg["model"]), j["prompt"], out, refs=r, aspect=j.get("aspect"), size="2K")
        return j["id"], "ok"
    except Exception as e:
        return j["id"], f"ERR {e}"

jobs = [j for j in cfg["jobs"] if not only or j["id"] in only]
with cf.ThreadPoolExecutor(6) as ex:
    for jid, st in ex.map(run, jobs):
        print(jid, st)
