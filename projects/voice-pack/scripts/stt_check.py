"""Сверка текста: распознаём каждую запись (ElevenLabs Scribe) и сравниваем со сценарием по словам."""
import json, re, difflib, requests, sys
from concurrent.futures import ThreadPoolExecutor
NUM = {'8-10': 'восемь десять', '8–10': 'восемь десять'}
def norm(t):
    for k, v in NUM.items(): t = t.replace(k, v)
    t = t.lower().replace('ё', 'е').replace('жэ-ка-тэ', 'жкт')
    return re.findall(r'[а-яa-z0-9]+', t)
ref = norm(open('text-tts.txt').read())
R = json.load(open('results.json'))
def check(vid):
    with open(f'audio/{vid}.mp3', 'rb') as f:
        j = requests.post('https://api.elevenlabs.io/v1/speech-to-text', headers={'xi-api-key': 'proxy-injected'},
                          data={'model_id': 'scribe_v1', 'language_code': 'ru'}, files={'file': f}, timeout=600).json()
    hyp = norm(j.get('text', ''))
    diffs = [(op, ' '.join(ref[a:b]), ' '.join(hyp[c:d]))
             for op, a, b, c, d in difflib.SequenceMatcher(None, ref, hyp, autojunk=False).get_opcodes() if op != 'equal']
    return vid, diffs
ids = sys.argv[1:] or sorted(R)
with ThreadPoolExecutor(5) as ex:
    for vid, d in ex.map(check, ids):
        R[vid]['stt_diffs'] = d
        print(vid, d if d else 'OK', flush=True)
json.dump(R, open('results.json', 'w'), ensure_ascii=False, indent=1)
