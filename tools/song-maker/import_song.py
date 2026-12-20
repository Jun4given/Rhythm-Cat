"""Import a finished song (MP3/WAV, e.g. from another music AI) into Rhythm Cat.

    python3 import_song.py song.mp3 --id golden --name "Golden Anthem" --color "#ffb800" --icon sun

Steps: split vocals/music (audio-separator, MDX model), find tempo and beat grid, detect sung notes and drum hits,
label sections, build Kitten/Cat/Hunter charts, write songs/<id>-music.mp3 + songs/<id>-voice.mp3,
and add or replace the song in index.html. Analysis is saved to imported/<id>.json.
Needs: pip install librosa audio-separator audioread onnxruntime; apt ffmpeg.
"""
import argparse, json, os, re, subprocess, sys, glob
import numpy as np, librosa
import scipy.signal as ss
from charts import build, P

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SR = 22050; HOP = 256

def separate(src, work):
    os.makedirs(work, exist_ok=True)
    have = glob.glob(os.path.join(work, '*(Vocals)*')) and glob.glob(os.path.join(work, '*(Instrumental)*'))
    if not have:
        subprocess.run(['audio-separator', src, '-m', 'UVR-MDX-NET-Inst_HQ_3.onnx', '--output_dir', work,
                        '--model_file_dir', os.path.join(work, 'models')], check=True)
    return glob.glob(os.path.join(work, '*(Instrumental)*'))[0], glob.glob(os.path.join(work, '*(Vocals)*'))[0]

def rms_frames(y): return librosa.feature.rms(y=y, frame_length=1024, hop_length=HOP)[0]

