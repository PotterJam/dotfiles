"""ROUND 3 searches.  usage: python3 experiments3.py <batch>  -> results3/<batch>.json   (same model as round 2: ranking A, Keep setup)"""
import sys, os, json, time
from multiprocessing import Pool
import numpy as np
import experiments2 as E
from experiments2 import *          # SETUPS, RANK, LIKES, RIGHT5, violations, build_pairs ...
RIGHT_SLOTS_ALL = [18, 19, 21, 22, 30, 31, 32]
COM = LAYOUTS['committed c24777b']; BAB = LAYOUTS['bab2dba (muscle memory)']
def make_sc3(rank, W=None, scale=None):
    d = dict(thumbsL=RANK[rank], bscale=1.0); d.update(W or {})
    return Scorer('james', d, 'all', None, freed=False, scale=scale)
def consistent_init(fixed):
    """committed layout with the fixed symbols swapped into their pinned slots"""
    s = list(COM)
    for p, ch in (fixed or {}).items():
        q = [i for i in range(60) if s[i] == ch][0]
        s[p], s[q] = s[q], s[p]
    return s
def worker(job):
    S = SETUPS['keep']
    sc = make_sc3(job.get('rank', 'A'), job.get('W'), job.get('scale'))
    fixed = {int(k): v for k, v in (job.get('fixed') or {}).items()}
    forbid = {A.index(c): v for c, v in job.get('forbid', {}).items()}
    slots = [p for p in S['slots'] if p not in fixed]
    init = None
    if job.get('init_committed'):
        init = from_layout(consistent_init(fixed), slots)
    elif job.get('initsym'):
        init = from_layout(job['initsym'], slots)
    ref = COM if job.get('lam') else None
    b = anneal(sc, S['slots'], init=init, ref=ref, lam=job.get('lam', 0.0), steps=job.get('steps', 18000), seed=job['seed'], fixed=fixed, clear=S['clear'],
               pairs=build_pairs(job.get('learn', 'none')), forbid=forbid, T0=job.get('T0', 2.0))
    sym = to_layout(slots, b[1], fixed, (), S['clear']); check_complete(sym)
    return dict(job=job, score=sc.score(sym), layout=sym, viol=violations(sym, job.get('learn', 'none')), mv_com=moves_vs(sym, COM), mv_bab=moves_vs(sym, BAB))
def run(jobs, out):
    t0 = time.time(); res = []; os.makedirs('results3', exist_ok=True)
    with Pool(2) as p:
        for r in p.imap_unordered(worker, jobs):
            res.append(r); j = r['job']
            print('%5.0fs %.2f viol %d mv %d/%d %s' % (time.time() - t0, r['score'], r['viol'], r['mv_com'], r['mv_bab'], {k: v for k, v in j.items() if k in ('name', 'seed', 'lam', 'learn')}), flush=True)
            json.dump(res, open('results3/%s.json' % out, 'w'))
def batch_pins():
    P = {'pin :55': {55: ':'}, 'pin "28': {28: '"'}, 'pin ;54': {54: ';'}, 'pin ;56': {56: ';'}, 'pin all ;54': {55: ':', 28: '"', 54: ';'}, 'pin all ;56': {55: ':', 28: '"', 56: ';'}}
    return [dict(name=n, learn='tidy', fixed={**LIKES, **f}, seed=21000 + k * 10 + s, steps=20000) for k, (n, f) in enumerate(P.items()) for s in range(4)]
def dockW(d): return dict(colcramp=(0.5, d, round(d - 0.5, 3), 0.0, 0.3, 0.5))
def batch_dock():
    jobs = []
    for d in (0.5, 1.0, 1.5, 2.0, 2.5):
        for s in range(3):
            jobs.append(dict(name='dock%.1f free' % d, dock=d, W=dockW(d), learn='tidy', fixed=LIKES, seed=22000 + s, steps=18000))
            jobs.append(dict(name='dock%.1f left' % d, dock=d, W=dockW(d), learn='tidy', fixed=LIKES, forbid={'(': RIGHT_SLOTS_ALL, ')': RIGHT_SLOTS_ALL}, seed=22010 + s, steps=18000))
    return jobs
