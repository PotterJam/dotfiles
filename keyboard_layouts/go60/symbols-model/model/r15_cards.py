"""Scores, term changes and `?` analysis for A1 A2 B1 B2.  python3 r15_cards.py"""
import io, contextlib, json, sys
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    from r15_lay import *
    import report, score as S, go60
    from report import seqcosts
    import r13_report as R
sc = make_sc3('A')
PAR = {'A1': ('X15', X15), 'A2': ('X15', X15), 'B1': ('MS18', MS18), 'B2': ('MS18', MS18)}
B_ = S.bc.B
def bigram_freq(chars):
    out = {}
    for lang in ('elixir', 'csharp', 'ts', 'js', 'english'):
        t = S.lang_prob(lang, 'all').reshape(B_, B_, B_).sum(2) * 1000
        out[lang] = {c: float(t[S.A.index(c[0]), S.A.index(c[1])]) for c in chars}
        out[lang]['?'] = float(t[S.A.index('?'), :].sum())
    mix = S.MIXES['james']; out['mix'] = {k: sum(wt * out[l][k] for l, wt in mix.items()) for k in out['elixir']}
    return out
def pair_cost(l, x, y):
    tot, br, t, (a, b, c, w) = sc.score(l, True)
    m = (a == S.A.index(x)) & (b == S.A.index(y))
    return sum(float(t[k][m].sum()) for k in ('sfb', 'scissor', 'lsb', 'outer', 'roll')), float(w[m].sum())
def qinfo(l):
    p = pos(l)['?']; fin = (go60.HAND[p], go60.FINGER[p]); T = sc.T
    letters = [(S.BASE[q], q) for q in range(60) if isinstance(S.BASE[q], str) and len(S.BASE[q]) == 1 and S.BASE[q].isalpha() and not go60.IS_THUMB[q] if False] if False else []
    letters = [(S.BASE[q], q) for q in range(60) if isinstance(S.BASE[q], str) and len(S.BASE[q]) == 1 and S.BASE[q].isalpha() and go60.HAND[q] == fin[0] and go60.FINGER[q] == fin[1]]
    d = {'pos': int(p), 'E1': float(T['E1'][p]), 'HC': float(T['HC'][p]), 'same-finger base letters': ''.join(c for c, q in letters)}
    d['pairs'] = {pr: round(pair_cost(l, pr[0], pr[1])[0], 3) for pr in ('??', '?.', '?:', '?(', '?)', '?"')}
    tot = 0; per = []
    for ch, q in letters:
        for pr in (ch + '?', '?' + ch):
            c, w = pair_cost(l, pr[0], pr[1]); tot += c; per.append((pr, round(c, 3)))
    d['letters_total'] = round(tot, 3); d['letters_top'] = sorted(per, key=lambda t: -t[1])[:4]
    # all terms in windows holding ?
    t_, (a, b, c, w) = sc.terms(*sc.maps(l)); m = (a == S.A.index('?')) | (b == S.A.index('?')) | (c == S.A.index('?'))
    d['all_windows'] = round(float(sum(v[m].sum() for v in t_.values())), 2)
    return d
if __name__ == '__main__':
    fr = bigram_freq(['??', '?.', '?:', '?(', '?)'])
    print('per 1,000 keystrokes:'); 
    for k, r in fr.items(): print('  %-8s' % k, {a: round(v, 3) for a, v in r.items()})
    base = {'A1': X15, 'A2': X15, 'B1': MS18, 'B2': MS18}
    TOT = {n: seqcosts(l) for n, l in list(LAY.items()) + [('X15', X15), ('MS18', MS18)]}
    for n, l in list(LAY.items()):
        pn, pl = PAR[n]; c = report.rec_card(n, l); p = pos(l); s = sc.score(l); sp = sc.score(pl)
        print('\n==', n, round(s, 2), '(%+.2f vs %s %.2f)' % (s - sp, pn, sp), 'moved from flashed %d (%.0f%% of symbol keystrokes), from bab2dba %d, committed %d' % (moves_vs(l, FLASH), c['mv_com'][1] if False else report.relearn(l, FLASH)[1], moves_vs(l, BAB), moves_vs(l, COM)))
        print(' differs from parent:', ' '.join('%s %d>%d' % (ch, pos(pl)[ch], p[ch]) for ch in SYMSET if pos(pl)[ch] != p[ch]))
        print(' moved from flashed:', ', '.join('%s %d->%d' % (ch, FPOS[ch], p[ch]) for ch in SYMSET if p[ch] != FPOS[ch]), '| stay', ''.join(ch for ch in SYMSET if p[ch] == FPOS[ch]))
        print(' worst', [(x, round(cc, 2)) for x, cc, f, po, k in c['worst']][:5], '| dock', [round(make_sc3('A', dockW(d) if d != 0.5 else None).score(l), 1) for d in (0.5, 1.0, 1.5)], {k: round(v) for k, v in c['by_lang'].items()})
        tot, br, d = TOT[n]; t0, br0, d0 = TOT[pn]
        print(' terms vs parent', {k: round(br[k] - br0[k], 2) for k in sorted(br, key=lambda k: -abs(br[k] - br0[k])) if abs(br[k] - br0[k]) > 0.1})
        dd = {k: d.get(k, 0) - d0.get(k, 0) for k in set(d) | set(d0)}
        print(' costing more:', [(''.join(k), round(v, 2)) for k, v in sorted(dd.items(), key=lambda kv: -kv[1])[:8]])
        print(' costing less:', [(''.join(k), round(v, 2)) for k, v in sorted(dd.items(), key=lambda kv: kv[1])[:6]])
        print(' pairs', {o + cl: R.rel(l, o, cl) + ' %d/%d' % (p[o], p[cl]) for o, cl in ('()', '[]', '{}', '<>')}, '| strict viol', violations(l, 'tidyH'), 'loose viol', violations(l, 'loose'))
        print(' ? info', qinfo(l))
    print('\nparents ? info: X15', qinfo(X15), '\n MS18', qinfo(MS18))
