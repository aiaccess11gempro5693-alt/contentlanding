"""Пакет голосов: Voice Design -> QA проб -> сохранение голоса -> озвучка полного текста -> QA.
Ключи подставляет прокси окружения (ElevenLabs и CometAPI); в коде ключей нет.
Запуск: python3 scripts/build.py [ID ...]   (из папки projects/voice-pack)"""
import json, base64, os, sys, subprocess, threading, requests
from concurrent.futures import ThreadPoolExecutor
EL = 'https://api.elevenlabs.io'
H = {'xi-api-key': 'proxy-injected'}
DESIGN_MODEL, TTS_MODEL, FMT = 'eleven_ttv_v4', 'eleven_v4', 'mp3_44100_192'
TEXT = open('text-tts.txt').read().strip()
PREVIEW_TEXT = TEXT[:TEXT.index('В категории')].strip()   # ≤1000 символов для Voice Design
SPEC = {v['id']: v for v in json.load(open('voices.json'))}
RES_PATH = 'results.json'
lock = threading.Lock()
RES = json.load(open(RES_PATH)) if os.path.exists(RES_PATH) else {}

def save():
    with lock:
        json.dump(RES, open(RES_PATH, 'w'), ensure_ascii=False, indent=1)

def dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))

def qa(path, desc):
    b = base64.b64encode(open(path, 'rb').read()).decode()
    prompt = ("You are a strict voice-over casting QA engineer. Listen carefully to this Russian voice-over sample. "
              "Reference script (stress marks not shown): " + TEXT + "\nTarget voice: " + desc +
              "\nBe critical. Return JSON only: {\"gender\":\"male|female\",\"age_estimate\":\"..\",\"timbre\":\"..\","
              "\"pace\":\"slow|medium|fast\",\"russian_native_no_accent\":true|false,"
              "\"artifacts\":\"none, or describe glitches/noise/robotic sound/clipping\","
              "\"mispronounced_words\":[\"word: what is wrong (wrong stress, skipped, garbled)\"],"
              "\"match_score\":1-10,\"quality_score\":1-10,\"comment\":\"short\"}")
    for _ in range(3):
        try:
            r = requests.post('https://api.cometapi.com/v1beta/models/gemini-3.5-flash:generateContent',
                              headers={'Authorization': 'Bearer proxy-injected'},
                              json={'contents': [{'parts': [{'inline_data': {'mime_type': 'audio/mpeg', 'data': b}}, {'text': prompt}]}],
                                    'generationConfig': {'responseMimeType': 'application/json'}}, timeout=300)
            return json.loads(r.json()['candidates'][0]['content']['parts'][0]['text'])
        except Exception as e:
            err = str(e)
    return {'error': err}

def ok(q, gender):
    a = str(q.get('artifacts', '')).lower()
    return (q.get('gender') == gender and q.get('russian_native_no_accent') is True
            and (a.startswith('none') or a == '') and q.get('match_score', 0) >= 7)

def build(vid):
    s = SPEC[vid]; r = RES.setdefault(vid, {'spec': s})
    os.makedirs('audio/design', exist_ok=True); os.makedirs('scratch/previews', exist_ok=True)
    # 1. Voice Design: до 3 попыток, по 3 пробы
    attempt = 0
    while 'voice_id' not in r and attempt < 3:
        attempt += 1
        j = requests.post(f'{EL}/v1/text-to-voice/design', headers=H, timeout=300,
                          json={'voice_description': s['desc'], 'model_id': DESIGN_MODEL, 'text': PREVIEW_TEXT}).json()
        cands = []
        for i, p in enumerate(j['previews']):
            path = f'scratch/previews/{vid}_a{attempt}_{i}.mp3'
            open(path, 'wb').write(base64.b64decode(p['audio_base_64']))
            q = qa(path, s['desc'])
            cands.append({'generated_voice_id': p['generated_voice_id'], 'path': path, 'qa': q})
        r.setdefault('design_attempts', []).append(cands); save()
        good = [c for c in cands if ok(c['qa'], s['gender'])]
        if not good:
            print(vid, 'attempt', attempt, 'no preview passed QA'); continue
        best = max(good, key=lambda c: c['qa'].get('match_score', 0) + c['qa'].get('quality_score', 0)
                   - len(c['qa'].get('mispronounced_words') or []))
        cv = requests.post(f'{EL}/v1/text-to-voice', headers=H, timeout=120,
                           json={'voice_name': f"ЦФ {vid} {s['role']}", 'voice_description': s['desc'],
                                 'generated_voice_id': best['generated_voice_id']}).json()
        r['voice_id'] = cv['voice_id']; r['generated_voice_id'] = best['generated_voice_id']
        r['design_qa'] = best['qa']
        os.replace(best['path'], f'audio/design/{vid}_design-preview.mp3')
        r['design_preview'] = f'audio/design/{vid}_design-preview.mp3'
        r['voice_settings'] = requests.get(f"{EL}/v1/voices/{r['voice_id']}/settings", headers=H, timeout=60).json()
        save()
    if 'voice_id' not in r:
        return vid, 'FAILED design'
    # 2. Озвучка полного текста
    out = f'audio/{vid}.mp3'
    if not os.path.exists(out):
        speed = s.get('speed')
        body = {'text': TEXT, 'model_id': TTS_MODEL}
        if speed: body['voice_settings'] = {**r['voice_settings'], 'speed': speed}
        resp = requests.post(f"{EL}/v1/text-to-speech/{r['voice_id']}?output_format={FMT}", headers=H, json=body, timeout=600)
        if resp.status_code != 200:
            r['tts_error'] = resp.text[:500]; save(); return vid, 'FAILED tts'
        open(out, 'wb').write(resp.content)
        r['tts'] = {'model_id': TTS_MODEL, 'output_format': FMT, 'speed': speed, 'file': out}
        r['duration_sec'] = round(dur(out), 1)
        r['tts_qa'] = qa(out, s['desc']); save()
    return vid, r.get('duration_sec'), r.get('tts_qa', {}).get('match_score')

if __name__ == '__main__':
    ids = sys.argv[1:] or list(SPEC)
    with ThreadPoolExecutor(4) as ex:
        for res in ex.map(build, ids):
            print(res, flush=True)
