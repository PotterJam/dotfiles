"""Effort model for the Go60 Symbols layer (right thumb holds / taps the layer key at position 59).

Every weight lives in DEFAULT_W with a provenance tag.  tables(W) turns weights into lookup tables over key positions;
score.py combines them with corpus n-gram counts.

Costs are positive = bad.  Roll bonuses are negative.  Units: 'effort' (glove80-layout scale, home-row index ~ 1.0).
"""
import numpy as np
import go60
from go60 import HAND, FINGER, COL, ROW, XY, LX

NK = 60
IS_THUMB = np.arange(NK) >= 54
RIGHT = HAND == 1

# ---------------------------------------------------------------- weights (value, provenance)
# SRC tags:  G80 = uynx/glove80-layout main.cpp (2026-11-19) ; OXY = Oxeylyzer config.toml (2026-11-12) ;
#            KC = Keycraft weights.txt (2026-11-25) ; KLD = Keyboard Layouts Doc ; DG = dariogoetz crkbd.yml / default.yml
#            ASSUME = my assumption (no source) ; FIT = fitted to James's own reports
DEFAULT_W = dict(
    # pair terms
    sfb=4.0,        # G80 sfb 4 (x distance); KC -8 / OXY -7 on their own scales
    sfs=1.5,        # G80 sfs 1.5
    rep=0.5,        # ASSUME: same key twice (== (( ** && ||); DG same_key_offset 0.25 (x finger factor), Getreuer: doubled keys off pinkies
    scissor=5.0,    # G80 scissor 5 (KC FSB 1/3 of SFB; Kuhlmak 10 vs SFB 10)
    half=1.5,       # G80 half_scissor 1.5
    wide=2.0,       # G80 wide_jump 2
    lsb=1.0,        # G80 lsb 1 (adjacent fingers, outer/inner column); KC/KLD: adjacent fingers >=2U apart
    inroll=0.6,     # G80 inroll -0.6
    outroll=0.3,    # G80 outroll -0.3
    skiproll=0.5,   # ASSUME: roll bonus x0.5 when fingers not adjacent (shirolyzer: credit fades with distance)
    ringpinky=0.5,  # G80 ring_pinky: halves the roll bonus
    roll3=0.3,      # G80 roll3 -0.3
    redirect=1.5,   # G80 redirect 1.5
    badredir=1.5,   # G80 bad_redirect (no index finger): total 3.0
    thumb_sfb=2.0,  # G80 thumb_sfb 2
    # layer terms
    lb=0.75,        # G80 layer_boundary 0.75 per switch between layers (entering and leaving a symbol run each pay it)
    thumb_slide=0.5,# ASSUME: leaving the layer onto the right thumb's own Space/Enter key costs half (thumb already there)
    # James-specific / thumb-hold terms
    os=1.2,         # FIT+KC/G80: starting a same-hand bigram on the outer pinky column (James: 'hard to roll from')
    cramp=1.0,      # FIT: scale of the right-hand hold-cramp map below (James: inner col 18/30 'terrible', RH bottom row cramped)
    tap=0.6,        # ASSUME: share of the cramp felt when a lone symbol is TAPPED (sticky layer) rather than held
    hpr=0.5,        # ASSUME: roll bonus kept for right-hand rolls inside a held layer (G80 cancels rolls across a layer boundary)
    grid='g80',     # which published position-effort grid
    thumbs=(1.3, 1.1, 1.8),   # RIGHT thumb T1,T2,T3 (59,58,57)
    thumbsL=(1.3, 1.1, 1.8),  # ROUND 2: LEFT thumb T1,T2,T3 = keys 54,55,56. Default = round-1 ranking A (55 best, 54 decent, 56 worst). James is unsure, so round 2 runs A, B=(1.8,1.1,1.4) and E=(1.5,1.1,1.5)
    bounce=1.0,     # ROUND 2, ASSUME: freed-right-hand setups only. Extra cost of the thumb leg 59->58 (releasing the layer to press base Space/Enter) as a multiple of the 58->59 slide cost already charged on re-entry")   # ASSUME: T1,T2,T3 effort (DG crkbd thumbs 6,3,6 vs home-middle 2; Go60 T1 sits right under the fingers: Arslan review)
    bscale=1.0,     # ROUND 2, ASSUME: scales EVERYTHING a freed-space bounce costs (the thumb leg, the re-entry press, boundary and slide). 0 = a bounce is free apart from the Space key press itself
    xlayer=0.4,     # G80 sfs/sfb = 1.5/4: a same-finger pair split by the layer-key press behaves like a skip-bigram, so its penalties are scaled
    thumb_mix=0.3,  # ASSUME: moving between a thumb key and a same-hand finger key (no analyzer models it: G80 returns 0, oxeylyzer scores thumb trigrams 0)
    finger_speed=True,  # OXY/Genkey finger-speed ratios (pinky 3.9x index) for SFB/SFS/rep
    colcramp=(0.5, 0.5, 0.0, 0.0, 0.3, 0.5),   # ROUND 2 (v3): C1..C6 extra effort for RIGHT-hand keys while the right thumb is down. James tested J and P (positions 18, 30): 'better than I thought, dock them slightly' => C1 2.5 -> 0.5 and C2 0.8 -> 0.5 (round 1 had 2.5, 0.8). Bottom row still cramped (rowcramp)
    rowcramp=(0.3, 0.0, 0.0, 1.2, 2.0),        # FIT: R1..R5
    r5=None,        # ROUND 4b: if set, effort of every row-5 key (48-50 left, 51-53 right); default = bottom row x1.4. James: row 5 is 'very very hard to hit'
)

