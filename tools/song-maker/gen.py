import subprocess, numpy as np, soundfile as sf, json, math, sys, os
from scipy.signal import butter, lfilter, resample_poly, medfilt
import pyworld as pw
from songs_def import SONGS

FS = 32000
SCALES = {'minor': [0, 2, 3, 5, 7, 8, 10], 'major': [0, 2, 4, 5, 7, 9, 11]}
NOTE = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)

def chord(name):
    r = NOTE[name[0]]; i = 1
    if len(name) > 1 and name[1] in '#b': r += 1 if name[1] == '#' else -1; i = 2
    minor = name[i:] == 'm'
    root = 48 + (r % 12)
    return root, [root, root + (3 if minor else 4), root + 7]

def parse_phrase(s, tonic):
    out = []
    for tok in s.split():
        a, b = tok.split(':')
        out.append((None if a == 'r' else tonic + int(a), float(b)))
    return out

# ---------------- vocals ----------------
VOW = None
def pho(text):
    out = subprocess.run(['espeak-ng', '-v', 'mb-us1', '-q', '--pho', text], capture_output=True, text=True).stdout
    toks = []
    for ln in out.splitlines():
        p = ln.split()
        if not p or p[0] == '_': continue
        toks.append([p[0], int(p[1]) / 1000, len(p) >= 4 and p[2] == '0'])
    return toks

def fit(notes, n, label):
    notes = list(notes)
    sung = lambda: [i for i, (m, b) in enumerate(notes) if m is not None]
    s = sung()
    if len(s) != n: print('  fit', label, len(s), '->', n)
    while len(sung()) > n:
        s = sung(); i, j = s[-1], s[-2]
        if i == j + 1: notes[j] = (notes[j][0], notes[j][1] + notes[i][1]); del notes[i]
        else: notes[i] = (None, notes[i][1])
    while len(sung()) < n:
        s = sung(); k = max(s, key=lambda i: notes[i][1]); m, b = notes[k]
        notes[k:k + 1] = [(m, b / 2), (m, b / 2)]
    return notes

def plan_line(text, notes, t0, spb):
    toks = pho(text); nuc = [i for i, t in enumerate(toks) if t[2]]
    notes = fit(notes, len(nuc), text)
    times = []; pos = t0
    for m, b in notes:
        if m is not None: times.append((pos, b * spb, m))
        pos += b * spb
    onset = [[] for _ in nuc]; coda = [[] for _ in nuc]
    onset[0] = toks[:nuc[0]]; coda[-1] = toks[nuc[-1] + 1:]
    for k in range(1, len(nuc)):
        btw = toks[nuc[k - 1] + 1:nuc[k]]
        if len(btw) >= 2: coda[k - 1] = btw[:1]; onset[k] = btw[1:]
        else: onset[k] = btw
    segs = []
    ons = lambda k: (sum(x[1] for x in onset[k]) * min(1, .11 / max(1e-9, sum(x[1] for x in onset[k])))) if k < len(times) else 0
    for k, (T, D, m) in enumerate(times):
        od = ons(k); sc = od / max(1e-9, sum(x[1] for x in onset[k])) if onset[k] else 1
        t = T - od
        for ph, d, _ in onset[k]: segs.append((ph, t, d * sc, None)); t += d * sc
        nxtT = times[k + 1][0] if k + 1 < len(times) else 1e9
        legato = nxtT - (T + D) < 0.05
        end = (nxtT - ons(k + 1)) if legato else T + D * 0.9
        cd = sum(x[1] for x in coda[k]); csc = min(1, .08 / cd) if cd > 0 else 1
        vend = end - cd * csc
        segs.append((toks[nuc[k]][0], T, max(0.04, vend - T), m))
        t = vend
        for ph, d, _ in coda[k]: segs.append((ph, t, d * csc, None)); t += d * csc
    return segs, times

