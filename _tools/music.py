"""Original, copyright-free background track for BallFindr videos (synthesised from scratch).
Usage: python3 music.py out.wav seconds [seed]"""
import sys, numpy as np, wave

OUT = sys.argv[1]
DUR = float(sys.argv[2])
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 1
SR = 44100
BPM = 118
beat = 60 / BPM
rng = np.random.default_rng(SEED)
n = int(SR * DUR)
t = np.arange(n) / SR
mix = np.zeros((n, 2))


def add(sig, start, gain=1.0, pan=0.0):
    i = int(start * SR)
    if i >= n:
        return
    s = sig[: n - i] * gain
    mix[i:i + len(s), 0] += s * (1 - max(pan, 0))
    mix[i:i + len(s), 1] += s * (1 + min(pan, 0))


def env(length, a=0.005, d=0.2):
    k = np.arange(int(length * SR)) / SR
    e = np.minimum(k / a, 1) * np.exp(-k / d)
    return e


def kick():
    L = 0.45
    k = np.arange(int(L * SR)) / SR
    f = 50 + 110 * np.exp(-k * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-k * 7) * 0.9


def snare():
    L = 0.25
    noise = rng.standard_normal(int(L * SR))
    k = np.arange(len(noise)) / SR
    tone = np.sin(2 * np.pi * 190 * k)
    return (noise * 0.3 + tone * 0.35) * np.exp(-k * 22) * 0.4


def hat():
    L = 0.06
    noise = rng.standard_normal(int(L * SR))
    noise = np.diff(np.concatenate([[0], noise]))  # crude high-pass
    k = np.arange(len(noise)) / SR
    return noise * np.exp(-k * 90) * 0.07


def midi(m):
    return 440 * 2 ** ((m - 69) / 12)


def saw(freq, length, cutoff=0.5):
    k = np.arange(int(length * SR)) / SR
    s = sum(np.sin(2 * np.pi * freq * h * k) / h * (cutoff ** (h - 1)) for h in range(1, 8))
    return s


# chord progression (A minor feel, uplifting): Am F C G
prog = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
bass = [45, 41, 48, 43]
bar = beat * 4
nbars = int(np.ceil(DUR / bar))
for b in range(nbars):
    t0 = b * bar
    ch = prog[b % 4]
    # pad
    for m in ch:
        p = saw(midi(m), bar, 0.35) * env(bar, a=0.08, d=bar * 1.4) * 0.06
        add(p, t0, pan=0.0)
    # bass: driving eighths
    for e in range(8):
        bb = saw(midi(bass[b % 4]), beat / 2 * 0.9, 0.5) * env(beat / 2 * 0.9, a=0.003, d=0.12) * 0.22
        add(bb, t0 + e * beat / 2)
    # pluck arpeggio from bar 2
    if b >= 1:
        arp = ch + [ch[0] + 12]
        for s16 in range(16):
            if s16 % 2 == 0 or s16 % 3 == 0:
                m = arp[s16 % 4] + 12
                pl = np.sin(2 * np.pi * midi(m) * np.arange(int(0.18 * SR)) / SR) * env(0.18, a=0.002, d=0.07) * 0.07
                add(pl, t0 + s16 * beat / 4, pan=0.3 if s16 % 4 < 2 else -0.3)
    # drums
    for q in range(4):
        add(kick(), t0 + q * beat)
        if q in (1, 3):
            add(snare(), t0 + q * beat, 0.9)
        for h in range(2):
            add(hat(), t0 + q * beat + h * beat / 2 + beat / 4 * (h), 1.0, pan=0.2)

# fade in/out
fade_in = np.minimum(t / 0.4, 1)
fade_out = np.minimum((DUR - t) / 1.5, 1)
mix *= (fade_in * fade_out)[:, None]
# gentle compression + normalise
mix = np.tanh(mix * 1.1)
mix /= np.max(np.abs(mix)) + 1e-9
mix *= 0.6  # about -4.4 dBFS peak, sits under any in-app sound

with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print('ok', OUT)
