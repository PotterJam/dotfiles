"""Pinned searches for the A / B variants.  python3 r15_search.py <tag> [iters]  -> results9/<tag>.json
Pins: ^ on 19, $ on 21 (nav layer); ? not on 17 (unless q17 allowed); parent A = X15 with variant X (loose), parent B = MS18 with variant XS (strict).
Budget kinds: dist k = symbols at a different key than in the parent; flash m = symbols moved from the flashed layer."""
import io, contextlib, json, random, sys, time, os
from multiprocessing import Pool
with contextlib.redirect_stdout(io.StringIO()):
    from r15_lay import *
sc = make_sc3('A')
PARENT = {'A': (X15, 'X'), 'B': (MS18, 'XS')}
def pins_ok(l, pins, q17):
    p = pos(l)
    return (not pins or (p['^'] == 19 and p['$'] == 21)) and (q17 or p['?'] != 17)
def dist(l, par): 
    a, b = pos(l), pos(par); return sum(1 for c in SYMSET if a[c] != b[c])
def obj(l, par, vn, kind, k):
    ex = (dist(l, par) if kind == 'dist' else moves_vs(l, FLASH)) - k
    return sc.score(l) + 500 * max(0, ex) + 500 * violations(l, VAR[vn]['learn'])
def descend(l, par, vn, kind, k, pins, q17, rng):
    v = VAR[vn]; slots = [p for p in LEFT_SLOTS + RIGHT[31] + extra_v(v) if p != 55 and not (pins and p in (19, 21))]; cur = obj(l, par, vn, kind, k)
    while True:
        cand = [(x, y) for i, x in enumerate(slots) for y in slots[i + 1:] if not (l[x] is None and l[y] is None)]; rng.shuffle(cand); imp = False
        for x, y in cand:
            t = list(l); t[x], t[y] = t[y], t[x]
            if not legal8(t, vn) or not pins_ok(t, pins, q17): continue
            o = obj(t, par, vn, kind, k)
            if o < cur - 1e-9: l, cur, imp = t, o, True
        if not imp: return l, cur
def starts(side, pins, q17):
    par, vn = PARENT[side]; S = [LAY[n] for n in (('A1', 'A2') if side == 'A' else ('B1', 'B2'))] if pins and not q17 else []
    t = list(par)
    if pins:                                                   # parent with the nav pins applied by swapping
        for ch, q in (('^', 19), ('$', 21)):
            p = pos(t)[ch]; o = t[q]; t[q] = ch; t[p] = o
        if legal8(t, vn) and pins_ok(t, pins, q17): S.append(t)
    if not pins: S.append(t)
    return [s for s in S if legal8(s, vn) and pins_ok(s, pins, q17)]
def task(job):
    side, pins, q17, kind, k, seed, iters = job[:7]; par, vn = PARENT[side]; rng = random.Random(seed); v = VAR[vn]
    S = starts(side, pins, q17) + ([job[7]] if len(job) > 7 else []); l0 = min(S, key=lambda s: obj(s, par, vn, kind, k))
    slots = [p for p in LEFT_SLOTS + RIGHT[31] + extra_v(v) if p != 55 and not (pins and p in (19, 21))]
    l, cur = descend(list(l0), par, vn, kind, k, pins, q17, rng); best = (cur, l)
    for it in range(iters):
        t = list(best[1])
        for _ in range(rng.choice((2, 3))):
            x, y = rng.sample(slots, 2); t[x], t[y] = t[y], t[x]
        if not (legal8(t, vn) and pins_ok(t, pins, q17)): continue
        t, o = descend(t, par, vn, kind, k, pins, q17, rng)
        if o < best[0] - 1e-9: best = (o, t)
    s = best[1]
    return dict(job=dict(side=side, pins=pins, q17=q17, kind=kind, k=k), layout=s, score=sc.score(s), dist=dist(s, par), mv=moves_vs(s, FLASH), viol=violations(s, v['learn']), qpos=pos(s)['?'])
def jobs_main(iters):
    J = []
    for side, flash in (('A', (15, 16, 18, 22)), ('B', (18, 19, 20, 22))):
        for k in (4, 5, 6, 8, 10, 12): J.append((side, True, False, 'dist', k, 97000 + k, iters))
        for m in flash: J.append((side, True, False, 'flash', m, 97100 + m, iters))
        par = flash[0]
        for m in (par, 30): J.append((side, True, True, 'flash', m, 97200 + m, iters))          # pins only, ? free
    return J
if __name__ == '__main__':
    tag = sys.argv[1]; iters = int(sys.argv[2]); os.makedirs('results9', exist_ok=True)
    jobs = jobs_main(iters); t0 = time.time(); res = []
    with Pool(2) as p:
        for r in p.imap_unordered(task, jobs):
            res.append(r); print('%5.0fs %.2f dist %d mv %d viol %d ? on %d %s' % (time.time() - t0, r['score'], r['dist'], r['mv'], r['viol'], r['qpos'], r['job']), flush=True)
            json.dump(res, open('results9/%s.json' % tag, 'w'))