def analyze(src, inst_p, voc_p):
    orig, _ = librosa.load(src, sr=SR, mono=True); inst, _ = librosa.load(inst_p, sr=SR, mono=True); voc, _ = librosa.load(voc_p, sr=SR, mono=True)
    n = min(len(orig), len(inst), len(voc)); orig, inst, voc = orig[:n], inst[:n], voc[:n]
    # --- beat grid: tempo from the beat tracker, then the phase is fitted to the drums window by window,
    #     so a stutter edit or tracker slip in the song can't drag the grid off the beat.
    perc = librosa.effects.percussive(inst)
    _, beats0 = librosa.beat.beat_track(y=orig, sr=SR, units='time', hop_length=HOP)
    spb0 = float(np.median(np.diff(beats0)))
    oh = 128; S = np.abs(librosa.stft(perc, n_fft=2048, hop_length=oh)) ** 2; fq = librosa.fft_frequencies(sr=SR, n_fft=2048)
    e = np.log1p(S[(fq >= 30) & (fq < 200)].sum(0)); low = np.maximum(0, np.diff(e, prepend=e[0])); low /= low.max() + 1e-9
    ot = lambda t: low[np.clip(np.round(np.asarray(t) * SR / oh).astype(int), 0, len(low) - 1)]
    dur = n / SR
    def fit(spb, a=0.0, z=None, phases=None):
        z = dur if z is None else z; best = (-1, 0)
        for ph in (np.arange(0, spb, 0.002) if phases is None else phases):
            t = ph + np.arange(np.ceil((a - ph) / spb), np.floor((z - ph) / spb) + 1) * spb
            sc = float(ot(t).sum())
            if sc > best[0]: best = (sc, ph)
        return best
    cands = [(fit(sp), sp) for sp in spb0 * (1 + np.linspace(-0.01, 0.01, 101))]
    (_, phase0), spb = max(cands, key=lambda x: x[0][0]); bpm = 60 / spb
    # small per-window nudges (never more than 30 ms) for songs that breathe a little
    beats = []; WIN = 16
    for a in np.arange(0, dur, WIN * spb):
        k0 = int(np.ceil((a - phase0) / spb)); base = phase0 + k0 * spb
        _, ph = fit(spb, a, a + WIN * spb, phases=phase0 + np.arange(-0.03, 0.0301, 0.002))
        for k in range(WIN):
            t = ph + (k0 + k) * spb
            if 0 <= t < dur and t < a + WIN * spb + 0.05 and (not beats or t - beats[-1] > spb * 0.6): beats.append(t)
    beats = np.array(beats)
    jumps = [round(float(beats[i]), 2) for i in range(1, len(beats)) if abs(beats[i] - beats[i - 1] - spb) > 0.02]
    # --- downbeats: per 16-beat window, the bar phase with the strongest low-end hits
    P_ = np.abs(librosa.stft(perc, n_fft=2048, hop_length=HOP)) ** 2
    freqs = librosa.fft_frequencies(sr=SR, n_fft=2048)
    def band_env(lo, hi):
        e = np.log1p(P_[(freqs >= lo) & (freqs < hi)].sum(0)); d = np.maximum(0, np.diff(e, prepend=e[0])); return d / (d.max() + 1e-9)
    kick_env, snare_env = band_env(30, 150), band_env(150, 400) * 0.5 + band_env(1500, 5000) * 0.5
    ft = librosa.frames_to_time(np.arange(len(kick_env)), sr=SR, hop_length=HOP)
    def env_at(env, t): i = int(round(t * SR / HOP)); return env[max(0, i - 2):i + 3].max() if 0 <= i < len(env) else 0
    phase = max(range(4), key=lambda p: sum(env_at(kick_env, beats[i]) for i in range(p, len(beats), 4)))
    downs = beats[phase::4]; bar = 4 * spb
    pre = [downs[0] - bar * k for k in range(1, 8) if downs[0] - bar * k > -0.05]
    downs = np.concatenate([sorted(pre), downs])
    g0 = float(downs[0])
    act = np.where(rms_frames(orig) > 0.01)[0]; end = librosa.frames_to_time(act[-1], sr=SR, hop_length=HOP) + 0.3 if len(act) else dur
    allb = np.concatenate([np.arange(downs[0], beats[0] - 1e-6, spb), beats]) if downs[0] < beats[0] - 0.01 else beats
    def snap(t, div, tol):
        i = np.searchsorted(allb, t) - 1
        if i < 0: i = 0
        b0 = allb[i]; step = (allb[i + 1] - b0 if i + 1 < len(allb) else spb) / div
        g = b0 + round((t - b0) / step) * step
        return g if abs(g - t) <= tol else None
    # --- sections per bar from vocal and total loudness
    downs = downs[downs < end]; nbars = len(downs); vr, tr = [], []
    for b in range(nbars):
        a, z = int(max(0, downs[b]) * SR), int((downs[b + 1] if b + 1 < nbars else end) * SR)
        vr.append(float(np.sqrt(np.mean(voc[a:z] ** 2))) if z > a else 0); tr.append(float(np.sqrt(np.mean(orig[a:z] ** 2))) if z > a else 0)
    vocal_bar = [v > 0.02 for v in vr]; vb = [i for i, v in enumerate(vocal_bar) if v]
    loud = np.percentile([tr[i] for i in vb], 55) if vb else 1
    names = []
    for i in range(nbars):
        if not vocal_bar[i]: names.append('intro' if (not vb or i < vb[0]) else 'outro' if i > vb[-1] else 'drop')
        else: names.append('chorus' if tr[i] >= loud else 'verse')
    for i in range(1, nbars - 1):  # smooth one-bar flips
        if names[i - 1] == names[i + 1] != names[i] and vocal_bar[i - 1] == vocal_bar[i] == vocal_bar[i + 1]: names[i] = names[i - 1]
    sections = []
    for i, nm in enumerate(names):
        if sections and sections[-1][1] == nm: sections[-1][2] += 1
        else: sections.append([round(max(0.0, float(downs[i])), 4), nm, 1])
    sec_at = lambda t: next((s[1] for s in reversed(sections) if t >= s[0] - 1e-6), sections[0][1])
    # --- sung notes: onsets + pitch on the vocal stem
    f0, vflag, vprob = librosa.pyin(voc, fmin=110, fmax=1100, sr=SR, hop_length=HOP, frame_length=2048)
    vr_f = rms_frames(voc)[:len(f0)]; voiced = vflag & (vprob > 0.3) & (vr_f > 0.01)
    on = librosa.onset.onset_detect(y=voc, sr=SR, hop_length=HOP, units='frames', backtrack=False, delta=0.04, wait=4)
    starts = sorted(set(on.tolist()))
    run_starts = [i for i in range(1, len(voiced)) if voiced[i] and not voiced[i - 1]]
    for r in run_starts:  # voiced phrases that begin without a detected onset
        if not starts or min(abs(r - s) for s in starts) > 13: starts.append(r)
    starts = sorted(starts); notes = []
    for k, s in enumerate(starts):
        e = starts[k + 1] if k + 1 < len(starts) else len(voiced)
        seg = np.where(voiced[s:min(e, s + 400)])[0]
        if len(seg) < 4: continue
        last = s + seg[-1]; gaps = np.where(np.diff(seg) > 15)[0]
        if len(gaps): last = s + seg[gaps[0]]
        T = librosa.frames_to_time(s, sr=SR, hop_length=HOP); D = librosa.frames_to_time(last - s + 1, sr=SR, hop_length=HOP)
        if D < 0.08: continue
        m = int(round(np.median(librosa.hz_to_midi(f0[s:last + 1][voiced[s:last + 1]]))))
        Ts = snap(T, 4, 0.05)
        notes.append([round(Ts if Ts is not None else T, 4), round(D, 4), m])
    vocal = [[T, D, m, sec_at(T)] for T, D, m in notes]
    # --- drum hits on the music stem, snapped to eighth notes
    def hits(env, thr, div=2):
        pk = librosa.util.peak_pick(env, pre_max=4, post_max=4, pre_avg=12, post_avg=12, delta=thr, wait=8)
        out = []
        for i in pk:
            g = snap(ft[i], div, 0.06)
            if g is not None and (not out or g - out[-1] > spb * 0.4): out.append(round(g, 4))
        return out
    kick = [[t, sec_at(t)] for t in hits(kick_env, 0.12) if t < end]
    clap = [[t, sec_at(t)] for t in hits(snare_env, 0.15, 1) if t < end]
    info = dict(bpm=round(bpm, 3), grid_jumps=jumps, grid0=round(g0, 4), length=round(end, 3),
                vocal_notes=len(vocal), kicks=len(kick), claps=len(clap), sections=[(s[1], s[2]) for s in sections])
    ev = dict(sections=sections, kick=kick, clap=clap, lead=[], vocal=vocal, bpm=round(bpm, 3), length=round(end, 3), grid0=round(g0, 4),
              downbeats=[round(float(d), 4) for d in downs], balance_drums=True)
    return ev, info

