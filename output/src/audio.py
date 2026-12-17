import numpy as np, wave, sys
SR = 44100; DUR = 38.0
N = int(SR * DUR); L = np.zeros(N); R = np.zeros(N)
rs = np.random.default_rng(7)

def add(sig, t0, gain=1.0, pan=0.0):
    i = int(t0 * SR); j = min(N, i + len(sig))
    if j <= i: return
    s = sig[: j - i] * gain
    L[i:j] += s * (1 - pan) ** 0.5 if pan > 0 else s
    R[i:j] += s * (1 + pan) ** 0.5 if pan < 0 else s

def env(n, a=0.005, d=0.3):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)

def lp(x, k):  # one-pole lowpass, k in (0,1)
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)):
        acc += k * (x[i] - acc); y[i] = acc
    return y

def lp_fast(x, cutoff):
    # FFT brickwall-ish lowpass
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / cutoff) ** 4); return np.fft.irfft(X, len(x))

def hp_fast(x, cutoff):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= (f / cutoff) ** 4 / (1 + (f / cutoff) ** 4); return np.fft.irfft(X, len(x))

def noise(sec): return rs.uniform(-1, 1, int(sec * SR))

def boom(sec=2.5, pitch=55):
    n = int(sec * SR); t = np.arange(n) / SR
    f = pitch * (1 + 2.5 * np.exp(-t * 8))
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.6)
    rumble = lp_fast(noise(sec), 300) * np.exp(-t * 1.2) * 2.5
    crack = hp_fast(noise(sec), 2000) * np.exp(-t * 18)
    return np.tanh((body + rumble + crack * 0.6) * 1.5)

def zap(sec=0.35):
    n = int(sec * SR); t = np.arange(n) / SR
    sq = np.sign(np.sin(2 * np.pi * (1800 - 1500 * t / sec) * t))
    crackle = hp_fast(noise(sec), 3000) * (rs.uniform(0, 1, n) > 0.7)
    return (sq * 0.3 + crackle) * env(n, 0.002, 0.12)

def crackle(sec, density=0.04):
    n = int(sec * SR); x = np.zeros(n)
    idx = rs.integers(0, n - 400, int(sec * 400 * density * 10))
    for i in idx:
        x[i:i + 300] += rs.uniform(-1, 1, 300) * np.exp(-np.arange(300) / 40)
    hum = np.sin(2 * np.pi * 120 * np.arange(n) / SR) * 0.15
    return hp_fast(x, 1500) * 0.6 + hum

def glass(sec=1.0):
    n = int(sec * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for _ in range(14):
        f = rs.uniform(2500, 7000); d = rs.uniform(0, 0.25); i = int(d * SR)
        m = n - i; tt = np.arange(m) / SR
        x[i:] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * rs.uniform(8, 20)) * rs.uniform(0.3, 1)
    return x * 0.25 + hp_fast(noise(sec), 4000) * np.exp(-t * 10) * 0.5

def riser(sec, f0=80, f1=900):
    n = int(sec * SR); t = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (t / sec)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR)
    nz = hp_fast(noise(sec), 800) * (t / sec)
    return (s * 0.35 + nz * 0.4) * (t / sec) ** 1.5

def whoosh(sec=0.7):
    n = int(sec * SR); t = np.arange(n) / SR
    return lp_fast(noise(sec), 1200) * np.sin(np.pi * t / sec) ** 2 * 1.5

def kick():
    n = int(0.35 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(50 + 120 * np.exp(-t * 30)) / SR) * np.exp(-t * 9)

def snare():
    n = int(0.25 * SR); t = np.arange(n) / SR
    return (hp_fast(noise(0.25), 1500) * 0.7 + np.sin(2 * np.pi * 190 * t) * 0.4) * np.exp(-t * 18)

def tone(f, sec, kind='saw', a=0.02, d=None):
    n = int(sec * SR); t = np.arange(n) / SR
    if kind == 'saw': x = sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, 9))
    else: x = np.sin(2 * np.pi * f * t)
    e = np.minimum(1, t / a) * (np.exp(-t / d) if d else np.minimum(1, (sec - t) / 0.1))
    return x * e

def pluck(f, sec=0.5):
    n = int(sec * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 5)

# ---------------- score ----------------
# Scene1 0-5: light jazzy plucks
mel = [523, 659, 784, 659, 587, 523, 587, 659]
for i, f in enumerate(mel): add(pluck(f), 0.3 + i * 0.4, 0.18)
for i, f in enumerate([131, 165, 196, 165]): add(pluck(f, 0.8), 0.3 + i * 0.8, 0.22)
add(zap(0.15), 3.62, 0.4)                    # snap
add(zap(0.4), 3.8, 0.9)                     # bolt
add(glass(1.2), 4.0, 1.0)                   # shatter
add(boom(1.2, 90), 3.95, 0.4)

