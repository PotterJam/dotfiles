"""ROUND 4b: Row 5 (48-50) and, in the main runs, the number row (2,3) are out.  python3 exp8.py <batch> -> results8/<batch>.json
Variants:  M = row5+num out, loose pairs   MS = same, strict   N = row5 out, [ ] may STAY on 2,3   NS strict
           X = M plus no } on a thumb and no - on the right hand (XS strict).   Backspace on 31, ':' on 55, \" ? ! left, moves vs the flashed layer."""
import sys, os, json, time, random
from multiprocessing import Pool
import search as SE
from experiments7 import *
VAR = {'M': dict(num=False, x=False, learn='loose'), 'MS': dict(num=False, x=False, learn='tidyH'),
       'N': dict(num=True, x=False, learn='loose'), 'NS': dict(num=True, x=False, learn='tidyH'),
       'X': dict(num=False, x=True, learn='loose'), 'XS': dict(num=False, x=True, learn='tidyH')}
def extra_v(v): return [47] + ([2, 3] if v['num'] else [])
def forbid8(v):
    fb = {c: [p for p in extra_v(v) if FPOS[c] != p] for c in SYMSET}
    for c in '?!"': fb[c] = fb[c] + RIGHT_ALL
    if v['x']: fb['}'] = fb['}'] + [54, 55, 56]; fb['-'] = fb['-'] + RIGHT_ALL
    return fb
def slotset(v): return set(LEFT_SLOTS + RIGHT[31] + extra_v(v))
def legal8(l, vn):
    v = VAR[vn]; p = pos(l)
    if l[55] != ':' or l[31] != '<BS>': return False
    fb = forbid8(v); ss = slotset(v)
    return all(p[c] in ss for c in SYMSET) and all(p[c] not in fb[c] for c in SYMSET)
from report import pos
def repair8(l, vn, rng=None):
    """move symbols sitting on keys outside the variant's slot set (or on forbidden keys) to legal empty slots"""
    v = VAR[vn]; ss = sorted(slotset(v)); fb = forbid8(v); t = list(l); p = pos(t)
    t[31] = '<BS>'
    isS = lambda x: isinstance(x, str) and len(x) == 1 and x in SYMSET
    bad = [c for c in SYMSET if p[c] not in ss or p[c] in fb[c]]
    for c in bad:
        if p[c] in range(60) and t[p[c]] == c: t[p[c]] = None
    for c in bad:
        free = [q for q in ss if not isS(t[q]) and t[q] not in ('<BS>',) and q != 55 and q not in fb_slots(fb[c]) and q != 31]
        free = [q for q in free if q not in fb[c]]
        if not free: return None
        q = (rng.choice(free) if rng else free[0]); t[q] = c
    return t if legal8(t, vn) else None
def fb_slots(x): return set(x)
def worker8(job):
    vn = job['var']; v = VAR[vn]; SE.template = lambda extra=(), clear=(): blank(COM, 31)
    fixed = {55: ':'}; slots_all = LEFT_SLOTS + RIGHT[31] + extra_v(v); slots = [p for p in slots_all if p not in fixed]
    forbid = {A.index(c): lst for c, lst in forbid8(v).items()}; sc = make_sc3('A', job.get('W')); rng = random.Random(job['seed'])
    init_sym = job.get('initsym') or init_for(fixed)
    content = from_layout(init_sym, slots)
    present = set(t for t in content if t >= 0); missing = [A.index(c) for c in SYMSET if A.index(c) not in present and c != ':']
    empt = [i for i, t in enumerate(content) if t < 0]; rng.shuffle(empt)
    for t, i in zip(missing, empt): content[i] = t
    b = anneal(sc, slots_all, init=content, ref=FLASH, lam=job['lam'], steps=job['steps'], seed=job['seed'], fixed=fixed, clear=(), pairs=build_pairs(v['learn']), forbid=forbid, T0=job['T0'])
    sym = to_layout(slots, b[1], fixed, (), ()); check_complete(sym)
    return dict(job=job, score=sc.score(sym), layout=sym, viol=violations(sym, v['learn']), mv=moves_vs(sym, FLASH), feas=legal8(sym, vn))
def run8(jobs, out, fn=worker8):
    os.makedirs('results8', exist_ok=True); t0 = time.time(); res = []
    with Pool(2) as p:
        for r in p.imap_unordered(fn, jobs):
            res.append(r); j = r['job']
            print('%5.0fs %.2f viol %d feas %s mv %d %s' % (time.time() - t0, r['score'], r['viol'], r['feas'], r['mv'], {k: j[k] for k in ('var', 'lam', 'm', 'seed') if k in j}), flush=True)
            json.dump(res, open('results8/%s.json' % out, 'w'))
LAMS8 = (1.0, 2.0, 3.0, 5.0, 8.0)
def batch_main():
    return [dict(var=vn, lam=lam, seed=90000 + 100 * k + 10 * i + vi, steps=16000, T0=1.0) for k, lam in enumerate(LAMS8) for vi, vn in enumerate(VAR) for i in range(2)]
def load8(n): return json.load(open('results8/%s.json' % n)) if os.path.exists('results8/%s.json' % n) else []
if __name__ == '__main__': run8(globals()['batch_' + sys.argv[1]](), sys.argv[1])