def mbrola(segs, total, fname):
    segs = sorted(segs, key=lambda s: s[1]); out = []; cur = 0.0; prev = None; prev_end = -9
    for i, (ph, t, d, m) in enumerate(segs):
        if t > cur + 0.004:
            gap = int((t - cur) * 1000)
            while gap > 0: out.append(f'_ {min(gap, 8000)}'); gap -= 8000
            cur = t
        elif t < cur:
            d = max(0.01, d - (cur - t)); t = cur
        ms = max(10, int(round(d * 1000)))
        if m is not None:
            f = hz(m); pts = []
            glide_from = prev if (prev is not None and t - prev_end < 0.3) else None
            for p in range(0, 101, 5):
                tt = p / 100 * d
                if glide_from is not None:
                    g = min(1, tt / min(0.09, d * 0.35))
                    g = g * g * (3 - 2 * g)
                    cents = (glide_from - m) * 100 * (1 - g)
                else:
                    cents = -60 * math.exp(-tt / 0.05)
                cents += min(1, max(0, (tt - 0.22) / 0.25)) * 22 * math.sin(2 * math.pi * 5.3 * tt)
                pts.append(f'{p} {f * 2 ** (cents / 1200):.1f}')
            out.append(f'{ph} {ms} ' + ' '.join(pts)); prev = m; prev_end = t + ms / 1000
        else:
            nm = next((s[3] for s in segs[i:i + 4] if s[3] is not None), prev)
            out.append(f'{ph} {ms}' + (f' 50 {hz(nm):.1f}' if nm is not None else ''))
        cur = t + ms / 1000
    gap = max(10, int((total - cur) * 1000))
    while gap > 0: out.append(f'_ {min(gap, 8000)}'); gap -= 8000
    open('tmp.pho', 'w').write('\n'.join(out) + '\n')
    subprocess.run(['mbrola', '-e', '/usr/share/mbrola/us1/us1', 'tmp.pho', fname], check=True)
    x, fs = sf.read(fname)
    return x.astype(np.float64), fs

def smooth_voice(x, fs):
    """WORLD re-synthesis with a smoothed pitch line: removes jitter and joins notes."""
    f0, t = pw.dio(x, fs, frame_period=5.0, f0_floor=120, f0_ceil=700)
    f0 = pw.stonemask(x, f0, t, fs)
    sp = pw.cheaptrick(x, f0, t, fs); ap = pw.d4c(x, f0, t, fs)
    v = f0 > 0
    lf = np.where(v, np.log(np.maximum(f0, 1)), 0)
    # fill short unvoiced gaps (<40ms) so pitch line flows through consonants
    idx = np.arange(len(f0)); vi = idx[v]
    if len(vi) > 2:
        interp = np.interp(idx, vi, lf[vi])
        gap = np.zeros(len(f0), bool); i = 0
        while i < len(f0):
            if not v[i]:
                j = i
                while j < len(f0) and not v[j]: j += 1
                if 0 < i and j < len(f0) and (j - i) <= 8: gap[i:j] = True
                i = j
            else: i += 1
        lf2 = medfilt(np.where(v, lf, interp), 5)
        k = np.exp(-0.5 * (np.arange(-6, 7) / 2.5) ** 2); k /= k.sum()
        lfs = np.convolve(lf2, k, 'same')
        f0n = np.where(v | gap, np.exp(lfs), 0)
        ap = np.where(gap[:, None], np.minimum(ap, 0.6), ap)
    else:
        f0n = f0
    ap = np.clip(ap * 1.05 + 0.02, 0, 1)  # a touch of breath
    y = pw.synthesize(f0n, sp, ap, fs, 5.0)
    return y

def harmony_note(m, tonic, scale):
    rel = m - tonic; o, pc = divmod(rel, 12)
    sc = SCALES[scale]
    if pc not in sc: return m + 3
    d = sc.index(pc) + 2
    return tonic + 12 * o + sc[d % 7] + 12 * (d // 7)

# ---------------- backing ----------------
rng = np.random.default_rng(5)
def filt(x, f, kind='low', order=2):
    f = min(f, FS / 2 * 0.95); b, a = butter(order, f / (FS / 2), kind); return lfilter(b, a, x)
def envl(n, a, r):
    t = np.arange(n) / FS; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)
def saw(f, n, ph=0.0):
    t = np.arange(n) / FS; return 2 * ((f * t + ph) % 1) - 1
def sq(f, n):
    t = np.arange(n) / FS; return np.sign(np.sin(2 * np.pi * f * t))
class Track:
    def __init__(s, secs): s.x = np.zeros(int(secs * FS) + FS)
    def add(s, sig, t, g=1.0):
        i = int(round(t * FS))
        if i < 0: sig = sig[-i:]; i = 0
        n = min(len(sig), len(s.x) - i)
        if n > 0: s.x[i:i + n] += sig[:n] * g
