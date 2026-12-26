# طلب واحد: Gemini يكتب ما يسمعه بالتشكيل، بلا أن يرى النص. لا يطبع المفتاح.
import base64, glob, json, os, sys, urllib.request, urllib.error
KEY = ''.join(os.environ['GEMINI_API_KEY'].split()); B = 'https://generativelanguage.googleapis.com/v1beta/'
def go(path, body=None):
    r = urllib.request.Request(B + path, json.dumps(body).encode() if body else None, {'x-goog-api-key': KEY, 'Content-Type': 'application/json'})
    try: return json.load(urllib.request.urlopen(r, timeout=200))
    except urllib.error.HTTPError as e: print('HTTP', e.code, e.read().decode('utf-8', 'replace').replace(KEY, '***')[:500])
ms = [m['name'] for m in (go('models?pageSize=200') or {}).get('models', []) if 'generateContent' in m.get('supportedGenerationMethods', [])]
lite = sorted(m for m in ms if 'flash-lite' in m and not any(x in m for x in ('tts', 'image', 'live', 'preview', 'audio')))
print('lite models:', lite)
parts = []
for f in sorted(glob.glob('voice-over/clean/*.flac')):
    parts += [{'text': 'Recording ' + os.path.basename(f)}, {'inlineData': {'mimeType': 'audio/flac', 'data': base64.b64encode(open(f, 'rb').read()).decode()}}]
parts.append({'text': 'For each recording: write exactly what you hear, line by line, in Arabic with full diacritics as actually PRONOUNCED (not as it should be). Then list any word pronounced wrongly, unnatural, clipped or with a foreign accent, with its time. Then one line on the tone. Do not be polite; if nothing is wrong say so.'})
for m in lite[::-1][:2]:
    r = go(m + ':generateContent', {'contents': [{'parts': parts}]})
    if r:
        t = ''.join(p.get('text', '') for p in r['candidates'][0]['content']['parts']); open(sys.argv[1] + '/listen.txt', 'w').write(m + '\n' + t); print(m, 'ok'); break
