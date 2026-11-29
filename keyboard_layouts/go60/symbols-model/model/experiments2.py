"""ROUND 2 searches.  usage: python3 experiments2.py <batch>  -> results2/<batch>.json
Thumb rankings (LEFT thumb keys 54,55,56 effort):  A = original (54 1.3, 55 1.1, 56 1.8)   B = swapped (54 1.8, 55 1.1, 56 1.4)   E = 54 and 56 equal (1.5, 1.1, 1.5)
Setups:  keep = Space/Enter/BS/Del/Tab stay on the layer, symbols may use right-hand keys 19 21 22 31 32
         keepwide = same but all 30 standard slots (incl. 18 23 42 47)
         left = no symbol on the right hand (backslash stays at 30); overflow goes to left number row 1-5 and row 5 48-50
         freed1 = Space+Enter leave the layer (33, 34 become slots); a space/enter between two layer symbols is typed on base thumbs 58/57 (thumb bounce)
         freed2 = freed1 and Backspace, Delete, Tab (20, 43, 44) also leave the layer."""
import sys, json, time
from multiprocessing import Pool
import numpy as np
import effort, score
from score import *
from search import *

RANK = {'A': (1.3, 1.1, 1.8), 'B': (1.8, 1.1, 1.4), 'E': (1.5, 1.1, 1.5)}
RIGHT5 = [18, 19, 21, 22, 30, 31, 32]    # v3: right-hand keys symbols may use (18 and 30 added: James: J and P are fine)
SETUPS = {
    'keep': dict(slots=LEFT_SLOTS + RIGHT5, clear=(), freed=False),
    'keepwide': dict(slots=STD_SLOTS, clear=(), freed=False),
    'left': dict(slots=LEFT_SLOTS + [1, 2, 3, 4, 5, 48, 49, 50], clear=(), freed=False),
    'freed1': dict(slots=LEFT_SLOTS + RIGHT5 + [33, 34], clear=(33, 34), freed=True),
    'freed2': dict(slots=LEFT_SLOTS + RIGHT5 + [33, 34, 20, 43, 44], clear=(33, 34, 20, 43, 44), freed=True),
}
def adjacent_pairs():
    L = set()
    for a in (0, 12, 24, 36):
        for i in range(5):
            L.add((a + i, a + i + 1)); L.add((a + 6 + i, a + 7 + i))     # opener immediately LEFT of closer, same row, same hand
    L |= {(48, 49), (49, 50), (51, 52), (52, 53), (54, 55), (55, 56)}
    return L
def mirror_pairs():
    s = set()
    for a in (0, 12, 24, 36):
        for i in range(6): s.add((a + i, a + 11 - i))                    # opener on the left hand, closer on the same finger/row of the right hand
    for i in range(3): s.add((48 + i, 53 - i))
    return s
ALLOWED = adjacent_pairs() | mirror_pairs()
ADJ, MIR = adjacent_pairs(), mirror_pairs()
ADJ_NT = {p for p in ADJ if p not in ((54, 55), (55, 56))}            # adjacent, no thumb pairs
ADJ_EITHER = ADJ | {(b, a) for a, b in ADJ}                           # adjacent in either order, thumbs allowed
TIDY = {'tidy+mirror*+': ADJ_NT | MIR, 'tidy': ADJ_NT, 'tidy*+': ADJ_NT, 'tidy+mirror': ADJ_NT | MIR, 'tidy-thumb': ADJ, 'tidy-either': ADJ_EITHER}
# ---- round 2 follow-up: "same relationship for every pair" rule (James: brackets may be backwards or vertical, but all pairs alike; a pair with a bracket on a thumb is exempt)
def rel_pairs(name, pure=False):
    s = set()
    for a in (0, 12, 24, 36):
        for i in range(5):
            s.add((a + i, a + i + 1)); s.add((a + 6 + i, a + 7 + i))                 # H+: opener immediately left of closer, same row
    H = s
    Hm = {(c, o) for o, c in H}
    V = {(p, p + 12) for p in range(0, 36)} | {(38, 48), (39, 49), (40, 50), (43, 51), (44, 52), (45, 53)}    # opener directly above closer
    Vm = {(c, o) for o, c in V}
    M = {(a + i, a + 11 - i) for a in (0, 12, 24, 36) for i in range(6)} | {(48 + i, 53 - i) for i in range(3)}   # opener on the left hand, closer on the same finger/row of the right hand
    Mm = {(c, o) for o, c in M}
    base = {'H+': H, 'H-': Hm, 'V+': V, 'V-': Vm, 'M+': M, 'M-': Mm}[name]
    thumb = {(o, c) for o in range(60) for c in range(60) if o in (54, 55, 56) or c in (54, 55, 56)}
    return base if pure else base | thumb
