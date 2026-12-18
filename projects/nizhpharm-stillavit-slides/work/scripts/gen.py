"""Генерация картинок через CometAPI (Nano Banana / GPT). Ключ подставляет прокси.
Использование: python3 -I gen.py jobs.json [job_id ...]"""
import json, sys, base64, os, urllib.request, pathlib
jobs_path = pathlib.Path(sys.argv[1]); base = jobs_path.parent
jobs = json.load(open(jobs_path)); only = set(sys.argv[2:])
KEY = os.environ.get("COMETAPI", "proxy-injected")
def post(url, body):
    req = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json", "Authorization": "Bearer " + KEY})
    return json.load(urllib.request.urlopen(req, timeout=300))
def run(j):
    out = base / j["out"]; out.parent.mkdir(parents=True, exist_ok=True)
    parts = [{"text": j["prompt"]}]
    for r in j.get("refs", []):
        parts.append({"inline_data": {"mime_type": "image/png", "data": base64.b64encode(open(base / r, "rb").read()).decode()}})
    body = {"contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": j.get("aspect", "16:9")}}}
    d = post(f"https://api.cometapi.com/v1beta/models/{j['model']}:generateContent", body)
    n = 0
    for c in d.get("candidates", []):
        for p in c.get("content", {}).get("parts", []):
            data = p.get("inlineData") or p.get("inline_data")
            if data:
                fn = out if n == 0 else out.with_name(out.stem + f"_{n}" + out.suffix)
                open(fn, "wb").write(base64.b64decode(data["data"])); n += 1; print("saved", fn)
    if not n: print("NO IMAGE", j["id"], json.dumps(d)[:500])

from concurrent.futures import ThreadPoolExecutor
todo = [j for j in jobs if not only or j["id"] in only]
def safe(j):
    try: run(j)
    except Exception as e: print("ERROR", j["id"], e)
with ThreadPoolExecutor(6) as ex: list(ex.map(safe, todo))
