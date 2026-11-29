"""Frontier from the flashed layer: best score at each number of moved symbols.  python3 r13_frontier.py"""
import io, contextlib, json, sys
with contextlib.redirect_stdout(io.StringIO()):
    from experiments7 import *
    from report import pos
sc = make_sc3('A')
NAMES7 = ('main', 'left', 'seeds', 'xseeds', 'ils', 'ils2', 'ils3', 'ils4', 'polish7')
def pool_all(names=NAMES7):
    return [r for n in names for r in load7(n)]
def ok7(l, var, bspc, pin):
    fixed = {55: ':', **({54: '('} if pin == 'p54' else {})}
    if not all(l[p] == c for p, c in fixed.items()): return False
    fb = forbid7(pin); p = pos(l)
    if not all(p[c] not in v for c, v in fb.items()): return False
    sl = set(LEFT_SLOTS + RIGHT[bspc] + EXTRA)
    if not all(p[c] in sl for c in SYMSET): return False
    return violations(l, LEARN[var]) == 0
def frontier(var, bspc, pin, extra=()):
    best = {}
    for r in pool_all():
        l = r['layout']
        if r['job']['bspc'] != bspc: continue          # a layout is tied to its Backspace key (slot set)
        if not ok7(l, var, bspc, pin): continue
        s = sc.score(l); m = moves_vs(l, FLASH)
        if m not in best or s < best[m][0]: best[m] = (s, l)
    return best
def cum(fr, m): return min([v for mm, v in fr.items() if mm <= m], key=lambda t: t[0], default=None)
if __name__ == '__main__':
    cols = [(v, b, p) for p in ('free', 'left') for v in ('strict', 'loose') for b in (31, 20)]
    tab = {c: frontier(*c) for c in cols}
    print('| moved | ' + ' | '.join('%s B%d %s' % c for c in cols) + ' |')
    for m in range(3, 24):
        print('| %d | ' % m + ' | '.join(('%.1f' % cum(tab[c], m)[0]) if cum(tab[c], m) else '-' for c in cols) + ' |')
