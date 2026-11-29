"""Simulated-annealing search over Symbols layouts.  The 26 movable symbols are assigned to free slots; backslash (30),
Backspace (20), Space (33), Enter (34), Tab (43), Delete (44) are pinned (James: leave backslash at 30; the right-hand
Space/Enter/BS/Del keys are his call).  Objective = model score + lam * (keys moved vs a reference layout)."""
import numpy as np, random, math, sys, json, time
import go60, effort, score
from score import *

MOVABLE = list(SYMSET)      # ROUND 2 (v3): backslash is movable too (round 1 pinned it at 30)
LEFT_SLOTS = list(range(12, 18)) + list(range(24, 30)) + list(range(36, 42)) + [54, 55, 56]
RIGHT_SLOTS = [18, 19, 21, 22, 23, 31, 32, 42, 47]
STD_SLOTS = LEFT_SLOTS + RIGHT_SLOTS
R5_SLOTS = [48, 49, 50, 51, 52, 53]
NUM_SLOTS = list(range(1, 11))

def tok2ch(c):
    return ' ' if c == SPS else '\n' if c == NLS else A[c]
def ch2tok(c):
    return SPS if c == ' ' else NLS if c == '\n' else A.index(c)

def template(extra=(), clear=()):
    t = list(LAYOUTS['committed c24777b'])
    for p in clear: t[p] = None
    for p in range(60):
        if isinstance(t[p], str) and len(t[p]) == 1 and (t[p] in MOVABLE or t[p] in extra):
            t[p] = None
    return t

def to_layout(slots, content, fixed=None, extra=(), clear=()):
    t = template(extra, clear)
    for p, ch in (fixed or {}).items():
        t[p] = ch
    for p, c in zip(slots, content):
        if c >= 0:
            t[p] = tok2ch(c)
    return t

def from_layout(sym, slots, extra=()):
    return [ch2tok(sym[p]) if isinstance(sym[p], str) and len(sym[p]) == 1 and (sym[p] in MOVABLE or sym[p] in extra) else -1 for p in slots]

def anneal(sc, slots, init=None, ref=None, lam=0.0, steps=30000, seed=0, T0=2.0, T1=0.02, forbid=(), fixed=None, extra=(), clear=(), pairs=()):
    rng = random.Random(seed)
    fixed = dict(fixed or {})
    slots = [p for p in slots if p not in fixed]; n = len(slots)
    toks = [A.index(c) for c in MOVABLE if c not in fixed.values()] + [ch2tok(c) for c in extra]
    if init is None:
        content = toks + [-1] * (n - len(toks)); rng.shuffle(content)
    else:
        content = list(init)
    base_sym = to_layout(slots, content, fixed, extra, clear)
    P, S = sc.maps(base_sym)
    refpos = {}
    if ref is not None:
        for p in range(60):
            ch = ref[p]
            if isinstance(ch, str) and len(ch) == 1 and ch in MOVABLE:
                refpos[A.index(ch)] = p
    def moved(t, pos):
        return 0 if (not refpos or refpos.get(t, -1) == pos) else 1
    fb = forbid if isinstance(forbid, dict) else {}
    pen = lambda t, pos: 50.0 if pos in fb.get(t, ()) else 0.0
    CP = 30.0
    viol = lambda P: sum(CP for ta, tb, al in pairs if (int(P[ta]), int(P[tb])) not in al)   # ROUND 2 learnability constraints (soft)
    cur = viol(P) + sc.total(P, S) + lam * sum(moved(t, P[t]) for t in toks) + sum(pen(t, P[t]) for t in toks)
    best = (cur, list(content))
    for step in range(steps):
        T = T0 * (T1 / T0) ** (step / steps)
        i, j = rng.randrange(n), rng.randrange(n)
        if i == j or (content[i] < 0 and content[j] < 0):
            continue
        ti, tj = content[i], content[j]
        mask = np.zeros(len(sc.w), bool)
        for t in (ti, tj):
            if t >= 0: mask |= sc.tokmask[t]
        idx = np.nonzero(mask)[0]
        old = sc.total(P, S, idx) + viol(P)
        dm = 0; dp = 0
        if ti >= 0:
            dm -= moved(ti, P[ti]); dp -= pen(ti, P[ti]); P[ti] = slots[j]; dm += moved(ti, P[ti]); dp += pen(ti, P[ti])
        if tj >= 0:
            dm -= moved(tj, P[tj]); dp -= pen(tj, P[tj]); P[tj] = slots[i]; dm += moved(tj, P[tj]); dp += pen(tj, P[tj])
        new = sc.total(P, S, idx) + viol(P)
        d = new - old + lam * dm + dp
        if d <= 0 or rng.random() < math.exp(-d / T):
            content[i], content[j] = tj, ti
            cur += d
            if cur < best[0] - 1e-9:
                best = (cur, list(content))
        else:
            if ti >= 0: P[ti] = slots[i]
            if tj >= 0: P[tj] = slots[j]
    return best

def moves_vs(sym, ref):
    return sum(1 for p in range(60) if isinstance(sym[p], str) and len(sym[p]) == 1 and sym[p] in MOVABLE and sym[p] != ref[p])

if __name__ == '__main__':
    sc = Scorer('james')
    t0 = time.time()
    b = anneal(sc, STD_SLOTS, steps=20000, seed=1)
    sym = to_layout(STD_SLOTS, b[1]); check_complete(sym)
    print('time', time.time() - t0, 'best', b[0], 'recheck', sc.score(sym))
    print(diagram(sym))
    print('committed', sc.score(LAYOUTS['committed c24777b']))
