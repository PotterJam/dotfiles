"""Score a Symbols-layer layout against corpus trigram counts with the effort model in effort.py.

A 'window' is a corpus character trigram (a, b, c).  Every key press is mapped to (position, layer):
  * letters / digits / _ ' , . / and ordinary Space/Enter  -> base layer (Gallium) positions, fixed
  * the 26 movable symbols + backslash                     -> Symbols layer position given by the layout
  * a Space/Enter typed between two layer symbols          -> token SPS/NLS = the layer's own Space (33) / Enter (34)
The score is the effort of everything that depends on the layout: any term that involves at least one layer symbol
(unigram effort + hold cramp, layer entry, bigram, skip-bigram and trigram terms).  Units: effort per 1000 keystrokes.
"""
import os, glob
import numpy as np
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "corpus"))
import go60, effort
import build_corpus as bc

HERE = os.path.dirname(os.path.abspath(__file__))
AGG = os.path.join(HERE, '..', 'corpus', 'agg')
A = bc.ALPHA
SYMSET = bc.SYMSET                     # 27 chars incl. backslash
SPS, NLS = bc.SPS, bc.NLS
SYMTOK = np.array([A.index(c) for c in SYMSET] + [SPS, NLS])
ISSYM = np.zeros(bc.B, bool); ISSYM[SYMTOK] = True
LAYER_KEY = 59
BASE_FILE = os.path.join(HERE, '..', 'james_c24777b.json')
BASE, _ = go60.load_layout(BASE_FILE)

def tri_prob(lang, variant='all'):
    z = np.load(os.path.join(AGG, '%s.%s.npz' % (lang, variant)))
    t = z['tri'].astype(float)
    return t / t.sum()

MIXES = {   # share of typed characters (ASSUMPTION from James: mainly Elixir, C#, JS/TS + lots of English)
    'james': {'elixir': .30, 'csharp': .25, 'ts': .15, 'js': .10, 'english': .20},
    'elixir': {'elixir': 1}, 'csharp': {'csharp': 1}, 'ts': {'ts': 1}, 'js': {'js': 1}, 'english': {'english': 1},
    'code': {'elixir': 1 / 3, 'csharp': 1 / 3, 'ts': 1 / 6, 'js': 1 / 6},
    'elixir_heavy': {'elixir': .5, 'csharp': .15, 'ts': .1, 'js': .05, 'english': .2},
    'csharp_heavy': {'elixir': .15, 'csharp': .5, 'ts': .1, 'js': .05, 'english': .2},
    'web_heavy': {'elixir': .15, 'csharp': .15, 'ts': .3, 'js': .2, 'english': .2},
    'english_heavy': {'elixir': .15, 'csharp': .15, 'ts': .1, 'js': .05, 'english': .55},
}

def lang_prob(lang, variant):
    if lang == 'english':
        return .5 * tri_prob('prose', variant) + .5 * tri_prob('chat', variant)
    return tri_prob(lang, variant)

_cache = {}
def mixture(name_or_dict, variant='all'):
    key = (str(name_or_dict), variant)
    if key in _cache:
        return _cache[key]
    mix = MIXES[name_or_dict] if isinstance(name_or_dict, str) else name_or_dict
    p = sum(w * lang_prob(l, variant) for l, w in mix.items())
    B = bc.B
    idx = np.nonzero(p)[0]
    a, b, c = idx // (B * B), (idx // B) % B, idx % B
    w = p[idx] * 1000.0
    keep = ISSYM[a] | ISSYM[b] | ISSYM[c]
    a, b, c, w = a[keep], b[keep], c[keep], w[keep]
    # drop the long tail: keep 99.7 % of the layout-dependent weight
    order = np.argsort(-w); cs = np.cumsum(w[order]); k = np.searchsorted(cs, 0.997 * cs[-1]) + 1
    sel = order[:k]
    out = (a[sel], b[sel], c[sel], w[sel], float(w.sum()))
    _cache[key] = out
    return out

