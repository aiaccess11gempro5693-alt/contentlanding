"""Мини-клиент CometAPI. Ключ подставляет прокси окружения, в коде его нет."""
import base64, io, json, os, sys, time, urllib.request
from PIL import Image

BASE = "https://api.cometapi.com"
KEY = os.environ.get("COMETAPI", "proxy-injected")


def _post(path, payload, timeout=600):
    req = urllib.request.Request(BASE + path, data=json.dumps(payload).encode(),
                                 headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")[:800]
            if attempt == 2 or e.code < 500:
                raise RuntimeError(f"HTTP {e.code}: {body}")
        except Exception:
            if attempt == 2:
                raise
        time.sleep(5 * (attempt + 1))


def img_b64(path, max_side=1600, fmt="JPEG"):
    im = Image.open(path).convert("RGB")
    im.thumbnail((max_side, max_side))
    buf = io.BytesIO(); im.save(buf, fmt, quality=88)
    return base64.b64encode(buf.getvalue()).decode()


def chat(model, text, images=(), max_side=1600):
    content = [{"type": "text", "text": text}]
    for p in images:
        content.append({"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + img_b64(p, max_side)}})
    r = _post("/v1/chat/completions", {"model": model, "messages": [{"role": "user", "content": content}]})
    return r["choices"][0]["message"]["content"]


def gemini_image(model, prompt, out_path, refs=(), aspect=None, size=None):
    parts = [{"text": prompt}]
    for p in refs:
        parts.append({"inline_data": {"mime_type": "image/png", "data": img_b64(p, 1536, "PNG")}})
    cfg = {"responseModalities": ["IMAGE", "TEXT"]}
    ic = {}
    if aspect: ic["aspectRatio"] = aspect
    if size: ic["imageSize"] = size
    if ic: cfg["imageConfig"] = ic
    r = _post(f"/v1beta/models/{model}:generateContent", {"contents": [{"role": "user", "parts": parts}], "generationConfig": cfg})
    for c in r.get("candidates", []):
        for part in c.get("content", {}).get("parts", []):
            d = part.get("inline_data") or part.get("inlineData")
            if d:
                open(out_path, "wb").write(base64.b64decode(d["data"]))
                return out_path
    raise RuntimeError("нет картинки в ответе: " + json.dumps(r, ensure_ascii=False)[:800])
