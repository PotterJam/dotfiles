"""Frontier for the row-5-out round, and cards.  python3 r14_frontier.py            -> table
   python3 r14_frontier.py name:var:m ...  -> cards (best legal layout in the variant with <= m moved symbols)"""
import io, contextlib, json, sys, glob, os
with contextlib.redirect_stdout(io.StringIO()):
    from exp8 import *
    import r13_report as R
    from report import seqcosts
    import report
sc = make_sc3('A')
TAGS = [os.path.basename(f)[:-5] for f in glob.glob('results8/*.json') if not os.path.basename(f).startswith(('picks', 'best'))]
def pool_all(): return [r['layout'] for t in TAGS for r in load8(t) if r.get('layout')]
_cache = {}
def scored():
    key = tuple(sorted(TAGS))
    if key not in _cache:
        seen = set(); out = []
        for l in pool_all():
            k = tuple(map(str, l))
            if k in seen: continue
            seen.add(k); out.append((sc.score(l), moves_vs(l, FLASH), l))
        _cache[key] = out
    return _cache[key]
def frontier(vn):
    best = {}
    for s, m, l in scored():
        if not legal8(l, vn) or violations(l, VAR[vn]['learn']): continue
        if m not in best or s < best[m][0]: best[m] = (s, l)
    return best
def cum(fr, m): return min([v for mm, v in fr.items() if mm <= m], key=lambda t: t[0], default=None)
LOST = {19: 'Ctrl', 20: 'Alt', 21: 'Gui', 22: 'Shift', 32: 'Tab'}
def lost(l): return [LOST[k] for k in LOST if isinstance(l[k], str) and len(l[k]) == 1 and l[k] in SYMSET]
if __name__ == '__main__':
    if len(sys.argv) == 1:
        vs = list(VAR); tab = {v: frontier(v) for v in vs}
        print('| moved | ' + ' | '.join(vs) + ' |')
        for m in range(4, 24):
            print('| %d | ' % m + ' | '.join(('%.1f' % cum(tab[v], m)[0]) if cum(tab[v], m) else '-' for v in vs) + ' |')
    else:
        out = {}
        for a in sys.argv[1:]:
            name, vn, m = a.split(':'); r = cum(frontier(vn), int(m)); out[name] = r[1]
            R.card(name, r[1]); print(' lost mods:', lost(r[1]), '| symbols on num row/row5:', [c for c in SYMSET if pos(r[1])[c] in (2, 3, 48, 49, 50)])
        os.makedirs('results8', exist_ok=True); json.dump(out, open('results8/picks_cards.json', 'w'))
