"""Macro and repeat keys in the effort model.

A macro key types a pair of characters (such as `%{`) with one press.  The corpus only has character trigrams, so the
typed stream is rewritten approximately (first-order Markov): in  ... a x y n ...  the pair x y becomes one token M,
giving  ... a M n ... , and the 4-grams that rewrite needs are estimated from trigrams.  Windows (prev, key, next):
    (q, a, x) -> (q, a, M)   for the share of (a, x) followed by y
    (a, x, y) -> (a, M, n)   with n drawn from P(n | x, y)
    (x, y, n) -> dropped     (the y press is gone)
    (y, n, r) -> (M, n, r)   for the share of (y, n) preceded by x
A repeat key (ZMK &key_repeat) SUBSTITUTES the second press of a doubled layer symbol ( x x -> x R ) the same way.
The repeat key may sit on the base layer (no layer press needed) or on the Symbols layer.

  ms = MacroScorer('james', macros=['%{', '|>'], repeat=True)
  ms.score_with(sym, {'%{': 12, '|>': 46, 'REP': (36, False)})   # position, or (position, on_symbols_layer)

Scores are in the same units as score.Scorer: effort per 1,000 original keystrokes, lower is better.
Doubled-character macros (`==`) and overlapping macros are approximations; macros are applied in the order given.
The repeat-key penalty looked too large when tried and is not trusted (2026-11-29).
"""
import numpy as np
import score as S
from score import A, SYMTOK
import build_corpus as bc

B = bc.B
FREE_TOKENS = list(range(72, B))          # alphabet slots after the 70 characters and SPS/NLS

def tok(ch):
    return {' ': S.SPS, '\n': S.NLS}[ch] if ch in ' \n' else A.index(ch)

def full_tensor(mix):
    mixd = S.MIXES[mix] if isinstance(mix, str) else mix
    return sum(w * S.lang_prob(l, 'all') for l, w in mixd.items()).reshape(B, B, B)

def _share(num, den):
    return np.divide(num, den, out=np.zeros_like(num), where=den > 0)

def merge(p, x, y, m):
    bi = p.sum(axis=2)
    f_next = _share(p[x, y, :], np.full(B, bi[x, y]))          # P(n | x, y)
    f_after = _share(p[:, x, y], bi[:, x])                     # indexed by a: P(y follows | a, x)
    f_before = _share(p[x, y, :], bi[y, :])                    # indexed by n: P(x precedes | y, n)
    q = p.copy(); new = np.zeros_like(p)
    new[:, m, :] += np.outer(p[:, x, y], f_next)               # (a, x, y) -> (a, M, n)
    q[:, x, y] = 0
    q[x, y, :] = 0                                             # (x, y, n) dropped
    mv = q[y, :, :] * f_before[:, None]; q[y, :, :] -= mv; new[m, :, :] += mv     # (y, n, r) -> (M, n, r)
    mv = q[:, :, x] * f_after[None, :]; q[:, :, x] -= mv; new[:, :, m] += mv      # (q, a, x) -> (q, a, M)
    return q + new

def substitute(p, x, r):
    bi = p.sum(axis=2)
    f_before = _share(p[x, x, :], bi[x, :])                    # indexed by n: P(this x was the repeated one | x, n)
    q = p.copy(); new = np.zeros_like(p)
    mv = q[:, x, x].copy(); q[:, x, x] = 0; new[:, x, r] += mv                    # (a, x, x) -> (a, x, R)
    mv = q[x, x, :].copy(); q[x, x, :] = 0; new[x, r, :] += mv                    # (x, x, n) -> (x, R, n)
    mv = q[x, :, :] * f_before[:, None]; q[x, :, :] -= mv; new[r, :, :] += mv     # (x, n, s) -> (R, n, s)
    return q + new

def filtered(p, symtok):
    issym = np.zeros(B, bool); issym[symtok] = True
    flat = p.ravel(); idx = np.nonzero(flat)[0]
    a, b, c = idx // (B * B), (idx // B) % B, idx % B
    w = flat[idx] * 1000.0
    keep = issym[a] | issym[b] | issym[c]
    a, b, c, w = a[keep], b[keep], c[keep], w[keep]
    order = np.argsort(-w); cs = np.cumsum(w[order]); k = np.searchsorted(cs, 0.997 * cs[-1]) + 1
    sel = order[:k]
    return a[sel], b[sel], c[sel], w[sel]

class MacroScorer(S.Scorer):
    def __init__(self, mix='james', macros=(), W=None, repeat=False):
        super().__init__(mix, W)
        p = full_tensor(mix)
        self.mtok = {}
        for k, s in enumerate(macros):
            assert len(s) == 2, 'macros are character pairs'
            self.mtok[s] = FREE_TOKENS[k]
            p = merge(p, tok(s[0]), tok(s[1]), self.mtok[s])
        self.rtok = None
        if repeat:
            self.rtok = FREE_TOKENS[len(macros)]
            for ch in S.SYMSET:
                p = substitute(p, A.index(ch), self.rtok)
        extra = list(self.mtok.values()) + ([self.rtok] if self.rtok is not None else [])
        self.symtok = np.array(list(SYMTOK) + extra)
        self.a, self.b, self.c, self.w = filtered(p, self.symtok)
        self.tokmask = {int(t): ((self.a == t) | (self.b == t) | (self.c == t)) for t in self.symtok}
        self.place = {}

    def maps(self, sym):
        P, Sl = super().maps(sym)
        for name, t in list(self.mtok.items()) + ([('REP', self.rtok)] if self.rtok is not None else []):
            v = self.place[name]
            pos, layer = v if isinstance(v, tuple) else (v, True)
            P[t] = pos; Sl[t] = layer
        return P, Sl

    def score_with(self, sym, place):
        self.place = dict(place)
        return self.score(sym)
