"""Pooled frontiers for the pinned searches.  python3 r15_frontier.py   /  python3 r15_frontier.py cards side:kind:k ..."""
import io, contextlib, json, sys, glob
with contextlib.redirect_stdout(io.StringIO()):
    from r15_search import *
    import report, r13_report as R
    from report import seqcosts
def pool():
    out = [l for r in sum((json.load(open(f)) for f in glob.glob('results9/s*.json')), []) for l in [r['layout']]]
    return out + list(LAY.values())
_cache = {}
def scored():
    if 'p' not in _cache:
        seen = set(); o = []
        for l in pool():
            k = tuple(map(str, l))
            if k in seen: continue
            seen.add(k); o.append((sc.score(l), l))
        _cache['p'] = o
    return _cache['p']
def best(side, kind, k, pins=True, q17=False):
    par, vn = PARENT[side]; b = None
    for s, l in scored():
        if not legal8(l, vn) or violations(l, VAR[vn]['learn']) or not pins_ok(l, pins, q17): continue
        d = dist(l, par) if kind == 'dist' else moves_vs(l, FLASH)
        if d <= k and (b is None or s < b[0]): b = (s, l)
    return b
if __name__ == '__main__':
    if len(sys.argv) == 1:
        for side, par in (('A', 'X15'), ('B', 'MS18')):
            print(side, 'parent', round(sc.score(PARENT[side][0]), 1))
            print(' dist:', {k: round(best(side, 'dist', k)[0], 1) for k in (5, 6, 7, 8, 9, 10, 12, 14, 21) if best(side, 'dist', k)})
            print(' flash (pins, ? off 17):', {m: round(best(side, 'flash', m)[0], 1) for m in (15, 16, 17, 18, 19, 20, 22, 30) if best(side, 'flash', m)})
            print(' flash (pins, ? free):', {m: round(best(side, 'flash', m, True, True)[0], 1) for m in (15, 16, 17, 18, 19, 20, 22, 30) if best(side, 'flash', m, True, True)})
    else:
        for a in sys.argv[2:]:
            side, kind, k = a.split(':'); r = best(side, kind, int(k)); par = PARENT[side][0]
            R.card('%s-%s%s' % (side, kind, k), r[1]); print(' dist from parent', dist(r[1], par), '| differs:', ' '.join('%s %d>%d' % (c, pos(par)[c], pos(r[1])[c]) for c in SYMSET if pos(par)[c] != pos(r[1])[c]))
