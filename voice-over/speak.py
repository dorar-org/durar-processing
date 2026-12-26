# يصنع عينات التعليق الصوتي لفيديو التعريف بدرر (أصوات Gemini الجاهزة، ليست صوت الشيخ). لا يطبع المفتاح.
import base64, json, os, sys, time, urllib.request, urllib.error, wave
KEY = ''.join(os.environ['GEMINI_API_KEY'].split())
H = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
TEXT = open(H + '/script.txt', encoding='utf-8').read().strip()
STYLE = ("A warm, calm male documentary narrator speaking clear, correct Modern Standard Arabic (fusha) with full, precise vowel endings. "
         "Unhurried and sincere, a gentle smile in the voice, never like an advertisement. The first question is quiet and thoughtful. "
         "Leave a clear pause of about one second between paragraphs and a short breath at each ellipsis.")
BASE = 'https://generativelanguage.googleapis.com/v1beta/'
def post(path, body):
    r = urllib.request.Request(BASE + path, json.dumps(body).encode(), {'x-goog-api-key': KEY, 'Content-Type': 'application/json'})
    try:
        return json.load(urllib.request.urlopen(r, timeout=300))
    except urllib.error.HTTPError as e:
        m = e.read().decode('utf-8', 'replace').replace(KEY, '***')
        print('HTTP', e.code, m[:900]); return None
def audio(o):
    best = b''; mime = ''
    def walk(x):
        nonlocal best, mime
        if isinstance(x, dict):
            d = x.get('data')
            if isinstance(d, str) and len(d) > 20000:
                b = base64.b64decode(d)
                if len(b) > len(best): best, mime = b, str(x.get('mime_type') or x.get('mimeType'))
            for v in x.values(): walk(v)
        elif isinstance(x, list):
            for v in x: walk(v)
    walk(o); return best, mime
def save(b, p):
    if b[:4] == b'RIFF': open(p, 'wb').write(b)
    else:
        w = wave.open(p, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(b); w.close()
def new(voice, model, text, style):
    return post('interactions', {'model': model, 'input': [{'type': 'user_input', 'content': [{'type': 'text', 'text': text,
        'annotations': [{'type': 'speech_metadata', 'style': style}]}]}], 'response_format': {'type': 'audio', 'mime_type': 'audio/wav', 'sample_rate': 24000},
        'generation_config': {'speech_config': [{'voice': voice}]}})
def old(voice, model, text, style):
    return post(f'models/{model}:generateContent', {'contents': [{'parts': [{'text': style + '\n\nRead only this Arabic text:\n' + text}]}],
        'generationConfig': {'responseModalities': ['AUDIO'], 'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': voice}}}}})
ok = 0
for i, t in enumerate(json.load(open(H + '/takes.json'))):
    if i: time.sleep(25)
    for fn, model in ((new, 'gemini-3.8-flash-tts'), (old, 'gemini-3.1-flash-tts-preview')):
        r = fn(t['voice'], model, t.get('text') or TEXT, t.get('style') or STYLE)
        b, mime = audio(r) if r else (b'', '')
        if b:
            save(b, f"{OUT}/{t['name']}.wav"); ok += 1
            print(t['name'], model, mime, len(b)); break
        if r: print(t['name'], model, 'no audio; keys:', list(r)[:12])
print('done', ok); sys.exit(0 if ok else 1)
