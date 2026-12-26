# يعيد تفريغ العينات بـWhisper المفتوح للتأكد من النطق ولأخذ توقيت الكلمات.
import glob, json, sys
from faster_whisper import WhisperModel
m = WhisperModel('large-v3', device='cpu', compute_type='int8')
for f in sorted(glob.glob('voice-over/clean/*.flac')):
    seg, info = m.transcribe(f, language='ar', word_timestamps=True, beam_size=5, condition_on_previous_text=False)
    out = [{'s': round(s.start, 2), 'e': round(s.end, 2), 'text': s.text.strip(), 'words': [[w.word.strip(), round(w.start, 2), round(w.end, 2), round(w.probability, 2)] for w in s.words]} for s in seg]
    json.dump({'duration': info.duration, 'segments': out}, open(sys.argv[1] + '/' + f.split('/')[-1][:-5] + '.json', 'w'), ensure_ascii=False, indent=1)
    print(f, round(info.duration, 1), 's'); [print('  ', o['s'], o['text']) for o in out]
