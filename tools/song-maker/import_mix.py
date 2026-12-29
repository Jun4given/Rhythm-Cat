"""Build note charts for finished mixes listed in mixes_def.py.
Unlike import_song.py, the vocals are not split out: the song plays as the one file, and a miss
dips the whole song. Reads ../../songs/<id>.mp3, saves the analysis to imported/<id>.json, and adds
or replaces the song in ../../index.html, just before the boss song.
Needs: pip install librosa numpy
How it works: a constant beat grid is fitted to the tracked beats; drum hits come from the
percussive part (low band = kick, high band = clap); melody notes come from onsets in the
harmonic part, with pitch from pYIN (voiced -> sung note, otherwise lead). Every note is
snapped to the 16th-note grid. Sections: intro before the singing starts, outro after it
ends, louder bars = chorus, quieter = verse, bars with no singing in the middle = drop."""
import json, os, sys
import numpy as np, librosa
from mixes_def import MIXES
from charts import build, P
import re

SR, HOP = 22050, 256

def grid_fit(y):
    """Find the constant tempo and beat phase whose 8th-note grid lands on the strongest onsets."""
    env = librosa.onset.onset_strength(y=y, sr=SR, hop_length=HOP); n = len(env)
    est = float(librosa.feature.tempo(onset_envelope=env, sr=SR, hop_length=HOP)[0])
    best = (-1, 0, 0)
    for c in {est / 2, est, est * 2}:
        if not 85 <= c <= 175: continue
        for bpm in np.arange(round(c) - 4, round(c) + 4.01, .25):
            spb = 60 / bpm
            for ph in np.arange(0, spb / 2, .005):
                i = np.round((np.arange(ph, n * HOP / SR, spb / 2)) * SR / HOP).astype(int); i = i[i < n]
                sc = env[i].mean()
                if sc > best[0]: best = (sc, bpm, ph)
    _, bpm, ph = best; spb = 60 / bpm
    def qmean(p):
        i = np.round(np.arange(p, n * HOP / SR, spb) * SR / HOP).astype(int); return env[i[i < n]].mean()
    t0 = ph if qmean(ph) >= qmean(ph + spb / 2) else ph + spb / 2
    bpm = float(bpm); bpm = int(bpm) if bpm.is_integer() else bpm
    return bpm, spb, t0, best[0]

def onsets(env, delta):
    pk = librosa.util.peak_pick(env, pre_max=3, post_max=3, pre_avg=8, post_avg=8, delta=delta, wait=6)
    return librosa.frames_to_time(pk, sr=SR, hop_length=HOP)

