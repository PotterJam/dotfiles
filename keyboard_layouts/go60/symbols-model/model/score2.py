"""ROUND 4b part 2: scorer that can put a layer symbol on a BASE-layer key (typed with no layer key) and can count windows with `_`.
Differences from score.Scorer (only for tokens flagged 'bq' = counted base tokens: `_` always, and any symbol given a base position):
  * a window is counted if it holds any layer token OR any bq token
  * bq tokens on the base layer pay: unigram effort (key), bigram/skip/trigram terms with full weight against base neighbours (same layer: xs=1, roll credit 1)
    but no layer entry, no hold cramp.
With no base symbols, Scorer2 == Scorer + a layout-independent constant from the `_` windows (differences between layouts agree)."""
import numpy as np
import score as S
import go60
from score import *
class Scorer2(S.Scorer):
    def __init__(self, mix='james', W=None, extra=('_',), basepos=None, **kw):
        super().__init__(mix, W, 'all', None, **kw)
        B = S.bc.B; self.extra = [A.index(c) for c in extra]
        keep_tok = S.ISSYM.copy()
        for t in self.extra: keep_tok[t] = True
        m = S.MIXES[mix] if isinstance(mix, str) else mix
        p = sum(wt * S.lang_prob(l, 'all') for l, wt in m.items())
        idx = np.nonzero(p)[0]; a, b, c = idx // (B * B), (idx // B) % B, idx % B; w = p[idx] * 1000.0
        keep = keep_tok[a] | keep_tok[b] | keep_tok[c]; a, b, c, w = a[keep], b[keep], c[keep], w[keep]
        order = np.argsort(-w); cs = np.cumsum(w[order]); k = np.searchsorted(cs, 0.997 * cs[-1]) + 1; sel = order[:k]
        self.a, self.b, self.c, self.w = a[sel], b[sel], c[sel], w[sel]
        self.tokmask = {int(t): ((self.a == t) | (self.b == t) | (self.c == t)) for t in list(S.SYMTOK) + self.extra}
        self.basepos = {A.index(ch): pp for ch, pp in (basepos or {}).items()}
        self.bq = np.zeros(B, bool)
        for t in self.extra: self.bq[t] = True
        for t in self.basepos: self.bq[t] = True
        self.base_default = {t: int(self.base_tok[t]) for t in self.extra}
    def maps(self, sym, basepos=None):
        P, Sm = super().maps(sym)
        bp = self.basepos if basepos is None else {A.index(ch): pp for ch, pp in basepos.items()}
        for t in self.extra:
            P[t] = self.base_default[t]; Sm[t] = False
        for p_, ch in enumerate(sym):                               # `_` (or another extra token) placed on the layer
            if isinstance(ch, str) and len(ch) == 1 and ch in A and A.index(ch) in self.extra: P[A.index(ch)] = p_; Sm[A.index(ch)] = True
        for t, pp in bp.items(): P[t] = pp; Sm[t] = False
        self._bq_now = self.bq.copy()
        for t in bp: self._bq_now[t] = True
        return P, Sm
    def terms(self, P, Sm, idx=None):
        T = self.T; W = self.W
        a, b, c, w = (self.a, self.b, self.c, self.w) if idx is None else (self.a[idx], self.b[idx], self.c[idx], self.w[idx])
        pa, pb, pc = P[a], P[b], P[c]; La, Lb, Lc = Sm[a], Sm[b], Sm[c]
        bq = getattr(self, '_bq_now', self.bq)
        Ga, Gb, Gc = La | bq[a], Lb | bq[b], Lc | bq[c]; inG = Ga | Gb | Gc
        tr = lambda x: np.where(x < 0, 0, x); pa, pb, pc = tr(pa), tr(pb), tr(pc)
        out = {}
        nbr = La | Lc; hold = np.where(nbr, 1.0, W['tap'])
        out['key'] = np.where(Gb, T['E1'][pb], 0.0)
        out['cramp'] = np.where(Lb, hold * T['HC'][pb], 0.0)
        ent = Lb & ~La
        out['entry'] = np.where(ent, (T['E1'][LAYER_KEY] + W['lb']), 0.0)
        thumb_a = (~La) & ((pa == 57) | (pa == 58)) & ((a < 2) | (a == SPS) | (a == NLS))
        out['slide'] = np.where(ent & thumb_a, T['sfb'][pa, LAYER_KEY], 0.0)
        bi = Ga | Gb; same = (La == Lb); right = (go60.HAND[pa] == 1)
        scale = np.where(same, np.where(La & right, W['hpr'], 1.0), 0.0); xs = np.where(same, 1.0, W['xlayer'])
        out['sfb'] = np.where(bi, T['sfb'][pa, pb] * xs, 0.0); out['scissor'] = np.where(bi, T['sc'][pa, pb] * xs, 0.0)
        out['lsb'] = np.where(bi, T['lsb'][pa, pb] * xs, 0.0); out['outer'] = np.where(bi, T['os'][pa, pb] * xs, 0.0)
        out['roll'] = np.where(bi, T['roll'][pa, pb] * scale, 0.0)
        out['sfs'] = np.where(Ga | Gc, T['sfs'][pa, pc], 0.0)
        same3 = (La == Lb) & (Lb == Lc); rt = (go60.HAND[pa] == 1) & (go60.HAND[pb] == 1) & (go60.HAND[pc] == 1)
        s3 = np.where(La & Lb & Lc, np.where(rt, W['hpr'], 1.0), 1.0)
        out['roll3'] = np.where(inG & same3, T['T3R'][pa, pb, pc] * s3, 0.0); out['redirect'] = np.where(inG, T['T3P'][pa, pb, pc], 0.0)
        return {k: v * w for k, v in out.items()}, (a, b, c, w)
    def total(self, P, Sm, idx=None):
        t, _ = self.terms(P, Sm, idx); return float(sum(v.sum() for v in t.values()))
    def score(self, sym, breakdown=False, basepos=None):
        P, Sm = self.maps(sym, basepos); t, win = self.terms(P, Sm); tot = float(sum(v.sum() for v in t.values()))
        return (tot, {k: float(v.sum()) for k, v in t.items()}, t, win) if breakdown else tot