G80 = {  # rows number/top/home/bottom, col0 = outer pinky .. col5 = inner index   (uynx/glove80-layout EFFORT[4][6])
    'number': [6.0, 4.5, 3.5, 3.0, 3.5, 4.5],
    'top':    [4.0, 2.6, 1.8, 1.4, 1.6, 2.4],
    'home':   [2.8, 1.6, 1.2, 1.0, 1.0, 1.9],
    'bottom': [4.0, 2.8, 2.0, 1.7, 1.5, 2.6],
}
CRK = {  # dariogoetz crkbd.yml (outer -> inner), divided by 2 so home-middle = 1.0
    'top':    [25, 20, 9, 5, 11, 17], 'home': [9, 5, 3, 2, 2, 8], 'bottom': [25, 10, 11, 11, 7, 11]}
CYA = {  # Cyanophage playground effort grid (outer -> inner, left half), +1 so best key = 1
    'top': [5, 3, 2, 1, 2, 7], 'home': [5, 1, 0, 0, 0, 5], 'bottom': [7, 3, 2, 2, 1, 8]}

def _grid(name):
    """-> 5x6 array [R1..R5][C1..C6]"""
    if name == 'g80':
        g = {k: np.array(v[::-1], float) for k, v in G80.items()}
        r5 = g['bottom'] * 1.4
    elif name == 'crk':
        g = {k: np.array(v[::-1], float) / 2 for k, v in CRK.items()}
        g['number'] = g['top'] * 1.3; r5 = g['bottom'] * 1.4
    elif name == 'cya':
        g = {k: (np.array(v[::-1], float) + 1) for k, v in CYA.items()}
        g['number'] = g['top'] * 1.3; r5 = g['bottom'] * 1.4
    else:
        raise ValueError(name)
    return np.vstack([g['number'], g['top'], g['home'], g['bottom'], r5])   # ASSUME: R5 = bottom x1.4

FS_SPEED = np.array([5.5 / 1.4, 5.5 / 3.6, 5.5 / 4.8, 1.0])   # pinky, ring, middle, index (OXY finger_weights lp 1.4 lr 3.6 lm 4.8 li 5.5)
FLEN = np.array([1, 2, 3, 2])                                  # P R M I (KLD / G80 / KC)
TH_N = {54: 0, 55: 1, 56: 2, 57: 2, 58: 1, 59: 0}

