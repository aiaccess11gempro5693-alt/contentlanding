"""Проверка различимости: 10 фрагментов одного пола в одном запросе к Gemini."""
import json, base64, subprocess, sys, requests, os
g = sys.argv[1]  # M или F
spec = [v for v in json.load(open('voices.json')) if v['id'].startswith(g)]
parts = []
os.makedirs('scratch/clips', exist_ok=True)
for v in spec:
    clip = f"scratch/clips/{v['id']}.mp3"
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '0', '-t', '20', '-i', f"audio/{v['id']}.mp3", clip], check=True)
    parts += [{'text': f"Sample {v['id']} (intended: {v['desc']})"},
              {'inline_data': {'mime_type': 'audio/mpeg', 'data': base64.b64encode(open(clip, 'rb').read()).decode()}}]
parts.append({'text': "You are a casting director. These are 10 voice samples reading the same Russian text. "
  "The client must get 10 CLEARLY DIFFERENT voices. Be strict. Return JSON only: "
  "{\"per_voice\":[{\"id\":\"..\",\"heard\":\"pitch/timbre, age, pace, delivery in a few words\",\"matches_intent\":1-10}],"
  "\"too_similar_pairs\":[{\"a\":\"..\",\"b\":\"..\",\"why\":\"..\"}],\"distinctiveness_overall\":1-10,\"comment\":\"..\"}"})
r = requests.post('https://api.cometapi.com/v1beta/models/gemini-3.5-flash:generateContent',
                  headers={'Authorization': 'Bearer proxy-injected'},
                  json={'contents': [{'parts': parts}], 'generationConfig': {'responseMimeType': 'application/json'}}, timeout=600)
out = json.loads(r.json()['candidates'][0]['content']['parts'][0]['text'])
json.dump(out, open(f'scratch/distinct_{g}.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
