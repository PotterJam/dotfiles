"""Hard-budget local search from the flashed layer: iterated swap descent with moves <= m.  python3 r13_ils.py   -> results7/ils.json
Objective = score + 500*max(0, moves-m) + 500*pair violations; constraints (fixed keys, forbidden keys, slot set) are hard."""
import io, contextlib, json, random, sys, time
from multiprocessing import Pool
with contextlib.redirect_stdout(io.StringIO()):
    from r13_frontier import *
BUDGETS = (6, 9, 12, 15)
def swaps(sym, slots, fixed):
    free = [p for p in slots if p not in fixed]
    return [(a, b) for i, a in enumerate(free) for b in free[i + 1:] if not (sym[a] in (None,) and sym[b] in (None,))]
def legal(sym, bspc, pin):
    fixed = {55: ':', **({54: '('} if pin == 'p54' else {})}
    fb = forbid7(pin); p = pos(sym)
    return all(p[c] not in v for c, v in fb.items()) and all(p[c] in set(LEFT_SLOTS + RIGHT[bspc] + EXTRA) for c in SYMSET)
def obj(sym, learn, m):
    return sc.score(sym) + 500 * max(0, moves_vs(sym, FLASH) - m) + 500 * violations(sym, learn)
def descend(sym, slots, fixed, learn, m, bspc, pin, rng):
    cur = obj(sym, learn, m)
    while True:
        cand = swaps(sym, slots, fixed); rng.shuffle(cand); imp = False
        for a, b in cand:
            t = list(sym); t[a], t[b] = t[b], t[a]
            if not legal(t, bspc, pin): continue
            o = obj(t, learn, m)
            if o < cur - 1e-9: sym, cur, imp = t, o, True
        if not imp: return sym, cur
def task(job):
    var, bspc, pin, m, seed, start = job; rng = random.Random(seed)
    fixed = {55: ':', **({54: '('} if pin == 'p54' else {})}
    slots = LEFT_SLOTS + RIGHT[bspc] + EXTRA; learn = LEARN[var]
    sym, cur = descend(list(start), slots, fixed, learn, m, bspc, pin, rng); best = (cur, sym)
    for it in range(job_iters):
        t = list(best[1])
        for _ in range(rng.choice((2, 3))):
            a, b = rng.sample([p for p in slots if p not in fixed], 2); t[a], t[b] = t[b], t[a]
        if not legal(t, bspc, pin): continue
        t, o = descend(t, slots, fixed, learn, m, bspc, pin, rng)
        if o < best[0] - 1e-9: best = (o, t)
    s = best[1]
    return dict(job=dict(var=var, bspc=bspc, pin=pin, m=m, seed=seed), layout=s, score=sc.score(s), mv=moves_vs(s, FLASH), viol=violations(s, learn), feas=legal(s, bspc, pin))
job_iters = 12
if __name__ == '__main__':
    os.makedirs('results7', exist_ok=True)
    if len(sys.argv) > 1: job_iters = int(sys.argv[1])
    PINS = sys.argv[2].split(',') if len(sys.argv) > 2 else ['free']; BUD = [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None; OUT = sys.argv[4] if len(sys.argv) > 4 else 'ils3'
    jobs = []
    for var in (('loose',) if BUD else ('strict', 'loose')):
        for bspc in (31, 20):
            for pin in PINS:
                fr = frontier(var, bspc, pin)
                for m in (BUD or (range(5, 16) if var == 'loose' else (9, 12, 15))):
                    c = [v for mm, v in fr.items() if mm <= m + 4]
                    if not c: continue
                    # start from the best layout with at most m moves, else the lowest-move one
                    ok = [v for mm, v in fr.items() if mm <= m]
                    s, l = min(ok, key=lambda t: t[0]) if ok else min(((v, mm) for mm, v in fr.items()), key=lambda t: t[1])[0]
                    jobs.append((var, bspc, pin, m, 82000 + m, l))
    print(len(jobs), 'ils jobs', flush=True)
    t0 = time.time(); res = []
    with Pool(2) as p:
        for r in p.imap_unordered(task, jobs):
            res.append(r); print('%5.0fs %.2f mv %d viol %d feas %s %s' % (time.time() - t0, r['score'], r['mv'], r['viol'], r['feas'], r['job']), flush=True)
            json.dump(res, open('results7/%s.json' % OUT + '', 'w'))
