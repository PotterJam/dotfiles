"""Fair re-optimisation test for a symbol on base 12: the layer may be rearranged (pair rule kept, same forbids), total moved symbols (X counts) <= budget;
gain is measured against the best layout WITHOUT the base change at the same budget (the frontier), so rearrangement alone does not count.
python3 r14_reopt.py name:var:X ...   e.g. X15:X:#"""
import io, contextlib, json, sys, random
with contextlib.redirect_stdout(io.StringIO()):
    from r14_base import *
    import r14_frontier as F
    from exp8 import VAR, forbid8, extra_v, RIGHT, LEFT_SLOTS, moves_vs as mv8, FLASH as FL8, build_pairs, A
CONST = None
def run(picks, name, vn, X, p=12, extra_moves=2, iters=8, seed=3):
    L = picks[name]; v = VAR[vn]; fb = forbid8(v); ss = LEFT_SLOTS + RIGHT[31] + extra_v(v); rng = random.Random(seed)
    const = s2.score(L) - F.sc.score(L); m0 = mv8(L, FL8) + extra_moves
    pairs = [(a, b, al) for a, b, al in build_pairs(v['learn'])]
    ref = F.cum(F.frontier(vn), m0)[0]
    def pp(t): return {t[i]: i for i in range(60) if isS(t[i])}
    def ok(t):
        q = pp(t); return all(q[c] in ss and q[c] not in fb[c] for c in q) and (X == ':' or t[55] == ':')
    def ob(t):
        q = pp(t); viol = sum(1 for a, b, al in pairs if S.A[a] in q and S.A[b] in q and (q[S.A[a]], q[S.A[b]]) not in al)
        return sc_with(t, X, p) - const + 500 * max(0, mv8(t, FL8) + 1 - m0) + 500 * viol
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
    best = desc(without(L, X))
    for _ in range(iters):
        u = list(best[0])
        for _k in range(2):
            x, y = rng.sample(slots, 2); u[x], u[y] = u[y], u[x]
        if not ok(u): continue
        u, o = desc(u)
        if o < best[1] - 1e-9: best = (u, o)
    return best, ref, L
if __name__ == '__main__':
    import layouts; picks = {n: layouts.get(n) for n in layouts.NAMED}
    for a in sys.argv[1:]:
        name, vn, X = a.split(':'); (t, o), ref, L = run(picks, name, vn, X)
        print('%s: %s on base 12, re-optimised layer: %.2f vs best same-budget layout without it %.2f -> gain %.2f (L itself %.2f); layer moves %d' % (name, X, o, ref, ref - o, F.sc.score(L), mv8(t, FL8)), flush=True)
        print(S.diagram(t) if False else ' '.join(t[i] if isS(t[i]) else '.' for i in range(60)))
