"""Part 2 (base-layer side study).  python3 r14_base.py name1,name2   (names from layouts.py, e.g. X15,MS18)
Gain = score(layout) - score(layout with the change), in the same units (effort per 1,000 keystrokes), so a positive gain is an improvement."""
import io, contextlib, json, sys, itertools, random
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    from score2 import Scorer2
    from experiments3 import make_sc3, COM
    from flash import *
    import score as S
    from report import pos
    import experiments2 as E2
W = dict(thumbsL=(1.3, 1.1, 1.8), bscale=1.0)
s2 = Scorer2('james', W, extra=('_', '/'), freed=False)
FREE = [12, 23, 36, 47]          # base keys holding no letter (24 is Esc, 35 holds `/`, 45 holds `_`)
isS = lambda x: isinstance(x, str) and len(x) == 1 and x in SYMSET
def without(l, X):
    t = list(l)
    for p in range(60):
        if t[p] == X: t[p] = None
    return t
def sc_with(l, X=None, p=None, us=None, usp=None, extra_bp=None):
    bp = {}
    if X is not None: bp[X] = p
    if us is not None: bp['_'] = us
    if extra_bp: bp.update(extra_bp)
    return s2.score(without(l, X) if X is not None else l, basepos=bp or None)
def freq_table():
    B = S.bc.B; rows = {}
    for lang in ('elixir', 'csharp', 'ts', 'js', 'english'):
        t = S.lang_prob(lang, 'all').reshape(B, B, B); u = t.sum((0, 2)) * 1000; rows[lang] = {c: float(u[S.A.index(c)]) for c in '_-;(":=)'}
    mix = S.MIXES['james']; rows['mix'] = {c: sum(wt * rows[l][c] for l, wt in mix.items()) for c in '_-;(":=)'}
    return rows
def underscore_cost(l, us=None):
    """effort of all windows holding `_` (+ the layer symbols they touch), for `_` on base key us (None = 45)"""
    P, Sm = s2.maps(l, {'_': us} if us is not None else {}); t, (a, b, c, w) = s2.terms(P, Sm)
    m = (a == S.A.index('_')) | (b == S.A.index('_')) | (c == S.A.index('_')); return float(sum(v[m].sum() for v in t.values())), float(w[m].sum() / 3)
