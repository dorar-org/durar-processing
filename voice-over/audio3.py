# الصوت: التعليق فوق كل شيء. نفس أماكن المؤثرات في audio2 لكن أقل عددًا، أخفت، أنعم، وتنخفض أكثر تحت الكلام.
# python3 audio3.py OUT.wav VOICE.wav [report]
import sys, subprocess, numpy as np
import audio2 as A
from audio2 import SR, OFF, DUR, f, nm, at, whoosh, tap, bubble, bubbles, shellopen, boom, noise
from scipy.io import wavfile
A.E.clear()
soft = lambda s, hi=2600: f(np.pad(s, (0, 960)), 'low', hi, 2)      # بلا حدّة ولا خشخشة
def put(n, s): at(n, soft(s))
put(2.03, A.snap()); put(2.3, bubbles(.8, 9, .12))
for c in (3.2, 10.6, 14.95, 19.75, 24.25, 31.65, 39.45, 42.85): put(c - .36, whoosh(.72, .28, 220, 1300))       # الغوص بين المشاهد
put(3.72, tap(.22)); put(3.80, shellopen(.34)); put(3.84, boom(.30))
for t in (11.32, 17.3, 20.7, 21.97, 27.5, 28.72, 34.75, 35.88, 36.52, 41.4, 43.68): put(t, tap(.26))             # لمسة اللؤلؤة
for i, t in enumerate((37.12, 37.7, 38.12, 38.5, 38.8)): put(t + .05, bubble(340 + 40 * i, .20, .11))            # كل صدفة تنفتح: فقاعة واحدة
put(15.45, bubble(300, .2, .12)); put(46.36, boom(.16))
GAIN, UNDER = .50, 10 ** (-13 / 20)      # شدة المؤثرات في السكوت، ثم كم تنخفض تحت الكلام
def voice(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-af', 'highpass=f=70,acompressor=threshold=-20dB:ratio=2.2:attack=8:release=140:makeup=1.5,loudnorm=I=-14.5:TP=-2:LRA=7', '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    v = np.frombuffer(raw, np.float32); N = int(DUR * SR); o = np.zeros(N); i = int(OFF * SR); o[i:i + len(v)] = v[:N - i]; return o
def talking(vo, pre=.18, post=.30):
    h = SR // 100; r = np.sqrt((vo[:len(vo) // h * h].reshape(-1, h) ** 2).mean(1)); on = r > .012; k = np.zeros(len(on)); a, b = int(pre * 100), int(post * 100)
    for i in np.flatnonzero(on): k[max(0, i - a):i + b] = 1
    return k, on, h
def build(path):
    vo = voice(path); N = len(vo); fx = np.zeros(N + 3 * SR)
    for t, s in A.E: i = max(0, int(t * SR)); fx[i:i + len(s)] += s
    fx = fx[:N]; k, _, h = talking(vo); g = np.interp(np.arange(N), np.arange(len(k)) * h, np.convolve(k, np.hanning(17) / np.hanning(17).sum(), 'same')); fx = fx * GAIN * (UNDER ** g)
    tt = np.arange(N) / SR; bed = nm(f(noise(DUR), 'band', [90, 320], 2)[:N], .006) * np.minimum(1, tt / .5) * np.minimum(1, (DUR - tt) / 1.6); return vo, fx + bed
def report(vo, fx, tag):
    """في نطاق الكلام 300–4000 هرتز، كل 100 مللي وهو يتكلم: كم يعلو الصوت على المؤثرات"""
    _, on, h = talking(vo); b = lambda x: f(x, 'band', [300, 4000], 2); n = SR // 10; L = len(vo) // n; p = lambda x: np.sqrt((b(x)[:L * n].reshape(L, n) ** 2).mean(1)) + 1e-7
    V, X = p(vo), p(fx); act = V > V.max() * 10 ** (-24 / 20); d = 20 * np.log10(V / X)[act]; pk = 20 * np.log10(np.abs(fx).max() / np.abs(vo).max())
    print(tag, 'speech over fx dB: median %.1f, worst5%% %.1f, min %.1f, share<12dB %.0f%%; fx peak vs voice peak %.1f dB' % (np.median(d), np.percentile(d, 5), d.min(), 100 * (d < 12).mean(), pk))
if __name__ == '__main__':
    vo, fx = build(sys.argv[2]); m = vo + fx; m = np.tanh(m * 1.02) * .97; fade = int(.8 * SR); m[-fade:] *= np.linspace(1, 0, fade); wavfile.write(sys.argv[1], SR, (np.stack([m, m], 1) * 32767).astype(np.int16)); report(vo, fx, 'new')
