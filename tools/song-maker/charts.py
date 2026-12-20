import json, math
from songs_def import SONGS
P = dict(kitten=dict(gap=.55, hb=1.5, hs=.8, drums='inst_k'),
         cat=dict(gap=.30, hb=1.0, hs=.45, drums='inst_kc_fill'),
         hunter=dict(gap=.20, hb=1.0, hs=.45, drums='all', chords=True))
def build(song, ev, d):
    p = P[d]; spb = 60 / song['bpm']; bar = 4 * spb; g0 = ev.get('grid0', 0)  # time of the first downbeat
    downs = ev.get('downbeats')
    is_down = (lambda t: any(abs(t - d) < 2e-3 for d in downs)) if downs else (lambda t: abs(((t - g0) / bar) - round((t - g0) / bar)) < 1e-3)
    secs = ev['sections']
    def sec_at(t):
        s = secs[0][1]
        for t0, n, nb in secs:
            if t >= t0 - 1e-6: s = n
        return s
    vt = sorted(v[0] for v in ev['vocal'])
    def near_vocal(t, w):
        import bisect; i = bisect.bisect_left(vt, t - w); return i < len(vt) and vt[i] <= t + w
    cand = []
    for T, D, m, s in ev['vocal']: cand.append(dict(t=T, d=D, k=0, m=m, imp=2 + D / spb))
    for T, D, m in ev['lead']: cand.append(dict(t=T, d=D, k=1, m=m, imp=1.8 + D / spb))
    inst = ('intro', 'drop', 'outro')
    for kind, key in ((2, 'kick'), (3, 'clap')):
        for T, s in ev[key]:
            down = is_down(T)
            ok = False
            if p['drums'] == 'inst_k': ok = kind == 2 and s in inst and not near_vocal(T, .5)
            elif p['drums'] == 'inst_kc_fill': ok = (s in inst and not near_vocal(T, .3)) or (kind == 3 and not near_vocal(T, .7))
            else: ok = not near_vocal(T, .22)
            if ok: cand.append(dict(t=T, d=0, k=kind, m=0, imp=1.2 + (.3 if down else 0) if kind == 2 else 1.0))
    cand.sort(key=lambda c: (c['t'], -c['imp']))
    # drop exact duplicates in time (keep most important)
    ded = []
    for c in cand:
        if ded and abs(ded[-1]['t'] - c['t']) < .02:
            if c['imp'] > ded[-1]['imp']: ded[-1] = c
            continue
        ded.append(c)
    cand = ded
    sel = []; last = -9; hold_end = -9
    for i, c in enumerate(cand):
        if c['t'] - last < p['gap'] or c['t'] < hold_end + .15: continue
        if any(cand[j]['imp'] > c['imp'] for j in range(i + 1, len(cand)) if cand[j]['t'] - c['t'] < p['gap']): continue
        hold = c['k'] in (0, 1) and c['d'] >= p['hb'] * spb - 1e-6 and c['d'] >= p['hs']
        c['te'] = c['t'] + c['d'] - min(.12, c['d'] * .2) if hold else 0
        sel.append(c); last = c['t']
        if hold: hold_end = c['te']
    # lanes: melodic notes by pitch, balanced; repeats of a common pitch alternate across its span
    mel = [c for c in sel if c['k'] in (0, 1)]
    cnt = {}
    for c in mel: cnt[c['m']] = cnt.get(c['m'], 0) + 1
    span = {}; cum = 0; N = max(1, len(mel))
    for m in sorted(cnt):
        k = cnt[m]; span[m] = (min(3, math.floor(cum / N * 4)), min(3, math.floor((cum + k - 1) / N * 4))); cum += k
    seen = {}
    for c in mel:
        lo, hi = span[c['m']]; k = seen.get(c['m'], 0); seen[c['m']] = k + 1; c['lane'] = lo + k % (hi - lo + 1)
    prev = None
    flip = 0
    for c in sel:
        if c['k'] in (2, 3) and ev.get('balance_drums'): flip ^= 1  # imported songs: drums alternate between two lanes
        if c['k'] == 2: c['lane'] = flip if ev.get('balance_drums') else 0
        if c['k'] == 3: c['lane'] = 3 - flip if ev.get('balance_drums') else 3
        if c['k'] in (2, 3) and prev is not None and prev['lane'] == c['lane'] and c['t'] - prev['t'] < .35:
            c['lane'] = 1 if c['lane'] == 0 else 2
        prev = c
    out = [[round(c['t'], 3), c['lane'], round(c['te'], 3) if c['te'] else 0, c['k'], c['m']] for c in sel]
    if p.get('chords'):
        kicks = set(round(T, 2) for T, s in ev['kick'] if s in ('chorus', 'drop'))
        extra = []
        for c in sel:
            if c['k'] == 0 and not c['te'] and round(c['t'], 2) in kicks and is_down(c['t']):
                extra.append([round(c['t'], 3), 0 if c['lane'] >= 2 else 3, 0, 2, 0])
        out += extra; out.sort()
    return out
def main():
    res = []
    for s in SONGS:
        ev = json.load(open(f'out/{s["id"]}-events.json'))
        entry = dict(id=s['id'], name=s['name'], color=s['color'], icon=s['icon'], bpm=s['bpm'], length=ev['length'],
                     sections=ev['sections'], charts={d: build(s, ev, d) for d in P})
        res.append(entry)
        print(s['id'].ljust(7), {d: (len(c), sum(1 for n in c if n[2]), [sum(1 for n in c if n[1] == l) for l in range(4)]) for d, c in entry['charts'].items()})
    json.dump(res, open('out/songs.json', 'w'), separators=(',', ':'))
    print('bytes', len(open('out/songs.json').read()))

if __name__ == '__main__':
    main()
