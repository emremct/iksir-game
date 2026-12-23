"""The third version's music and ambience: a small band in a bedroom, 2006. Nothing is sampled, every instrument is a physical
model: plucked strings are extended Karplus-Strong loops, reeds and voices are driven harmonics, drums and bells are modes and noise,
and everybody plays with a human clock, in one room, onto one tape.
usage: <python with numpy, scipy, soundfile, numba> art/songs2006.py [out=<folder>] [names]     without names: everything
       <python> art/songs2006.py theory [names]     prints every strong melody note against its chord instead of writing files
One function per track; the leitmotif (TUNE, BRIDGE) runs through title, idle, work, sneak, evening, end_theme and ringtone."""
import os, sys, tempfile, numpy as np, soundfile as sf
os.environ.setdefault('NUMBA_CACHE_DIR', os.path.join(tempfile.gettempdir(), 'numba-songs2006'))
from numba import njit
from scipy.fft import rfft, irfft, rfftfreq, next_fast_len
from scipy.ndimage import maximum_filter1d, uniform_filter1d

SR = 44100
OUT = os.path.join(tempfile.gettempdir(), 'audio2006', '')        # never straight into assets/audio: listen first, then copy
THEORY = False
hz = lambda m: 440 * 2 ** ((np.asarray(m, float) - 69) / 12)
ax = lambda d: np.arange(int(SR * d)) / SR
db = lambda x: 10 ** (x / 20)
R = np.random.default_rng(2006)