class Scorer:
    def __init__(self, mix='james', W=None, variant='all', tables=None, freed=False, scale=None):
        self.freed = freed      # ROUND 2: Space/Enter are NOT on the layer; a space/newline between two layer symbols is typed on the base thumb keys 58/57 (thumb bounce)
        self.a, self.b, self.c, self.w, self.total_sym_weight = mixture(mix, variant)
        if scale:       # ROUND 3: typed-count scale per character, e.g. {'}': 0.2} = auto-pairing types only 20% of the corpus '}' (windows weighted by f per occurrence)
            w = self.w.copy()
            for ch, f in scale.items():
                t = A.index(ch); w = w * f ** ((self.a == t).astype(int) + (self.b == t) + (self.c == t))
            self.w = w
        self.T = tables if tables is not None else effort.tables(W)
        self.W = self.T['W']
        self.base_tok = np.full(bc.B, -1)
        for p, ch in enumerate(BASE):
            if isinstance(ch, str) and len(ch) == 1 and ch in A:
                self.base_tok[A.index(ch)] = p
        # token masks for incremental evaluation
        self.tokmask = {int(t): ((self.a == t) | (self.b == t) | (self.c == t)) for t in SYMTOK}

    # ----------------------------------------------------------- mapping
    def maps(self, sym):
        """sym: list of 60 (char | special | None | 'TRANS') -> (P, S) token arrays"""
        P = self.base_tok.copy(); S = np.zeros(bc.B, bool)
        for p, ch in enumerate(sym):
            if isinstance(ch, str) and len(ch) == 1:
                if ch in SYMSET:
                    t = A.index(ch)
                elif ch == ' ':
                    t = SPS
                elif ch == '\n':
                    t = NLS
                else:
                    continue
                P[t] = p; S[t] = True
        if self.freed:
            P[SPS], S[SPS] = 58, False
            P[NLS], S[NLS] = 57, False
        for t in SYMTOK:
            if not S[t] and not (self.freed and t in (SPS, NLS)):
                P[t] = 0   # missing from layout: charged as position 0; callers assert completeness
        return P, S

    # ----------------------------------------------------------- core
    def terms(self, P, S, idx=None):
        T = self.T; W = self.W
        if idx is None:
            a, b, c, w = self.a, self.b, self.c, self.w
        else:
            a, b, c, w = self.a[idx], self.b[idx], self.c[idx], self.w[idx]
        pa, pb, pc = P[a], P[b], P[c]
        Sa, Sb, Sc = S[a], S[b], S[c]
        inS = Sa | Sb | Sc
        tr = lambda x: np.where(x < 0, 0, x)
        pa, pb, pc = tr(pa), tr(pb), tr(pc)
        out = {}
        # unigram effort of the middle key + hold cramp on the right hand
        nbr = Sa | Sc
        hold = np.where(nbr, 1.0, W['tap'])
        out['key'] = np.where(Sb, T['E1'][pb], 0.0)
        out['cramp'] = np.where(Sb, hold * T['HC'][pb], 0.0)
        # layer entry (thumb press + boundary) and the thumb slide from the right thumb's own Space/Enter
        ent = Sb & ~Sa
        afterSP = ent & ((a == SPS) | (a == NLS)) if self.freed else np.zeros(len(a), bool)
        es = np.where(afterSP, W['bscale'], 1.0)          # re-entry after a freed-space bounce is scaled by bscale
        out['entry'] = np.where(ent, (T['E1'][LAYER_KEY] + W['lb']) * es, 0.0)
        thumb_a = (~Sa) & ((pa == 57) | (pa == 58)) & ((a < 2) | (a == SPS) | (a == NLS))
        out['slide'] = np.where(ent & thumb_a, T['sfb'][pa, LAYER_KEY] * es, 0.0)
        if self.freed:
            isSP = (b == SPS) | (b == NLS)
            out['bounce'] = np.where(isSP, T['E1'][pb] + W['bscale'] * W['bounce'] * T['sfb'][pb, LAYER_KEY], 0.0)
        # bigram (a, b)
        bi = Sa | Sb
        right = (go60.HAND[pa] == 1)
        scale = np.where(Sa & Sb, np.where(right, W['hpr'], 1.0), 0.0)
        xs = np.where(Sa & Sb, 1.0, W['xlayer'])
        out['sfb'] = np.where(bi, T['sfb'][pa, pb] * xs, 0.0)
        out['scissor'] = np.where(bi, T['sc'][pa, pb] * xs, 0.0)
        out['lsb'] = np.where(bi, T['lsb'][pa, pb] * xs, 0.0)
        out['outer'] = np.where(bi, T['os'][pa, pb] * xs, 0.0)
        out['roll'] = np.where(bi, T['roll'][pa, pb] * scale, 0.0)
        # skip-bigram (a, c)
        out['sfs'] = np.where(Sa | Sc, T['sfs'][pa, pc], 0.0)
        # trigram
        same = (Sa == Sb) & (Sb == Sc)
        rt = (go60.HAND[pa] == 1) & (go60.HAND[pb] == 1) & (go60.HAND[pc] == 1)
        s3 = np.where(Sa & Sb & Sc, np.where(rt, W['hpr'], 1.0), 1.0)
        out['roll3'] = np.where(inS & same, T['T3R'][pa, pb, pc] * s3, 0.0)
        out['redirect'] = np.where(inS, T['T3P'][pa, pb, pc], 0.0)
        return {k: v * w for k, v in out.items()}, (a, b, c, w)

    def total(self, P, S, idx=None):
        t, _ = self.terms(P, S, idx)
        return float(sum(v.sum() for v in t.values()))

    def score(self, sym, breakdown=False):
        P, S = self.maps(sym)
        t, win = self.terms(P, S)
        tot = float(sum(v.sum() for v in t.values()))
        if breakdown:
            return tot, {k: float(v.sum()) for k, v in t.items()}, t, win
        return tot

