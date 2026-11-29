"""Section 0 (flashed baseline): score the flashed layer; recount moves for earlier layouts.  python3 r13_base.py"""
import io, contextlib, json
with contextlib.redirect_stdout(io.StringIO()):
    from flash import *
    from experiments3 import make_sc3
    sc = make_sc3('A')
    from report import pos
    import report, worst
    from report import seqcosts
import layouts
NAMED = {n: layouts.get(n) for n in layouts.NAMED if n != 'flashed'}
if __name__ == '__main__':
    c = report.rec_card('flashed', FLASH); p = pos(FLASH)
    print('FLASHED', round(sc.score(FLASH), 2), {k: round(v) for k, v in c['by_lang'].items()}, 'dock', [round(make_sc3('A', dockW(d) if d != 0.5 else None).score(FLASH), 1) for d in (0.5, 1.0, 1.5)])
    print(diagram(FLASH)); print('worst', [(x, round(cc, 2), k) for x, cc, f, po, k in c['worst']][:8])
    tot, br, d = seqcosts(FLASH); print('terms', {k: round(v, 1) for k, v in sorted(br.items(), key=lambda kv: -abs(kv[1]))})
    print('worst 3-key', sorted(((''.join(k), round(v, 2)) for k, v in d.items()), key=lambda t: -t[1])[:8])
    for lg in ('elixir', 'csharp', 'ts', 'js', 'english'): print(lg, [(x, round(cc, 2)) for x, cc, f, po, k in c['worst_lang'].get(lg, [])][:3])
    print()
    for n, l in NAMED.items():
        pl = pos(l); mv = [ch for ch in SYMSET if pl[ch] != p[ch]]
        print('%-10s score %.1f  moved from flashed %d (%.0f%% of keystrokes)  from bab2dba %d  committed %d' % (n, sc.score(l), len(mv), report.relearn(l, FLASH)[1], moves_vs(l, BAB), moves_vs(l, COM)), ''.join(mv))