def kick(hard=1.0):
    n = int(.4 * FS); t = np.arange(n) / FS; f = 45 + 130 * np.exp(-t / .035)
    return np.sin(2 * np.pi * np.cumsum(f) / FS) * np.exp(-t / (.14 * hard)) + filt(rng.standard_normal(n), 3000, 'high') * envl(n, .0005, .004) * .3
def clap():
    n = int(.3 * FS); x = filt(rng.standard_normal(n), 1200, 'high') * envl(n, .001, .09) * .55
    for d in (.008, .016): x[int(d * FS):] += filt(rng.standard_normal(n - int(d * FS)), 1200, 'high') * envl(n - int(d * FS), .0005, .01) * .4
    return x
def snare():
    n = int(.2 * FS); t = np.arange(n) / FS
    return filt(rng.standard_normal(n), 1800, 'high') * envl(n, .001, .05) * .45 + np.sin(2 * np.pi * 190 * t) * envl(n, .001, .04) * .3
def rim():
    n = int(.06 * FS); return filt(rng.standard_normal(n), 2500, 'band' if False else 'high') * envl(n, .0005, .01) * .35
def hat(o=False):
    n = int((.25 if o else .05) * FS); return filt(rng.standard_normal(n), 8000, 'high') * envl(n, .001, .08 if o else .014) * .22
def crash():
    n = int(1.8 * FS); return filt(rng.standard_normal(n), 5000, 'high') * envl(n, .002, .6) * .3
def sub_drop():
    n = int(1.0 * FS); t = np.arange(n) / FS; f = 30 + 60 * np.exp(-t / .3)
    return np.sin(2 * np.pi * np.cumsum(f) / FS) * envl(n, .01, .5) * .55
def riser(dur):
    n = int(dur * FS); x = rng.standard_normal(n); out = np.zeros(n); seg = int(.05 * FS)
    for i in range(0, n, seg):
        fr = 400 * (20 ** (i / n)); out[i:i + seg] = filt(x[i:i + seg], fr, 'low')
    return out * np.linspace(0, 1, n) ** 2 * .25
def supersaw(notes, dur, cut, g):
    n = int(dur * FS); x = np.zeros(n)
    for m in notes:
        for d in (-0.12, -0.05, 0, 0.05, 0.12): x += saw(hz(m) * 2 ** (d / 12), n, rng.random())
    x = filt(x, cut, 'low')
    e = np.minimum(1, np.arange(n) / FS / .03) * np.minimum(1, (n - np.arange(n)) / FS / .05)
    return x * e * g / (len(notes) * 5) * 3
def pluck(m, dur, g=.12, bright=3000):
    n = int(max(dur, .2) * FS); t = np.arange(n) / FS
    x = saw(hz(m), n) * .6 + sq(hz(m) * 2, n) * .2
    return filt(x, bright) * envl(n, .002, .13) * g
def lead(m, dur, g=.16):
    n = int(dur * FS); x = sq(hz(m), n) * .5 + saw(hz(m) * 1.004, n) * .5
    t = np.arange(n) / FS; x *= 1 + .0 * t
    return filt(x, 4500) * np.minimum(1, t / .01) * np.minimum(1, (n - np.arange(n)) / FS / .04) * g
def bass_note(m, dur, style):
    n = int(dur * FS); t = np.arange(n) / FS
    if style == 'trap':
        n = int(max(dur, .6) * FS); t = np.arange(n) / FS
        f = hz(m) * (1 + .8 * np.exp(-t / .02))
        x = np.tanh(np.sin(2 * np.pi * np.cumsum(f) / FS) * 2.2) * envl(n, .002, .7) * .6
        return x
    if style == 'soft':
        return np.sin(2 * np.pi * hz(m) * t) * envl(n, .01, .9) * .5
    x = filt(saw(hz(m), n), 700) * .5 + np.sin(2 * np.pi * hz(m) * t) * .5
    return x * np.minimum(1, t / .004) * np.minimum(1, (n - np.arange(n)) / FS / .02) * .55