# Scene2 5-10: rumble + riser + drums
add(lp_fast(noise(5), 120) * 3, 5.0, 0.5)
add(riser(4.6, 60, 700), 5.2, 0.9)
bpm = 140; beat = 60 / bpm
for k in range(int(4.8 / beat)):
    tt = 5.0 + k * beat
    add(kick(), tt, 0.8 if k % 2 == 0 else 0.5)
    if k % 2 == 1 and tt > 6.5: add(snare(), tt, 0.5)
for i, f in enumerate([55, 55, 58.3, 55, 65.4, 61.7]): add(tone(f, 0.8, 'saw'), 5.0 + i * 0.8, 0.12)
add(boom(2.5, 50), 9.8, 1.0)

# Scene3 10-15: electric hum + crackle + drums
add(crackle(5.0), 10.0, 0.5)
add(riser(2.6, 100, 1200), 10.2, 0.6)
for k in range(int(5 / beat)):
    tt = 10.0 + k * beat
    add(kick(), tt, 0.7 if k % 2 == 0 else 0.45)
    if k % 2 == 1: add(snare(), tt, 0.45)
for i, f in enumerate([73.4, 73.4, 69.3, 77.8, 82.4, 87.3]): add(tone(f, 0.8, 'saw'), 10.0 + i * 0.8, 0.12)
for tt in [10.5, 10.8, 11.1, 11.4]: add(zap(0.3), tt, 0.4, pan=rs.uniform(-.7, .7))
add(boom(1.5, 70), 12.7, 0.7)

# Scene4 15-23: big clash
add(whoosh(1.0), 15.0, 0.8)
add(crackle(7.5, 0.08), 16.0, 0.9)
add(lp_fast(noise(7.5), 200) * 3, 16.0, 0.6)
for k in range(int(7.5 / (beat / 2))):
    tt = 15.5 + k * beat / 2
    if k % 4 == 0: add(kick(), tt, 0.85)
    if k % 4 == 2: add(snare(), tt, 0.55)
    if k % 2 == 1: add(hp_fast(noise(0.05), 6000) * np.exp(-np.arange(int(0.05 * SR)) / 300), tt, 0.25)
bass = [55, 55, 65.4, 61.7, 55, 55, 73.4, 69.3, 55, 82.4]
for i, f in enumerate(bass): add(tone(f, 0.75, 'saw'), 15.5 + i * 0.75, 0.14)
for k in range(6): add(boom(0.9, 80), 16.3 + k * 1.1, 0.35)
add(riser(1.8, 150, 1500), 20.8, 0.8)
add(boom(3.0, 45), 22.6, 1.1)

# Scene5 23-31: space
add(lp_fast(noise(8), 400) * 0.6, 23.0, 0.5)
for tt in np.arange(23.3, 27.3, 0.6): add(whoosh(0.6), tt, 0.6, pan=float(np.sin(tt * 3)) * 0.8)
for tt in [24.0, 25.2, 26.4]: add(zap(0.3), tt, 0.5)
add(riser(1.3, 200, 2000), 27.0, 0.9)
add(boom(3.5, 38), 28.3, 1.3)
# warm chord as world lights up
for f in [261.6, 329.6, 392.0, 523.3]:
    add(tone(f, 2.8, 'sine', a=0.6) * 0.5 + tone(f * 2, 2.8, 'sine', a=0.8) * 0.15, 29.4, 0.12)

# Scene6 31-38: twist
for tt in [32.6, 32.75, 33.0, 33.2, 33.5]: add(zap(0.05), tt, 0.25)
n = int(4 * SR); add(np.sin(2 * np.pi * 120 * np.arange(n) / SR) * 0.06 * np.minimum(1, np.arange(n) / SR), 33.6)
for i, f in enumerate([523, 659, 784, 1047]): add(pluck(f, 0.8), 34.2 + i * 0.12, 0.2)
# end sting
for f in [130.8, 196, 261.6, 329.6, 392]: add(tone(f, 2.0, 'saw', a=0.01, d=0.8), 36.9, 0.07)
add(boom(1.5, 60), 36.9, 0.6)

mix = np.stack([L, R], 1)
mix /= np.max(np.abs(mix)) + 1e-9
mix = np.tanh(mix * 1.4) / np.tanh(1.4) * 0.9
fade = np.ones(N); fade[-int(SR * 0.5):] = np.linspace(1, 0, int(SR * 0.5)); mix *= fade[:, None]
data = (mix * 32767).astype(np.int16)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes())
print('ok')
