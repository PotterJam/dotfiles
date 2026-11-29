"""ROUND 4 (flashed baseline): fewer-moves searches from the layout James actually types on.  python3 experiments7.py <batch> -> results7/<batch>.json
Moves are symbols not on their flashed key (flash.FLASH).  Slots: the usual left slots + right slots (Backspace on 31 or 20) + flashed-only slots 2,3,47,48,49,50 (a symbol may only STAY there).
Fixed: ':' on 55 (and optionally '(' on 54).  '\"' '?' '!' forbidden on the right hand.  Space 33, Enter 34.  Pair rules as in experiments5/6: strict = tidyH, loose = loose."""
import sys, os, json, time
from multiprocessing import Pool
import search as SE
from flash import *
from experiments2 import build_pairs, violations, SETUPS
from experiments3 import make_sc3, dockW, LEFT_SLOTS, anneal, from_layout, to_layout, check_complete, moves_vs, SYMSET, A
RIGHT = {31: [18, 19, 20, 21, 22, 30, 32], 20: [18, 19, 21, 22, 30, 31, 32]}       # right-hand slots when Backspace is on 31 / on 20
RIGHT_ALL = [18, 19, 20, 21, 22, 30, 31, 32]
FPOS = {ch: p for p, ch in FL_SPEC.items()}
def base_for(bspc): return blank(COM, bspc)
def forbid7(pin='free'):
    fb = {c: [p for p in EXTRA if FPOS[c] != p] for c in SYMSET}
    for c in '?!"': fb[c] = fb[c] + RIGHT_ALL
    if pin == 'left':      # ( and ) both stay on left-hand finger keys (no thumb, no right hand)
        for c in '()': fb[c] = fb[c] + RIGHT_ALL + [54, 55, 56]
    if pin == 'tl':        # ) not on the right hand (( may use thumb 54 or anywhere)
        fb[')'] = fb[')'] + RIGHT_ALL
    return fb
def init_for(fixed):
    s = list(FLASH)
    for p, ch in fixed.items():
        q = [i for i in range(60) if s[i] == ch][0]; s[p], s[q] = s[q], s[p]
    return s
def worker7(job):
    bspc = job['bspc']; SE.template = lambda extra=(), clear=(): blank(COM, bspc)
    fixed = {int(k): v for k, v in job['fixed'].items()}
    slots_all = LEFT_SLOTS + RIGHT[bspc] + EXTRA
    slots = [p for p in slots_all if p not in fixed]
    forbid = {A.index(c): v for c, v in forbid7(job['pin']).items()}
    sc = make_sc3('A', job.get('W'))
    init = from_layout(job.get('initsym') or init_for(fixed), slots)
    b = anneal(sc, slots_all, init=init, ref=FLASH, lam=job['lam'], steps=job['steps'], seed=job['seed'], fixed=fixed, clear=(), pairs=build_pairs(job['learn']), forbid=forbid, T0=job['T0'])
    sym = to_layout(slots, b[1], fixed, (), ()); check_complete(sym)
    ok = all(sym[p] == c for p, c in fixed.items()) and all(sym[p] not in v for c, v in forbid7(job['pin']).items() for p in range(60) if sym[p] == c)
    return dict(job=job, score=sc.score(sym), layout=sym, viol=violations(sym, job['learn']), mv=moves_vs(sym, FLASH), feas=ok)
def run7(jobs, out):
    os.makedirs('results7', exist_ok=True); t0 = time.time(); res = []
    with Pool(2) as p:
        for r in p.imap_unordered(worker7, jobs):
            res.append(r); j = r['job']
            print('%5.0fs %.2f viol %d feas %s mv %d %s' % (time.time() - t0, r['score'], r['viol'], r['feas'], r['mv'], {k: j[k] for k in ('var', 'bspc', 'pin', 'lam', 'seed')}), flush=True)
            json.dump(res, open('results7/%s.json' % out, 'w'))
LEARN = {'strict': 'tidyH', 'loose': 'loose'}
def J7(var, bspc, pin, lam, seed, **kw):
    d = dict(var=var, learn=LEARN[var], bspc=bspc, pin=pin, fixed={55: ':', **({54: '('} if pin == 'p54' else {})}, lam=lam, seed=seed, steps=16000, T0=1.0); d.update(kw); return d
LAMS = (0.8, 1.2, 1.6, 2.0, 2.5, 3.0, 4.0, 5.0, 7.0, 10.0)
def batch_main():
    jobs = []
    for k, lam in enumerate(LAMS):
        for var in ('strict', 'loose'):
            for bspc in (31, 20):
                for i in range(2): jobs.append(J7(var, bspc, 'free', lam, 70000 + 100 * k + 10 * i + (bspc == 20)))
                jobs.append(J7(var, bspc, 'p54', lam, 71000 + 100 * k + (bspc == 20)))
    return jobs
def batch_left():
    return [J7(var, bspc, 'left', lam, 72000 + 100 * k + (bspc == 20)) for k, lam in enumerate(LAMS) for var in ('strict', 'loose') for bspc in (31, 20)]
def load7(n): return json.load(open('results7/%s.json' % n)) if os.path.exists('results7/%s.json' % n) else []
if __name__ == '__main__': run7(globals()['batch_' + sys.argv[1]](), sys.argv[1])
