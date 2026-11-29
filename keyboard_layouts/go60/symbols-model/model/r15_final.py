import io, contextlib, json, sys
with contextlib.redirect_stdout(io.StringIO()):
    from r15_frontier import *
    from r15_cards import qinfo, PAR
    import r14_frontier as F14
SEL = [a.split(':') for a in sys.argv[1:]]
out = {}; TOT = {}
tp = {'A': seqcosts(X15), 'B': seqcosts(MS18)}
LEFT = set(list(range(12, 18)) + list(range(24, 30)) + list(range(36, 42)) + [54, 55, 56, 2, 3, 48, 49, 50])
for nm, side, kind, k in SEL:
    r = best(side, kind, int(k)); l = r[1]; par = PARENT[side][0]; out[nm] = l; p = pos(l); pp = pos(par)
    c = report.rec_card(nm, l); tot, br, d = seqcosts(l); t0, br0, d0 = tp[side]
    print('\n==', nm, round(r[0], 2), '(%+.2f vs parent %.2f)' % (r[0] - sc.score(par), sc.score(par)), 'moved from flashed %d (%.0f%% of keystrokes), bab2dba %d, committed %d' % (moves_vs(l, FLASH), report.relearn(l, FLASH)[1], moves_vs(l, BAB), moves_vs(l, COM)))
    print(R.fmt(l)); 
    ch = [c_ for c_ in SYMSET if pp[c_] != p[c_]]
    print(' differs from parent (%d, of which %d were on the left hand in the parent):' % (len(ch), sum(1 for c_ in ch if pp[c_] in LEFT)), ' '.join('%s %d>%d' % (c_, pp[c_], p[c_]) for c_ in ch))
    print(' moved from flashed:', ', '.join('%s %d->%d' % (c_, FPOS[c_], p[c_]) for c_ in SYMSET if p[c_] != FPOS[c_])); print(' stay:', ''.join(c_ for c_ in SYMSET if p[c_] == FPOS[c_]))
    print(' lost mods:', F14.lost(l), '| worst', [(x, round(cc, 2)) for x, cc, f, po, kk in c['worst']][:5])
    print(' dock', [round(make_sc3('A', dockW(dd) if dd != 0.5 else None).score(l), 1) for dd in (0.5, 1.0, 1.5)], {kk: round(v) for kk, v in c['by_lang'].items()})
    print(' terms vs parent', {kk: round(br[kk] - br0[kk], 2) for kk in sorted(br, key=lambda kk: -abs(br[kk] - br0[kk])) if abs(br[kk] - br0[kk]) > 0.1})
    dd = {kk: d.get(kk, 0) - d0.get(kk, 0) for kk in set(d) | set(d0)}
    print(' costing more:', [(''.join(kk), round(v, 2)) for kk, v in sorted(dd.items(), key=lambda kv: -kv[1])[:6]], '\n costing less:', [(''.join(kk), round(v, 2)) for kk, v in sorted(dd.items(), key=lambda kv: kv[1])[:5]])
    print(' pairs', {o + cl: R.rel(l, o, cl) + ' %d/%d' % (p[o], p[cl]) for o, cl in ('()', '[]', '{}', '<>')})
    print(' ? info', qinfo(l))
os.makedirs('results9', exist_ok=True); json.dump(out, open('results9/picks.json', 'w'))
