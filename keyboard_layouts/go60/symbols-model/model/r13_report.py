"""Cards for the flashed-baseline section.  python3 r13_report.py [name:var:bspc:pin:m ...]  (best layout with <= m moved symbols)"""
import io, contextlib, json, sys
with contextlib.redirect_stdout(io.StringIO()):
    from r13_frontier import *
    import report, experiments2 as E2
    from report import seqcosts
def fmt(l):
    g = lambda i: {'<BS>': '⌫', '<DEL>': '⌦', '<TAB>': 'S⇥', ' ': '␣', '\n': '⏎', None: '·', 'TRANS': '‥'}.get(l[i], l[i]) if not (isinstance(l[i], str) and len(l[i]) == 1 and l[i] in SYMSET) else l[i]
    isS = lambda i: isinstance(l[i], str) and len(l[i]) == 1 and l[i] in SYMSET
    row = lambda a, n, r: ' '.join('%-2s' % g(a + i) for i in range(n)).rstrip() + '        ' + ' '.join('%-2s' % g(a + 6 + i) for i in range(r)).rstrip()
    out = []
    if any(isS(i) for i in range(0, 12)): out.append('num   ' + ' '.join('%-2s' % g(i) for i in range(6)).rstrip())
    out.append('top   ' + row(12, 6, 5)); out.append('home  ' + row(24, 6, 5))
    br = ' '.join('%-2s' % g(36 + i) for i in range(6)).rstrip() + '        ' + ' '.join('%-2s' % g(42 + i) for i in range(3)) + ' ,  .' + ('  ' + g(47) if isS(47) else '')
    out.append('bot   ' + br)
    if any(isS(i) for i in (48, 49, 50)): out.append('row5        ' + ' '.join('%-2s' % g(i) for i in (48, 49, 50)).rstrip())
    out.append('thumbs      ' + ' '.join('%-2s' % g(i) for i in (54, 55, 56)).rstrip())
    return '\n'.join(out)
def rel(l, o, c):
    p = pos(l); po, pc = p[o], p[c]
    if (po, pc) in E2.ADJ: return 'side by side, opener first'
    if (pc, po) in E2.ADJ: return 'side by side, closer first'
    if (po, pc) in E2._TH_E: return 'thumb + home row'
    if (po, pc) in E2._V_E: return 'stacked'
    if (po, pc) in E2._M_E: return 'mirrored'
    if (po, pc) in E2._ROWSPAN: return 'same row, opener left, others between'
    return 'UNRELATED'
def card(name, l, bspc=None):
    c = report.rec_card(name, l); p = pos(l); s = sc.score(l); tot, br, d = seqcosts(FLASH)
    mv = [ch for ch in SYMSET if p[ch] != FPOS[ch]]; st = [ch for ch in SYMSET if p[ch] == FPOS[ch]]
    print('\n== %s: %.1f, moved %d (%.0f%% of symbol keystrokes), from bab2dba %d, committed %d' % (name, s, len(mv), report.relearn(l, FLASH)[1], moves_vs(l, BAB), moves_vs(l, COM)))
    print(fmt(l)); print(' backspace on', 31 if l[31] == '<BS>' else 20 if l[20] == '<BS>' else '?')
    print(' moved:', ', '.join('%s %d->%d' % (ch, FPOS[ch], p[ch]) for ch in mv)); print(' stay:', ' '.join(st))
    print(' worst', [(x, round(cc, 2)) for x, cc, f, po, k in c['worst']][:4]); print(' dock', [round(make_sc3('A', dockW(dd) if dd != 0.5 else None).score(l), 1) for dd in (0.5, 1.0, 1.5)], {k: round(v) for k, v in c['by_lang'].items()})
    print(' pairs', {o + cl: '%s %d/%d' % (rel(l, o, cl), p[o], p[cl]) for o, cl in ('()', '[]', '{}', '<>')}, '| strict viol', E2.violations(l, 'tidyH'), 'loose viol', E2.violations(l, 'loose'))
    print(' keys: ; %d : %d " %d ? %d ! %d ( %d ) %d \\ %d' % tuple(p[ch] for ch in ';:"?!()\\'))
if __name__ == '__main__':
    out = {}
    for a in sys.argv[1:]:
        name, var, b, pin, m = a.split(':'); fr = frontier(var, int(b), pin); r = cum(fr, int(m)); card(name, r[1]); out[name] = r[1]
    os.makedirs('results7', exist_ok=True); json.dump(out, open('results7/picks.json', 'w'))