# ================================================================ filters: all as analog curves on the spectrum, so a loop stays a loop
class EQ:
    """a chain of gentle, causal filters; call it on a signal (circular)"""
    def __init__(s): s.f = []
    def hp(s, fc, o=2): s.f += [lambda q, fc=fc: (lambda p: p * p / (p * p + np.sqrt(2) * p + 1))(1j * q / fc)] * (o // 2); return s
    def lp(s, fc, o=2): s.f += [lambda q, fc=fc: (lambda p: 1 / (p * p + np.sqrt(2) * p + 1))(1j * q / fc)] * (o // 2); return s
    def peak(s, fc, g, Q=1.):
        A = 10 ** (g / 40); s.f += [lambda q: (lambda p: (p * p + p * A / Q + 1) / (p * p + p / (A * Q) + 1))(1j * q / fc)]; return s
    def high(s, fc, g): A = db(g); s.f += [lambda q: (lambda p: (1 + A * p) / (1 + p))(1j * q / fc)]; return s
    def low(s, fc, g): A = db(g); s.f += [lambda q: (lambda p: (A + p) / (1 + p))(1j * q / fc)]; return s
    def modes(s, ms, dry=1.):
        """a resonating box: (frequency, sharpness, gain)"""
        s.f += [lambda q: dry + sum(g * (1j * q * f / Q) / (f * f - q * q + 1j * q * f / Q) for f, Q, g in ms)]; return s
    def __call__(s, x):
        n = len(x); q = rfftfreq(n, 1 / SR); H = np.ones(len(q), complex)
        for f in s.f: H = H * f(q)
        H = H if x.ndim == 1 else H[:, None]; return irfft(rfft(x, axis=0) * H, n, axis=0)

def pad(x, k=2048): return np.concatenate([x, np.zeros((k,) + x.shape[1:])])
def flt(x, eq): return eq(pad(x))[:len(x)]                                     # for short sounds
def noise(n): return R.normal(0, 1, n)
def nband(n, a, b, o=2): return flt(noise(n), EQ().hp(a, o).lp(b, o))
def fade(x, a=.002, r=.01):
    n = len(x); e = np.ones(n); k = min(n, max(1, int(SR * a))); e[:k] *= .5 - .5 * np.cos(np.pi * np.arange(k) / k); k = min(n, max(1, int(SR * r))); e[n - k:] *= .5 + .5 * np.cos(np.pi * np.arange(k) / k)
    return x * (e if x.ndim == 1 else e[:, None])
def drift(n, hz_, seed=None):
    """a slow random wander, about -1..1"""
    k = max(4, int(n / SR * hz_) + 4); p = R.normal(0, 1, k); u = np.linspace(0, k - 3.001, n); i = u.astype(int); f = u - i; f = f * f * (3 - 2 * f); return p[i] * (1 - f) + p[i + 1] * f


# ================================================================ strings
@njit(cache=True)
def _string(x, D, g, a, c, M, out):
    """one plucked string: delay line, 4-point fractional delay, damping low-pass, stiffness all-passes"""
    N = 8192; buf = np.zeros(N); s = 0.; ax_ = np.zeros(8); ay = np.zeros(8)
    for n in range(len(x)):
        d = D[n]; i = int(d) - 1
        if i < 1: i = 1
        t = d - i; b0 = -(t - 1) * (t - 2) * (t - 3) / 6; b1 = t * (t - 2) * (t - 3) / 2; b2 = -t * (t - 1) * (t - 3) / 2; b3 = t * (t - 1) * (t - 2) / 6
        v = b0 * buf[(n - i) & (N - 1)] + b1 * buf[(n - i - 1) & (N - 1)] + b2 * buf[(n - i - 2) & (N - 1)] + b3 * buf[(n - i - 3) & (N - 1)]
        for k in range(M):
            w = c * v + ax_[k] - c * ay[k]; ax_[k] = v; ay[k] = w; v = w
        s = (1 - a) * v + a * s
        y = x[n] + g[n] * s; buf[n & (N - 1)] = y; out[n] = y

class Kind:
    """what a string is made of. t: seconds to die (60 dB) at 110 Hz, fall: how much sooner high notes die, hi: seconds for the
    partials at 3 kHz, fc: brightness of the finger, tilt: slope of the pluck, p: where it is plucked, c,M: stiffness, click: nail"""
    def __init__(s, t, fall, hi, fc, tilt=1., p=.17, c=-.2, M=1, click=.04, rel=.09): s.__dict__.update(t=t, fall=fall, hi=hi, fc=fc, tilt=tilt, p=p, c=c, M=M, click=click, rel=rel)
STEEL = Kind(6., .55, 1.5, 5600, 1.0, .16, -.30, 2, .13)
NYLON = Kind(3.6, .5, .45, 2900, 1.1, .21, -.10, 1, .055)
PIZZ = Kind(.75, .45, .10, 1500, 1.1, .16, -.10, 1, .035, .06)
MUTE = Kind(.42, .3, .10, 2600, 1.0, .14, -.25, 2, .07, .05)
DEAD = Kind(.07, .1, .03, 3200, .9, .14, -.2, 1, .16, .03)
ELEC = Kind(9., .5, 1.9, 5200, 1.0, .10, -.28, 2, .05, .05)
EPALM = Kind(.55, .3, .12, 3600, 1.0, .07, -.28, 2, .08, .04)
EBASS = Kind(7., .6, .30, 1100, 1.1, .20, -.32, 2, .015, .07)
PBASS = Kind(5., .6, .55, 2600, 1.0, .12, -.32, 2, .05, .05)
UBASS = Kind(1.9, .5, .10, 620, 1.2, .24, -.15, 1, .02, .10)

def damping(f, tlo, thi):
    """low-pass coefficient and loop gain that give the two decay times"""
    w0 = 2 * np.pi * f / SR; wh = 2 * np.pi * max(3000., 2.6 * f) / SR; want = 10 ** (-3 / f * max(0., 1 / thi - 1 / tlo)); H = lambda a, w: (1 - a) / np.sqrt(1 - 2 * a * np.cos(w) + a * a); lo, hi = 0., .97
    for _ in range(36):
        a = (lo + hi) / 2
        if H(a, wh) / H(a, w0) > want: lo = a
        else: hi = a
    return a, min(10 ** (-3 / (f * tlo)) / H(a, w0), .99996)

def string(f, on, v, k, p=None, bright=1., two=True):
    """f: pitch curve in Hz (its length is the length of the sound), on: seconds until the finger comes back, v: 0..1"""
    n = len(f); f0 = float(f[0]); tlo = k.t * (110 / f0) ** k.fall; a, g0 = damping(f0, tlo, k.hi); p = k.p if p is None else p
    L = max(8, int(round(SR / f0))); q = np.arange(1, L // 2); fc = k.fc * bright * (.45 + .75 * v)
    X = np.zeros(L // 2 + 1, complex); shape = (1 - np.exp(-2j * np.pi * q * p)) / (1j * q) ** k.tilt / (1 + (q * f0 / fc) ** 2) ** .7
    X[q] = shape * np.exp(R.normal(0, .14, len(q)) + 1j * R.normal(0, .22, len(q))) + .16 * np.abs(shape) * np.exp(2j * np.pi * R.random(len(q)))
    e = np.fft.irfft(X, L); e /= np.sqrt((e ** 2).mean()) + 1e-12; x = np.zeros(n); m = min(n, L); x[:m] = e[:m]
    if L < 60: x[:m] *= 1.0
    w = 2 * np.pi * f / SR; pl = np.arctan2(a * np.sin(w), 1 - a * np.cos(w)) / w; pa = 1 - 2 * np.arctan2(k.c * np.sin(w), 1 + k.c * np.cos(w)) / w; g = np.full(n, g0); i = int(on * SR)
    if i < n: g[i:] = 10 ** (-3 / (f0 * k.rel))
    y = np.zeros(n); _string(x, SR / f - pl - k.M * pa, g, a, k.c, k.M, y)
    if two:
        z = np.zeros(n); g2 = np.where(g == g0, min(10 ** (-3 / (f0 * tlo * .5)) * g0 / 10 ** (-3 / (f0 * tlo)), .99996), g); _string(x, SR / (f * 1.0005) - pl - k.M * pa, g2, a, k.c, k.M, z); y = (y + .5 * z) / 1.5
    c = nband(int(SR * .012), 1500, 6000) * np.exp(-ax(.012) * 420); m = min(n, len(c)); y[:m] += c[:m] * k.click * (.4 + v)
    return fade(y * v, .0006, .012)

OPEN = [40, 45, 50, 55, 59, 64]
class Guitar:
    """six strings and two hands. Notes are collected first; a string that is plucked again stops what it was playing."""
    def __init__(s, S, bus, kind, capo=0, tune=OPEN, spread=.10, jit=.005, pan=0., gain=1.): s.S = S; s.bus = bus; s.kind = kind; s.capo = capo; s.tune = tune; s.spread = spread; s.jit = jit; s.pan = pan; s.ev = []; s.gain = gain
    def pluck(s, b, st, fret, v, dur=None, kind=None, dt=0., ham=None, slide=None, vib=0., **k):
        """string 0..5, dur in beats; ham=(beats later, frets) hammer-on or pull-off; slide=(from frets, seconds)"""
        s.ev.append((s.S.time(b) + dt + R.normal(0, s.jit), st, s.tune[st] + s.capo + fret, float(np.clip(v * R.normal(1, .07), .05, 1.2)), None if dur is None else dur * s.S.bt, kind or s.kind, ham, slide, vib, k))
    def shape(s, name): return [None if c == 'x' else int(c, 16) for c in SHAPES[name]]
    def strum(s, b, name, v, up=False, ms=22, dur=None, kind=None, strings=None, **k):
        """down goes low to high and slows a little under the plectrum; up catches only the upper strings"""
        sh = s.shape(name); st = [i for i in range(6) if sh[i] is not None and (strings is None or i in strings)]
        if up: st = st[::-1][:4 if strings is None else 6]
        ms = ms * R.uniform(.8, 1.25); m = max(1, len(st) - 1)
        for j, i in enumerate(st): s.pluck(b, i, sh[i], v * (1 - .05 * j + (.10 if (j == 0) != up else 0)) * R.uniform(.88, 1.06), dur, kind, dt=(j / m) ** 1.15 * ms / 1000 - ms / 2500, **k)
    def pick(s, beat, name, pat, v=.6, **k):
        """a finger pattern: (beat, role, loudness); roles B: lowest string of the shape, b: next bass, 4..1: strings from the fourth to the first"""
        sh = s.shape(name); snd = [i for i in range(6) if sh[i] is not None]; lo = [i for i in snd if i < 4]
        for q in pat:
            b, r, g = q[:3]; kw = dict(k, **(q[3] if len(q) > 3 else {})); i = lo[0] if r == 'B' else lo[min(1, len(lo) - 1)] if r == 'b' else 6 - int(r)
            if sh[i] is not None: s.pluck(beat + b, i, sh[i] + kw.pop('add', 0), v * g, **kw)
    def done(s):
        ev = sorted(s.ev, key=lambda e: (e[1], e[0])); T = s.S.T
        for j, (t, st, m, v, dur, kind, ham, slide, vib, k) in enumerate(ev):
            same = [e for e in ev[j + 1:j + 2] if e[1] == st]; nx = same[0][0] if same else ([e for e in ev if e[1] == st][0][0] + T if s.S.loop else 1e9)
            on = min(nx - t - .004, 1e9 if dur is None else dur, 11.); re = nx - t - .004 <= on + .001
            if on < .015: continue
            n = int(SR * min(on + (.035 if re else max(.12, kind.rel * 2.2)), 12.)); q = np.full(n, float(m)); u = np.arange(n) / SR
            if slide: q += slide[0] * np.clip(1 - u / slide[1], 0, 1) ** .8
            if ham: q += ham[1] / (1 + np.exp(-(u - ham[0] * s.S.bt) / .0016))
            if vib: q += vib * np.sin(2 * np.pi * (5.1 + R.normal(0, .25)) * u + R.uniform(0, 1)) * np.clip((u - .22) / .3, 0, 1)
            q += .07 * v * np.exp(-u / .05)                                                             # a hard pluck starts a hair sharp
            y = string(hz(q), on, v, kind, **k); s.S.put(s.bus, t, y, s.gain, s.pan + s.spread * (st - 2.5) / 2.5)
        s.ev = []

# chords as they are fretted, low string first
SHAPES = {'G': '320003', 'G3': '320033', 'D/F#': '2x0232', 'D7/F#': '2x0212', 'Em7': '022030', 'Em': '022000', 'Cadd9': 'x32030', 'C': 'x32010', 'G/B': 'x20033', 'Cm': 'x31013', 'G/D': 'xx0003', 'D7': 'xx0212', 'D': 'xx0232', 'Dsus4': 'xx0233', 'Am7': 'x02010', 'Bm7': 'x20202', 'Am': 'x02210',
          'G7/B': 'x20001', 'Fadd9': '133213', 'F': '133211', 'A': 'x02220', 'B': 'x24442', 'Fm': '133111', 'C/E': '032010', 'C/G': '332010', 'G7': '320001', 'Dm7': 'xx0211', 'Gsus4': '330013', 'Fmaj7': '1x2210', 'Dm': 'xx0231', 'E7': '020100', 'A7': 'x02020', 'Cmaj7': 'x32000', 'C6': 'x32213', 'E7/B': 'x20100', 'B7': 'x21202', 'B7/D#': 'xx1202', 'A7/C#': 'x42020', 'G6': '320000', 'F#7': '242322', 'Am6': 'x02212', 'F7': '131211', 'Bb7': 'x13131', 'D7/A': 'x00212', 'Gm': '355333'}
PC = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def tones(name, capo=0): return {(o + int(c, 16) + capo) % 12 for o, c in zip(OPEN, SHAPES[name]) if c != 'x'}
def root(name): r = name.split('/')[-1]; return (PC[r[0]] + (1 if r[1:2] == '#' else -1 if r[1:2] == 'b' else 0)) % 12

STEELBODY = lambda q: EQ().hp(70).modes([(101 * q, 10, .85), (196 * q, 11, .9), (232 * q, 14, .4), (342 / q, 16, .35), (415 * q, 18, .4), (560 / q, 18, .3), (735 * q, 20, .35), (980 / q, 18, .3), (1340 * q, 15, .3)], .8).peak(2900, 1.5, .8).high(7500, -4)
NYLONBODY = lambda q: EQ().hp(75).modes([(94 * q, 9, .8), (188 * q, 10, .95), (268 / q, 13, .5), (390 * q, 14, .4), (520 / q, 16, .35), (800 * q, 14, .35)], .8).high(3200, -5)
UPRIGHT = lambda q: EQ().hp(36).modes([(62 * q, 7, 1.), (104 * q, 8, 1.2), (165 / q, 10, .8), (320 * q, 12, .5), (610, 10, .3)], .8).lp(2600)

# ================================================================ reeds, whistle, voices: a phase that never stops and harmonics that open with the breath
@njit(cache=True)
def _harm(f, amp, tilt, odd, K, out):
    p = 0.; lk = np.log(np.arange(1, K + 1).astype(np.float64)); w = np.ones(K)
    for k in range(1, K, 2): w[k] = odd
    for n in range(len(f)):
        p += 2 * np.pi * f[n] / SR
        if p > 6.283185307179586: p -= 6.283185307179586
        if amp[n] < 1e-5: continue
        y = 0.; s1 = np.sin(p); c1 = np.cos(p); s = s1; c = c1
        for k in range(K):
            fk = f[n] * (k + 1)
            if fk > 13000: break
            y += w[k] * np.exp(-tilt[n] * lk[k]) * s * (1. if fk < 9000 else (13000 - fk) / 4000)
            t = s * c1 + c * s1; c = c * c1 - s * s1; s = t
        out[n] = y * amp[n]

def breathline(S, notes, start=0., att=.045, rel=.09, glide=.012, scoop=.18, vib=.05, vrate=5.0, vdelay=.35, short=1., lag=0., jit=.009):
    """a monophonic player: notes (pitch, beats[, loudness]) -> pitch curve, breath 0..1, start in seconds. Long notes swell and tremble, neighbours are tied."""
    b = start; ev = []
    for q in notes:
        if q[0] is not None: ev.append([S.time(b) + lag + R.normal(0, jit), S.time(b + q[1] * short) + lag - .012, q[0], q[2] if len(q) > 2 else 1.])
        b += q[1]
    t0 = ev[0][0] - .05; n = int(SR * (ev[-1][1] - t0 + rel * 5 + .1)); u = np.arange(n) / SR + t0; m = np.full(n, float(ev[0][2])); env = np.zeros(n)
    for j, (a, z, p, v) in enumerate(ev):
        tied = j and a - ev[j - 1][1] < .05; i = int((a - t0) * SR); m[i:] = p; x = u - a; L = max(z - a, .05)
        if tied: k = np.exp(-np.clip(x, 0, None) / glide); m[i:] += (ev[j - 1][2] - p) * k[i:]
        else: m[i:] -= scoop * np.exp(-x[i:] / .045)
        e = np.where(x > 0, 1 - np.exp(-np.clip(x, 0, None) / (att * (.35 if tied else .6))), 0) * (.86 + .22 * np.sin(np.pi * np.clip(x / L, 0, 1)) ** 1 - .10 * np.clip(x / L, 0, 1)); e = np.where(u > z, e * np.exp(-(u - z).clip(0) / rel), e)
        nx = ev[j + 1][0] if j + 1 < len(ev) else 1e9
        if nx - z < .05: e = np.where(u > nx - .012, e * np.exp(-(u - nx + .012).clip(0) / .012) , e)
        env = np.maximum(env, e * v); q = np.clip((x - vdelay) / .35, 0, 1) * (x < L + rel) * (x > 0); m += vib * q * np.sin(2 * np.pi * vrate * (1 + .03 * np.sin(x * 2.1)) * x); env *= 1 + min(.9 * vib, .10) * q * np.sin(2 * np.pi * vrate * x + 1.)
    return m + .03 * drift(n, 1.6), np.clip(env, 0, 1.4), t0

def melodica(S, bus, notes, start=0., g=1., pan=0., reeds=((0, 1.),), tilt=(2.0, .86), odd=.80, body=None, air=.012, **k):
    """free reeds: the harder it is blown the more the harmonics open. reeds: (cents, loudness) - one for a melodica, three for an accordion"""
    m, e, t0 = breathline(S, notes, start, **k); n = len(m); out = np.zeros(n)
    for c, a in reeds: y = np.zeros(n); _harm(hz(m + c / 100 + .008 * drift(n, 3)), e * a, tilt[0] - (tilt[0] - tilt[1]) * np.clip(e, 0, 1.2) + .05 * drift(n, 4), odd, 30, y); out += y
    out += air * nband(n, 900, 5000) * e; S.put(bus, t0, (body or EQ().hp(170).peak(620, 3, 1.2).peak(1500, 3.5, 1.3).peak(3100, -2.5, 1).lp(5200))(pad(out)), g, pan)
MUSETTE = ((-9, .8), (0, 1.), (8, .8)); BOX = lambda: EQ().hp(150).peak(480, 3, 1).peak(1150, 2.5, 1.2).peak(2900, -4, .9).lp(4200)
def whistle(S, bus, notes, start=0., g=1., pan=0., **k):
    k = dict(dict(att=.05, glide=.028, scoop=.7, vib=.16, vrate=5.6, vdelay=.22, rel=.05), **k); m, e, t0 = breathline(S, notes, start, **k); n = len(m); y = np.zeros(n); _harm(hz(m + .03 * drift(n, 7)), e, np.full(n, 3.6), 1., 4, y); p = 2 * np.pi * np.cumsum(hz(m)) / SR
    air = nband(n, 5, 260) * np.sin(p) + nband(n, 5, 260) * np.cos(p); air /= np.abs(air).max() + 1e-9; S.put(bus, t0, (y + .22 * air * e + .012 * nband(n, 1500, 7000) * e), g, pan)
def clarinet(S, bus, notes, start=0., g=1., pan=0., **k):
    """a low reed in a wooden tube: hollow, mostly odd harmonics"""
    k = dict(dict(att=.028, rel=.05, glide=.008, scoop=.12, vib=.02), **k); m, e, t0 = breathline(S, notes, start, **k); n = len(m); y = np.zeros(n); _harm(hz(m), e, 1.75 - .75 * np.clip(e, 0, 1.2), .16, 26, y); S.put(bus, t0, EQ().hp(55).peak(300, 3, 1).peak(1250, 3, 1.4).lp(3000)(pad(y + .012 * nband(n, 500, 3000) * e)), g, pan)
def falsetto(S, bus, notes, start=0., g=1., pan=0., vowel=((430, 5, 90), (1050, 7, 120), (2750, 14, 200), (3500, 9, 300)), **k):
    """a high, breathy sung vowel (no words)"""
    k = dict(dict(att=.07, rel=.10, glide=.045, scoop=.9, vib=.32, vrate=5.7, vdelay=.28), **k); m, e, t0 = breathline(S, notes, start, **k); n = len(m); y = np.zeros(n); _harm(hz(m + .05 * drift(n, 9)), e, 1.9 - .5 * np.clip(e, 0, 1.2), 1., 24, y); q = EQ().hp(260)
    for f, a, bw in vowel: q.peak(f, a, f / bw / 2)
    S.put(bus, t0, q.lp(8500)(pad(y + .05 * nband(n, 1500, 8000) * e)), g, pan)

# ================================================================ bars and keys
def modal(d, ms, att=.0008): t = ax(d); return fade(sum(a * np.sin(2 * np.pi * f * t + p) * np.exp(-6.9 * t / T) for f, a, T, p in [(m + (0.,))[:4] for m in ms if m[0] < 17000]), att, .03)
def glock(m, v=.7): f = float(hz(m)); s = (1000 / f) ** .5; return v * (modal(2.6 * min(1.2, s), [(f, 1, 2.6 * s), (f * 1.0012, .3, 2.0 * s), (f * 2.756, .26 * v, .75 * s), (f * 5.404, .12 * v * v, .25 * s), (f * 8.93, .04 * v * v, .1)]) + pad(nband(int(SR * .02), 2500, 8000) * np.exp(-ax(.02) * 300) * .05 * v, int(SR * 2.6 * min(1.2, s)) - int(SR * .02)))
def piano(m, d, v=.5):
    """an old upright with a felt: stretched partials, two strings each, quick first decay and a long second one, the knock of the key"""
    f = float(hz(m)); B = 3.5e-4 * 2 ** ((m - 60) / 9.); D = d + .5; t = ax(D); out = np.zeros(len(t)); fc = 900 + 2600 * v
    for k in range(1, 26):
        fk = f * k * np.sqrt(1 + B * k * k)
        if fk > 9000: break
        a = abs(np.sin(np.pi * k / 8.3)) / k ** .55 / (1 + (fk / fc) ** 2) + .004; T1 = 2.4 * (220 / f) ** .4 / (1 + .22 * k); ph = R.uniform(0, 6.28)
        out += a * (np.sin(2 * np.pi * fk * t + ph) + .8 * np.sin(2 * np.pi * fk * (1 + .0004 * (1 + .3 * R.normal())) * t + ph)) * (.75 * np.exp(-6.9 * t / (T1 + .15)) + .25 * np.exp(-6.9 * t / (3.4 * T1)))
    out *= np.clip(t / .0025, 0, 1) * np.where(t > d, np.exp(-(t - d).clip(0) / .09), 1); out /= 1.6; k = int(SR * .06); out[:k] += (nband(k, 90, 900) * .25 + nband(k, 1200, 3500) * .04) * np.exp(-ax(.06)[:k] * 90) * (.3 + v); return fade(out * v, .001, .05)

# ================================================================ drums, hands, small things
def kick(v=.8, rock=False):
    t = ax(.5); f = (54 + (70 if rock else 34) * np.exp(-t * (48 if rock else 34)) + 4 * np.exp(-t * 7)); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * (8.5 if rock else 11)); x = np.tanh(x * (1.8 if rock else 1.1)); x += .22 * np.sin(2 * np.pi * 118 * t) * np.exp(-t * 26) + (.55 if rock else .10) * v * nband(len(t), 1400 if rock else 500, 5200 if rock else 1800) * np.exp(-t * (190 if rock else 120)); return fade(x * v, .0008, .05)
def snare(v=.8, tune=1.):
    t = ax(.42); q = tune * R.normal(1, .006); x = sum(a * np.sin(2 * np.pi * (f * q * t + .55 * (1 - np.exp(-t * 60)))) * np.exp(-t * k) for f, a, k in ((187, .75, 19), (288, .38, 26), (334, .30, 24), (517, .16, 36))); w = nband(len(t), 1100, 9500) * (.55 * np.exp(-t * 15) + .55 * np.exp(-t * 60)) + nband(len(t), 350, 1200) * .30 * np.exp(-t * 22); return fade(np.tanh((x * .8 + w * (.45 + .3 * v)) * 1.3) * v, .0006, .05)
def brush(v=.6): t = ax(.30); return fade(v * (nband(len(t), 900, 6200) * (1 - np.exp(-t * 500)) * (.75 * np.exp(-t * 34) + .22 * np.exp(-t * 11)) + .35 * np.sin(2 * np.pi * 196 * t) * np.exp(-t * 28) + .18 * np.sin(2 * np.pi * 318 * t) * np.exp(-t * 40)), .001, .04)
def swirl(d, v=.4): t = ax(d); u = t / d; return fade(v * nband(len(t), 1100, 5200) * (.25 + np.sin(np.pi * u) ** 1.4) * (1 + .15 * drift(len(t), 18)), .05, .08) * .5
def stick(v=.6): t = ax(.12); q = R.normal(1, .01); return fade(v * (sum(a * np.sin(2 * np.pi * f * q * t) * np.exp(-t * k) for f, a, k in ((410, .5, 60), (905, .7, 75), (1640, .55, 95), (2580, .25, 130))) + nband(len(t), 1500, 6500) * .35 * np.exp(-t * 260)), .0005, .02)
_M = np.random.default_rng(3); HATF = _M.uniform(3200, 11500, 34); CYF = np.concatenate([_M.uniform(280, 2500, 26), _M.uniform(2500, 11000, 70)]); CYP = _M.uniform(0, 6.28, 96)
def hat(v=.5, op=0.):
    d = .09 + op * .5; t = ax(d); k = 62 / (1 + 9 * op); x = sum(np.sin(2 * np.pi * f * t + p) for f, p in zip(HATF * R.normal(1, .002), CYP)) / 9; return fade(v * (x * .5 + nband(len(t), 6000, 12500) * .55) * (.7 * np.exp(-t * k) + .3 * np.exp(-t * k * 3)), .0007, .02)
def cymbal(v=.6, d=2.6, ride=False):
    t = ax(d); x = sum(np.sin(2 * np.pi * f * R.normal(1, .001) * t + p) * np.exp(-t * (1.1 + f / 3300 + (2.5 if ride else 0))) * (.5 if f < 900 else 1) for f, p in zip(CYF, CYP)) / 14; x = x * (1 - np.exp(-t * (400 if ride else 90))) * (.8 if ride else 1) + nband(len(t), 3000, 12000) * (.16 if ride else .55) * np.exp(-t * (9 if ride else 2.6)); x += .5 * nband(len(t), 3500, 9000) * np.exp(-t * 160) * ride; return fade(v * x, .0007, .3)
def tom(f, v=.7): t = ax(.55); return fade(v * (np.sin(2 * np.pi * np.cumsum(f * (1 + .35 * np.exp(-t * 26))) / SR) * np.exp(-t * 9) + .35 * np.sin(2 * np.pi * f * 1.52 * t) * np.exp(-t * 16) + .25 * nband(len(t), 300, 4000) * np.exp(-t * 70)), .0008, .05)
def shaker(v=.4): t = ax(.12); return fade(v * nband(len(t), 4200, 11000) * (np.exp(-((t - .028) / .016) ** 2) + .4 * np.exp(-((t - .062) / .02) ** 2)), .004, .02)
def tamb(v=.4): t = ax(.28); return fade(v * (sum(np.sin(2 * np.pi * f * t) for f in R.uniform(4200, 10500, 14)) / 7 + nband(len(t), 5000, 12000) * .6) * (np.exp(-t * 26) * .7 + np.exp(-t * 90)), .001, .03)
def claps(v=.6, people=4):
    n = int(SR * .4); x = np.zeros((n, 2))
    for _ in range(people):
        d = int(SR * abs(R.normal(0, .011))); t = ax(.16); f = R.uniform(850, 1500); y = nband(len(t), f * .62, f * 2.6) * (np.exp(-t * 170) + .28 * np.exp(-t * 38)) + .15 * nband(len(t), 3000, 8000) * np.exp(-t * 260); p = R.uniform(-.6, .6); y = fade(y, .0007, .02) * R.uniform(.6, 1); x[d:d + len(y)] += np.stack([y * np.sqrt(.5 - .5 * p), y * np.sqrt(.5 + .5 * p)], 1)
    return x * v
def snap(v=.6): t = ax(.16); f = R.uniform(1750, 2150); x = nband(len(t), f * .8, f * 1.9) * np.exp(-t * 95) + .8 * np.sin(2 * np.pi * f * t) * np.exp(-t * 120) + .3 * np.sin(2 * np.pi * f * 1.47 * t) * np.exp(-t * 150); y = np.zeros(len(t) + 500); y[380:380 + len(t)] += x; y[:200] += nband(200, 900, 3000) * .15 * np.linspace(1, 0, 200); return fade(v * y, .0007, .02)
def wood(f, v=.5): return v * modal(.16, [(f, 1, .10), (f * 2.42, .45, .05), (f * 4.1, .15, .03)]) + 0
def tock(v=.4, hi=True): f = 1850 if hi else 1290; t = ax(.09); return fade(v * (np.sin(2 * np.pi * f * t) * np.exp(-t * 130) + .6 * np.sin(2 * np.pi * f * 1.93 * t) * np.exp(-t * 190) + .4 * nband(len(t), 2500, 7000) * np.exp(-t * 420) + .3 * np.sin(2 * np.pi * 320 * t) * np.exp(-t * 90)), .0005, .02)


# ================================================================ rooms: mirror images of the walls for the first reflections, then a tail that loses its top
def room_ir(dim=(4.4, 3.6, 2.6), t60=.34, dark=4200, src=(0., 1.7), late=1., seed=5, order=3):
    """src: (left-right metres, distance) as seen from the microphones"""
    q = np.random.default_rng(seed); L = int(SR * (t60 * 1.25 + .06)); h = np.zeros((L, 2)); W, D, H = dim; mic = np.array([W / 2, .9, 1.2]); s = np.array([np.clip(W / 2 + src[0], .3, W - .3), min(.9 + src[1], D - .25), 1.05]); beta = .74; r = np.arange(-order, order + 1)
    d0 = np.linalg.norm(s - mic)
    for i in r:
        for j in r:
            for k in range(-2, 3):
                o = abs(i) + abs(j) + abs(k)
                if o == 0 or o > order: continue
                p = np.array([i * W + (s[0] if i % 2 == 0 else W - s[0]), j * D + (s[1] if j % 2 == 0 else D - s[1]), k * H + (s[2] if k % 2 == 0 else H - s[2])])
                for c in (0, 1):
                    m = mic + np.array([(-.09, .09)[c], 0, 0]); v = p - m; d = np.linalg.norm(v); a = np.arctan2(v[0], v[1]); g = .5 + .5 * np.cos(a - (-.95, .95)[c]); n = (d - d0) / 343 * SR; n0 = int(n)
                    if 0 <= n0 < L - 1: A = beta ** o / d * d0 * g * q.choice([-1, 1], p=[.2, .8]); h[n0, c] += A * (1 - n + n0); h[n0 + 1, c] += A * (n - n0)
    h = np.stack([flt(h[:, c], EQ().lp(7000)) for c in (0, 1)], 1); t = np.arange(L) / SR; tail = np.zeros((L, 2))
    for a, b, m in ((60, 400, 1.), (400, 1600, .95), (1600, dark, .75), (dark, 11000, .42)):
        x = q.normal(0, 1, (L, 2)); x = np.stack([flt(x[:, c], EQ().hp(a).lp(b)) for c in (0, 1)], 1); tail += x * np.exp(-6.9 * t / (t60 * m))[:, None] * (.7 if a < 100 else 1 if b <= dark else .4)
    tail *= (np.clip((t - .006) / .02, 0, 1))[:, None]; e = np.sqrt((h ** 2).sum()); h = h / e + late * tail / np.sqrt((tail ** 2).sum()); return h / np.sqrt((h ** 2).sum() / 2)
def bed(x=0., d=1.7): return room_ir(src=(x, d))                                                             # the bedroom
def hall(x=0., d=3., t=1.3, dark=3400): return room_ir((9., 14., 4.5), t, dark, (x, d), 1.6, 8)              # a stairwell with nice manners
def garage(x=0., d=2.): return room_ir((6.5, 5.5, 3.), .55, 5200, (x, d), 1.1, 6)
def tiles(x=0., d=6., t=2.1): return room_ir((4., 38., 3.4), t, 2600, (x, d), 2.4, 9)                        # the school corridor

def kweight(x):
    q = rfftfreq(len(x), 1 / SR); p = 1j * q; hs = (1 + 1.585 * (p / 1500) ** 2 + 1.75 * p / 1500) / (1 + (p / 1500) ** 2 + 1.41 * p / 1500); hp_ = (p / 38) ** 2 / ((p / 38) ** 2 + 2 * p / 38 + 1); return irfft(rfft(x, axis=0) * (hs * hp_)[:, None], len(x), axis=0)
def lufs(x):
    """integrated loudness as in BS.1770 (gated)"""
    x = x if x.ndim == 2 else np.stack([x, x], 1); y = (kweight(x) ** 2).sum(1); c = np.concatenate([[0], np.cumsum(y)]); w = int(.4 * SR); i = np.arange(0, max(1, len(y) - w), int(.1 * SR)); p = (c[np.minimum(i + w, len(y))] - c[i]) / w + 1e-12; p = p[p > 10 ** ((-70 + .691) / 10)]
    if not len(p): return -99.
    p = p[p > p.mean() * .1]; return -.691 + 10 * np.log10(p.mean())

@njit(cache=True)
def _follow(e, a, r):
    y = 0.; o = np.empty_like(e)
    for _ in range(2):                                                                                       # twice round, so the loop has no beginning
        for n in range(len(e)): y += (e[n] - y) * (a if e[n] > y else r); o[n] = y
    return o
def squeeze(x, over=-16., ratio=2.2, att=.012, rel=.16, knee=6.):
    """a slow, soft compressor on the loudness of both sides"""
    e = np.sqrt(_follow((x ** 2).mean(1) if x.ndim == 2 else x ** 2, 1 - np.exp(-1 / (SR * att)), 1 - np.exp(-1 / (SR * rel))) + 1e-12); l = 20 * np.log10(e) - over; g = np.where(l > knee / 2, l, np.where(l < -knee / 2, 0, (l + knee / 2) ** 2 / (2 * knee))) * (1 / ratio - 1); return x * (db(g)[:, None] if x.ndim == 2 else db(g))
def upsample(x, k): n = len(x); return irfft(np.concatenate([rfft(x, axis=0), np.zeros((n * k // 2 + 1 - (n // 2 + 1),) + x.shape[1:])]) * k, n * k, axis=0)
def downsample(x, k): n = len(x) // k; return irfft(rfft(x, axis=0)[:n // 2 + 1] / k, n, axis=0)
def limit(x, ceil):
    """looks 4 ms ahead; measures between the samples too"""
    p = np.abs(upsample(x, 4)).reshape(len(x), 4, -1).max((1, 2)); w = int(SR * .004) | 1; g = np.minimum(1, ceil / maximum_filter1d(p, 2 * w + 1, mode='wrap')); g = uniform_filter1d(uniform_filter1d(g, w, mode='wrap'), w, mode='wrap'); return x * g[:, None]
def amp(x, drive=10., bias=.12, tone=4300, mid=4.):
    """guitar amplifier and speaker: tightened lows, a pushed middle, two soft clippings at four times the rate, then the paper cone"""
    n = len(x); y = EQ().hp(110).peak(750, mid, .8).lp(5200)(x); y = upsample(y / (np.sqrt((y[np.abs(y) > 1e-4] ** 2).mean()) + 1e-9) * .25, 4); y = np.tanh(drive * y + bias) - np.tanh(bias); y = np.tanh(1.4 * y) ; y = downsample(y, 4)
    return EQ().hp(85).peak(115, 3, 1.2).peak(420, -3, .9).peak(2300, 3.5, 1.1).lp(tone, 4).lp(tone * 1.25, 2)(y)


# ================================================================ a session: buses, a common pulse that breathes, a mix and a tape
class Song:
    def __init__(s, bpm, beats, loop=True, swing=(.5, 0.), breathe=.014, name=''):
        s.bt = 60 / bpm; s.beats = beats; s.T = beats * s.bt; s.loop = loop; s.n = 2 * int(round(s.T * SR / 2)); s.T = s.n / SR; s.bt = s.T / beats; s.b = {}; s.mixb = np.zeros((s.n, 2)); s.swing = swing; q = np.random.default_rng(len(name) + beats); s.wob = [(k, a, p) for k, a, p in zip((2, 3, 5, 8, 13), q.normal(0, breathe, 5) / np.array([1, 1, 1.3, 1.8, 2.6]), q.uniform(0, 6.28, 5))]; s.chords = []; s.mel = []; s.name = name
    def time(s, b):
        """seconds of a beat: swung, and leaning forward and back like people do; the whole band leans together"""
        u, a = s.swing; q = b / (2 * u); i = np.floor(q + 1e-9); f = q - i; h = .5 + a / 2; f = f * h / .5 if f < .5 else h + (f - .5) * (1 - h) / .5; t = (i + f) * 2 * u * s.bt; return t + sum(a * (np.sin(2 * np.pi * k * t / s.T + p) - np.sin(p)) for k, a, p in s.wob)
    def put(s, bus, t, x, g=1., pan=0.):
        B = s.b.setdefault(bus, np.zeros((s.n, 2))); x = x if x.ndim == 2 else np.stack([x * np.sqrt(.5 - .5 * np.clip(pan, -1, 1)), x * np.sqrt(.5 + .5 * np.clip(pan, -1, 1))], 1) * 1.414; i = int(round(t * SR))
        if s.loop:
            i %= s.n
            while len(x): m = min(len(x), s.n - i); B[i:i + m] += x[:m] * g; x = x[m:]; i = 0
        else:
            if i < 0: x = x[-i:]; i = 0
            m = min(len(x), s.n - i)
            if m > 0: B[i:i + m] += x[:m] * g
    def hit(s, bus, b, x, g=1., pan=0., jit=.006, lag=0.): s.put(bus, s.time(b) + R.normal(0, jit) + lag, x, g * R.uniform(.88, 1.08), pan)
    def tune(s, notes, start, chords, capo=0, bar=4):
        """remembers melody and chords for the theory check"""
        b = start
        for q in notes: s.mel.append((b, q[0], q[1])) if q[0] is not None else None; b += q[1]
        for c in chords: s.chords.append((c[0], c[1], c[2], capo))
    def mix(s, bus, loud, room=None, wet=-12., eq=None, width=1., pan=0., comp=None):
        """loud: how loud this player sits in the mix (LUFS of its own track), wet: room against direct sound in dB"""
        x = s.b[bus]; x = eq(x) if isinstance(eq, EQ) else np.stack([eq[c](x[:, c]) for c in (0, 1)], 1) if eq else x; x = squeeze(x * db(-16 - lufs(x)), *comp) if comp else x
        if width != 1: m = x.mean(1, keepdims=True); x = m + (x - m) * width
        if pan: x = x * np.array([np.sqrt(1 - pan), np.sqrt(1 + pan)])
        x = x * db(loud - lufs(x))
        if room is not None: m = (x * .5).sum(1); n = s.n; K = rfft(m)[:, None] * rfft(np.concatenate([room, np.zeros((n - len(room), 2))]) if len(room) < n else room[:n], axis=0); w = irfft(K, n, axis=0); x = x + w * db(wet)
        s.mixb += x; return x
    def ride(s, pts):
        """a hand on the fader: (beat, dB)"""
        s.mixb *= db(np.interp(np.arange(s.n) / SR, [s.time(b) for b, _ in pts], [g for _, g in pts]))[:, None]
    def tape(s, x, wow=.00032, hiss=-58., sat=1., top=12500):
        """a four-track cassette: slow and fast speed errors that meet at the loop point, soft iron, a rounded top, a little hiss"""
        n = s.n; t = np.arange(n) / SR; per = lambda f: max(1, round(f * s.T)) / s.T
        d = wow * (np.sin(2 * np.pi * per(.55) * t) + .5 * np.sin(2 * np.pi * per(.83) * t + 2)) + wow * .05 * np.sin(2 * np.pi * per(6.7) * t + 1) + wow * .025 * np.sin(2 * np.pi * per(9.4) * t); u = np.arange(n) + d * SR * (1 if s.loop else np.clip(t, 0, 1)); i = np.floor(u).astype(int); f = (u - i)[:, None]; g = lambda k: x[(i + k) % n]
        a, b, c, e = g(-1), g(0), g(1), g(2); x = b + .5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - e + f * (3 * (b - c) + e - a))); r = db(-15.5 - lufs(x)) * sat; y = upsample(x * r, 2); y = np.tanh(y + .04) - np.tanh(.04); x = downsample(y, 2) / r
        h = noise(2 * n).reshape(n, 2); h = EQ().hp(400).high(2500, 5).lp(9000)(h); return EQ().hp(38).low(90, 1.).lp(top)(x) + h * db(hiss) / np.sqrt((h ** 2).mean()) * np.sqrt((x ** 2).mean()) / db(-19)
    def out(s, loud=-16.5, peak=-2.2, glue=(-15., 1.8, .02, .22), tape=True, eq=None, q=.27, **k):
        if THEORY: return s.theory()
        x = s.mixb; x = x * db(-16 - lufs(x)); x = squeeze(x, *glue) if glue else x; x = eq(x) if eq else x; x = s.tape(x, **k) if tape else x
        y0 = x
        for _ in range(4):                                                                                       # the codec adds a little height: listen to the file, lower the ceiling if needed
            x = y0
            for _ in range(3): x = limit(x * db(loud - lufs(x)), db(peak))
            if not s.loop: x[:220] *= np.linspace(0, 1, 220)[:, None]; m = int(SR * 1.2); x[-m:] *= (np.cos(np.linspace(0, np.pi / 2, m)) ** 2)[:, None]
            save(s.name, x, q); z = sf.read(OUT + s.name + '.ogg')[0]; tp = 20 * np.log10(np.abs(upsample(z[:len(z) // 2 * 2], 4)).max())
            if tp < -1.75: break
            peak -= tp + 1.9
    def theory(s):
        N = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'G#', 'A', 'Bb', 'B']; bad = 0; row = []
        for b, m, d in sorted(s.mel):
            c = [c for c in s.chords if c[0] <= b + 1e-6 < c[0] + c[1]]
            if not c: continue
            t = tones(c[0][2], c[0][3]) | {(root(q) + c[0][3]) % 12 for q in (c[0][2], c[0][2].split('/')[0])}; ok = m % 12 in t; strong = b % 2 < .01 or d >= 1.; bad += strong and not ok; row.append(f"{b:g}:{N[m % 12]}{m // 12 - 1}/{c[0][2]}{'' if ok else ' (passing)' if not strong else ' <<<'}")
        print(f'== {s.name}: {len(row)} notes, {bad} strong or long notes outside the chord\n   ' + '  '.join(row))

def save(name, x, q=.42):
    os.makedirs(OUT, exist_ok=True); x = np.asarray(x, np.float32); f = sf.SoundFile(OUT + name + '.ogg', 'w', SR, 1 if x.ndim == 1 else x.shape[1], format='OGG', subtype='VORBIS', compression_level=1 - q)
    for i in range(0, len(x), 8192): f.write(x[i:i + 8192])
    f.close(); print(f'{name:12s} {len(x) / SR:6.2f} s  {lufs(np.asarray(x, float)):6.1f} LUFS  peak {20 * np.log10(np.abs(x).max() + 1e-9):5.1f}  {os.path.getsize(OUT + name + ".ogg") // 1024} kB', flush=True)


# ================================================================ the leitmotif: B A G D' | C B A | G A B E' | D' C G ...
TUNE = [(71, 1.5), (69, .5), (67, 1), (74, 1), (72, .5), (71, .5), (69, 2), (None, 1), (67, 1.5), (69, .5), (71, 1), (76, 1), (74, .5), (72, .5), (67, 2), (None, 1),
        (71, 1.5), (69, .5), (67, 1), (79, 1), (76, 1.5), (74, .5), (75, 1), (72, 1), (71, 1), (72, .5), (71, .5), (69, 1.5), (71, .5), (67, 3), (None, 1)]
TUNE_G = [('G', 4), ('D7/F#', 4), ('Em7', 4), ('Cadd9', 4), ('G/B', 4), ('C', 2), ('Cm', 2), ('G/D', 2), ('D7', 2), ('G', 4)]
TUNE_C = [('C', 4), ('G7/B', 4), ('Am7', 4), ('Fadd9', 4), ('C/E', 4), ('F', 2), ('Fm', 2), ('C/G', 2), ('G7', 2), ('C', 4)]
BRIDGE = [(76, 1.5), (74, .5), (72, 1), (76, 1), (74, .5), (76, .5), (78, 2), (None, 1), (78, 1.5), (76, .5), (74, 1), (78, 1), (76, .5), (78, .5), (79, 2), (None, 1),
          (79, 1.5), (78, .5), (76, 1), (72, 1), (74, 2), (71, 1), (74, 1), (72, 1.5), (71, .5), (69, 1), (72, 1), (74, 3), (None, 1)]
BELOW = [(72, 1.5), (71, .5), (69, 1), (72, 1), (69, .5), (72, .5), (74, 2), (None, 1), (74, 1.5), (72, .5), (71, 1), (74, 1), (71, .5), (74, .5), (71, 2), (None, 1),
         (76, 1.5), (74, .5), (72, 1), (67, 1), (71, 2), (67, 1), (71, 1), (69, 1.5), (67, .5), (64, 1), (69, 1), (67, 2), (66, 1), (None, 1)]          # a second voice under the bridge
BRIDGE_G = [('Am7', 4), ('D', 4), ('Bm7', 4), ('Em7', 4), ('C', 4), ('G/B', 4), ('Am7', 4), ('Dsus4', 2), ('D', 2)]
BRIDGE_C = [('Dm7', 4), ('G', 4), ('Em7', 4), ('Am7', 4), ('F', 4), ('C/E', 4), ('Dm7', 4), ('Gsus4', 2), ('G', 2)]
def up(notes, k, v=1.): return [(None if q[0] is None else q[0] + k, q[1]) + ((q[2] * v if len(q) > 2 else v),) for q in notes]
def spans(prog, start=0):
    for c, n in prog: yield start, n, c; start += n
def chords(prog, start=0): return [(b, n, c) for b, n, c in spans(prog, start)]
def sung(notes, q=.12):
    """loudness of a phrase: the high and the long notes carry it"""
    p = [n[0] for n in notes if n[0] is not None]; a, b = min(p), max(p); return [(m[0], m[1], (m[2] if len(m) > 2 else 1.) * (1 if m[0] is None else .84 + q * (m[0] - a) / max(1, b - a) + .05 * min(m[1], 2))) for m in notes]
def graced(notes, key, k=0):
    """a quick step from below before a long note that is reached by a leap, the way a finger rolls onto a key; every k-th chance is left out"""
    out = []; c = 0; sc = {(key + z) % 12 for z in (0, 2, 4, 5, 7, 9, 11)}
    for q in notes:
        if out and q[0] is not None and out[-1][0] is not None and q[1] >= 1 and q[0] - out[-1][0] >= 3 and out[-1][1] > .4:
            c += 1
            if not k or c % k: g = next(z for z in (q[0] - 1, q[0] - 2) if z % 12 in sc); l = out[-1]; out[-1] = (l[0], l[1] - .13) + tuple(l[2:]); out.append((g, .13, .7))
        out.append(q)
    return out
PA = [(0, 'B', 1), (0, '1', .50), (.5, '3', .5), (1, 'b', .7), (1.5, '2', .6), (2, 'B', .84), (2.5, '3', .5), (3, 'b', .62), (3.5, '1', .56)]
PB = [(0, 'B', 1), (.5, '3', .5), (1, '2', .62), (1.5, '1', .6), (2, 'b', .8), (2.5, '3', .5), (3, '1', .62), (3.5, '2', .5)]
PC_ = [(0, 'B', 1), (.5, '3', .5), (1, 'b', .66), (1.5, '1', .62), (2, 'B', .84), (2.25, '3', .36), (2.5, '2', .55), (3, 'b', .62), (3.25, '3', .36), (3.5, '1', .56)]
PH = [(0, 'B', 1), (.5, '3', .5), (1, '2', .64), (1.5, '1', .56)]
def fingerpick(g, prog, start, v=.6, pats=(PA, PB, PA, PC_), **k):
    for j, (b, n, c) in enumerate(spans(prog, start)):
        g.pick(b, c, PH if n == 2 else pats[j % len(pats)], v, **k)
        if R.random() < .45: d = R.uniform(.05, .10); t = ax(d); f = np.linspace(1500, 2500, len(t)) * R.uniform(.85, 1.2); g.S.put(g.bus, g.S.time(b) - d - .01, fade((np.sin(2 * np.pi * np.cumsum(f) / SR) * .4 + 1.) * nband(len(t), 1300, 4200) * .035 * R.uniform(.5, 1.2), .02, .02))          # skin on a wound string
def low(name, top=43): r = root(name) + 24; return r + 12 if r < 28 else r if r <= top else r - 12
def other(name, r):
    """the note a bass leans on besides r: the fifth above or below it if the chord has one, else the root of the chord"""
    m = r + 7 if (r + 7) % 12 in tones(name) else r + (root(name.split('/')[0]) - r) % 12; return m if m <= 45 and m > r else m - 12 if m - 12 >= 28 else m
def bassline(g, prog, start, v=.7, style='half', cap=0):
    """fingers on a bass: the root, a fifth to lean on, a step towards the next chord"""
    q = list(spans(prog, start)); place = lambda m: next((3 - 0 - j, m - t) for j, t in enumerate((43, 38, 33, 28)) if m >= t)
    def pl(b, m, v, d, **k): i, f = place(m + cap); g.pluck(b, i, f, v, d, **k)
    for j, (b, n, c) in enumerate(q):
        r = low(c); nx = low(q[(j + 1) % len(q)][2]); f = other(c, r); step = nx + (1 if nx < r else -1) * (1 if abs(nx - r) > 1 else 0)
        if n == 2: pl(b, r, v, 1.4); pl(b + 1.5, r if j % 2 else f, v * .62, .42); continue
        if style == 'half': pl(b, r, v, 2.3); pl(b + 2.5, f, v * .68, .45); pl(b + 3, r, v * .78, .9)
        if style == 'song': pl(b, r, v, 1.4); pl(b + 1.5, r, v * .6, .4); pl(b + 2, f, v * .8, .9); pl(b + 3, r + 12 if r < 33 else r, v * .66, .45); pl(b + 3.5, step, v * .62, .45)
        if style == 'groove': pl(b, r, v, .7); pl(b + .75, r, v * .42, .18); pl(b + 1.5, r + 12 if r < 34 else f, v * .7, .35); pl(b + 2, r, v * .85, .5); pl(b + 2.75, f, v * .62, .22); pl(b + 3.25, r, v * .4, .15); pl(b + 3.5, step, v * .7, .4)
        if style == 'eights': [pl(b + .5 * i, r, v * (1 if i % 2 == 0 else .82), .46) for i in range(int(n * 2))]
BASS4 = [28, 33, 38, 43]
def kit(song, bus, bar, v=1., rock=False, **rows):
    """sixteen steps a bar, the figure is the loudness; k kick, s snare, b brush, x cross-stick, h hat, o open hat, r ride, c crash, S shaker, T tambourine"""
    P = dict(k=(lambda a: kick(a, rock), 0), s=(snare, .05), b=(brush, .10), x=(stick, -.15), h=(hat, -.38), o=(lambda a: hat(a, .8), -.38), r=(lambda a: cymbal(a, 1.6, True), .42), c=(lambda a: cymbal(a, 2.8), .35), S=(shaker, .5), T=(tamb, .45))
    for key, row in rows.items():
        f, p = P[key]
        for i, c in enumerate(row):
            if c.isdigit(): song.hit(bus, bar * 4 + i * 4 / len(row), f(int(c) / 9 * R.uniform(.9, 1.06)), v, p, .003 if rock else .006, .004 if key in 'sbx' else 0)
def warm(x, k=2.2): r = np.sqrt((x ** 2).mean()) * 6 + 1e-9; return np.tanh(x / r * k + .12) - np.tanh(.12)      # the little amplifier of the bass
STEEL2 = (STEELBODY(1), STEELBODY(1.035)); NYLON2 = (NYLONBODY(1), NYLONBODY(1.04)); BASSEQ = EQ().hp(38).peak(80, 2, .8).peak(720, 4, .8).lp(2400)
def seeded(name): global R; R = np.random.default_rng(2006 + sum(map(ord, name)))


def title():
    """G major, 88. A guitar alone, then a melodica sings the tune, then two of them and little bells"""
    seeded('title'); S = Song(88, 80, name='title'); g = Guitar(S, 'gtr', STEEL); n = Guitar(S, 'nyl', NYLON, tune=OPEN, pan=0); b = Guitar(S, 'bass', EBASS, tune=BASS4, spread=0)
    intro = [('G', 4), ('D7/F#', 4), ('Em7', 4), ('Cadd9', 4)]; prog = intro + TUNE_G + BRIDGE_G
    fingerpick(g, intro, 0, .62); fingerpick(g, TUNE_G, 16, .55); fingerpick(g, BRIDGE_G, 48, .62, (PC_, PA, PC_, PB))
    g.pluck(7, 4, 1, .4, .5, ham=(.25, 2)); g.pluck(15, 4, 1, .42, 1, ham=(.5, 2)); g.pluck(47, 5, 3, .4, 1)
    for bt, st, f, v in ((8, 5, 0, .5), (10, 4, 0, .46), (12, 4, 3, .5), (13.5, 4, 1, .4), (14, 3, 0, .5), (23, 3, 2, .42), (23.5, 4, 1, .4), (31, 4, 1, .42), (31.5, 5, 0, .4), (46, 4, 0, .4), (46.5, 4, 3, .42), (47, 5, 3, .44)): n.pluck(bt, st, f, v, 1.8)
    for bar, c in ((12, 'Am7'), (13, 'D'), (14, 'Bm7'), (15, 'Em7'), (16, 'C'), (17, 'G/B'), (18, 'Am7'), (19, 'D')): n.pick(bar * 4, c, [(.5, '2', .7), (1.5, '1', .8), (2.5, '2', .6), (3, '1', .7), (3.5, '3', .6)], .5, add=0)
    bassline(b, TUNE_G, 16, .62, 'half'); bassline(b, BRIDGE_G, 48, .7, 'song'); [q.done() for q in (g, n, b)]
    melodica(S, 'mel', graced(sung(TUNE), 7, 2), 16); melodica(S, 'mel', graced(sung(BRIDGE), 7, 3), 48); melodica(S, 'mel2', sung(up(BELOW, 0, .9)), 48, lag=.012); S.tune(TUNE + BRIDGE, 16, chords(prog)); S.tune(BELOW, 48, [])
    for bt, m, v in ((16, 83, .3), (24, 79, .3), (32, 83, .32), (44, 79, .3), (48, 88, .5), (52, 86, .45), (54, 90, .4), (56, 90, .5), (60, 88, .45), (62, 91, .4), (64, 91, .5), (68, 86, .5), (72, 84, .45), (76, 86, .5), (77, 86, .3), (78, 90, .35), (79, 81, .25)): S.hit('bell', bt, glock(m, v), 1, .3)
    for bar in range(12, 20): kit(S, 'kit', bar, .9, k='4.........3.....', b='....4.......5...' if bar < 19 else '....4.......4.33', S='3.2.3.2.3.2.3.23')
    for bar in range(8, 12): kit(S, 'kit', bar, .8, S='2...2...2...2.1.')
    S.mix('gtr', -18.5, bed(-.7, 1.2), -9, STEEL2, pan=-.28); S.mix('nyl', -25, bed(1., 1.6), -8, NYLON2, pan=.42); S.b['bass'] = warm(S.b['bass']); S.mix('bass', -21.5, bed(0, 1.5), -20, BASSEQ)
    S.mix('mel', -18.8, bed(.35, 1.5), -7.5, pan=.10); S.mix('mel2', -23.5, bed(-.5, 1.9), -7, pan=-.2); S.mix('bell', -29, bed(1., 2.), -5); S.mix('kit', -27, bed(0, 2.2), -8, EQ().hp(45).lp(9000)); S.out(-16.5, eq=EQ().peak(340, -1.5, .8).peak(2600, 2.5, .6))


def idle():
    """C major, 96, lazy sixteenths. The back row in the sun: a damped guitar, a bass, brushes, a whistle that half remembers the tune"""
    seeded('idle'); S = Song(96, 96, name='idle', swing=(.25, .20)); g = Guitar(S, 'gtr', STEEL, jit=.004); b = Guitar(S, 'bass', EBASS, tune=BASS4, spread=0); n = Guitar(S, 'nyl', NYLON)
    vamp = [('C6', 4), ('Am7', 4), ('Dm7', 4), ('G7', 4)]; sun = [('F', 4), ('Em7', 4), ('Dm7', 2), ('G7', 2), ('C6', 4), ('F', 4), ('E7', 4), ('Am7', 4), ('D7', 2), ('G7', 2)]; prog = vamp + TUNE_C + sun + vamp
    for b0, ln, c in spans(prog):
        for q, kd, v, u in ((0, 0, .72, 0), (.5, 2, .30, 0), (.75, 0, .40, 1), (1, 1, .62, 0), (1.5, 0, .50, 0), (1.75, 0, .38, 1), (2, 2, .3, 0), (2.5, 0, .55, 0), (2.75, 0, .36, 1), (3, 1, .62, 0), (3.5, 2, .28, 0), (3.75, 0, .42, 1)):
            if q < ln: g.strum(b0 + q, c, v * R.uniform(.9, 1.08), bool(u), 15 if u else 20, (.34 if q else .62) if kd == 0 else .12, (STEEL, DEAD, MUTE)[kd])
    bassline(b, prog, 0, .75, 'groove')
    lazy = [(None, .5), (69, .5), (72, 1), (69, 1), (72, 1), (71, 1.5), (67, .5), (64, 2), (None, .5), (65, .5), (69, 1), (71, 1.5), (67, .5), (67, 3), (None, 1), (None, .5), (69, .5), (72, 1), (77, 1), (76, .5), (72, .5), (76, 1), (74, .5), (71, .5), (68, 2), (69, 1.5), (71, .5), (72, 1), (76, 1), (74, 1), (72, .5), (69, .5), (71, 2)]
    t = 48
    for m, d in lazy:
        if m: st = 5 if m >= 69 else 4; n.pluck(t, st, m - OPEN[st], .72, d * .96, slide=(-2, .06) if d >= 1.5 else None, vib=.10 if d >= 1.5 else 0)
        t += d
    [q.done() for q in (g, b, n)]; T = up(TUNE, 17); S.tune(TUNE and up(TUNE, 5), 16, chords(prog)); S.tune(lazy, 48, [])
    whistle(S, 'whis', sung(T[:7]), 16); whistle(S, 'whis', sung(T[16:]), 32); whistle(S, 'whis', [(91, 1.5), (88, .5), (84, 2), (None, 4), (86, .5), (88, .5), (86, 1), (81, 1), (None, 1), (83, .5), (86, .5), (83, 2)], 80); S.tune([(91, 1.5), (88, .5), (84, 2), (None, 4), (86, .5), (88, .5), (86, 1), (81, 1), (None, 1), (83, .5), (86, .5), (83, 2)], 80, [])
    for (m, d, _), q in zip(T[8:15], np.cumsum([0] + [d[1] for d in T[8:15]])): m and S.hit('bell', 24 + q, glock(m, .6), 1, .35)
    for q, m in ((6, 88), (6.75, 91), (14, 86), (14.5, 83), (55, 79), (62.5, 84), (63, 88), (71, 80), (79, 86), (79.5, 83)): S.hit('bell', q, glock(m, .45), 1, .35)
    for bar in range(24): kit(S, 'kit', bar, 1., k='6.....3..4......' if bar % 2 else '6.........4..3..', b='....6.......6...' if bar % 4 < 3 else '....6..2....6.33', h='3.4.3.4.3.4.3.4.' if bar >= 4 else '..3...3...3...3.'); bar >= 12 and [S.hit('clap', bar * 4 + q, claps(.6), 1, 0, .009) for q in ((1, 3) if bar % 4 < 3 else (1, 2.5, 3))]
    S.mix('gtr', -19.5, bed(-.8, 1.3), -9, STEEL2, pan=-.35, comp=(-17, 2.2, .01, .12)); S.b['bass'] = warm(S.b['bass']); S.mix('bass', -20.5, bed(0, 1.5), -20, BASSEQ); S.mix('nyl', -21, bed(.8, 1.4), -8, NYLON2, pan=.3); S.mix('whis', -22, bed(.4, 2.2), -4, EQ().hp(400).lp(7000), pan=.15); S.mix('bell', -28.5, bed(1., 2.), -5)
    S.mix('kit', -23, bed(.2, 2.), -7, EQ().hp(42).lp(9500)); S.mix('clap', -27, bed(-.3, 2.3), -2, EQ().hp(300).lp(7500)); S.out(-16.5)


def work():
    """E minor, 110. Three heads over a glass: plucked strings on tiptoe, an upright bass, a clock; the tune turned to its dark side"""
    seeded('work'); S = Song(110, 96, name='work', breathe=.007); g = Guitar(S, 'piz', PIZZ, jit=.004); l = Guitar(S, 'lead', NYLON); b = Guitar(S, 'bass', UBASS, tune=BASS4, spread=0)
    A = [('Em', 4), ('B7/D#', 4), ('G/D', 4), ('A7/C#', 4), ('Cmaj7', 4), ('Am6', 4), ('B7', 4), ('Em', 4)]; B = [('Am6', 4), ('Em', 4), ('F#7', 4), ('B7', 4), ('Am6', 4), ('Em', 4), ('F#7', 2), ('B7', 2), ('Em', 4)]; prog = [('Em', 4), ('Em', 4), ('Am6', 4), ('B7', 4)] + A + B + [('Am6', 4), ('Am6', 4), ('F#7', 4), ('B7', 4)]
    dark = [(67, 1.5), (66, .5), (64, 1), (71, 1), (69, .5), (67, .5), (66, 2), (None, 1), (67, 1.5), (69, .5), (71, 1), (74, 1), (73, .5), (71, .5), (69, 2), (None, 1), (67, 1.5), (66, .5), (64, 1), (76, 1), (72, 1.5), (71, .5), (69, 1), (66, 1), (66, 1), (67, .5), (66, .5), (63, 1.5), (66, .5), (64, 2), (None, 2)]
    odd = [(76, .5), (None, .5), (76, .5), (75, .5), (76, 1), (72, 1), (71, .5), (None, .5), (71, .5), (69, .5), (71, 1), (67, 1), (73, .5), (None, .5), (73, .5), (71, .5), (70, 1), (66, 1), (71, 2), (None, 2), (76, .5), (None, .5), (76, .5), (75, .5), (76, 1), (78, 1), (79, .5), (None, .5), (79, .5), (78, .5), (76, 1), (71, 1), (70, 1), (73, 1), (75, 1), (71, 1), (76, 2), (None, 2)]
    for j, (q, ln, c) in enumerate(spans(prog)): g.pick(q, c, [(0, 'B', .9), (.5, '2', .55), (1, '3', .62), (1.5, '1', .5), (2, 'b', .75), (2.5, '2', .52), (2.75, '3', .36), (3, '1', .6), (3.5, '3', .5)][:4 if ln == 2 else 9], .7)
    for notes, at in ((dark, 16),):
        t = at
        for m, d in notes: st = 5 if m and m >= 69 else 4 if m and m >= 63 else 3; m and l.pluck(t, st, m - OPEN[st], .75, d * .9, vib=.07 if d > 1.4 else 0); t += d
    t = 48
    for m, d in odd: m and S.hit('bell', t, glock(m + 12, .62), 1, .2, .005); m and t >= 64 and l.pluck(t, 5 if m >= 69 else 4, m - OPEN[5 if m >= 69 else 4], .5, d * .8); t += d
    for q, m in ((6, 88), (6.5, 87), (7, 88), (14, 87), (14.5, 90), (22.5, 90), (23, 87), (30.5, 88), (31, 85), (46, 91), (46.5, 90), (47, 88), (80, 84), (81.5, 81), (84, 78), (85.5, 81), (88, 82), (89, 85), (90, 88), (92, 87), (93, 83), (94, 81), (95, 78)): S.hit('bell', q, glock(m, .5), 1, .3)
    q = list(spans(prog))
    for j, (t, ln, c) in enumerate(q):
        r = low(c); nx = low(q[(j + 1) % len(q)][2]); P = lambda b_, m, v, d: (lambda i: b.pluck(b_, i, m - BASS4[i], v, d))(max(i for i in range(4) if BASS4[i] <= m)); P(t, r, .85, .7)
        if ln == 4: P(t + 2, other(c, r), .7, .6); P(t + 3, r + 12 if r < 33 else r, .5, .3); P(t + 3.5, nx + (1 if nx < r or nx == 28 else -1), .6, .4)
        else: P(t + 1, other(c, r), .6, .5)
    clarinet(S, 'clar', [(52, 1, .8), (None, 1), (52, .5), (51, .5), (52, 1), (45, 1), (None, 1), (45, .5), (48, .5), (54, 1), (54, 1), (None, 1), (52, .5), (49, .5), (46, 1), (47, 1), (None, 1), (51, .5), (54, .5), (57, 1)], 80 - 4, short=.55); [w.done() for w in (g, l, b)]; S.tune(dark + odd, 16, chords(prog))
    for i in range(96): S.hit('clock', i, tock(.5, i % 2 == 0), 1, -.3 if i % 2 else .3, .002)
    for bar in range(24):
        kit(S, 'kit', bar, .8, S='2.122.122.122.12' if bar >= 4 else '................', k='5.......4.......' if bar >= 4 else '5...............', b='............3...' if bar % 2 else '................')
        if bar % 4 == 3: [S.hit('clock', bar * 4 + 2 + i * .5, wood(f, .5), .9, .2) for i, f in enumerate((620, 780, 620, 930))]
    S.mix('piz', -20.5, bed(-.8, 1.2), -9, NYLON2, pan=-.35); S.mix('lead', -20, bed(.5, 1.3), -8, NYLON2, pan=.2); S.mix('bass', -20.5, bed(0, 1.4), -16, (UPRIGHT(1), UPRIGHT(1.02))); S.mix('bell', -25.5, bed(.8, 1.9), -5); S.mix('clar', -25, bed(.2, 1.9), -7, pan=.1); S.mix('clock', -29.5, bed(0, 2.2), -4, EQ().lp(6500)); S.mix('kit', -28, bed(0, 2.), -7, EQ().hp(45).lp(9000)); S.out(-16.5)


HARMO = Kind(4.5, .25, .9, 3000, 1.15, .31, -.20, 1, .05)
def tense():
    """E minor, 82, much air. Straws are drawn: bell-like string harmonics, a heart in the bass, brushes that circle, and a wink"""
    seeded('tense'); S = Song(82, 48, name='tense', breathe=.010); h = Guitar(S, 'harm', HARMO, spread=.5, jit=.008); p = Guitar(S, 'piz', PIZZ); b = Guitar(S, 'bass', Kind(.6, .5, .08, 700, 1.2, .2, -.2, 1, .03, .05), tune=BASS4, spread=0)
    prog = [('Em', 4), ('Em', 4), ('Fmaj7', 4), ('Em', 4), ('Am6', 4), ('Em', 4), ('F#7', 4), ('B7', 4), ('Em', 4), ('Am6', 4), ('F', 4), ('B7', 4)]
    bells = [((0, 71), (1.5, 76), (3, 79)), ((0, 76), (2, 71)), ((0, 72), (1.5, 76), (3, 81)), ((0, 76), (2.5, 71)), ((0, 72), (1.5, 78), (3, 76)), ((0, 79), (2, 76)), ((0, 73), (1.5, 76), (3, 78)), ((0, 75), (2, 71)), ((0, 71), (1.5, 76), (3, 83)), ((0, 81), (1.5, 78), (3, 76)), ((0, 77), (1.5, 72), (3, 69)), ((0, 75), )]
    for i, (row, c) in enumerate(zip(bells, prog)):
        for j, (q, m) in enumerate(row): h.pluck(i * 4 + q, (i + j * 2) % 6, m - OPEN[(i + j * 2) % 6], .62, 3.4); S.mel.append((i * 4 + q, m, 1))
        r = low(c[0]); r = r + 12 if r < 30 else r; k = lambda m: max(z for z in range(4) if BASS4[z] <= m)
        for q, v in ((0, .9), (.5, .5), (2, .8), (2.5, .45)) if i % 4 != 3 else ((0, .9), (.5, .5), (1.5, .6)): b.pluck(i * 4 + q, k(r), r - BASS4[k(r)], v, .4)
    for q, m, v in ((14, 64, .5), (14.5, 63, .5), (15, 64, .6), (30, 59, .5), (30.5, 63, .5), (31, 66, .65), (45, 71, .55), (45.5, 70, .5), (46, 69, .5), (46.5, 66, .55), (47, 63, .7), (6.5, 67, .4), (7, 66, .4), (22.5, 64, .4), (23, 67, .45), (38, 66, .4), (38.5, 69, .45)): st = max(z for z in range(6) if OPEN[z] <= m); p.pluck(q, st, m - OPEN[st], v, .5)
    p.pluck(47.5, 3, 11, .6, .5, NYLON, slide=(-7, .22)); [q.done() for q in (h, p, b)]; S.chords = [(q, n, c, 0) for q, n, c in spans(prog)]
    clarinet(S, 'clar', [(40, 3.4, .7), (None, 4.6), (41, 3.4, .75), (None, 4.6), (45, 3.4, .75), (None, 4.6), (42, 3.4, .8), (None, 4.6), (40, 3.4, .7), (None, 4.6), (41, 3.4, .8), (None, 4.6)], 0, att=.35, rel=.25)
    for i in range(24): S.hit('kit', i * 2, swirl(S.bt * 1.8, .55), 1, .35 if i % 2 else -.35, .01)
    for i in range(12): S.hit('kit', i * 4 + 1, brush(.35), 1, .1); S.hit('kit', i * 4 + 3, brush(.45), 1, .1); i % 4 == 3 and [S.hit('kit', i * 4 + 2 + z, stick(.4 + .1 * z), .8, -.2) for z in (0, .33, .67)]
    for i in range(48): S.hit('clock', i, tock(.35, i % 2 == 0), 1, .5, .002)
    S.mix('harm', -19.5, bed(0, 2.2), -3, (STEELBODY(1), STEELBODY(1.04))); S.mix('piz', -23, bed(-.8, 1.4), -6, NYLON2, pan=-.3); S.mix('bass', -20.5, bed(0, 1.4), -14, (UPRIGHT(1), UPRIGHT(1.02))); S.mix('clar', -27, bed(.6, 2.), -5, pan=.25); S.mix('kit', -26.5, bed(0, 1.8), -7, EQ().hp(200).lp(8000)); S.mix('clock', -36, bed(.8, 2.4), -2); S.out(-17.5)


def sneak():
    """A minor, 104, swung. Somebody you cannot see walks past on tiptoe: a low reed, fingers, and a melodica that answers"""
    seeded('sneak'); S = Song(104, 96, name='sneak', swing=(.5, .24), breathe=.008); b = Guitar(S, 'bass', UBASS, tune=BASS4, spread=0); g = Guitar(S, 'piz', PIZZ, jit=.005)
    A = [('Am', 4), ('Am', 4), ('Dm', 4), ('Am', 4), ('F7', 4), ('E7', 4), ('Am', 4), ('E7', 4)]; B = [('Dm', 4), ('Am', 4), ('B7', 4), ('E7', 4), ('Dm', 4), ('Am', 4), ('F7', 2), ('E7', 2), ('Am', 4)]
    walk = [(45, 1), (48, 1), (52, 1), (51, .5), (50, .5), (48, 1), (47, 1), (45, 1), (None, 1), (50, 1), (53, 1), (57, 1), (56, .5), (55, .5), (52, 1), (48, 1), (45, 1), (None, 1), (41, 1), (45, 1), (48, 1), (51, 1), (52, 1), (50, 1), (47, 1), (44, 1), (45, 1), (52, 1), (45, 1), (None, 1), (40, 1), (44, 1), (47, 1), (50, .5), (47, .5)]
    walkb = [(50, 1), (None, 1), (53, .5), (52, .5), (50, 1), (45, 1), (None, 1), (48, .5), (47, .5), (45, 1), (47, 1), (None, 1), (51, .5), (54, .5), (57, 1), (52, 1), (50, 1), (47, 1), (44, 1), (50, 1), (None, 1), (53, .5), (52, .5), (50, 1), (45, 1), (None, 1), (48, .5), (52, .5), (57, 1), (53, 1), (48, 1), (52, 1), (44, 1), (45, 1), (None, 3)]
    answer = [(72, 1.5), (71, .5), (69, 1), (76, 1), (76, .5), (74, .5), (72, 2), (None, 1), (74, 1.5), (72, .5), (69, 1), (77, 1), (76, .5), (74, .5), (69, 2), (None, 1), (69, 1.5), (67, .5), (65, 1), (75, 1), (74, 1), (72, .5), (71, .5), (68, 2), (69, 1), (71, .5), (72, .5), (76, 1), (72, 1), (71, 3), (None, 1)]
    call = [(None, 1), (69, .5), (74, .5), (77, 2), (None, 1), (69, .5), (72, .5), (76, 2), (None, 1), (66, .5), (71, .5), (75, 2), (None, 1), (68, .5), (71, .5), (74, 2), (None, 1), (69, .5), (74, .5), (77, 2), (None, 1), (69, .5), (72, .5), (76, 2), (75, 1), (72, 1), (71, 1), (68, 1), (69, 2), (None, 2)]
    prog = A + A + B; clarinet(S, 'clar', [(m, d, .9 if m and m < 48 else 1.) for m, d in walk + walk + walkb], 0, short=.52)
    t = 0
    for m, d in walk + walk + walkb: m and (lambda i: b.pluck(t, i, m - BASS4[i], .7, d * .7))(max(i for i in range(4) if BASS4[i] <= m)); t += d
    for q, ln, c in spans(prog): [g.strum(q + z, c, v, up=z % 1 > 0, ms=12, dur=.3, strings=(2, 3, 4, 5)) for z, v in ((1, .4), (1.5, .25), (3, .42)) if z < ln]
    t = 64
    for m, d in call: m and g.pluck(t, 5 if m >= 69 else 4, m - OPEN[5 if m >= 69 else 4], .8, d * .9, NYLON, vib=.09 if d >= 2 else 0); t += d
    [w.done() for w in (b, g)]; tips = [(None, 6), (76, .5), (75, .5), (76, .5), (None, .5), (None, 6), (72, .5), (71, .5), (69, .5), (None, .5), (None, 6), (74, .5), (71, .5), (68, .5), (None, 5.5), (76, .5), (77, .5), (76, .5), (74, .5)]
    melodica(S, 'mel', [(m, d, .8) for m, d in tips], 0, short=.6, vib=0); melodica(S, 'mel', sung(answer), 32, short=.93); melodica(S, 'mel', [(None, 6), (77, .5), (76, .5), (74, .5), (None, 5.5), (76, .5), (None, .5), (72, .5), (None, 5), (75, .5), (77, .5), (78, .5), (None, 5.5), (80, .5), (77, .5), (74, .5)], 64, short=.6, vib=0); S.tune(answer + call, 32, chords(prog))
    for bar in range(24): [S.hit('snap', bar * 4 + q, snap(.7), 1, p, .006) for q, p in ((1, -.25), (3, .25))]; kit(S, 'kit', bar, .8, h='....3..2....3..2', k='4...............' if bar % 2 else '4.......3.......', b='...........2....' if bar % 4 != 3 else '..........2.3.4.')
    for q in (95, 95.5): S.hit('kit', q, wood(700 + 240 * (q - 95) * 2, .5), .9, .2)
    S.mix('clar', -18.5, bed(-.4, 1.4), -8, pan=-.12); S.mix('bass', -22, bed(0, 1.4), -16, (UPRIGHT(1), UPRIGHT(1.02))); S.mix('piz', -23, bed(-.9, 1.5), -7, NYLON2, pan=-.35); S.mix('mel', -20.5, bed(.8, 1.8), -5.5, pan=.28); S.mix('snap', -26, bed(.2, 2.1), -3, EQ().hp(350).lp(8000)); S.mix('kit', -28, bed(0, 2.), -6, EQ().hp(45).lp(9000)); S.out(-16.8)


def evening():
    """D major (C shapes, second fret), 84. From Karakoy up to Taksim: two guitars, then the whole tune, then the drums, then everybody"""
    seeded('evening'); S = Song(84, 128, name='evening', breathe=.018); g = Guitar(S, 'gtr', STEEL, capo=2); a = Guitar(S, 'str', STEEL, capo=2, jit=.006); n = Guitar(S, 'nyl', NYLON, capo=2); b = Guitar(S, 'bass', EBASS, tune=BASS4, spread=0)
    intro = [('C', 4), ('Am7', 4), ('Fadd9', 4), ('Gsus4', 2), ('G', 2)]; tail = [('C', 4), ('Am7', 4), ('F', 2), ('Fm', 2), ('Gsus4', 2), ('G7', 2)]; prog = intro + TUNE_C + BRIDGE_C + TUNE_C + tail
    fingerpick(g, intro, 0, .62); fingerpick(g, TUNE_C, 16, .56, (PA, PB, PC_, PB)); fingerpick(g, BRIDGE_C, 48, .62, (PC_, PA)); fingerpick(g, TUNE_C, 80, .64, (PC_, PC_, PA, PC_)); fingerpick(g, tail, 112, .58)
    # the second guitar answers high up, in the holes the tune leaves
    for t, st, f, v, d in ((4, 5, 0, .5, 1), (5, 5, 3, .5, 1.5), (6.5, 4, 1, .42, 1), (8, 5, 1, .5, 1.5), (9.5, 5, 0, .4, .5), (10, 4, 1, .46, 1.5), (12, 4, 3, .5, 1.5), (13.5, 4, 1, .4, .5), (14, 4, 0, .5, 1.8), (23, 4, 3, .44, .5), (23.5, 5, 1, .42, 1), (31, 4, 1, .44, .5), (31.5, 5, 0, .44, 1), (46, 4, 1, .44, .5), (46.5, 5, 0, .46, .5), (47, 5, 3, .5, 1), (55, 5, 3, .46, .5), (55.5, 5, 7, .46, 1), (63, 5, 5, .46, .5), (63.5, 5, 8, .5, 1), (79, 5, 7, .5, .5), (79.5, 5, 5, .46, .5),
                          (87, 5, 5, .5, .5), (87.5, 5, 7, .5, 1), (95, 5, 5, .5, .5), (95.5, 5, 8, .5, 1), (110, 5, 3, .5, .5), (110.5, 5, 5, .5, .5), (111, 5, 8, .55, 1.5), (116, 5, 0, .5, 1), (117, 5, 3, .48, 1.5), (120, 5, 5, .5, 1), (121, 5, 1, .46, 1), (122, 5, 4, .5, 1), (123, 5, 1, .44, 1), (124, 4, 3, .5, 1.5), (126, 4, 0, .46, 1.8)): n.pluck(t, st, f, v, d, vib=.06 if d >= 1.5 else 0)
    for bar, c in enumerate(['Dm7', 'G', 'Em7', 'Am7', 'F', 'C/E', 'Dm7', 'Gsus4']): n.pick(48 + bar * 4, c, [(.5, '2', .7), (1, '1', .7), (1.5, '2', .55), (2.5, '1', .7), (3.5, '3', .6)], .46)
    for q, ln, c in spans(TUNE_C, 80):                                                                          # strummed, only when everybody is there
        for z, v, u in ((0, .62, 0), (1, .46, 0), (1.5, .34, 1), (2, .40, 0), (2.5, .36, 1), (3, .50, 0), (3.5, .36, 1)):
            if z < ln: a.strum(q + z, c, v, bool(u), 26 if not u else 16, .95 if z in (0, 1, 3) else .5)
    for q, ln, c in spans(BRIDGE_C, 48): a.strum(q, c, .42, False, 34, 3.6 if ln == 4 else 1.9); ln == 4 and q >= 64 and a.strum(q + 2.5, c, .28, True, 18, 1.4)
    bassline(b, TUNE_C[4:], 32, .6, 'half', 2); bassline(b, BRIDGE_C, 48, .7, 'song', 2); bassline(b, TUNE_C, 80, .76, 'song', 2); bassline(b, tail[:2], 112, .6, 'half', 2); b.pluck(120, 0, 3, .55, 1.8); b.pluck(122, 0, 3, .5, 1.8); b.pluck(124, 1, 0, .5, 3.2); [w.done() for w in (g, a, n, b)]
    # the tune: low and alone, then the bridge with a second voice, then an octave up on the accordion
    melodica(S, 'mel', sung(up(TUNE, -5)), 16, rel=.11); melodica(S, 'mel', graced(sung(up(BRIDGE, -5)), 2, 2), 48); melodica(S, 'mel2', sung(up(BELOW, -5)), 48, lag=.014); melodica(S, 'mel2', sung(up(TUNE, -5)), 80, lag=.010); melodica(S, 'acc', graced(sung(up(TUNE, 7)), 2), 80, reeds=MUSETTE, body=BOX(), att=.055, tilt=(2.1, 1.0), odd=1., vib=.03, rel=.10)
    melodica(S, 'mel', sung([(66, 1.5), (64, .5), (62, 1), (69, 1), (66, 1), (64, .5), (62, .5), (59, 2), (71, 2), (70, 1), (67, 1), (69, 3), (None, 1)]), 112, rel=.14); S.tune(up(TUNE, -5) + up(BRIDGE, -5) + up(TUNE, 7) + [(66, 1.5), (64, .5), (62, 1), (69, 1), (66, 1), (64, .5), (62, .5), (59, 2), (71, 2), (70, 1), (67, 1), (69, 3)], 16, chords(prog), 2); S.tune(up(BELOW, -5), 48, [])
    for q, ln, c in list(spans(BRIDGE_C, 48)) + list(spans(TUNE_C, 80)) + list(spans(intro[2:], 8)) + list(spans(tail[2:], 120)):       # the left hand of the accordion, far back
        pcs = sorted(tones(c, 2)); v = [next(m for m in range(b0, b0 + 12) if m % 12 in pcs) for b0 in (55, 59, 64)]; [melodica(S, 'pad', [(m, ln, .62)], q, reeds=MUSETTE, body=BOX(), att=.28, rel=.22, tilt=(2.5, 1.7), odd=1., vib=0) for m in sorted(set(v))]
    for j, (q, ln, c) in enumerate(list(spans(BRIDGE_C, 48)) + list(spans(TUNE_C, 80))):                      # piano: a low octave and a small broken chord
        pcs = tones(c, 2); r = low(c) + 14; hi = [m for m in range(62, 80) if m % 12 in pcs]; S.hit('pno', q, piano(r, S.bt * ln * .95, .42)); [S.hit('pno', q + z, piano(hi[i % len(hi)], S.bt * 1.4, v)) for z, i, v in ((.5, 0, .30), (1, 1, .34), (1.5, 2, .30), (2.5, 3, .34), (3, 2, .28)) if z < ln]
    for t, m, v in ((48, 79, .4), (54, 85, .4), (62, 86, .4), (70, 86, .35), (76, 81, .4), (80, 90, .5), (83, 93, .4), (88, 86, .45), (91, 83, .4), (96, 90, .45), (99, 98, .4), (100, 95, .45), (102, 94, .4), (104, 90, .4), (108, 86, .5), (109, 90, .4), (110, 93, .35), (124, 88, .3), (126, 85, .28)): S.hit('bell', t, glock(m, v), 1, .3)
    for bar in range(8, 12): kit(S, 'kit', bar, .8, S='3.2.3.2.3.2.3.23', b='............3...' if bar < 11 else '........3.3.4.44', k='4...............')
    for bar in range(12, 20): kit(S, 'kit', bar, .92, k='6......3..5.....' if bar % 2 else '6.........5.....', x='....5.......5...' if bar < 16 else '................', b='....2.......2...' if bar < 16 else '....6.......6...', h='4.3.4.3.4.3.4.3.', S='..2...2...2...2.')
    for bar in range(20, 28): kit(S, 'kit', bar, 1., k='7......4..6.....' if bar % 2 else '7.........6..3..', s='....4.......4...', b='....6..2.2..6...' if bar % 4 != 3 else '....6..2.26.6.55', h='5.3.5.3.5.3.5.3.', T='....3.......3...', S='.2.2.2.2.2.2.2.2')
    for bar in (28, 29): kit(S, 'kit', bar, .8, k='5.........3.....', b='....4.......4...', h='3...3...3...3...')
    for q, v in ((48, .28), (80, .42), (96, .3), (112, .3)): S.hit('kit', q, cymbal(v, 3.4), .8, .3)
    S.hit('kit', 78, swirl(S.bt * 2, .5), 1, .1); S.hit('kit', 79.5, tom(110, .5), .8, -.3); S.hit('kit', 79.75, tom(88, .55), .8, .3)
    S.mix('gtr', -20, bed(-.8, 1.2), -9, STEEL2, pan=-.38); S.mix('str', -24.5, bed(1., 1.5), -8, STEEL2, pan=.48); S.mix('nyl', -23.5, bed(1., 1.4), -7, NYLON2, pan=.40); S.b['bass'] = warm(S.b['bass']); S.mix('bass', -21.5, bed(0, 1.5), -20, BASSEQ); S.mix('mel', -19.5, bed(.2, 1.5), -7, pan=.06); S.mix('mel2', -23.5, bed(-.6, 1.8), -7, pan=-.22); S.mix('acc', -20.2, bed(.3, 1.7), -6, pan=.12)
    S.mix('pad', -28, hall(-.8, 3.), -2, EQ().peak(300, -3, .8), pan=-.12); S.mix('pno', -25, bed(-1., 1.9), -7, EQ().hp(70).lp(5000), pan=-.2); S.mix('bell', -31, bed(1., 2.), -4); S.mix('kit', -23.5, bed(0, 1.9), -7, EQ().hp(42).lp(9500)); S.ride([(0, .5), (44, 0), (48, -1.4), (72, -.6), (79, .2), (80, 1.), (110, 1.), (114, 0), (128, .5)]); S.out(-16.2, glue=(-14.5, 1.7, .025, .25), eq=EQ().peak(330, -2.5, .7).peak(2400, 2.5, .6))


def end_theme():
    """D major, 72, once. One guitar remembers the tune; a melodica from another roof; the sea"""
    seeded('end_theme'); S = Song(72, 63, loop=False, name='end_theme', breathe=.03); g = Guitar(S, 'gtr', STEEL, capo=2, jit=.007)
    U = [(0, 'B', 1), (1, '3', .42), (1.5, 'b', .5), (2, 'B', .7), (3, '3', .42), (3.5, 'b', .44)]; H = [(0, 'B', 1), (1, '3', .42), (1.5, 'b', .46)]; intro = [('C', 4), ('Fadd9', 4)]; end = [('F', 2), ('Fm', 2), ('C/G', 2), ('G7', 2)]; prog = intro + TUNE_C + end
    g.pick(0, 'C', PB, .52); g.pick(4, 'Fadd9', PB, .5)
    for q, ln, c in spans(TUNE_C + end, 8): g.pick(q, c, H if ln == 2 else U, .52)
    t = 8; song = up(TUNE, -7)[:-2] + [(60, 2.5), (62, .5), (64, 1)] + [(69, 1.5), (67, .5), (68, 1), (65, 1), (64, 1), (67, 1), (62, 1.5), (59, .5)]          # sung on the highest strings
    for q in song:
        m, d = q[:2]
        if m: st = 5 if m >= 64 else 4 if m >= 59 else 3; g.pluck(t, st, m - OPEN[st], .80 if d >= 1 else .66, d * 1.02, vib=.06 if d >= 1.5 and m not in OPEN else 0, slide=(-2, .05) if d >= 1 and m - OPEN[st] > 4 else None)
        t += d
    for j, (st, f) in enumerate(((1, 3), (2, 2), (3, 0), (4, 3), (5, 0), (5, 7))): g.pluck(48 + j * (.16 + .03 * j), st, f, .80 - .05 * j, 18, Kind(13., .4, 2.4, 5000, 1.0, .16, -.30, 2, .10))
    g.pluck(51, 5, 12, .30, 14, HARMO); g.pluck(51.6, 4, 12, .26, 14, HARMO); g.done(); melodica(S, 'mel', sung([(None, 16)] + up(TUNE, -5)[16:28] + [(62, 4), (71, 1.5), (69, .5), (70, 1), (67, 1), (66, 2), (64, 2), (62, 10)]), 8, rel=.35, att=.10)
    for m, v in ((57, .5), (66, .55), (69, .4)): melodica(S, 'mel', [(m, 9.5, v)], 48.6, att=.6, rel=.5, vib=.02)          # the last chord is held by the melodica when the strings are gone
    S.tune([(m if m is None else m + 2, d) for m, d in [q[:2] for q in song]], 8, chords(prog), 2); sea, gulls = sea_wash(S.T, False), np.zeros((S.n, 2))
    for q, k, p in ((3., 0, -.5), (21, 1, .6), (39.5, 0, .4), (45, 1, -.6)): x = gull(k); i = int(q * SR); m = min(len(x), S.n - i); gulls[i:i + m] += np.stack([x * (1 - p), x * (1 + p)], 1)[:m] * .5
    S.b['sea'] = sea[:S.n]; S.b['gull'] = gulls; S.mix('gtr', -17.5, bed(-.3, 1.2), -8, STEEL2, pan=-.08); S.mix('mel', -26, hall(.9, 5., 1.5), 3, EQ().lp(3200), pan=.3); S.mix('sea', -33, eq=EQ().lp(2500)); S.mix('gull', -39, hall(0, 8., 1.8), 5, EQ().lp(3500)); S.out(-18, glue=(-15, 1.6, .03, .3))


# ================================================================ three bands that never existed
def echo(x, d, fb=.45, n=5, top=3000): return x + sum(EQ().hp(200).lp(top)(np.roll(x[:, ::-1] if i % 2 else x, int(d * SR) * i, 0)) * fb ** i for i in range(1, n))
def riff(g, b, root_fret, st, v, d, kind=None, third=False): [g.pluck(b, st + i, f, v, d, kind, dt=i * R.uniform(.001, .005)) for i, f in enumerate((root_fret, root_fret + 2, root_fret + 2)[:3 if st < 3 else 2])]
def electric(S, bus, drive, tone=4300, mid=4., bias=.12): S.b[bus] = amp(EQ().hp(80).peak(2700, 6, 1.6).lp(4200)(S.b[bus].sum(1) * .5), drive, bias, tone, mid); S.b[bus] = np.stack([S.b[bus]] * 2, 1)

def band0():
    """KUTUP ISIGI, E minor, 138: a sky full of tremolo guitars, galloping drums, a voice that is almost not there"""
    seeded('band0'); S = Song(138, 48, name='band0', breathe=.002); P = lambda n, k=ELEC, j=.003: Guitar(S, n, k, jit=j, spread=0); l, r, tl, tr = P('gl'), P('gr'), P('tl'), P('tr'); b = Guitar(S, 'bass', PBASS, tune=BASS4, spread=0, jit=.003)
    prog = [('Em', 4), ('Em', 4), ('C', 4), ('C', 4), ('G', 4), ('D', 4), ('Am', 4), ('B7', 4), ('Em', 4), ('C', 4), ('Am', 4), ('B7', 4)]; high = [(76, 79), (83, 79), (79, 76), (84, 79), (83, 79), (81, 78), (81, 84), (83, 87), (88, 83), (84, 79), (84, 81), (87, 83)]
    for j, (q, ln, c) in enumerate(spans(prog)):
        rt = {'Em': (0, 0), 'C': (3, 1), 'G': (3, 0), 'D': (5, 1), 'Am': (0, 1), 'B7': (2, 1)}[c]
        for w in (l, r): riff(w, q, *rt, .8, 1.4); riff(w, q + 1.5, *rt, .7, .45); riff(w, q + 2, *rt, .74, 1.9)
        for w, o in ((tl, 0), (tr, 1)):
            for i in range(16): m = high[j][(i // 8 + 0) % 2] - (12 if o else 0); st = 5 if m >= 69 else 4; w.pluck(q + i / 4, st, m - OPEN[st], (.72 if i % 4 == 0 else .5 if i % 2 == 0 else .42) * (.8 + .2 * j / 12), .24, dt=.001 * (i % 2))
        rl = low(c); k = max(z for z in range(4) if BASS4[z] <= rl); [b.pluck(q + z + i, k, rl - BASS4[k] + (12 if i == 3 and z == .75 and rl < 33 else 0), v, .22 if z else .4) for i in range(4) for z, v in ((0, .9), (.5, .6), (.75, .66))]
        kit(S, 'kit', j, 1., True, k='8..58...8.858...' if j % 2 else '8..58...8..58...', s='....8.......8..2' if j % 4 != 3 else '....8.....6.8.78', **({'r': '5.4.5.4.5.4.5.4.'} if j >= 4 else {'h': '6.4.6.4.6.4.6.4.'}))
    [w.done() for w in (l, r, tl, tr, b)]; [S.hit('kit', q, cymbal(.8, 3.), 1, p, .002) for q, p in ((0, .4), (16, -.4), (32, .4))]
    sky = [(71, 1.5), (76, 2.5), (79, 1), (78, .5), (76, .5), (71, 2), (72, 1.5), (76, 1.5), (79, 1), (76, 3), (None, 1), (74, 1.5), (79, 2.5), (78, 1.5), (76, .5), (74, 2), (72, 1), (76, 1), (81, 2), (78, 2), (75, 2), (83, 3), (79, 1), (79, 2), (76, 2), (81, 1.5), (79, .5), (76, 1), (72, 1), (78, 1), (75, 1), (71, 1), (None, 1)]
    falsetto(S, 'vox', sung(sky), 0); falsetto(S, 'vox2', sung(sky), 0, lag=.018, vrate=5.2); S.tune(sky, 0, chords(prog)); [electric(S, w, d, t, m) for w, d, t, m in (('gl', 9, 3900, 3), ('gr', 11, 3600, 5), ('tl', 7, 4600, 5), ('tr', 7, 4200, 5))]; S.b['bass'] = warm(S.b['bass'], 7.)
    for w in ('tl', 'tr', 'vox'): S.b[w] = echo(S.b[w], S.bt * .75, .42)
    S.mix('gl', -19, garage(-1.8), -12, pan=-.75); S.mix('gr', -19, garage(1.8), -12, pan=.75); S.mix('tl', -20.5, garage(-1, 3), -6, pan=-.42); S.mix('tr', -21.5, garage(1, 3), -6, pan=.42); S.mix('bass', -17.5, eq=EQ().hp(42).peak(900, 4, .8).lp(3200)); S.mix('kit', -16.2, garage(0, 2.2), -7, EQ().hp(38).peak(380, -3, 1).lp(11000), comp=(-17, 3, .006, .09)); S.mix('vox', -17.2, hall(0, 4, 2.), -5); S.mix('vox2', -24, hall(.5, 4, 2.), -3, pan=.3)
    S.out(-11.6, -2.1, glue=(-14, 2.2, .01, .12), eq=EQ().low(75, -3.5).peak(3000, 2.5, .6), hiss=-70, sat=1.2, wow=.00008, top=12500)

def band1():
    """uykusuz sehir, A minor, 84: a clean guitar at four in the morning, and at the end the lights come on"""
    seeded('band1'); S = Song(84, 32, name='band1', breathe=.006); c1 = Guitar(S, 'cl', ELEC, spread=.12, jit=.005); l, r = Guitar(S, 'gl', ELEC, spread=0), Guitar(S, 'gr', ELEC, spread=0); s = Guitar(S, 'solo', ELEC, spread=0); b = Guitar(S, 'bass', EBASS, tune=BASS4, spread=0)
    prog = [('Am7', 4), ('Fmaj7', 4), ('C', 4), ('G6', 4), ('Am7', 4), ('Fmaj7', 4), ('Dm7', 4), ('E7', 4)]
    arp = [(0, 'B', .9), (.5, '3', .6), (1, '2', .66), (1.5, '1', .7), (2, '2', .6), (2.5, '3', .56), (3, '1', .68), (3.5, '2', .56)]
    for j, (q, ln, c) in enumerate(spans(prog)):
        c1.pick(q, c, arp, .7); rt = {'Am7': (0, 1), 'Fmaj7': (1, 0), 'Dm7': (5, 1), 'E7': (0, 0)}.get(c)
        if j >= 4: [(riff(w, q, *rt, .7, 1.9), riff(w, q + 2, *rt, .62, 1.4), riff(w, q + 3.5, *rt, .55, .45)) for w in (l, r)]
        kit(S, 'kit', j, .9, j >= 4, k='7.....4...6.....', **({'x': '....6.......6...', 'h': '4.3.4.3.4.3.4.3.'} if j < 4 else {'s': '....7.......7...' if j < 7 else '....7....4.57.77', 'r': '6.4.6.4.6.4.6.4.'}))
    bassline(b, prog, 0, .75, 'song'); lead = [(None, 1), (76, 1), (74, .5), (72, .5), (69, 1), (72, 3), (None, 1), (None, 1), (79, 1), (76, .5), (74, .5), (72, 1), (71, 2), (74, 2), (76, 2), (72, 1), (69, 1), (69, 1.5), (71, .5), (72, 1), (76, 1), (77, 2), (74, 1), (72, 1), (71, 1), (74, 1), (68, 2)]; t = 0
    for m, d in lead: m and s.pluck(t, 5 if m >= 71 else 4, m - OPEN[5 if m >= 71 else 4], .75, d * .98, slide=(-2, .07) if d >= 2 else None, vib=.22 if d >= 1 else 0); t += d
    [w.done() for w in (c1, l, r, s, b)]; S.tune(lead, 0, chords(prog)); S.hit('kit', 16, cymbal(.75, 3.2), 1, .35, .002); S.hit('kit', 0, cymbal(.35, 3.), 1, -.3)
    x = EQ().hp(110).peak(2600, 4, 1.4).high(4000, -5).lp(5200)(S.b['cl']); n = S.n; tt = np.arange(n) / SR; lf = np.sin(2 * np.pi * round(.7 * S.T) / S.T * tt); q = lambda y, d: y[(np.arange(n) - d.astype(int)) % n] * (1 - d % 1) + y[(np.arange(n) - d.astype(int) - 1) % n] * (d % 1); S.b['cl'] = np.stack([x[:, 0] + .8 * q(x[:, 0], (.011 + .0016 * lf) * SR), x[:, 1] + .8 * q(x[:, 1], (.013 - .0016 * lf) * SR)], 1); S.b['cl'] = echo(S.b['cl'], S.bt * .75, .32, 4)
    [electric(S, w, d, t, m) for w, d, t, m in (('gl', 6, 3600, 2), ('gr', 7, 3300, 4), ('solo', 5, 3400, 6))]; S.b['solo'] = echo(S.b['solo'], S.bt * .5, .38); S.b['bass'] = warm(S.b['bass'], 3.)
    S.mix('cl', -18.5, hall(-.4, 3, 1.4), -8); S.mix('gl', -22.5, garage(-1.8), -10, pan=-.7); S.mix('gr', -22.5, garage(1.8), -10, pan=.7); S.mix('solo', -18.5, hall(.4, 4, 1.8), -5, pan=.12); S.mix('bass', -20, eq=BASSEQ); S.mix('kit', -18.5, garage(0, 2.4), -5, EQ().hp(38).peak(380, -3, 1).lp(9500), comp=(-17, 2.6, .008, .12)); S.out(-13.7, -2.2, glue=(-15, 2., .015, .16), eq=EQ().low(75, -2.5).peak(3000, 2, .6), hiss=-70, wow=.00012, top=10500)

def band2():
    """PASLI MAKAS, E, 176: a cellar, two loud guitars, no plan"""
    seeded('band2'); S = Song(176, 64, name='band2', breathe=.003); P = lambda n, k=ELEC: Guitar(S, n, k, jit=.004, spread=0); l, r, s = P('gl'), P('gr'), P('solo'); b = Guitar(S, 'bass', PBASS, tune=BASS4, spread=0, jit=.004)
    verse = [[(0, 0, 0, 1.4), (1.5, 0, 0, .4), (2, 0, 0, .9), (3, 3, 0, .9)], [(0, 5, 0, 1.4), (1.5, 5, 0, .4), (2, 3, 0, .9), (3, 0, 0, .9)], [(0, 0, 0, 1.4), (1.5, 0, 0, .4), (2, 0, 0, .9), (3, 3, 0, .9)], [(0, 3, 1, 1.9), (2, 2, 1, 1.9)]]; names = {(0, 0): 'E', (3, 0): 'G', (5, 0): 'A', (3, 1): 'C', (2, 1): 'B', (5, 1): 'D'}; chorus = [(5, 0), (3, 1), (3, 0), (5, 1), (5, 0), (3, 1), (2, 1), (2, 1)]
    for bar in range(16):
        q = bar * 4
        if bar < 8:
            for z, f, st, d in verse[bar % 4]:
                for w in (l, r): riff(w, q + z, f, st, .85, d * .95)
                m = [40, 45][st] + f - 12; k = max(i for i in range(4) if BASS4[i] <= m); [b.pluck(q + z + i * .5, k, m - BASS4[k], .85, .45) for i in range(max(1, int(round(d * 2))))]
        else:
            f, st = chorus[bar - 8]; [riff(w, q + i * .5, f, st, .88 if i % 2 == 0 else .7, .48 if i < 7 else .4) for i in range(8) for w in (l, r)]; m = [40, 45][st] + f - 12; k = max(i for i in range(4) if BASS4[i] <= m); [b.pluck(q + i * .5, k, m - BASS4[k], .85, .45) for i in range(8)]
        fill = bar in (7, 15); kit(S, 'kit', bar, 1., True, k='8.....8.8.......' if bar < 8 else '8...8.8.8...8...', s=('....9.......9...' if bar < 8 else '..8...8...8...8.') if not fill else '....9...7.7.8.99', **({'o': '7.5.7.5.7.5.7.5.'} if bar < 8 else {'c': '5...4...5...4...'}))
        if bar == 15: [S.hit('kit', q + 2 + i * .25, tom(f, .8), 1, p, .002) for i, (f, p) in enumerate(((190, -.4), (190, -.3), (150, -.1), (150, 0), (118, .2), (118, .3), (90, .4), (90, .5)))]
    [S.hit('kit', q, cymbal(.9, 2.4), 1, p, .002) for q, p in ((0, .4), (16, -.4), (32, .4), (48, -.4))]
    cut = [(76, .5), (76, .5), (79, .5), (76, .5), (74, .5), (71, .5), (74, 1), (76, 1.5), (72, .5), (78, 1), (75, 1), (69, .5), (72, .5), (76, .5), (72, .5), (76, 2), (72, .5), (72, .5), (76, .5), (79, .5), (79, 2), (74, .5), (74, .5), (79, .5), (83, .5), (79, 2), (78, .5), (78, .5), (81, .5), (78, .5), (74, 2), (81, 1), (76, 1), (81, 1), (84, 1), (84, 1.5), (79, .5), (76, 2), (75, .5), (78, .5), (83, .5), (78, .5), (75, 1), (78, 1), (83, 4)]; t = 24                      # one finger, two strings, no mercy
    S.tune(cut, 24, chords([('Em', 28), ('C', 2), ('B', 2)] + [(names[c], 4) for c in chorus]))
    for m, d in cut: s.pluck(t, 5, m - 64, .9, d * .95, slide=(-2, .05) if d >= 1 else None, vib=.3 if d >= 2 else 0); low_ = [z for z in range(59, m - 2) if t >= 32 and z % 12 == root(names[chorus[int(t - 32) // 4]])]; low_ and s.pluck(t, 4, low_[-1] - 59, .5, d * .9); t += d
    [w.done() for w in (l, r, s, b)]; [electric(S, w, d, t, m) for w, d, t, m in (('gl', 16, 4300, 5), ('gr', 20, 3900, 3), ('solo', 14, 4400, 7))]; S.b['bass'] = warm(S.b['bass'], 9.)
    S.mix('gl', -16, garage(-1.8, 1.5), -9, pan=-.7); S.mix('gr', -16, garage(1.8, 1.5), -9, pan=.7); S.mix('solo', -17, garage(.3, 2.4), -6, pan=.1); S.mix('bass', -17, eq=EQ().hp(42).peak(850, 5, .8).lp(3400)); S.mix('kit', -14.5, garage(0, 2.), -5, EQ().hp(38).peak(400, -3, 1).lp(11000), comp=(-17, 3.5, .005, .08)); S.out(-9.8, -3.0, q=.36, glue=(-14, 2.8, .006, .09), eq=EQ().low(75, -4).peak(2600, 3, .6), hiss=-70, sat=1.7, wow=.00005, top=12000)


# ================================================================ people far away: a throat, four formants that wander between Turkish vowels, no words
@njit(cache=True)
def _speak(f0, av, an, F, B, out):
    p = 0.; y1 = np.zeros(4); y2 = np.zeros(4); a = np.zeros(4); b = np.zeros(4); c = np.zeros(4); g0 = 0.; np.random.seed(7)
    for n in range(len(f0)):
        p += f0[n] / SR
        if p >= 1: p -= 1
        g = 0. if p > .62 else (3 * (p / .42) ** 2 - 2 * (p / .42) ** 3 if p < .42 else 1 - ((p - .42) / .20) ** 2); e = g - g0; g0 = g; x = e * av[n] * 14 + (np.random.random() - .5) * (an[n] + .10 * av[n] * g)
        if n % 16 == 0:
            for k in range(4): r = np.exp(-np.pi * B[k] / SR); b[k] = 2 * r * np.cos(2 * np.pi * F[n, k] / SR); c[k] = -r * r; a[k] = 1 - b[k] - c[k]
        for k in range(4): y = a[k] * x + b[k] * y1[k] + c[k] * y2[k]; y2[k] = y1[k]; y1[k] = y; x = y
        out[n] = x
VOWELS = dict(a=(700, 1250, 2500), e=(500, 1850, 2550), y=(350, 1450, 2350), i=(300, 2250, 2950), o=(480, 850, 2450), O=(440, 1500, 2250), u=(330, 780, 2300), U=(320, 1750, 2250))
def throat(segs, f0, size=1., wob=.03):
    """segs: (vowel, seconds, pitch factor from, to, voice 0..1, breath 0..1)"""
    n = sum(int(s[1] * SR) for s in segs); F = np.zeros((n, 4)); f = np.zeros(n); av = np.zeros(n); an = np.zeros(n); i = 0
    for v, d, a, b, x, y in segs: m = int(d * SR); F[i:i + m, :3] = np.array(VOWELS[v]) * size; f[i:i + m] = np.linspace(a, b, m); av[i:i + m] = x; an[i:i + m] = y; i += m
    F[:, 3] = 3500 * size; w = lambda z, t: uniform_filter1d(z, max(1, int(SR * t)), axis=0, mode='nearest'); out = np.zeros(n)
    _speak(f0 * w(f, .05) * (1 + wob * .4 * drift(n, 6)), w(av, .025), w(an, .012), w(F, .055), np.array([75., 95., 130., 220.]) * 1.1, out); return out + .55 * np.sqrt((out ** 2).mean()) / .12 * w(an, .012) * nband(n, 3200, 8000)
def babble(d, f0, size=1., busy=.6, pace=1., effort=.6):
    """somebody talking for d seconds, with pauses in which the others answer"""
    segs = []; t = R.uniform(0, 1.2); segs.append(('a', t, 1, 1, 0, 0)); K = list(VOWELS)
    while t < d - .3:
        m = R.integers(3, 13); top = R.uniform(1., 1.25)
        for k in range(m):
            v = K[R.choice(8, p=[.24, .18, .12, .18, .09, .05, .08, .06])]; p = top * (1 - .28 * k / m) * R.uniform(.94, 1.07); L = R.uniform(.07, .16) / pace * (1.7 if k == m - 1 else 1); c = R.random()
            if c < .35: segs += [(v, .045, p, p, 0, 0), (v, .012, p, p, .1, .8)]; t += .057
            elif c < .55: segs += [(v, .07, p, p, .05, .55 * effort)]; t += .07
            elif c < .85: segs += [(v, .05, p, p, .28, .02)]; t += .05
            segs.append((v, L, p, p * R.uniform(.93, 1.04), effort * R.uniform(.7, 1.1), .05)); t += L
        q = R.exponential(.9) * (1 - busy) * 2 + .15; segs.append((v, q, 1, 1, 0, 0)); t += q
    return throat(segs, f0, size)[:int(d * SR)]
def shout(kind=0):
    """a playing child: 'aaa', 'ey', a name nobody can make out"""
    f = R.uniform(330, 520); s = 1.18; k = kind % 4
    return throat([[('a', .10, .8, 1.1, .8, .1), ('a', R.uniform(.25, .6), 1.15, .85, 1, .08)], [('e', .16, .9, 1.2, .9, .1), ('i', .22, 1.2, .9, .9, .05)], [('o', .12, 1, 1.05, .9, .1), ('o', .05, 1, 1, .2, 0), ('u', .30, 1.2, .8, 1, .05)], [('a', .12, 1, 1, .9, .1), ('a', .05, 1, 1, .1, .3), ('a', .12, 1.1, 1.1, .9, .1), ('i', .3, 1.25, .95, 1, .05)]][k] + [('a', .06, .9, .9, 0, 0)], f, s, .05)

class Place:
    """a loop of a place: things happen near or far, all of it in one acoustics"""
    def __init__(s, name, T): s.name = name; s.n = 2 * int(T * SR / 2); s.T = T; s.dry = np.zeros((s.n, 2)); s.wet = np.zeros((s.n, 2))
    def put(s, t, x, g, pan=0., wet=1., dry=1.):
        x = x if x.ndim == 2 else np.stack([x * np.sqrt(.5 - .5 * pan), x * np.sqrt(.5 + .5 * pan)], 1) * 1.414; i = (int(t * SR) + np.arange(len(x))) % s.n; np.add.at(s.dry, i, x * g * dry); np.add.at(s.wet, i, x * g * wet)
    def bedsound(s, x, g, wet=0.): s.dry += x * g; s.wet += x * g * wet
    def hiss(s, eq, g, move=None): x = eq(noise(2 * s.n).reshape(s.n, 2)); x /= np.sqrt((x ** 2).mean()); s.dry += x * g * (1 if move is None else move[:, None] if move.ndim == 1 else move)
    def sway(s, ks, seed=0):
        """a periodic slow curve between about 0 and 1"""
        q = np.random.default_rng(seed); t = np.arange(s.n) / s.n; y = sum(np.sin(2 * np.pi * (k * t + q.random())) / np.sqrt(j + 1) for j, k in enumerate(ks)); return (y - y.min()) / (y.max() - y.min())
    def out(s, room, wet, loud, eq=None, peak=-6., mono=False, q=.25):
        K = rfft(s.wet, axis=0) * rfft(np.concatenate([room, np.zeros((s.n - len(room), 2))]), axis=0); y = s.dry + irfft(K, s.n, axis=0) * wet; y = EQ().hp(45)(y); y = eq(y) if eq else y
        for _ in range(3): y = limit(y * db(loud - lufs(y)), db(peak))
        save(s.name, y, q)
def level(x, g=1.): return x / (np.sqrt((x ** 2).mean()) + 1e-12) * g * .1                                                        # -20 dB times g

def sea_wash(T, loop=True):
    n = 2 * int(T * SR / 2); t = np.arange(n) / n; k = np.array([.16, .21, .27, .11]) * T; k = np.maximum(1, k.round()); P = R.uniform(0, 1, (4, 2)); w = np.stack([sum(np.sin(2 * np.pi * (k[i] * t + P[i, 0] + .06 * c)) * a for i, a in enumerate((1, .8, .5, .7))) for c in (0, 1)], 1); w = np.clip(w / 3 + .45, 0, 1.3) ** 1.6
    a = EQ().hp(60).lp(420)(noise(2 * n).reshape(n, 2)); b = EQ().hp(500).lp(3800)(noise(2 * n).reshape(n, 2)); b *= np.roll(w, int(.35 * SR), 0) ** 1.8; return (level(a) * (.55 + .6 * w) + level(b, .55) * 1.1) * .5
def gull(kind=0):
    """0: the big one laughs down the scale, 1: the small black-headed one rasps"""
    out = []; m = R.integers(3, 6) if kind == 0 else R.integers(1, 4)
    for i in range(m):
        d = (R.uniform(.30, .40) - .025 * i) if kind == 0 else R.uniform(.22, .42); t = ax(d); u = t / d
        f = (880 - 26 * i) * (1 + .50 * np.exp(-((u - .22) / .17) ** 2) - .16 * u) if kind == 0 else 1380 * (1 + .32 * np.sin(np.pi * np.clip(u * 1.3, 0, 1)) - .20 * u) * (1 + .025 * np.sin(2 * np.pi * 58 * t))
        y = np.zeros(len(t)); _harm(f, np.sin(np.pi * u) ** .7 * (1 if kind == 0 else (.6 + .4 * np.sin(2 * np.pi * 58 * t))), np.full(len(t), .9 if kind == 0 else 1.1), .8, 9, y); out += [y + .05 * nband(len(t), 1500, 5000) * np.sin(np.pi * u), np.zeros(int(SR * R.uniform(.05, .12)))]
    return EQ().hp(600).peak(2400, 4, 1.2).lp(5200)(pad(np.concatenate(out))) * .4
def sparrow():
    out = []
    for i in range(R.integers(2, 7)): d = R.uniform(.05, .10); t = ax(d); u = t / d; f0 = R.uniform(3000, 3900); f = f0 * (1 + R.uniform(.15, .40) * np.sin(np.pi * u ** .7) - .10 * u); y = np.zeros(len(t)); _harm(f, np.sin(np.pi * u) ** .8, np.full(len(t), 2.2), 1., 3, y); out += [y * R.uniform(.5, 1), np.zeros(int(SR * R.uniform(.06, .20)))]
    return np.concatenate(out)
def engine(T, f0, f1, dark=900, rough=.25):
    n = int(T * SR); f = np.linspace(f0, f1, n) * (1 + .03 * drift(n, 2)); y = np.zeros(n); _harm(f, np.ones(n) * (1 + rough * drift(n, 25)), np.full(n, .9), .7, 24, y); return level(EQ().hp(70).peak(260, 5, 1).lp(dark)(y + .4 * nband(n, 100, 900)))
def thud(f=90, v=1.): t = ax(.18); return fade(v * (np.sin(2 * np.pi * (f * t + .5 * (1 - np.exp(-t * 60)))) * np.exp(-t * 26) + .3 * nband(len(t), 250, 2200) * np.exp(-t * 90)), .001, .02)
def bounce(v=1.): return thud(105, v) + pad(modal(.14, [(410, .25, .10), (690, .12, .07)]) * v, int(SR * .04))[:int(SR * .18)]
def footstep(v=1., hard=.5):
    """heel, then sole, on stone"""
    t = ax(.24); x = np.zeros(len(t))
    for at, g, h in ((.004, 1, hard), (R.uniform(.055, .085), .5, hard * .7)):
        i = int(at * SR); m = len(t) - i; u = t[:m]; q = R.normal(1, .06); x[i:] += g * (.8 * np.sin(2 * np.pi * (78 + 40 * h) * q * u) * np.exp(-u * 48) + nband(m, 220, 1500) * .50 * np.exp(-u * 75) + h * nband(m, 1500, 5200) * .38 * np.exp(-u * 210) + h * .22 * np.sin(2 * np.pi * 1130 * q * u) * np.exp(-u * 120))
    i = int(.015 * SR); x[i:] += (nband(len(t) - i, 900, 4200) * .035 * np.exp(-((t[:-i] - .05) / .035) ** 2)); return fade(x * v, .001, .04)
def scrape(d=.55, f=150, wood_=True):
    """a chair leg that sticks and slips"""
    n = int(d * SR); u = np.arange(n) / n; f = f * (1 + .5 * np.sin(np.pi * u) + .12 * drift(n, 14)); p = np.cumsum(f) / SR; saw_ = 2 * (p % 1) - 1; e = np.sin(np.pi * u ** .6) ** .7 * (1 + .35 * drift(n, 22)); x = (saw_ * .6 + .5 * nband(n, 400, 4200)) * e; return level(EQ().hp(120).modes([(240, 8, 1.2), (520, 9, 1.4), (880, 10, 1.2), (1430, 9, .8), (2300, 7, .4)], .25).lp(4200)(pad(x)))
def door(v=1.): t = ax(.5); return fade(v * (np.sin(2 * np.pi * 72 * t) * np.exp(-t * 16) + .5 * np.sin(2 * np.pi * 131 * t) * np.exp(-t * 22) + .5 * nband(len(t), 150, 1500) * np.exp(-t * 40) + pad(.35 * nband(int(SR * .05), 1500, 5000) * np.exp(-ax(.05) * 120), len(t) - int(SR * .05))), .002, .06)
def rustle(d=.4, lo=900, hi=6500, v=1.): n = int(d * SR); u = np.arange(n) / n; e = np.clip(drift(n, 16) + .5, 0, 3) * np.sin(np.pi * u ** .7) ** 1.3; return v * nband(n, lo, hi) * e * (.6 + .4 * (R.random(n) > .995))

def murmur():
    """the corridor in a break: everybody at once, nobody in particular, a tiled hall"""
    seeded('murmur'); S = Place('murmur', 40)
    for i in range(21): boy = R.random() < .5; f = R.uniform(125, 190) if boy else R.uniform(215, 300); far = R.random(); x = babble(S.T - 1, f, 1.0 if boy else 1.15, R.uniform(.3, .75), R.uniform(.9, 1.2), R.uniform(.5, .8)); x = EQ().hp(180).lp(5200 - 3600 * far)(x); S.put(R.uniform(0, S.T), level(x), .75 - .45 * far, R.uniform(-.85, .85), 1.1, .30 - .25 * far)
    for i in range(7): x = shout(i); S.put(R.uniform(0, S.T), level(EQ().hp(250).lp(2200)(pad(x))), R.uniform(.7, 1.3), R.uniform(-.8, .8), 1.1, .10)
    for t0, m, v, p0, p1 in ((3, 14, .9, -.8, .5), (15, 11, .6, .8, 0), (27, 16, .8, .1, -.9)):
        for k in range(m): S.put(t0 + k * .56 + R.normal(0, .02), footstep(1, .7), .55 * v * (.5 + .5 * np.sin(np.pi * (k + 1) / (m + 1))), p0 + (p1 - p0) * k / m, .8, .5)
    S.put(9.5, scrape(.5, 170), 1.9, .5, 1., .15); S.put(33.2, scrape(.35, 210), 1.5, -.4, 1., .1); S.put(21, door(), .75, -.6, 1.3, .1); S.put(37.4, door(.7), .5, .7, 1.4, .05)
    t = 12.; gap = .62
    for i in range(7): S.put(t, bounce(.9 ** i), .9, .3 + .06 * i, 1.4, .08); t += gap; gap *= .80
    S.hiss(EQ().hp(120).lp(600), .010); S.hiss(EQ().hp(1500).lp(6000), .0035); S.out(tiles(0, 7., 1.9), .85, -22, EQ().peak(480, -2.5, .8).high(1600, 5), -8, q=.35)

def class_():
    """a lesson: the tube hums, chalk, a page, the yard behind the window, a moped far down the hill"""
    seeded('class'); S = Place('class', 30); n = S.n; t = np.arange(n) / SR; hum = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in ((100, 1, 0), (200, .55, 1), (300, .32, 2), (400, .20, .4), (600, .10, 1.2), (1200, .03, .2))) * (1 + .05 * S.sway((3, 7, 11), 4)); S.put(0, hum, .0045, .3, .3)
    for i in range(7): x = babble(S.T - 1, R.uniform(210, 320), 1.18, .4, 1.1, .8); S.put(R.uniform(0, 30), level(EQ().hp(200).lp(620)(x)), .11, -.6, .3, .8)
    for i in range(8): S.put(R.uniform(0, 30), level(EQ().hp(250).lp(850)(pad(shout(i)))), R.uniform(.10, .22), R.uniform(-.8, -.4), .4, .8)
    for q, m in ((2.2, 7), (11.5, 5), (20.4, 8)):
        for k in range(m):
            L = R.uniform(.05, .16); x = nband(int(L * SR), 1500, 5200) * np.exp(-ax(L) * 14); x[:int(.012 * SR)] += .8 * nband(int(.012 * SR), 500, 2400) * np.exp(-ax(.012) * 200); S.put(q + k * R.uniform(.20, .27), fade(x, .001, .02), .05, .35, .8)
    for q, p in ((7.6, -.2), (17.2, .5), (26.8, .1)): S.put(q, rustle(.45, 700, 5500), .035, p, .7); S.put(q + .38, rustle(.18, 1200, 7000), .03, p, .7)
    x = engine(9., 128, 96, 700) * np.exp(-((np.arange(int(9 * SR)) / SR - 4.6) / 2.) ** 2); S.put(13, x, .30, -.7, .2); S.put(24, level(scrape(.22, 230)), .12, .6, .9); S.put(5.2, modal(.10, [(900, .5, .05), (2100, .4, .04)]), .035, -.3, 1.); S.hiss(EQ().hp(100).lp(500), .006); S.out(room_ir((7., 9., 3.2), .75, 3200, (0, 3.)), .6, -26.5, None, -10)

def yard():
    """the yard: wind in the plane trees, a few sparrows, a game of football far off, a man who sells simit"""
    seeded('yard'); S = Place('yard', 42); S.hiss(EQ().hp(80).lp(260), .016, .5 + .8 * S.sway((2, 3, 7), 1)); S.hiss(EQ().hp(900).lp(4200), .012, .25 + 1.2 * S.sway((3, 5, 8, 13), 2) ** 2); S.hiss(EQ().hp(70).lp(190), .018, .6 + .5 * S.sway((1, 4), 3))
    for i in range(13): S.put(R.uniform(0, 42), sparrow(), R.uniform(.015, .06), R.uniform(-.9, .9), .5)
    for i in range(6): x = babble(40, R.uniform(230, 320), 1.18, .35, 1.1, .85); S.put(R.uniform(0, 42), level(EQ().hp(250).lp(1500)(x)), .11, R.uniform(-.2, .8), .6, .7)
    for i in range(17): S.put(R.uniform(0, 42), level(EQ().hp(300).lp(2300)(pad(shout(R.integers(0, 4))))), R.uniform(.14, .42), R.uniform(-.1, .8), .8, .7)
    for i in range(12): q = R.uniform(0, 42); S.put(q, thud(120), .10, R.uniform(.1, .7), .8); R.random() < .5 and [S.put(q + .9 + k * .42 * .85 ** k, bounce(), .07 * .8 ** k, .4, .8) for k in range(4)]
    cry = lambda: level(EQ().hp(250).peak(1200, 3).lp(1900)(pad(throat([('i', .10, .9, 1., .7, .2), ('i', .55, 1., 1.12, 1, .05), ('y', .06, 1.1, 1.1, .3, .1), ('i', .85, 1.18, .92, 1, .04), ('i', .06, .9, .9, 0, .3), ('a', .35, .9, .9, 0, 0), ('a', .16, 1., 1.05, .9, .1), ('e', .7, 1.12, .82, 1, .04), ('e', .1, .8, .8, 0, 0)], 205, 1.0, .05)))); S.put(8.5, cry(), .30, -.7, 1., .7); S.put(29, cry(), .22, -.85, 1.1, .6)
    x = engine(12., 74, 66, 420) * np.exp(-((np.arange(int(12 * SR)) / SR - 6) / 2.6) ** 2); S.put(17, x, .28, -.5, .2); S.out(room_ir((26., 40., 12.), 1.2, 2600, (0, 12.), .8, 12), .35, -21.5, None, -6)

def street():
    """Karakoy at dusk: water against the quay, gulls, one horn, the tram, people, an accordion around the corner"""
    seeded('street'); S = Place('street', 46); S.bedsound(sea_wash(46), .60, .1)
    for q, k, g, p in ((2.1, 0, .16, -.6), (7.4, 1, .10, .5), (12.8, 1, .13, .7), (17.5, 0, .09, .2), (25.2, 0, .18, .6), (27.9, 1, .08, -.7), (35.5, 1, .12, -.2), (40.3, 0, .11, -.8)): S.put(q, gull(k), g, p, .9)
    t = ax(3.4); y = sum(np.sin(2 * np.pi * f * (1 - .012 * np.exp(-t * 5)) * t + i) * a for i, (f, a) in enumerate(((116.5, 1), (146.8, .8), (233, .55), (293.6, .45), (349.5, .3), (440.4, .22), (587, .1)))); y = fade(np.tanh(y * .8), .22, .7); S.put(20.3, level(EQ().lp(900)(pad(y))), .55, -.45, 1.6, .5)
    n = int(11 * SR); u = np.arange(n) / SR; e = np.exp(-((u - 5.5) / 2.3) ** 2); x = level(nband(n, 45, 240)) + .22 * level(nband(n, 500, 1600)) * (1 + .4 * drift(n, 9)); x[: n] += .10 * np.sin(2 * np.pi * np.cumsum(610 + 25 * drift(n, 1.5)) / SR) * .10; S.put(29.5, np.stack([x * e * np.linspace(1.3, .5, n), x * e * np.linspace(.5, 1.3, n)], 1), .75, 0, .3)
    for k in range(9): q = 31.4 + k * .74; [S.put(q + z, door(.5), .10 * np.exp(-((q - 35) / 2.2) ** 2), -.4 + .1 * k, .5) for z in (0, .13)]
    for z in (0, .24, .72): S.put(33.0 + z, modal(1.1, [(1240, 1, .9), (2010, .6, .6), (3350, .3, .35)]), .035, .2, 1.)
    for i in range(16): man = R.random() < .55; x = babble(44, R.uniform(100, 155) if man else R.uniform(185, 240), .98 if man else 1.12, .45, 1., .6); S.put(R.uniform(0, 46), level(EQ().hp(170).lp(R.uniform(900, 2200))(x)), R.uniform(.10, .24), R.uniform(-.8, .8), .8, .6)
    A = Song(84, 32, False, name='far'); melodica(A, 'a', sung(up(TUNE[:16], -5)), 1, reeds=MUSETTE, body=BOX(), odd=1.); [melodica(A, 'a', [(m, 3.8, .5)], 1 + 4 * j, reeds=MUSETTE, body=BOX(), att=.12, odd=1., vib=0) for j, c in enumerate(((50, 57, 62), (49, 55, 61), (47, 54, 62), (55, 59, 62))) for m in c]; x = A.b['a'].mean(1)[:int(14 * SR)]; S.put(4., level(EQ().hp(250).lp(1500)(fade(x, .4, 1.6))), .16, .8, 1.6, .35)
    for k in range(18): S.put(9 + k * .53 + R.normal(0, .02), footstep(1, .5), .06 * np.sin(np.pi * (k + 1) / 19), -.7 + 1.3 * k / 18, .5)
    S.out(room_ir((22., 60., 14.), 1.5, 2600, (0, 14.), .9, 14), .45, -19.5, EQ().high(4500, -2), -6)


# ================================================================ small things
def fx(name, d, items, peak=-6., loud=None, room=None, wet=-14., eq=None):
    """items: (seconds, sound, loudness). Written in mono; peak in dBFS like its neighbours in assets/audio"""
    n = 2 * int(d * SR / 2); x = np.zeros(n)
    for t, y, g in items: i = int(t * SR); m = min(len(y), n - i); x[i:i + m] += y[:m] * g
    if room is not None: h = room.mean(1); h /= np.sqrt((h ** 2).sum()); L = next_fast_len(n + len(h)); x = x + irfft(rfft(x, L) * rfft(h, L), L)[:n] * db(wet)
    x = flt(x, (eq or EQ()).hp(45)); x = fade(x, .0008, min(.05, d * .15)); x = x / np.abs(x).max()
    if loud: x = limit((x * db(loud - lufs(pad(x, SR // 2))))[:, None], db(peak))[:, 0]
    else: x = x * db(peak)
    save(name, x, .35)
def motor(d, f, g=1., wob=.02): n = int(d * SR); q = f * np.ones(n) if np.isscalar(f) else np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(f)), f); y = np.zeros(n); _harm(q * (1 + wob * drift(n, 20)), np.ones(n), np.full(n, 1.), .8, 16, y); return fade(EQ().hp(250).peak(1700, 6, 1.5).lp(6000)(pad(y * (1 + .3 * drift(n, 40)) + .25 * nband(n, 1500, 6000)))[:n], .008, .015) * .3 * g
def clack(v=1., f=1400, body=300): t = ax(.07); return fade(v * (nband(len(t), 900, 7000) * np.exp(-t * 330) + .5 * np.sin(2 * np.pi * f * t) * np.exp(-t * 190) + .35 * np.sin(2 * np.pi * f * 2.3 * t) * np.exp(-t * 260) + .6 * np.sin(2 * np.pi * body * t) * np.exp(-t * 85)), .0004, .01)
def beep(f, d, v=1., duty=1.4): n = int(d * SR); y = np.zeros(n); _harm(np.full(n, float(f)), np.ones(n), np.full(n, duty), .35, 12, y); return fade(y * v, .003, .008)
SPEAKER = lambda: EQ().hp(520).peak(1900, 5, 1.2).peak(3200, 3, 2).lp(5200)                                         # the coin-sized one in a phone
def effects(which=None):
    want = lambda n: which is None or n in which
    if want('shutter'):
        seeded('shutter'); d = 1.5; t = ax(1.15); whine = fade(np.sin(2 * np.pi * np.cumsum(2300 + 4300 * (1 - np.exp(-t * 2.2))) / SR) * (.5 + .5 * np.sin(2 * np.pi * 47 * t) * .3), .12, .35)
        fx('shutter', d, [(0, motor(.075, (420, 560)), 1.), (.095, motor(.05, (560, 430)), .8), (.175, clack(.9, 1700, 420), 1.), (.232, clack(.7, 1250, 380), .9), (.215, nband(int(.03 * SR), 2000, 6000) * np.hanning(int(.03 * SR)), .10), (.33, whine, .045), (.30, motor(.06, (380, 300)), .5)], -5, -21.5, room=bed(), eq=EQ().lp(9000))
    if want('camera_on'):
        seeded('camera_on'); fx('camera_on', 1.7, [(0, clack(.6, 2100, 600), .8), (.09, motor(.50, (250, 330, 335, 320)), 1.1), (.57, clack(.8, 900, 300), .7), (.62, motor(.10, (520, 610)), .6)] + [(.80 + i * .11, flt(beep(float(hz(m)), .10 if i < 2 else .30, 1.) * np.exp(-ax(.10 if i < 2 else .30) * 6), SPEAKER()), .30) for i, m in enumerate((79, 83, 90))], -6, -17, room=bed(), eq=EQ().lp(8500))
    if want('messenger'):
        seeded('messenger'); v = lambda m, d: (lambda t, f: fade((np.sin(2 * np.pi * f * t + 1.3 * np.exp(-t * 16) * np.sin(2 * np.pi * f * 2 * t)) + .25 * np.sin(2 * np.pi * f * 3 * t) * np.exp(-t * 14)) * np.exp(-t * 6.5), .003, .06))(ax(d), float(hz(m)))
        fx('messenger', 1.2, [(0, v(74, .5), .7), (.115, v(81, .5), .62), (.23, v(78, .9), .8), (.23, v(66, .9), .25)], -4.5, room=room_ir(t60=.5), wet=-13, eq=EQ().lp(7500))
    if want('nudge'):
        seeded('nudge'); n = int(.62 * SR); t = np.arange(n) / SR; f = 62 + 10 * np.sin(2 * np.pi * 13 * t); y = np.zeros(n); _harm(f, np.abs(np.sin(2 * np.pi * 6.5 * t)) ** .5, np.full(n, .75), 1., 40, y); r = np.tanh(7 * y / np.abs(y).max()) + .25 * nband(n, 800, 3500) * (np.sin(2 * np.pi * np.cumsum(f) / SR) > .6); r = flt(r, EQ().hp(170).peak(420, 4, 1).peak(1100, 6, .8)); r = np.tanh(1.6 * r / np.sqrt((r ** 2).mean())); fx('nudge', .8, [(0, fade(r, .006, .06), 1.), (.62, thud(110), .12)], -5.5, -14, eq=EQ().hp(140).lp(4200))
    if want('ringtone'):
        seeded('ringtone'); bt = .30; t = 0; it = []
        for m, d, _ in up(TUNE[:16], 12): m and it.append((t, beep(float(hz(m)), d * bt * .88, 1., 1.05), .8)); t += d * bt
        it.append((t - .02, beep(float(hz(91)), .12), .7)); fx('ringtone', 5.1, it, -6, -14, eq=SPEAKER())
    if want('sms'):
        seeded('sms'); n = int(.62 * SR); t = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(158 + 10 * np.clip(t * 12, 0, 1) - 10 + 3 * drift(n, 5)) / SR; hitw = np.maximum(0, np.sin(ph)) ** 6; buzz = flt(.6 * np.sin(ph) + hitw * (1.1 + .9 * noise(n)) * 1.2, EQ().hp(110).modes([(190, 7, 1.2), (415, 9, 1.4), (930, 9, .8), (1650, 8, .8)], .3).hp(170).lp(4200)); buzz = fade(buzz, .04, .07) * .4
        fx('sms', 1.75, [(0, flt(beep(1318.5, .09), SPEAKER()), .42), (.15, flt(beep(1760, .13), SPEAKER()), .42), (.36, buzz, 1.), (1.12, buzz[:int(.5 * SR)] * np.linspace(1, .8, int(.5 * SR)), .95)], -5.5, room=bed())
    if want('modem'):
        seeded('modem'); s = lambda f, d, g=1.: g * np.sin(2 * np.pi * f * ax(d)); sc = lambda d, a, b: nband(int(d * SR), a, b, 4) * .8; tr = np.concatenate([s(f, .055) for f in (1270, 1070, 1270, 2225, 2025, 2225, 1070, 1270)]); ans = s(2100, .5) * np.where((ax(.5) % .22) < .11, 1, -1)
        q = np.sign(np.sin(2 * np.pi * 1800 * ax(.5))) * np.sign(R.normal(0, 1, 200).repeat(int(.5 * SR) // 200 + 1)[:int(.5 * SR)]) * .5
        fx('modem', 3.1, [(0, fade(ans, .004, .004), .55), (.52, fade(tr, .003, .003), .6), (.97, fade(s(980, .22) + s(1650, .22) * .7, .003, .003), .4), (1.20, fade(flt(q, EQ().hp(700).lp(2900)), .003, .003), .55), (1.72, fade(s(1200, .10) + s(2400, .10), .003, .003), .45), (1.83, fade(sc(.55, 600, 3000), .003, .003), .5), (2.38, fade(sc(.12, 1500, 2600), .003, .003), .6), (2.50, fade(sc(.58, 400, 3400), .003, .02), .42)], -8, -17, eq=EQ().hp(320).peak(1100, 3, 1).lp(3200, 4))
    if want('tape_in'):
        seeded('tape_in'); h = nband(int(.95 * SR), 1200, 9000) * np.clip(ax(.95) / .25, 0, 1); m = motor(.95, (60, 118, 120, 120)) * .5
        fx('tape_in', 2.3, [(0, clack(.5, 1900, 500), .5), (.06, rustle(.22, 1200, 6500), .22), (.17, clack(.6, 1500, 420), .6), (.30, clack(.9, 1050, 260), .9), (.335, clack(.4, 2300, 700), .5), (.80, clack(.5, 1250, 330), .5), (.86, door(.8)[:int(.2 * SR)], .5), (.87, clack(1., 760, 210), 1.), (1.20, clack(.8, 620, 170), .9), (1.235, clack(1., 980, 240), 1.), (1.29, h, .035), (1.27, m, .12)], -5, -22, room=bed(), eq=EQ().lp(9500))
    if want('tape_stop'):
        if not os.path.exists(OUT + 'title.ogg'): title()
        seeded('tape_stop'); m, _ = sf.read(OUT + 'title.ogg'); m = m.mean(1); a = int(29.6 * SR); d = .74; t = ax(d); sp = (1 - t / d) ** .75; u = a + np.cumsum(sp); y = np.interp(u, np.arange(len(m)), m) * np.clip(sp * 2.2, 0, 1); fx('tape_stop', .82, [(0, y / np.abs(y).max(), 1.), (.70, clack(.7, 760, 220), .5)], -5, eq=EQ().lp(8000))
    if want('bell'):
        seeded('bell'); g = modal(1.1, [(742, .8, .50, .3), (1486, .9, .32, 1.), (2215, .75, .22, 2.), (2960, .45, .15, .5), (4350, .2, .10, 1.5)]); tr = np.zeros(int(2.45 * SR)); t = .01
        while t < 2.42: tr[int(t * SR)] = R.uniform(.75, 1.05) * min(1, .5 + t * 4); t += R.normal(1 / 21., .0016)
        L = next_fast_len(len(tr) + len(g)); y = irfft(rfft(tr, L) * rfft(g, L), L); c = irfft(rfft(tr, L) * rfft(clack(1., 2600, 500), L), L); fx('bell', 3.5, [(0, y / np.abs(y).max(), 1.), (0, c / np.abs(c).max(), .42)], -5.5, -12.5, tiles(.5, 6., 1.5), -1.5, EQ().hp(250).high(2600, -7).lp(5200))
    if want('radio_tune'):
        seeded('radio_tune'); d = 2.6; n = int(d * SR); u = np.arange(n) / n; q = np.array([.22, .50, .80]); near = np.exp(-((u[:, None] - q) / .045) ** 2); st = 1 - near.max(1) * .85; stat = nband(n, 500, 6000) * (.75 + .25 * drift(n, 12)) * st + (R.random(n) > .9995) * 5 * st; wh = sum(np.sin(2 * np.pi * np.cumsum(np.abs(u - c) * 26000 + 40) / SR) * np.exp(-((u - c) / .05) ** 2) * (1 - near[:, i]) for i, c in enumerate(q))
        G = Song(110, 5, False, name='x'); g = Guitar(G, 'g', STEEL); [g.strum(z, 'Am7', .8, z % 1 > 0) for z in (0, 1, 1.5, 2, 3, 3.5, 4)]; g.done(); gt = pad(G.b['g'].mean(1), n)[:n]; ac = np.zeros(n); A = Song(110, 5, False, name='y'); melodica(A, 'a', [(69, .5), (72, .5), (76, 1), (74, .5), (72, .5), (71, 2)], 0, reeds=MUSETTE, body=BOX(), odd=1.); ac = pad(A.b['a'].mean(1), n)[:n]
        fx('radio_tune', d, [(0, stat, .10), (0, wh, .10), (0, level(babble(d + 1.5, 118, 1., .95, 1.2, .9)[int(1.3 * SR):][:n]) * near[:, 0], 3.2), (0, level(gt) * near[:, 1], 3.), (0, level(ac) * near[:, 2], 3.)], -7, -19, eq=EQ().hp(260).peak(1400, 3, .8).lp(4600))
    if want('pen_click'): seeded('pen_click'); fx('pen_click', .20, [(0, clack(.7, 2600, 900), .7), (.085, clack(1., 3100, 1050), 1.), (.012, modal(.05, [(4200, .5, .03)]), .1)], -6, eq=EQ().hp(300).lp(9500))
    if want('chair'): seeded('chair'); fx('chair', .85, [(.0, scrape(.42, 135), 3.), (.44, scrape(.20, 190), 2.), (.63, thud(130), .6), (.632, clack(.7, 620, 210), .4)], -7, room=room_ir((7., 9., 3.2), .6, 3200, (0, 2.)), wet=-9)
    for i in range(3):
        if want('cloth%d' % i): seeded('cloth%d' % i); d = (.34, .46, .28)[i]; fx('cloth%d' % i, d + .04, [(0, rustle(d, 500 + 150 * i, 4200 + 500 * i), 1.), (.03, rustle(d * .7, 180, 900), .5)], -13, -26, eq=EQ().lp(6500))
    for i in range(4):
        if want('step_tile%d' % i): seeded('step_tile%d' % i); hard = (.75, .62, .22, .28)[i]; sq = fade(np.sin(2 * np.pi * np.cumsum(np.linspace(1500, 2050, int(.05 * SR))) / SR) * np.hanning(int(.05 * SR)), .003, .01); fx('step_tile%d' % i, .34, [(0, footstep(1., hard), 1.)] + ([(.045, sq, .035)] if i == 3 else []), -6, loud=-18.5, room=tiles(0, 3., .8), wet=-13, eq=EQ().hp(70).high(3500, -2))

FX = ['shutter', 'camera_on', 'messenger', 'nudge', 'ringtone', 'sms', 'modem', 'tape_in', 'tape_stop', 'bell', 'radio_tune', 'pen_click', 'chair', 'cloth0', 'cloth1', 'cloth2', 'step_tile0', 'step_tile1', 'step_tile2', 'step_tile3']
MUSIC = dict(title=title, idle=idle, work=work, tense=tense, sneak=sneak, evening=evening, end_theme=end_theme, band0=band0, band1=band1, band2=band2); PLACES = {'murmur': murmur, 'class': class_, 'yard': yard, 'street': street}
if __name__ == '__main__':
    a = sys.argv[1:]; OUT = next((os.path.join(x[4:], '') for x in a if x.startswith('out=')), OUT); THEORY = 'theory' in a; names = [x for x in a if x != 'theory' and not x.startswith('out=')]
    for n, f in {**MUSIC, **({} if THEORY else PLACES)}.items():
        if not names or n in names: f()
    if not THEORY and (not names or set(names) & set(FX)): effects(set(names) & set(FX) or None)