RELS = ['H+', 'H-', 'V+', 'V-', 'M+', 'M-']
# ---- ROUND 3 sec.8: 'sensible pair' rule (James: pairs need some sense, not randomly split)
_V = {(p, p + 12) for p in range(0, 36)}
_V_E = _V | {(b, a) for a, b in _V}
_M_E = MIR | {(b, a) for a, b in MIR}
_HOME = set(range(24, 36))
_TH_OPEN = {(t, h) for t in (54, 55, 56) for h in _HOME}          # opener on a left thumb key, closer on a home-row key (either hand)
_TH_E = _TH_OPEN | {(h, t) for t, h in _TH_OPEN}
_ROWSPAN = {(a + i, a + j) for a in (0, 6, 12, 18, 24, 30, 36, 42) for i in range(6) for j in range(i + 1, 6)}   # same row, same hand, opener to the left of the closer, anything in between (like < | * >)
LOOSE = ADJ_EITHER | _V_E | _M_E | _TH_E | _ROWSPAN
def build_pairs(level):
    P = []
    if level == 'loose':
        for o, c in ('()', '[]', '{}', '<>'): P.append((A.index(o), A.index(c), LOOSE))
        return P
    if level == 'tidyH':     # strict T1 for [ ] { } < >, and ( ) either T1 or opener on a thumb with the closer on a home-row key
        for o, c in ('[]', '{}', '<>'): P.append((A.index(o), A.index(c), ADJ_NT))
        P.append((A.index('('), A.index(')'), ADJ_NT | _TH_OPEN))
        return P
    if level in ('tidy3', 'tidy3*+'):      # ROUND 4: [ ] { } < > tidy, ( ) free
        for o, c in ('[]', '{}', '<>'): P.append((A.index(o), A.index(c), ADJ_NT))
        return P
    if level.startswith('rel:'):
        _, nm, *flags = level.split(':')
        al = rel_pairs(nm, 'pure' in flags)
        for o, c in ('()', '[]', '{}') + (() if 'no<>' in flags else ('<>',)):
            P.append((A.index(o), A.index(c), al))
        return P
    if level in ('brk', 'brk*+', 'brk<>', 'brk<>*+'):
        for o, c in ('()', '[]', '{}'): P.append((A.index(o), A.index(c), ALLOWED))
    if level in ('brk<>', 'brk<>*+'): P.append((A.index('<'), A.index('>'), ALLOWED))
    if level in ('brk*+', 'brk<>*+', 'star+'): P.append((A.index('*'), A.index('+'), {(17, 29), (29, 41)}))   # * directly above + in the left inner column
    if level in TIDY:   # ROUND 2 "conventional brackets" track: all four pairs ( ) [ ] { } < >
        for o, c in ('()', '[]', '{}', '<>'): P.append((A.index(o), A.index(c), TIDY[level]))
        if level in ('tidy*+', 'tidy+mirror*+'): P.append((A.index('*'), A.index('+'), {(17, 29), (29, 41)}))
    return P

def violations(sym, level):
    pos = {sym[p]: p for p in range(60) if isinstance(sym[p], str) and len(sym[p]) == 1 and sym[p] in SYMSET}
    return sum(1 for ta, tb, al in build_pairs(level) if (pos[A[ta]], pos[A[tb]]) not in al)

def make_sc(rank, setup, bscale=1.0, W=None):
    d = dict(thumbsL=RANK[rank], bscale=bscale); d.update(W or {})
    return Scorer('james', d, 'all', None, freed=SETUPS[setup]['freed'])

