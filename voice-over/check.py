# يفرّغ المزيج القديم والجديد بـWhisper المفتوح: هل المؤثرات تغطي أي كلمة من التعليق؟
import json, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
V = 'voice-over/clean/3-sadaltager.flac'; T = sys.argv[1]
subprocess.run([sys.executable, 'voice-over/audio2.py', '/tmp/old.wav', V], check=True); subprocess.run([sys.executable, 'voice-over/audio3.py', '/tmp/new.wav', V], check=True)
m = WhisperModel('large-v3', device='cpu', compute_type='int8')
for k in ('old', 'new'):
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'/tmp/{k}.wav', '-ar', '16000', '-ac', '1', '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16).astype(np.float32) / 32768
    seg, info = m.transcribe(a, language='ar', word_timestamps=True, beam_size=5, condition_on_previous_text=False)
    w = [[x.word.strip(), round(x.start, 2), round(x.probability, 2)] for s in seg for x in s.words]
    json.dump(w, open(f'{T}/mix-{k}.json', 'w'), ensure_ascii=False); print(k, ' '.join(x[0] for x in w))
