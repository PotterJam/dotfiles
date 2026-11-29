"""Reporting helpers shared by the round-4 scripts: key positions, relearning counts, per-language scores, worst sequences.
(Replaces the round-2/3 report modules, which read result files at import time.)"""
import os
import numpy as np
from experiments2 import *          # Scorer, SYMSET, A, RANK, MIXES, LAYOUTS, violations ...
import worst, classify
from analyze import tokname

AGG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'corpus', 'agg')
com = LAYOUTS['committed c24777b']; bab = LAYOUTS['bab2dba (muscle memory)']

def pos(s):
    """symbol -> key position (0-59) for the 27 layer symbols"""
    return {s[p]: p for p in range(60) if isinstance(s[p], str) and len(s[p]) == 1 and s[p] in SYMSET}

def _uni(lang):
    f = lambda n: (lambda z: z / z.sum())(np.load(os.path.join(AGG, '%s.all.npz' % n))['uni'].astype(float))
    return .5 * f('prose') + .5 * f('chat') if lang == 'english' else f(lang)
_U = {l: _uni(l) * 1000 for l in ('elixir', 'csharp', 'ts', 'js', 'english')}
_M = sum(w * _U[l] for l, w in MIXES['james'].items())
FREQ = {ch: float(_M[A.index(ch)]) for ch in SYMSET}        # typed count per 1,000 keystrokes on James's mix

def relearn(sym, ref):
    """(symbols moved, % of symbol keystrokes on a moved key, the moved symbols)"""
    a, b = pos(sym), pos(ref); mv = [c for c in SYMSET if a[c] != b[c]]
    return len(mv), 100 * sum(FREQ[c] for c in mv) / sum(FREQ.values()), mv

def seqcosts(sym, sc=None):
    """(total, cost by term, {3-key window: effort}) with the standard scorer"""
    sc = sc or Scorer('james', dict(thumbsL=RANK['A'], bscale=1.0), 'all', None, freed=False)
    tot, br, t, (a, b, c, w) = sc.score(sym, True)
    d = {}
    for i in range(len(a)):
        key = tuple(tokname(int(x)) for x in (a[i], b[i], c[i])); d[key] = d.get(key, 0) + sum(float(t[k][i]) for k in t)
    return tot, br, d

def rec_card(name, sym, setup='keep'):
    row = dict(name=name, layout=sym, setup=setup)
    row['by_lang'] = {}
    for m in ('james', 'elixir', 'csharp', 'ts', 'js', 'english'):
        row['by_lang'][m] = Scorer(m, dict(thumbsL=RANK['A']), 'all', None, freed=False).score(sym)
    row['mv_com'] = relearn(sym, com); row['mv_bab'] = relearn(sym, bab)
    sc = Scorer('james', dict(thumbsL=RANK['A']), 'all', None, freed=False)
    row['worst'] = worst.pair_table(sc, sym, 8)
    row['worst_lang'] = {m: worst.pair_table(Scorer(m, dict(thumbsL=RANK['A']), 'all', None, freed=False), sym, 5) for m in ('elixir', 'csharp', 'ts', 'js')}
    p = pos(sym)
    row['bigrams'] = {b: classify.rel(p[b[0]], p[b[1]]) for b in classify.BIGRAMS}
    return row