def worker(job):
    S = SETUPS[job['setup']]
    sc = make_sc(job['rank'], job['setup'], job.get('bscale', 1.0), job.get('W'))
    fixed = job.get('fixed') or {}
    forbid = {A.index(c): v for c, v in job.get('forbid', {}).items()}
    init = from_layout(job['initsym'], [p for p in S['slots'] if p not in fixed]) if job.get('initsym') else None
    b = anneal(sc, S['slots'], init=init, steps=job.get('steps', 16000), seed=job['seed'], fixed=fixed, clear=S['clear'],
               pairs=build_pairs(job.get('learn', 'none')), forbid=forbid, T0=job.get('T0', 2.0))
    sym = to_layout([p for p in S['slots'] if p not in fixed], b[1], fixed, (), S['clear'])
    check_complete(sym)
    return dict(job=job, score=sc.score(sym), obj=b[0], layout=sym, viol=violations(sym, job.get('learn', 'none')))

def run(jobs, out):
    t0 = time.time(); res = []
    with Pool(2) as p:
        for r in p.imap_unordered(worker, jobs):
            res.append(r); j = r['job']
            print('%5.0fs score %.2f viol %d  %s' % (time.time() - t0, r['score'], r['viol'], {k: v for k, v in j.items() if k not in ('steps',)}), flush=True)
            json.dump(res, open('results2/%s.json' % out, 'w'))
    return res

def batch_main():
    """v3 main: ranking A (James: middle thumb best, inner better than outer), 4 setups x 3 learnability levels x 3 seeds"""
    jobs = []
    for setup in ('keep', 'left', 'freed1', 'freed2'):
        for learn in ('none', 'brk', 'brk*+'):
            for seed in range(3): jobs.append(dict(setup=setup, rank='A', learn=learn, seed=6000 + seed))
    return jobs
def batch_sens():
    jobs = []
    for learn in ('none', 'brk', 'brk*+'):                                   # ranking B kept as one line of sensitivity
        for seed in range(3): jobs.append(dict(setup='keep', rank='B', learn=learn, seed=6100 + seed))
    for setup in ('freed1', 'freed2'):                                       # thumb-bounce cost scale (assumption): 0, 0.5, 2 (1.0 is in main)
        for bs in (0.0, 0.5, 2.0):
            for seed in range(2): jobs.append(dict(setup=setup, rank='A', learn='none', bscale=bs, seed=6200 + seed))
    for name, cc in (('cramp 0', (0.0, 0.0, 0, 0, 0.3, 0.5)), ('cramp C1 1.5 C2 0.8', (1.5, 0.8, 0, 0, 0.3, 0.5)), ('old cramp 2.5/0.8', (2.5, 0.8, 0, 0, 0.3, 0.5))):
        for seed in range(3): jobs.append(dict(name=name, setup='keep', rank='A', learn='none', W=dict(colcramp=cc), seed=6300 + seed))
    for learn in ('none', 'brk*+'):                                          # what keeping backslash at 30 costs
        for seed in range(3): jobs.append(dict(name='backslash pinned at 30', setup='keep', rank='A', learn=learn, fixed={30: '\\'}, seed=6400 + seed))
    for rank in ('A', 'B'):                                                  # ; pinned at 56 (James liked it; he now feels a stretch there)
        for learn in ('none', 'brk*+'):
            for seed in range(3): jobs.append(dict(name=';@56', setup='keep', rank=rank, learn=learn, fixed={56: ';'}, seed=6500 + seed))
    for seed in range(3): jobs.append(dict(setup='keepwide', rank='A', learn='none', seed=6600 + seed))
    for seed in range(3): jobs.append(dict(setup='keep', rank='A', learn='brk<>', seed=6700 + seed))
    return jobs
def batch_tidy():
    jobs = []
    for level in ('tidy', 'tidy*+', 'tidy+mirror', 'tidy-thumb', 'tidy-either'):
        for seed in range(4): jobs.append(dict(setup='keep', rank='A', learn=level, seed=8000 + seed, steps=24000))
    for seed in range(3): jobs.append(dict(setup='left', rank='A', learn='tidy', seed=8100 + seed, steps=24000))
    return jobs