def tables(W=None):
    W = dict(DEFAULT_W, **(W or {}))
    g = _grid(W['grid'])
    E1 = np.zeros(NK); HC = np.zeros(NK)
    for p in range(NK):
        if IS_THUMB[p]:
            E1[p] = (W['thumbsL'] if p < 57 else W['thumbs'])[TH_N[p]]
        else:
            E1[p] = g[ROW[p] - 1, COL[p] - 1]
            if ROW[p] == 5 and W['r5'] is not None: E1[p] = W['r5']
            if RIGHT[p]:
                HC[p] = W['cramp'] * (W['colcramp'][COL[p] - 1] + W['rowcramp'][ROW[p] - 1])
    fs = FS_SPEED if W['finger_speed'] else np.ones(4)
    P, Q = np.meshgrid(np.arange(NK), np.arange(NK), indexing='ij')
    fin = ~IS_THUMB
    same_hand = (HAND[P] == HAND[Q])
    fP, fQ = FINGER[P], FINGER[Q]
    dx = np.abs(LX[P] - LX[Q]); dy = np.abs(XY[P, 1] - XY[Q, 1])
    dist = np.sqrt(1.4 * dx ** 2 + dy ** 2)
    both_f = same_hand & fin[P] & fin[Q]
    fsp = fs[np.minimum(fP, 3)]
    # --- penalties split by kind
    sfb = np.zeros((NK, NK)); sc = np.zeros((NK, NK)); lsb = np.zeros((NK, NK)); osn = np.zeros((NK, NK)); roll = np.zeros((NK, NK))
    sf = both_f & (fP == fQ)
    sfb[sf & (P == Q)] = (W['rep'] * fsp)[sf & (P == Q)]
    m = sf & (P != Q); sfb[m] = (W['sfb'] * dist * fsp)[m]
    th = same_hand & IS_THUMB[P] & IS_THUMB[Q]
    sfb[th & (P != Q)] = (W['thumb_sfb'] * np.sqrt(dx ** 2 + dy ** 2))[th & (P != Q)]
    sfb[th & (P == Q)] = W['rep']
    mix = same_hand & (IS_THUMB[P] ^ IS_THUMB[Q])
    sfb[mix] = W['thumb_mix']
    df = both_f & (fP != fQ)
    adj = df & (np.abs(fP - fQ) == 1)
    dR = ROW[Q] - ROW[P]                      # >0: q is on a lower row
    lowfing_len = np.where(dR > 0, FLEN[np.minimum(fQ, 3)], FLEN[np.minimum(fP, 3)])
    upfing_len = np.where(dR > 0, FLEN[np.minimum(fP, 3)], FLEN[np.minimum(fQ, 3)])
    full = adj & (np.abs(dR) >= 2)
    halfm = adj & (np.abs(dR) == 1) & (lowfing_len > upfing_len)
    wide = df & ~adj & (np.abs(dR) >= 2)
    sc[full] = W['scissor']; sc[halfm] = W['half']; sc[wide] = W['wide']
    lsbm = adj & (dx >= 2.0 - 1e-9)
    lsb[lsbm] = W['lsb']
    osn[df & (COL[P] == 6)] = W['os']
    # rolls
    rowf = np.where(dR == 0, 1.0, np.where((np.abs(dR) == 1) & ~halfm, 0.5, 0.0))
    fingf = np.where(adj, 1.0, W['skiproll'])
    rp = ((fP == 0) & (fQ == 1)) | ((fP == 1) & (fQ == 0))
    base = np.where(fQ > fP, W['inroll'], W['outroll'])
    roll[df] = (-base * rowf * fingf * np.where(rp, W['ringpinky'], 1.0))[df]
    roll[full | lsbm | wide] = 0.0
    # --- skipgram (a _ c) same finger different key, any middle key
    sfs = np.zeros((NK, NK))
    m2 = both_f & (fP == fQ) & (P != Q)
    sfs[m2] = (W['sfs'] * dist * fsp)[m2]
    # --- trigram (all same hand finger keys, distinct neighbouring fingers)
    a = np.arange(NK)
    p3, q3, r3 = np.meshgrid(a, a, a, indexing='ij')
    ok = fin[p3] & fin[q3] & fin[r3] & (HAND[p3] == HAND[q3]) & (HAND[q3] == HAND[r3]) & (FINGER[p3] != FINGER[q3]) & (FINGER[q3] != FINGER[r3])
    f1, f2, f3 = FINGER[p3], FINGER[q3], FINGER[r3]
    d1 = np.sign(f2 - f1); d2 = np.sign(f3 - f2)
    comfy = (sc + lsb) == 0
    mono = ok & (d1 == d2) & comfy[p3, q3] & comfy[q3, r3]
    T3R = np.where(mono, -W['roll3'], 0.0)
    red = ok & (d1 != d2)
    noidx = (f1 < 3) & (f2 < 3) & (f3 < 3)
    T3P = np.where(red, W['redirect'] + np.where(noidx, W['badredir'], 0.0), 0.0)
    return dict(W=W, E1=E1, HC=HC, sfb=sfb, sc=sc, lsb=lsb, os=osn, roll=roll, sfs=sfs, T3R=T3R, T3P=T3P)

if __name__ == '__main__':
    T = tables()
    np.set_printoptions(precision=2, suppress=True, linewidth=160)
    print('E1 + tap*HC  (per key) rows R2..R4 left | right')
    eff = T['E1'] + T['W']['tap'] * T['HC']
    for a in (12, 24, 36):
        print(eff[a:a + 6], '|', eff[a + 6:a + 12])
    print('thumbs', eff[54:60])