# ------------------------------------------------------------------------- layouts
def chars_of(path, layer=1):
    return go60.load_layer_chars(path, layer)

def display(ch):
    return {'<BS>': '⌫', '<DEL>': '⌦', '<TAB>': '⇥', ' ': '␣', '\n': '⏎', None: '·', 'TRANS': '‥'}.get(ch, ch)

def diagram(sym, indent=''):
    """Rows R2-R4 and the left thumbs as in the brief; the number row (0-11) and R5 (48-53) are added only when they hold a symbol."""
    has = lambda r: any(isinstance(sym[i], str) and len(sym[i]) == 1 and sym[i] in SYMSET for i in r)
    rows = []
    if has(range(0, 12)):
        rows.append(indent + ' '.join('%-2s' % display(sym[i]) for i in range(0, 6)).rstrip() + '     ' + ' '.join('%-2s' % display(sym[i]) for i in range(6, 12)).rstrip() + '    (number row)')
    for a in (12, 24, 36):
        L = ' '.join('%-2s' % display(sym[i]) for i in range(a, a + 6)).rstrip()
        R = ' '.join('%-2s' % display(sym[i]) for i in range(a + 6, a + 12)).rstrip()
        rows.append(indent + L + '     ' + R)
    if has(range(48, 54)):
        rows.append(indent + '      ' + ' '.join('%-2s' % display(sym[i]) for i in (48, 49, 50)) + '       ' + ' '.join('%-2s' % display(sym[i]) for i in (51, 52, 53)) + '    (row 5)')
    rows.append(indent + '      ' + ' '.join('%-2s' % display(sym[i]) for i in (54, 55, 56)))
    return '\n'.join(rows)

LAYOUTS = {}
def load_known():
    base_dir = os.path.join(HERE, '..')
    LAYOUTS['committed c24777b'] = chars_of(os.path.join(base_dir, 'james_c24777b.json'))
    LAYOUTS['bab2dba (muscle memory)'] = chars_of(os.path.join(base_dir, 'james_bab2dba.json'))
    p = list(LAYOUTS['committed c24777b'])
    prop = {12: '^', 13: '[', 14: '{', 15: '}', 16: ']', 17: '%', 24: '*', 25: '?', 26: '-', 27: '=', 28: '"', 29: '+',
            36: '~', 37: '<', 38: '|', 39: '&', 40: '>', 41: '`', 54: '!', 55: ':', 56: ';', 19: '#', 22: '@', 21: '$'}
    for i in (12, 13, 14, 15, 16, 17, 24, 25, 26, 27, 28, 29, 36, 37, 38, 39, 40, 41, 54, 55, 56, 19, 21, 22):
        p[i] = prop[i]
    LAYOUTS['proposal (rejected)'] = p
load_known()

def check_complete(sym):
    got = sorted(ch for ch in sym if isinstance(ch, str) and len(ch) == 1 and ch in SYMSET)
    want = sorted(SYMSET)
    assert got == want, (set(want) - set(got), [c for c in got if got.count(c) > 1])

if __name__ == '__main__':
    import time
    for name, sym in LAYOUTS.items():
        check_complete(sym)
    sc = Scorer('james')
    print('windows', len(sc.w), 'sym weight/1000', sc.total_sym_weight)
    for name, sym in LAYOUTS.items():
        t0 = time.time(); tot, br, _, _ = sc.score(sym, True)
        print('%-26s %8.2f  (%.0f ms)  ' % (name, tot, 1000 * (time.time() - t0)), {k: round(v, 1) for k, v in br.items()})
        print(diagram(sym, '    '))
