# مؤثرات من ضجيج مرشّح وماء وفقاعات، بلا موسيقى، ومزجها مع الصوت 3.
import sys, numpy as np, subprocess
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
SR = 48000; g = np.random.default_rng(4); OFF, END = .5, 50.9; DUR = OFF + END
noise = lambda d: g.standard_normal(int(d * SR))
def f(x, k, fr, o=3): return sosfilt(butter(o, fr, k, fs=SR, output='sos'), x)
def ev(n, a, d): t = np.arange(n) / SR; return np.where(t < a, t / a, np.exp(-(t - a) / d))
def nm(x, p): return x / (np.abs(x).max() + 1e-9) * p
def sweep(d, f0, f1, w=.7):
    n = int(d * SR); x = noise(d + .2); out = np.zeros(n + 2048)
    for s in range(0, n, 512): fc = f0 * (f1 / f0) ** (s / n); y = f(x[s:s + 3072], 'band', [fc * (1 - w / 2), fc * (1 + w / 2)], 2)[:1024]; out[s:s + len(y)] += y * np.hanning(1024)[:len(y)]
    return out[:n]
def whoosh(d=.65, p=.3, a=300, b=2600): x = sweep(d, a, b); return nm(x * np.sin(np.pi * np.linspace(0, 1, len(x))) ** 1.6, p)
def tap(p=.32): n = int(.22 * SR); return nm(f(noise(.22), 'low', 700) * ev(n, .002, .03) + .5 * f(noise(.22), 'high', 4500) * ev(n, .0005, .004), p)
def bubble(fr=420, p=.16, d=.09): t = np.arange(int(d * SR)) / SR; return nm(np.sin(2 * np.pi * (fr * t + fr * 5 * t ** 2)) * np.exp(-t / (d * .28)) * np.minimum(1, t / .003), p)
def bubbles(d=.8, k=14, p=.13):
    o = np.zeros(int((d + .2) * SR))
    for _ in range(k): s = int(g.random() * d * SR); b = bubble(260 + 700 * g.random(), .3 + .7 * g.random(), .04 + .07 * g.random()); o[s:s + len(b)] += b
    return nm(o, p)
def snap():       # خيط ينقطع: طقة جافة وارتداد هواء
    n = int(.5 * SR); c = f(noise(.5), 'band', [1200, 7000]) * ev(n, .0004, .012); t = f(noise(.5), 'low', 240) * ev(n, .002, .07); w = whoosh(.5, .35, 3500, 500); w = np.pad(w, (0, max(0, n - len(w))))[:n]; return nm(nm(c, .9) + nm(t, .8) + w, .62)
def boom(p=.5): n = int(1.3 * SR); return nm(f(noise(1.3), 'low', 130, 4) * ev(n, .004, .28) + .12 * f(noise(1.3), 'band', [1500, 6000]) * ev(n, .02, .3), p)
def sonar(p=.3):  # نبضة ماء عميقة وصداها
    n = int(1.5 * SR); o = np.zeros(n)
    for k in range(4): s = int(k * .3 * SR); x = f(noise(.5), 'band', [330, 520], 2) * ev(int(.5 * SR), .01, .12); o[s:s + len(x)] += x * .5 ** k
    return nm(o, p)
def shellopen(p=.3): n = int(.42 * SR); c = f(noise(.42), 'band', [500, 2600]) * np.linspace(.3, 1, n) * (.5 + .5 * np.sign(np.sin(2 * np.pi * np.cumsum(np.linspace(28, 60, n)) / SR))) * ev(n, .05, .16); return nm(c, p * .55)
def glint(p=.18, d=.8, k=36):
    o = np.zeros(int((d + .1) * SR))
    for _ in range(k): u = g.random() ** 1.6; s = int(u * d * SR); n = int(.012 * SR); o[s:s + n] += f(noise(.012), 'high', 6000) * ev(n, .0004, .003) * (1 - u)
    return nm(o, p)
def paper(p=.25):
    o = np.zeros(int(.5 * SR))
    for k, a in enumerate((0, .1, .19, .27)): n = int(.13 * SR); s = int(a * SR); o[s:s + n] += f(noise(.13), 'band', [900, 7000], 2) * ev(n, .015, .04) * (1 - .18 * k)
    return nm(o, p)