def batch_polish():
    """low-temperature restarts from the best 2 layouts found so far for each (setup, rule, fixed) cell"""
    import glob
    res = []
    for f in ('main', 'sens', 'refine', 'tidy'):
        if os.path.exists('results2/%s.json' % f): res += json.load(open('results2/%s.json' % f))
    cells = {}
    for r in res:
        j = r['job']
        if r['viol'] or j.get('rank') != 'A' or j.get('W') or j.get('bscale') is not None or j.get('polish'): continue
        key = (j['setup'], j['learn'], json.dumps(j.get('fixed'), sort_keys=True), j.get('name'))
        cells.setdefault(key, []).append(r)
    jobs = []
    for key, rs in cells.items():
        if key[0] not in ('keep', 'left') or key[3] not in (None, '[@15') or key[1] == 'brk<>': continue
        rs.sort(key=lambda r: r['score'])
        for i, r in enumerate(rs[:2]):
            for seed in range(1):
                jobs.append(dict(name=key[3], setup=key[0], rank='A', learn=key[1], fixed={int(k): v for k, v in (json.loads(key[2]) or {}).items()}, seed=9000 + 10 * i + seed, steps=14000, T0=0.5, initsym=r['layout'], polish=True))
    return jobs
LIKES = {29: '*', 41: '+', 15: '['}      # James: likes * directly above + on the left inner column (29/41) and [ on 15
def batch_extra3():
    jobs = []
    for seed in range(4): jobs.append(dict(name=None, setup='keep', rank='A', learn='star+', seed=9500 + seed, steps=24000))
    for seed in range(4): jobs.append(dict(name='likes', setup='keep', rank='A', learn='none', fixed=LIKES, seed=9510 + seed, steps=24000))
    for seed in range(4): jobs.append(dict(name=None, setup='keep', rank='A', learn='tidy+mirror*+', seed=9520 + seed, steps=24000))
    for seed in range(4): jobs.append(dict(name='likes', setup='keep', rank='A', learn='tidy+mirror', fixed=LIKES, seed=9530 + seed, steps=24000))
    for seed in range(4): jobs.append(dict(name='likes', setup='keep', rank='A', learn='tidy', fixed=LIKES, seed=9540 + seed, steps=24000))
    for seed in range(4): jobs.append(dict(name='[@15', setup='keep', rank='A', learn='tidy+mirror', fixed={15: '['}, seed=9550 + seed, steps=24000))
    return jobs
def batch_noq():
    jobs = []
    FQ = {'\"': [54, 55, 56]}
    for seed in range(5): jobs.append(dict(name='likes noquote', setup='keep', rank='A', learn='none', fixed=LIKES, forbid=FQ, seed=9700 + seed, steps=26000))
    for seed in range(5): jobs.append(dict(name='likes noquote', setup='keep', rank='A', learn='tidy+mirror', fixed=LIKES, forbid=FQ, seed=9710 + seed, steps=26000))
    for seed in range(4): jobs.append(dict(name='noquote', setup='keep', rank='A', learn='none', forbid=FQ, seed=9720 + seed, steps=26000))
    return jobs
def batch_t56():
    jobs = []
    for seed in range(4): jobs.append(dict(name='t56 dear', setup='keep', rank='A', learn='none', fixed=LIKES, W=dict(thumbsL=(1.3, 1.1, 2.6)), seed=9800 + seed, steps=24000))
    return jobs
def batch_rel():
    jobs = []
    for nm in RELS:
        for seed in range(3):
            jobs.append(dict(name=None, setup='keep', rank='A', learn='rel:' + nm, seed=11000 + seed, steps=20000))
            jobs.append(dict(name='likes', setup='keep', rank='A', learn='rel:' + nm, fixed=LIKES, seed=11010 + seed, steps=20000))
            jobs.append(dict(name=None, setup='keep', rank='A', learn='rel:' + nm + ':no<>', seed=11020 + seed, steps=20000))
    return jobs
def batch_rel2():
    ph = json.load(open('results2/posthoc.json'))
    jobs = []
    for nm in RELS:
        for seed in range(3):
            jobs.append(dict(name=None, setup='keep', rank='A', learn='rel:' + nm + ':pure', seed=11100 + seed, steps=22000))
    rb = json.load(open('results2/rel_best.json'))
    for nm in RELS:
        for tag, key in (('', 'free'),):
            b = rb[nm][key]
            for seed in range(2):
                jobs.append(dict(name=None, setup='keep', rank='A', learn='rel:' + nm, initsym=b['layout'], seed=11200 + seed, steps=14000, T0=0.5, polish=True))
    return jobs
def batch_rel3():
    rp = json.load(open('results2/rel_pure.json'))
    jobs = []
    for nm in RELS:
        if nm == 'H+': continue
        for seed in range(3):
            jobs.append(dict(name=None, setup='keep', rank='A', learn='rel:' + nm + ':pure', initsym=rp[nm]['layout'], seed=11300 + seed, steps=16000, T0=0.8, polish=True))
    return jobs
