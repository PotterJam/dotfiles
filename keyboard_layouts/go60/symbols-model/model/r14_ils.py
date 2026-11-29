"""Hard-budget local search for the row-5-out round.  python3 r14_ils.py <tag> [var:m,m,..;var:m..]   -> results8/<tag>.json
Start for each (variant, budget) = best legal layout in the pool (annealing results + every earlier layout repaired into the variant) by score + 500*excess moves."""
import io, contextlib, json, random, sys, time, glob, os
from multiprocessing import Pool
with contextlib.redirect_stdout(io.StringIO()):
    from exp8 import *
sc = make_sc3('A')
DEF = {'M': (7, 9, 10, 12, 13, 14, 15, 16, 18, 20), 'MS': (12, 15, 18, 20, 22), 'N': (9, 12, 15, 18), 'NS': (15, 18, 20), 'X': (9, 12, 15, 18), 'XS': (15, 18, 20, 22)}
def obj(sym, vn, m): return sc.score(sym) + 500 * max(0, moves_vs(sym, FLASH) - m) + 500 * violations(sym, VAR[vn]['learn'])
def descend(sym, vn, m, rng):
    v = VAR[vn]; slots = [p for p in LEFT_SLOTS + RIGHT[31] + extra_v(v) if p != 55]; cur = obj(sym, vn, m)
    while True:
        cand = [(x, y) for i, x in enumerate(slots) for y in slots[i + 1:] if not (sym[x] is None and sym[y] is None)]; rng.shuffle(cand); imp = False
        for x, y in cand:
            t = list(sym); t[x], t[y] = t[y], t[x]
            if not legal8(t, vn): continue
            o = obj(t, vn, m)
            if o < cur - 1e-9: sym, cur, imp = t, o, True
        if not imp: return sym, cur
def task(job):
    vn, m, seed, start, iters = job; rng = random.Random(seed); v = VAR[vn]
    slots = [p for p in LEFT_SLOTS + RIGHT[31] + extra_v(v) if p != 55]
    sym, cur = descend(list(start), vn, m, rng); best = (cur, sym)
    for it in range(iters):
        t = list(best[1])
        for _ in range(rng.choice((2, 3))):
            x, y = rng.sample(slots, 2); t[x], t[y] = t[y], t[x]
        if not legal8(t, vn): continue
        t, o = descend(t, vn, m, rng)
        if o < best[0] - 1e-9: best = (o, t)
    s = best[1]
    return dict(job=dict(var=vn, m=m, seed=seed), layout=s, score=sc.score(s), mv=moves_vs(s, FLASH), viol=violations(s, v['learn']), feas=legal8(s, vn))
def raw_layouts():
    out = []
    for n in ('main', 'left', 'seeds', 'xseeds', 'ils', 'ils2', 'ils3', 'ils4', 'polish7'):
        out += [r['layout'] for r in load7(n)]
    for f in ('picks_loose.json', 'picks_other.json', 'picks_final.json', 'picks.json'):
        try: out += list(json.load(open('results7/' + f)).values())
        except Exception: pass
    import layouts
    out += [layouts.get(n) for n in layouts.NAMED]
    return out
def pool_for(vn, extra_tags=()):
    rng = random.Random(1); P = []; seen = set()
    cand = [r['layout'] for t in ('main',) + tuple(extra_tags) for r in load8(t)]
    for l in raw_layouts() + cand:
        t = list(l)
        if t[20] == '<BS>': t[20] = None
        if t[31] != '<BS>': t[31] = '<BS>' if not (isinstance(t[31], str) and t[31] in SYMSET) else t[31]
        r = repair8(t, vn, rng)
        if r is None: continue
        k = tuple(map(str, r))
        if k in seen: continue
        seen.add(k); P.append(r)
    return P
if __name__ == '__main__':
    os.makedirs('results8', exist_ok=True)
    tag = sys.argv[1]; iters = int(sys.argv[2]); spec = DEF if len(sys.argv) < 4 else {x.split(':')[0]: tuple(int(y) for y in x.split(':')[1].split(',')) for x in sys.argv[3].split(';')}
    extra = tuple(sys.argv[4].split(',')) if len(sys.argv) > 4 else (); jobs = []
    for vn, ms in spec.items():
        P = [(sc.score(l), l) for l in pool_for(vn, extra)]; print(vn, len(P), 'pool', flush=True)
        for m in ms:
            s, l = min(P, key=lambda t: t[0] + 500 * max(0, moves_vs(t[1], FLASH) - m) + 500 * violations(t[1], VAR[vn]['learn']))
            jobs.append((vn, m, 95000 + m, l, iters))
    t0 = time.time(); res = []
    with Pool(2) as p:
        for r in p.imap_unordered(task, jobs):
            res.append(r); print('%5.0fs %.2f mv %d viol %d feas %s %s' % (time.time() - t0, r['score'], r['mv'], r['viol'], r['feas'], r['job']), flush=True)
            json.dump(res, open('results8/%s.json' % tag, 'w'))