def build(song):
    bpm = song['bpm']; spb = 60 / bpm; tonic = song['tonic']; style = song['style']
    bars = sum(b for _, b in song['struct']); total = bars * 4 * spb + 2.5
    music = Track(total)
    ev = dict(kick=[], clap=[], lead=[], vocal=[], sections=[])
    # ----- timeline
    bar0 = 0; vsegs = []; hsegs = []; chorus_lines = song['lines'].get('chorus', [])
    for sname, nb in song['struct']:
        t_sec = bar0 * 4 * spb; ev['sections'].append([round(t_sec, 4), sname, nb])
        lines = song['lines'].get(sname, [])
        if lines:
            span = max(st + sum(b for _, b in parse_phrase(ph, tonic)) for _, ph, st in lines)
            period = math.ceil(span / 16) * 16
            reps = [r for r in range(0, nb * 4, period) if r + 0 < nb * 4]
            for r in reps:
                for text, ph, st in lines:
                    if r + st >= nb * 4: continue
                    notes = parse_phrase(ph, tonic)
                    segs, times = plan_line(text, notes, (bar0 * 4 + r + st) * spb, spb)
                    vsegs += segs
                    for T, D, m in times: ev['vocal'].append([round(T, 4), round(D, 4), m, sname])
                    if sname == 'chorus':
                        hsegs += [(p, t, d, harmony_note(m, tonic, song['scale']) if m is not None else None) for p, t, d, m in segs]
        # ----- backing per bar
        for b in range(nb):
            gb = bar0 + b; tb = gb * 4 * spb; root, tri = chord(song['prog'][gb % 4]); last = b == nb - 1
            full = sname in ('chorus', 'drop')
            cut = dict(intro=900 + 300 * b, verse=1400, pre=1400 + 900 * b, chorus=4200, drop=5200, outro=1600)[sname]
            padg = dict(intro=.05, verse=.045, pre=.06, chorus=.08, drop=.075, outro=.06)[sname]
            if style == 'soft': padg *= .8; cut *= .7
            music.add(supersaw([m + 12 for m in tri] + ([tri[0] + 24] if full else []), 4 * spb, cut, padg), tb)
            # bass
            if not (sname == 'pre' and last):
                if style == 'trap':
                    for k in (0, 2.5): music.add(bass_note(root - 12 + 12 * (root < 45), 1.4 * spb, 'trap'), tb + k * spb, .9)
                elif style == 'soft':
                    if sname != 'intro' or b >= 2: music.add(bass_note(root - 12, 2 * spb, 'soft'), tb); music.add(bass_note(root - 12, 2 * spb, 'soft'), tb + 2 * spb)
                elif style == 'edm':
                    for k in range(4):
                        music.add(bass_note(root - 12, .45 * spb, 'x'), tb + (k + .5) * spb)
                else:
                    step = .25 if (style == 'boss' and full) else .5
                    for k in np.arange(0, 4, step):
                        music.add(bass_note(root - 12 + (12 if (k % 1 == .5 and style == 'pop') else 0), step * .9 * spb, 'x'), tb + k * spb, .8)
            # arps
            if full or (style == 'soft' and sname != 'intro'):
                seq = [tri[0] + 24, tri[1] + 24, tri[2] + 24, tri[1] + 36]
                step = .5 if style == 'soft' else .25
                for i, k in enumerate(np.arange(0, 4, step)):
                    music.add(pluck(seq[i % 4], step * spb * 1.6, .08 if style != 'soft' else .1), tb + k * spb)
            # drums
            def K(k, g=1.0):
                music.add(kick(), tb + k * spb, .85 * g); ev['kick'].append([round(tb + k * spb, 4), sname])
            def C(k, g=1.0, snr=False):
                music.add(snare() if snr else clap(), tb + k * spb, g); ev['clap'].append([round(tb + k * spb, 4), sname])
            if sname == 'intro':
                for k in np.arange(0, 4, .5): music.add(hat(), tb + k * spb, .7)
                if b >= 2: K(0); K(2)
                if last:
                    for k in np.arange(2, 4, .25): music.add(snare(), tb + k * spb, .2 + .3 * (k - 2))
            elif sname == 'outro':
                if b == 0: K(0); music.add(crash(), tb); music.add(sub_drop(), tb)
                if b == 1: K(0)
            else:
                if style == 'soft':
                    K(0, .7); K(2, .7)
                    for k in (1, 3): music.add(rim(), tb + k * spb, 1.0); ev['clap'].append([round(tb + k * spb, 4), sname])
                    for k in np.arange(0, 4, 1 if sname == 'verse' else .5): music.add(hat(), tb + k * spb, .5)
                elif style == 'trap':
                    K(0); K(2.5)
                    C(2)
                    for k in np.arange(0, 4, .25):
                        if b % 2 == 1 and 3 <= k < 4:
                            for j in range(3): music.add(hat(), tb + (k + j / 12) * spb, .55)
                        else: music.add(hat(), tb + k * spb, .5 if k % .5 == 0 else .3)
                elif style in ('edm', 'boss'):
                    if not (sname == 'pre' and last):
                        for k in range(4): K(k)
                    for k in (1, 3): C(k)
                    for k in range(4): music.add(hat(True), tb + (k + .5) * spb, .6)
                    if style == 'boss' or full:
                        for k in np.arange(0, 4, .25): music.add(hat(), tb + k * spb, .3)
                else:
                    if not (sname == 'pre' and last): K(0); K(2); K(2.5, .7) if full else None
                    C(1); C(3)
                    for k in np.arange(0, 4, .5): music.add(hat(full and k % 1 == .5), tb + k * spb, .55)
                if sname == 'pre' and last:
                    for k in np.arange(0, 4, .25 if style != 'soft' else .5): music.add(snare(), tb + k * spb, .15 + .1 * k)
                if b == 0 and sname in ('chorus', 'drop'):
                    music.add(crash(), tb); music.add(sub_drop(), tb)
            if sname == 'pre' and b == 0 and style != 'soft': music.add(riser(nb * 4 * spb), tb)
        # drop lead = chorus melody up an octave
        if sname == 'drop' and chorus_lines:
            for text, ph, st in chorus_lines:
                pos = (bar0 * 4 + st) * spb
                for m, bb in parse_phrase(ph, tonic):
                    if m is not None:
                        music.add(lead(m + 12, bb * spb * .9), pos); ev['lead'].append([round(pos, 4), round(bb * spb, 4), m + 12])
                    pos += bb * spb
        bar0 += nb
    # ----- vocals
    x, fs = mbrola(vsegs, total, 'lead.wav'); lead_v = smooth_voice(x, fs)
    xh, _ = mbrola(hsegs, total, 'harm.wav') if hsegs else (np.zeros_like(x), fs)
    harm_v = smooth_voice(xh, fs) if hsegs else np.zeros_like(lead_v)
    n = min(len(lead_v), len(harm_v)); v = lead_v[:n] + harm_v[:n] * .38
    v = resample_poly(v, FS // 1000, fs // 1000)
    v = filt(v, 140, 'high')
    dbl = np.interp(np.arange(len(v)) * 1.0025, np.arange(len(v)), v) * .28 + np.interp(np.arange(len(v)) * .9975, np.arange(len(v)), v) * .28
    dry = v + dbl
    d8 = int(spb / 2 * FS * 1.5)  # dotted-eighth echo
    echo = np.zeros_like(dry); echo[d8:] += dry[:-d8] * .22; echo[2 * d8:] += dry[:-2 * d8] * .1
    irn = int(1.4 * FS); ir = rng.standard_normal(irn) * np.exp(-np.arange(irn) / FS / .45)
    ir = filt(ir, 5000); ir /= np.sqrt((ir ** 2).sum())
    wet = np.convolve(dry, ir)[:len(dry)] * .22
    voc = dry * .8 + filt(echo, 4000) + wet
    voc = np.tanh(voc / (np.abs(voc).max() + 1e-9) * 1.6) / np.tanh(1.6)  # gentle compression
    mus = music.x
    # music reverb (light)
    mus = mus + np.convolve(mus, ir[:int(.6 * FS)])[:len(mus)] * .05
    L = max(len(mus), len(voc)); mus = np.pad(mus, (0, L - len(mus))); voc = np.pad(voc, (0, L - len(voc)))
    pk = np.abs(mus + voc * .55).max()
    k = 0.93 / pk
    return mus * k, voc * .55 * k, ev, total

if __name__ == '__main__':
    os.makedirs('out', exist_ok=True)
    only = sys.argv[1:] or [s['id'] for s in SONGS]
    for s in SONGS:
        if s['id'] not in only: continue
        print('song', s['id'])
        mus, voc, ev, total = build(s)
        sf.write(f'out/{s["id"]}-music.wav', mus.astype(np.float32), FS)
        sf.write(f'out/{s["id"]}-voice.wav', voc.astype(np.float32), FS)
        sf.write(f'out/{s["id"]}-mix.wav', (mus + voc).astype(np.float32), FS)
        ev['bpm'] = s['bpm']; ev['length'] = round(sum(b for _, b in s['struct']) * 4 * 60 / s['bpm'], 3)
        json.dump(ev, open(f'out/{s["id"]}-events.json', 'w'))
        print('  len', ev['length'], 'vocal notes', len(ev['vocal']))