def batch_curly():
    jobs = []
    for f in (0.5, 0.2):
        for s in range(4):
            jobs.append(dict(name='curly%.1f main' % f, scale={'}': f}, learn='none', fixed=LIKES, forbid={'"': [54, 55, 56]}, seed=23000 + s, steps=20000))
            jobs.append(dict(name='curly%.1f tidy' % f, scale={'}': f}, learn='tidy', fixed=LIKES, seed=23010 + s, steps=20000))
    return jobs
def batch_prose():
    F = {c: RIGHT_SLOTS_ALL for c in '?!"'}
    jobs = []
    for s in range(4):
        jobs.append(dict(name='prose main', learn='none', fixed=LIKES, forbid=F, seed=24000 + s, steps=20000))
        jobs.append(dict(name='prose tidy', learn='tidy', fixed=LIKES, forbid=F, seed=24010 + s, steps=20000))
    return jobs
def batch_moves():
    jobs = []
    for lam in (1, 2, 3, 4, 5, 6, 8, 10):
        for s in range(3):
            jobs.append(dict(name='moves tidy', learn='tidy', lam=lam, init_committed=True, seed=25000 + s, steps=14000, T0=1.0))
            jobs.append(dict(name='moves tidy likes', learn='tidy', lam=lam, fixed=LIKES, init_committed=True, seed=25010 + s, steps=14000, T0=1.0))
    return jobs
def batch_pinpolish():
    R = json.load(open('results3/pins.json')); jobs = []
    for n in sorted({r['job']['name'] for r in R}):
        xs = sorted([r for r in R if r['job']['name'] == n and r['viol'] == 0], key=lambda r: r['score'])
        for i, r in enumerate(xs[:2]):
            for s in range(2):
                jobs.append(dict(name=n, learn='tidy', fixed=r['job']['fixed'], initsym=r['layout'], seed=27000 + 10 * i + s, steps=14000, T0=0.6, polish=True))
    return jobs
def batch_prose2():
    F = {c: RIGHT_SLOTS_ALL for c in '?!"'}; F['"'] = RIGHT_SLOTS_ALL + [54, 55, 56]
    return [dict(name='prose main nq', learn='none', fixed=LIKES, forbid=F, seed=28000 + s, steps=20000) for s in range(6)]
def batch_movepolish():
    mb = json.load(open('results3/moves_best.json')); jobs = []
    for k, key in (('8', 'free'), ('12', 'free'), ('16', 'free')):
        b = mb[key].get(k)
        if not b: continue
        for lam in (0.3, 0.8):
            for s in range(2):
                jobs.append(dict(name='movepolish %s' % k, learn='tidy', lam=lam, initsym=b['layout'], seed=29000 + s, steps=14000, T0=0.6, polish=True))
    return jobs
def batch_final():
    S = SETUPS['keep']['slots']
    base_forbid = {';': [p for p in S if p not in (54, 56)], '}': [54, 55, 56], '?': RIGHT_SLOTS_ALL, '!': RIGHT_SLOTS_ALL}
    fixed = {**LIKES, 55: ':', 28: '"'}
    jobs = []
    for learn in ('tidy', 'none'):
        for parens in ('free', 'left'):
            fb = dict(base_forbid)
            if parens == 'left': fb['('] = RIGHT_SLOTS_ALL; fb[')'] = RIGHT_SLOTS_ALL
            for lam in (0, 2):
                for s in range(4):
                    jobs.append(dict(name='final %s %s' % (learn, parens), learn=learn, fixed=fixed, forbid=fb, lam=lam, init_committed=bool(lam), seed=26000 + s + 10 * lam, steps=20000, T0=1.0 if lam else 2.0))
    return jobs
if __name__ == '__main__':
    run(globals()['batch_' + sys.argv[1]](), sys.argv[1])
