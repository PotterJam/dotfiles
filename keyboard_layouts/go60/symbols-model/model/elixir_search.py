#!/usr/bin/env python3
"""Elixir-focused Symbols layer: annealing under an Elixir-heavy mix, with C# kept usable.

  python3 elixir_search.py [runs] [steps] [--prefs]   -> prints the best layouts and writes results_elixir[_prefs].json
  --prefs also forbids } on a thumb key and - on the right hand.

Objective: effort on the ELIXIR mix below, plus a penalty for every unit the C# score goes over CS_CAP.
Constraints (James's hard ones): Space 33, Enter 34, Backspace 31; no symbol on the number row, key 47 or row 5;
" ? ! on the left hand (prose); bracket pairs sensible ('loose' rule).  ':' is free, and there is no move penalty (min-max).
"""
import json, sys, random
from multiprocessing import Pool
import search as SE
import layouts
from flash import blank, COM
from experiments2 import build_pairs, violations, RANK
from experiments3 import LEFT_SLOTS, anneal, from_layout, to_layout, check_complete, moves_vs, SYMSET, A
from score import Scorer

ELIXIR = {'elixir': .75, 'csharp': .1, 'english': .15}
CS_CAP = 330.0          # C# score allowed before the penalty starts (current layer: 307, old flashed layer: 375)
SLOTS = LEFT_SLOTS + [18, 19, 20, 21, 22, 30, 32]
RIGHT = [18, 19, 20, 21, 22, 30, 31, 32]

def scorers():
    W = dict(thumbsL=RANK['A'], bscale=1.0)
    return {m: Scorer(mix, W, 'all', None) for m, mix in (('elixir', ELIXIR), ('csharp', {'csharp': 1.0}), ('james', 'james'))}

PREFS = '--prefs' in sys.argv     # James's standing dislikes: no } on a thumb key, - on the left hand
def forbid():
    fb = {A.index(c): RIGHT for c in '?!"'}
    if PREFS: fb[A.index('}')] = [54, 55, 56]; fb[A.index('-')] = RIGHT
    return fb

def worker(job):
    SE.template = lambda extra=(), clear=(): blank(COM, 31)
    sc = scorers(); rng = random.Random(job['seed'])
    init = list(layouts.get('current')) if job['seed'] % 2 == 0 else None
    best = None
    for rnd in range(job['rounds']):
        b = anneal(sc['elixir'], SLOTS, init=from_layout(init, SLOTS) if init else None, steps=job['steps'], seed=job['seed'] * 10 + rnd,
                   pairs=build_pairs('loose'), forbid=forbid(), T0=2.0 if rnd == 0 else 0.5)
        sym = to_layout(SLOTS, b[1]); check_complete(sym)
        cs = sc['csharp'].score(sym); obj = sc['elixir'].score(sym) + 3.0 * max(0.0, cs - CS_CAP)
        if best is None or obj < best[0]: best = (obj, sym)
        init = best[1]          # next round: restart cooler from the best so far (pushes C# back under the cap)
    sym = best[1]
    ok = all(sym[p] != A[t] for t, ps in forbid().items() for p in ps)
    return dict(seed=job['seed'], obj=best[0], elixir_mix=sc['elixir'].score(sym), csharp=sc['csharp'].score(sym), james=sc['james'].score(sym),
                viol=violations(sym, 'loose'), feas=ok, mv=moves_vs(sym, layouts.get('current')), layout=sym)

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    runs = int(args[0]) if args else 8; steps = int(args[1]) if len(args) > 1 else 16000
    with Pool(2) as p:
        res = list(p.imap_unordered(worker, [dict(seed=s, steps=steps, rounds=3) for s in range(1, runs + 1)]))
    res.sort(key=lambda r: r['obj'])
    json.dump(res, open('results_elixir%s.json' % ('_prefs' if PREFS else ''), 'w'))
    for r in res[:3]:
        print('obj %.1f  elixir-mix %.1f  C# %.1f  James mix %.1f  viol %d  feas %s  moved from current %d' % (r['obj'], r['elixir_mix'], r['csharp'], r['james'], r['viol'], r['feas'], r['mv']))
        print(layouts.render(r['layout'])); print()
