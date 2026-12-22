"""Генерация слоя через Nano Banana 2 (gemini-3.1-flash-image) в CometAPI.
Ключ подставляет прокси окружения. Использование: python nb2.py jobs.json [id ...]"""
import json, sys, base64, os, urllib.request, concurrent.futures as cf
MODEL = "gemini-3.1-flash-image"
URL = f"https://api.cometapi.com/v1beta/models/{MODEL}:generateContent"
def run(job, base):
    parts = [{"text": job["prompt"]}]
    for ref in job.get("refs", []):
        with open(os.path.join(base, ref), "rb") as f:
            parts.append({"inline_data": {"mime_type": "image/png" if ref.endswith("png") else "image/jpeg",
                                          "data": base64.b64encode(f.read()).decode()}})
    body = {"contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"responseModalities": ["IMAGE"],
                                 "imageConfig": {"aspectRatio": job.get("aspect", "16:9"), "imageSize": job.get("size", "2K")}}}
    req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json",
                                 "Authorization": "Bearer " + os.environ.get("COMETAPI", "proxy-injected")})
    d = json.load(urllib.request.urlopen(req, timeout=300))
    for p in d["candidates"][0]["content"]["parts"]:
        data = p.get("inlineData") or p.get("inline_data")
        if data:
            out = os.path.join(base, job["out"])
            with open(out, "wb") as f: f.write(base64.b64decode(data["data"]))
            return job["id"], out
    return job["id"], "NO IMAGE: " + json.dumps(d)[:500]
if __name__ == "__main__":
    path = sys.argv[1]; base = os.path.dirname(os.path.abspath(path))
    jobs = json.load(open(path)); ids = set(sys.argv[2:])
    jobs = [j for j in jobs if not ids or j["id"] in ids]
    with cf.ThreadPoolExecutor(6) as ex:
        for fut in cf.as_completed([ex.submit(run, j, base) for j in jobs]):
            try: print(*fut.result())
            except Exception as e: print("ERR", e, getattr(e, "read", lambda: b"")()[:500])