def click(p=.2): n = int(.05 * SR); return nm(f(noise(.05), 'band', [1800, 7500], 2) * ev(n, .0004, .006), p)
E = []
def at(n, s): E.append((n + OFF, s))
at(-.45, whoosh(.9, .16, 200, 900)); at(2.03, snap())
for i, t in enumerate((2.25, 2.45, 2.62, 2.8, 2.95)): at(t, bubble(300 + 60 * i, .16)); 
at(2.3, bubbles(.9, 16))
for c in (3.2, 10.6, 14.95, 19.75, 24.25, 31.65, 39.45, 42.85): at(c - .36, whoosh(.72, .30, 260, 2400)); at(c + .02, bubbles(.45, 8, .10))
at(3.72, tap(.25)); at(3.78, shellopen(.4)); at(3.84, boom(.42)); at(3.95, glint(.2))
at(8.15, whoosh(1.7, .20, 500, 2200))
for i in range(16): at(8.4 + i * .095, click(.10 + .004 * i))
at(9.85, boom(.28)); at(9.85, glint(.18))
at(11.32, tap()); at(12.5, whoosh(.42, .2, 700, 2600)); at(12.98, paper(.16)); at(13.48, paper(.12)); at(13.96, paper(.12))
at(15.4, tap(.25)); at(15.45, sonar(.34)); at(16.05, sonar(.2)); at(16.52, whoosh(.42, .2, 700, 2600)); at(17.0, whoosh(.45, .2, 400, 1800)); at(17.3, tap()); at(17.32, glint(.2))
at(20.2, click(.13)); at(20.42, click(.13)); at(20.7, tap(.36)); at(20.74, glint(.26)); at(21.25, whoosh(.5, .15, 500, 1500)); at(21.97, tap())
for k in range(5): at(24.62 + k * .07, paper(.12))
at(26.0, whoosh(.4, .16, 500, 1800)); at(26.45, paper(.12)); at(26.92, paper(.1)); at(27.5, tap()); at(28.72, tap()); at(29.35, whoosh(.8, .24, 400, 2600))
for k in range(3): at(30.12 + k * .14, tap(.2)); at(30.14 + k * .14, glint(.1, .4, 14))
at(34.75, tap()); at(35.0, whoosh(.42, .2, 700, 2600)); at(35.88, tap()); at(35.95, whoosh(.42, .2, 700, 2600)); at(36.52, tap()); at(36.7, whoosh(.55, .2, 300, 1800))
for i, t in enumerate((37.12, 37.7, 38.12, 38.5, 38.8)): at(t, shellopen(.42)); at(t + .12, bubble(360 + 40 * i, .16)); at(t + .1, glint(.15, .5, 18))
at(39.5, bubbles(.6, 14, .12)); at(40.85, whoosh(.55, .28, 400, 2800)); at(41.4, tap(.36))
at(42.95, bubbles(.5, 8, .08))
for i in range(15): at(43.3 + i * .055, click(.08))
at(43.68, tap(.3)); at(43.7, glint(.2)); at(46.34, boom(.24)); at(46.36, glint(.26, 1.1, 50)); at(45.25, whoosh(.45, .12, 700, 2200))
for i in range(6): at((14.95, 19.75, 24.25, 31.65, 39.45, 42.85)[i] + .42, click(.16)) if i < 5 else None
if __name__ == '__main__':
    out = sys.argv[1]; N = int(DUR * SR); fx = np.zeros(N + 3 * SR)
    for t, s in E: i = max(0, int(t * SR)); fx[i:i + len(s)] += s
    fx = fx[:N]
    # همس ماء خفيف تحت كل شيء
    bed = f(noise(DUR), 'band', [90, 420], 2)[:N]; tt = np.arange(N) / SR; bed = nm(bed * (.7 + .3 * np.sin(2 * np.pi * .11 * tt)), .022); bed *= np.minimum(1, tt / .5) * np.minimum(1, (DUR - tt) / 1.6)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[2], '-af', 'highpass=f=70,loudnorm=I=-16:TP=-2:LRA=9', '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True, check=True).stdout; v = np.frombuffer(raw, np.float32); vo = np.zeros(N); i = int(OFF * SR); vo[i:i + len(v)] = v[:N - i]
    e = np.sqrt(np.convolve(vo ** 2, np.ones(4800) / 4800, 'same')); duck = 1 - .55 * np.clip(e / .07, 0, 1); duck = np.convolve(duck, np.ones(2400) / 2400, 'same')
    m = vo + fx * duck * .85 + bed; m = np.tanh(m * 1.02) * .96; fade = int(.8 * SR); m[-fade:] *= np.linspace(1, 0, fade)
    wavfile.write(out, SR, (np.stack([m, m], 1) * 32767).astype(np.int16)); print('voice peak', np.abs(vo).max().round(2), 'mix', np.abs(m).max().round(2), 'dur', DUR, 'fx/voice rms dB', round(20 * np.log10((fx * duck * .85).std() / vo.std()), 1))
