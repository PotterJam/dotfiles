"""Highest-cost sequences per layout: pair-level (bigram + skip-bigram) with the dominant term, and trigram redirects."""
import json
import numpy as np
from score import *
import analyze
from analyze import tokname

def pair_table(sc, sym, k=8):
    tot, br, t, (a, b, c, w) = sc.score(sym, True)
    terms = ['sfb', 'scissor', 'lsb', 'outer', 'roll']
    d = {}
    for i in range(len(a)):
        key = (int(a[i]), int(b[i]))
        e = d.setdefault(key, dict(cost=0.0, freq=0.0, kinds={}))
        v = {tm: float(t[tm][i]) for tm in terms}
        e['cost'] += sum(v.values()); e['freq'] += float(w[i])
        for tm in terms: e['kinds'][tm] = e['kinds'].get(tm, 0) + v[tm]
    rows = sorted(d.items(), key=lambda kv: -kv[1]['cost'])[:k]
    names = {'sfb': 'same-finger', 'scissor': 'scissor/jump', 'lsb': 'stretch', 'outer': 'outer-pinky start', 'roll': 'roll'}
    out = []
    for (x, y), e in rows:
        kind = max(e['kinds'], key=lambda tm: abs(e['kinds'][tm]))
        out.append((tokname(x) + tokname(y), e['cost'], e['freq'], e['cost'] / e['freq'], names[kind]))
    return out

if __name__ == '__main__':
    C = json.load(open('results/candidates.json'))
    names = ['Committed (c24777b)', 'bab2dba (muscle memory)', 'Last proposal (rejected)']
    res = {}
    for n in names:
        res[n] = {}
        for m in ['james', 'elixir', 'csharp', 'ts', 'js', 'english']:
            res[n][m] = pair_table(Scorer(m), C[n], 8 if m == 'james' else 6)
        print('==', n)
        for r in res[n]['james']: print('  %-5s cost %.2f  freq/1000 %.3f  per-occ %.1f  %s' % r)
    json.dump(res, open('results/worst.json', 'w'))