def batch_rel4():
    jobs = []
    for nm in RELS:
        for seed in range(2):
            jobs.append(dict(name='noquote', setup='keep', rank='A', learn='rel:' + nm, forbid={'"': [54, 55, 56]}, seed=11400 + seed, steps=22000))
    return jobs
def batch_final():
    ph = json.load(open('results2/posthoc.json'))
    c1 = ph['T1 strict + likes']['layout']
    FQ = {'\"': [54, 55, 56]}; FQ54 = {'\"': [54]}
    jobs = []
    for seed in range(5): jobs.append(dict(name='likes noquote', setup='keep', rank='B', learn='none', fixed=LIKES, forbid=FQ, seed=9900 + seed, steps=26000))
    for seed in range(4): jobs.append(dict(name='likes', setup='keep', rank='B', learn='tidy', fixed=LIKES, seed=9910 + seed, steps=26000))
    for seed in range(4): jobs.append(dict(name='likes', setup='keep', rank='B', learn='tidy+mirror', fixed=LIKES, seed=9920 + seed, steps=26000))
    for seed in range(4): jobs.append(dict(name='likes', setup='keep', rank='A', learn='tidy', fixed=LIKES, initsym=c1, seed=9930 + seed, steps=14000, T0=0.5, polish=True))
    for seed in range(4): jobs.append(dict(name=None, setup='keep', rank='A', learn='tidy', initsym=c1, seed=9940 + seed, steps=14000, T0=0.5, polish=True))
    for seed in range(5): jobs.append(dict(name='tidy likes noquote', setup='keep', rank='A', learn='tidy', fixed=LIKES, forbid=FQ, seed=9950 + seed, steps=26000))
    for seed in range(4): jobs.append(dict(name='tidy likes noquote54', setup='keep', rank='A', learn='tidy', fixed=LIKES, forbid=FQ54, seed=9960 + seed, steps=26000))
    for seed in range(4): jobs.append(dict(name='t56 dear', setup='keep', rank='A', learn='none', fixed=LIKES, W=dict(thumbsL=(1.3, 1.1, 2.6)), seed=9800 + seed, steps=24000))
    return jobs
def batch_semi2():
    jobs = []
    for rank in ('A', 'B'):
        for seed in range(3):
            jobs.append(dict(name='semi56 likes noquote', setup='keep', rank=rank, learn='none', fixed={**LIKES, 56: ';'}, forbid={'\"': [54, 55, 56]}, seed=9970 + seed, steps=24000))
            jobs.append(dict(name='semi56 tidy likes', setup='keep', rank=rank, learn='tidy', fixed={**LIKES, 56: ';'}, seed=9980 + seed, steps=24000))
    return jobs
def batch_polish2():
    res = json.load(open('results2/extra3.json'))
    cells = {}
    for r in res:
        if r['viol']: continue
        j = r['job']; cells.setdefault((j['learn'], json.dumps(j.get('fixed'), sort_keys=True), j.get('name')), []).append(r)
    jobs = []
    for key, rs in cells.items():
        rs.sort(key=lambda r: r['score'])
        for i, r in enumerate(rs[:2]):
            jobs.append(dict(name=key[2], setup='keep', rank='A', learn=key[0], fixed={int(k): v for k, v in (json.loads(key[1]) or {}).items()}, seed=9600 + i, steps=14000, T0=0.5, initsym=r['layout'], polish=True))
    return jobs
def batch_refine():
    jobs = []
    for rank, n in (('A', 1), ('B', 0)):
        for seed in range(6 if rank == 'A' else 4): jobs.append(dict(setup='keep', rank=rank, learn='brk*+', seed=7000 + seed, steps=28000))
    for seed in range(4): jobs.append(dict(name='[@15', setup='keep', rank='A', learn='brk*+', fixed={15: '['}, seed=7100 + seed, steps=28000))
    for seed in range(4): jobs.append(dict(setup='keep', rank='A', learn='brk', seed=7200 + seed, steps=28000))
    for seed in range(4): jobs.append(dict(setup='keep', rank='A', learn='none', seed=7300 + seed, steps=28000))
    return jobs
if __name__ == '__main__':
    os.makedirs('results2', exist_ok=True)
    run(globals()['batch_' + sys.argv[1]](), sys.argv[1])
