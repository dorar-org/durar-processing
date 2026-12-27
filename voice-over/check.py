# يفرّغ التسجيلات بـWhisper المفتوح: مراجعة النطق وتوقيت الكلمات.
import glob, json, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
T = sys.argv[1]; m = WhisperModel('large-v3', device='cpu', compute_type='int8')
for f in sorted(glob.glob(T + '/*.wav')):
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ar', '16000', '-ac', '1', '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16).astype(np.float32) / 32768
    seg, info = m.transcribe(a, language='ar', word_timestamps=True, beam_size=5, condition_on_previous_text=False)
    w = [[x.word.strip(), round(x.start, 2), round(x.end, 2), round(x.probability, 2)] for s in seg for x in s.words]
    json.dump(w, open(f[:-4] + '.json', 'w'), ensure_ascii=False); print(f, len(a) / 16000, ' '.join(x[0] for x in w))