def analyze(path):
    y, _ = librosa.load(path, sr=SR, mono=True)
    length = round(len(y) / SR, 3)
    bpm, spb, t0, err = grid_fit(y)
    q = spb / 4
    snap = lambda t: round(t0 + round((t - t0) / q) * q, 3)
    H, P = librosa.effects.hpss(y)
    S = np.abs(librosa.stft(P, n_fft=2048, hop_length=HOP)); f = librosa.fft_frequencies(sr=SR, n_fft=2048)
    def band(lo, hi):
        e = np.maximum(0, np.diff(np.log1p(S[(f >= lo) & (f < hi)]), axis=1)).sum(0)
        e = np.concatenate([[0], e]); return e / (e.max() + 1e-9)
    def on_beats(ts, keep):  # hits that sit on a beat, snapped to it; keep(beat index) filters which beats
        out = set()
        for t in ts:
            k = round((t - t0) / spb)
            if abs(t - (t0 + k * spb)) < .05 and keep(k): out.add(round(t0 + k * spb, 3))
        return sorted(out)
    kick = on_beats(onsets(band(30, 150), .15), lambda k: True)
    clap = on_beats(onsets(band(1500, 6000), .15), lambda k: k % 4 == 3)  # one clap per bar, on beat 4
    # melody
    oenv = librosa.onset.onset_strength(y=H, sr=SR, hop_length=HOP)
    mel_on = sorted(set(snap(t) for t in librosa.onset.onset_detect(onset_envelope=oenv, sr=SR, hop_length=HOP, units='time', delta=.12)))
    f0, vflag, vprob = librosa.pyin(H, fmin=110, fmax=880, sr=SR, frame_length=2048, hop_length=HOP)
    ft = librosa.times_like(f0, sr=SR, hop_length=HOP)
    midi = librosa.hz_to_midi(np.where(vflag, f0, np.nan))
    chroma = librosa.feature.chroma_cqt(y=H, sr=SR, hop_length=HOP)
    def seg(a, b): return (ft >= a) & (ft < b)
    vocal, lead = [], []
    for i, t in enumerate(mel_on):
        nxt = mel_on[i + 1] if i + 1 < len(mel_on) else length
        d = min(nxt - t, 4 * spb)
        m = seg(t + .03, t + min(d, .3))
        if not m.any(): continue
        vf = vflag[m].mean()
        if vf > .5:
            pitch = int(round(np.nanmedian(midi[m])))
            # held while still voiced near this pitch
            end = t + .1
            for k in np.where(ft >= t)[0]:
                if ft[k] >= t + d or not vflag[k] or abs(midi[k] - pitch) > 1.5: break
                end = ft[k]
            vocal.append([t, round(max(q, round((end - t) / q) * q), 3), pitch])
        else:
            pc = int(np.argmax(chroma[:, m].mean(1)))
            lead.append([t, round(min(d, spb), 3), 60 + pc])
    # sections by bar
    bar = 4 * spb; nb = int(np.ceil((length - t0) / bar))
    rms = librosa.feature.rms(y=y, hop_length=HOP)[0]; rt = librosa.times_like(rms, sr=SR, hop_length=HOP)
    E, V = [], []
    for b in range(nb):
        a = t0 + b * bar; m = (rt >= a) & (rt < a + bar); n = seg(a, a + bar)
        E.append(rms[m].mean() if m.any() else 0); V.append(vflag[n].mean() if n.any() else 0)
    sung = [b for b in range(nb) if V[b] > .25]
    first, last = (sung[0], sung[-1]) if sung else (0, nb - 1)
    first = min(first, 8); mid = E[first:last + 1]; thr = np.median(mid) if mid else 0
    lab = []
    for b in range(nb):
        if b < first: lab.append('intro')
        elif b > last: lab.append('outro')
        elif V[b] < .1: lab.append('drop')
        else: lab.append('chorus' if E[b] >= thr else 'verse')
    sections = []
    for b, l in enumerate(lab):
        if sections and sections[-1][1] == l: sections[-1][2] += 1
        else: sections.append([round(0.0 if b == 0 else t0 + b * bar, 4), l, 1])
    def sec_at(t):
        s = sections[0][1]
        for a, n, _ in sections:
            if t >= a - 1e-6: s = n
        return s
    ev = dict(length=length, sections=sections,
              vocal=[[t, d, m, sec_at(t)] for t, d, m in vocal if t < length - .5],
              lead=[[t, d, m] for t, d, m in lead if t < length - .5],
              kick=[[t, sec_at(t)] for t in kick if 0 < t < length - .5],
              clap=[[t, sec_at(t)] for t in clap if 0 < t < length - .5])
    print(os.path.basename(path), 'bpm', bpm, 'grid fit %.2f' % err, {k: len(v) for k, v in ev.items() if isinstance(v, list)})
    return bpm, ev

def add_to_index(entry):
    p = '../../index.html'; html = open(p).read()
    m = re.search(r'const SONGS=(\[.*?\]);\n', html, re.S); songs = json.loads(m.group(1)); old = m.group(1)
    blob = json.dumps(entry, separators=(',', ':'))
    if any(x['id'] == entry['id'] for x in songs):
        i = next(i for i, x in enumerate(songs) if x['id'] == entry['id'])
        a = old.index('{"id":"%s"' % entry['id']); b = old.index('{"id":"%s"' % songs[i + 1]['id']) - 1 if i + 1 < len(songs) else len(old) - 1
        new = old[:a] + blob + old[b:]
    else:
        a = old.index('{"id":"boss"'); new = old[:a] + blob + ',' + old[a:]
    assert [x['id'] for x in json.loads(new)] is not None
    open(p, 'w').write(html.replace(old, new, 1))

if __name__ == '__main__':
    os.makedirs('imported', exist_ok=True)
    only = sys.argv[1:]
    for s in MIXES:
        if only and s['id'] not in only: continue
        bpm, ev = analyze(f'../../songs/{s["id"]}.mp3'); ev['bpm'] = bpm; ev['balance_drums'] = True
        json.dump(ev, open(f'imported/{s["id"]}.json', 'w'), separators=(',', ':'))
        song = dict(s, bpm=bpm)
        entry = dict(id=s['id'], name=s['name'], color=s['color'], icon=s['icon'], bpm=bpm, length=ev['length'], mix=1,
                     sections=ev['sections'], charts={d: build(song, ev, d) for d in P})
        print(s['id'].ljust(9), {d: len(c) for d, c in entry['charts'].items()})
        add_to_index(entry)