if __name__ == '__main__':
    import layouts; picks = {n: layouts.get(n) for n in layouts.NAMED}; names = sys.argv[1].split(',')
    print('E1 base keys:', {p: float(s2.T['E1'][p]) for p in (12, 23, 36, 47, 45, 35, 13, 25, 37)})
    fr = freq_table(); print('per 1,000 keystrokes (unigram):'); print('%-8s' % '', ' '.join('%6s' % c for c in fr['mix']))
    for k, r in fr.items(): print('%-8s' % k, ' '.join('%6.2f' % v for v in r.values()))
    for nm in names:
        L = picks[nm]; base = s2.score(L); print('\n=====', nm, 'score (std)', round(make_sc3('A').score(L), 1), 'Scorer2', round(base, 1))
        # A. one symbol on base 12
        g = {X: base - sc_with(L, X, 12) for X in SYMSET}
        print('gain of X on base 12 (layer key left empty):', [(X, round(v, 2)) for X, v in sorted(g.items(), key=lambda kv: -kv[1])[:8]], '| worst', [(X, round(v, 1)) for X, v in sorted(g.items(), key=lambda kv: kv[1])[:3]])
        # B. every symbol on every free base key
        allg = sorted(((base - sc_with(L, X, p), X, p) for X in SYMSET for p in FREE), reverse=True)
        print('best (X, key):', [(X, p, round(v, 2)) for v, X, p in allg[:8]])
        # C. `_`
        c45, wt = underscore_cost(L); print('`_` windows: weight %.2f per 1,000 keystrokes touched, effort at 45 = %.2f' % (wt, c45))
        us = {p: base - sc_with(L, us=p) for p in FREE + [35]}
        us35 = base - sc_with(L, us=35, extra_bp={'/': 45}); print('`_` moved to base key (gain; negative = worse):', {p: round(v, 2) for p, v in us.items() if p != 35}, '| `_`<->`/` swap (`_` on 35, `/` on 45):', round(us35, 2))
        # `_` onto the layer: every empty key of the layout
        empt = [p for p in LEFT_SLOTS + [18, 19, 20, 21, 22, 30, 32] if not isS(L[p]) and p != 31]
        lay = []
        for p in empt:
            t = list(L); t[p] = '_'; lay.append((base - s2.score(t), p))
        print('`_` on a free layer key (gain):', [(p, round(v, 2)) for v, p in sorted(lay, reverse=True)[:4]])
        # D. combos: Y on base key q, `_` on key r (r may be 45)
        best = []
        for X in SYMSET:
            for q in FREE + [45]:
                for r in [45] + [x for x in FREE if x != q]:
                    if q == 45 and r == 45: continue
                    if q == 45 and r == 45: continue
                    if q == r: continue
                    best.append((base - sc_with(L, X, q, us=(r if r != 45 else None)), X, q, r))
        best.sort(reverse=True); print('best combos (X on key q, `_` on key r):', [(X, q, r, round(v, 2)) for v, X, q, r in best[:6]])
    # E. asked-for symbols on base 12, pair costs with b / n / x, and re-optimised layer for the best few
    from exp8 import VAR, forbid8, extra_v, RIGHT, LEFT_SLOTS, FLASH as FL8, moves_vs as mv8
    import random
    def pair_sfb(l, X, p, letters='bnx'):
        P, Sm = s2.maps(without(l, X), {X: p}); t, (a, b, c, w) = s2.terms(P, Sm); tx = S.A.index(X); out = {}
        for ch in letters:
            tl = S.A.index(ch); m = ((a == tx) & (b == tl)) | ((a == tl) & (b == tx))
            out[ch] = round(float(t['sfb'][m].sum() + t['outer'][m].sum()), 3)
        return out
    def reopt(l, X, p, vn, extra_moves=2, iters=6, seed=3):
        rng = random.Random(seed); v = VAR[vn]; fb = forbid8(v); ss = LEFT_SLOTS + RIGHT[31] + extra_v(v)
        t0 = without(l, X); m0 = mv8(l, FL8) + extra_moves
        def ok(t):
            pp = pos(t) if False else {t[i]: i for i in range(60) if isS(t[i])}
            return all(pp[c] in ss and pp[c] not in fb[c] for c in pp) and (X == ':' or t[55] == ':')
        def ob(t): return sc_with(t, X, p) + 500 * max(0, mv8(t, FL8) + 1 - m0) + 500 * E2.violations(add_dummy(t, X), 'loose') * 0
        slots = [q for q in ss if q != 55 or X == ':']
        def desc(t):
            cur = ob(t)
            while True:
                cand = [(x, y) for i, x in enumerate(slots) for y in slots[i + 1:] if not (t[x] is None and t[y] is None)]; rng.shuffle(cand); imp = False
                for x, y in cand:
                    u = list(t); u[x], u[y] = u[y], u[x]
                    if not ok(u): continue
                    o = ob(u)
                    if o < cur - 1e-9: t, cur, imp = u, o, True
                if not imp: return t, cur
        best = desc(t0)
        for _ in range(iters):
            u = list(best[0])
            for _k in range(2):
                x, y = rng.sample(slots, 2); u[x], u[y] = u[y], u[x]
            if not ok(u): continue
            u, o = desc(u)
            if o < best[1] - 1e-9: best = (u, o)
        return best[0], base - sc_with(best[0], X, p)
    def add_dummy(t, X): return t
    for nm in names:
        L = picks[nm]; base = s2.score(L); mvL = mv8(L, FL8)
        print('\n----', nm, 'asked symbols on base 12:', {X: round(base - sc_with(L, X, 12), 2) for X in ';()":='})
        top = [X for v, X, p in sorted(((base - sc_with(L, X, 12), X, 12) for X in SYMSET), reverse=True)[:3]]
        for X in top + [';']:
            print('  ', X, 'sfb+outer-start cost with b/n/x at 13/25/37 (pairs in either order):', pair_sfb(L, X, 12))
        for X in top[:2]:
            t, g2 = reopt(L, X, 12, 'M'); print('  re-optimised layer, %s on base 12, <= %d extra moves: gain %.2f' % (X, 2, g2), '| layer moves %d' % mv8(t, FL8))