def upsert(entry):
    p = os.path.join(ROOT, 'index.html'); s = open(p).read()
    m = re.search(r'const SONGS=(\[.*?\]);\n', s, flags=re.S); songs = json.loads(m.group(1))
    songs = [x for x in songs if x['id'] != entry['id']]
    at = next((i for i, x in enumerate(songs) if x['id'] == 'boss'), len(songs))  # the boss song stays last
    songs.insert(at, entry)
    s = s[:m.start()] + 'const SONGS=' + json.dumps(songs, separators=(',', ':')) + ';\n' + s[m.end():]
    open(p, 'w').write(s)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('--id', required=True); ap.add_argument('--name', required=True)
    ap.add_argument('--color', default='#ffd23f'); ap.add_argument('--icon', default='paw'); ap.add_argument('--work', default=None)
    a = ap.parse_args(); work = a.work or os.path.join(HERE, 'out', 'import-' + a.id)
    inst, voc = separate(a.src, work)
    ev, info = analyze(a.src, inst, voc); print(json.dumps(info, indent=1))
    song = dict(id=a.id, bpm=ev['bpm'])
    entry = dict(id=a.id, name=a.name, color=a.color, icon=a.icon, bpm=ev['bpm'], length=ev['length'], sections=ev['sections'],
                 charts={d: build(song, ev, d) for d in P}, imported=True)
    for d, c in entry['charts'].items():
        print(d, 'notes', len(c), 'holds', sum(1 for x in c if x[2]), 'lanes', [sum(1 for x in c if x[1] == l) for l in range(4)])
    os.makedirs(os.path.join(HERE, 'imported'), exist_ok=True)
    json.dump(dict(meta=dict(id=a.id, name=a.name, color=a.color, icon=a.icon, source=os.path.basename(a.src)), info=info, events=ev),
              open(os.path.join(HERE, 'imported', a.id + '.json'), 'w'))
    for k, f in (('music', inst), ('voice', voc)):
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-t', str(ev['length'] + 1.5), '-ac', '1', '-b:a', '96k',
                        os.path.join(ROOT, 'songs', f'{a.id}-{k}.mp3')], check=True)
    upsert(entry); print('index.html updated. Now add', a.id, 'to SONGS in sw.js and bump VERSION.')

if __name__ == '__main__':
    main()
