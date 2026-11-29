"""Go60 geometry + layout parsing.

Geometry is copied from MoErgo's ZMK source:
  https://github.com/moergo-sc/zmk/blob/main/app/boards/arm/go60/go60-layouts.dtsi   (physical_layout_0, units = 1/100 key)
Key index order = row-major, left-to-right, rows R1..R4 (12 keys each), then R5 (3 left, 3 right),
then thumbs 54-56 (left T1,T2,T3 = nearest the fingers first) and 57-59 (right T3,T2,T1).
Finger assignment from the MoErgo user guide: C1,C2 = index; C3 = middle; C4 = ring; C5,C6 = pinky.
"""
import json, math
import numpy as np

# (x, y, rot_deg) for the 60 keys, unit 1/100 key; rotation about the key's own (x, y) origin (top-left corner).
_R = {
    0: (0, 50), 1: (100, 50), 2: (200, 0), 3: (300, 0), 4: (400, 0), 5: (500, 0),
    6: (1150, 0), 7: (1250, 0), 8: (1350, 0), 9: (1450, 0), 10: (1550, 50), 11: (1650, 50),
}
KEYS = []
for r in range(4):
    for i in range(12):
        x = [0, 100, 200, 300, 400, 500, 1150, 1250, 1350, 1450, 1550, 1650][i]
        stag = 50 if i in (0, 1, 10, 11) else 0
        KEYS.append((x, r * 100 + stag, 0.0))
KEYS += [(200, 400, 0), (300, 400, 0), (400, 400, 0), (1250, 400, 0), (1350, 400, 0), (1450, 400, 0)]
KEYS += [(520, 410, 12.5), (640, 440, 25.0), (750, 495, 37.0), (915, 550, -37.0), (1015, 480, -25.0), (1130, 430, -12.5)]
assert len(KEYS) == 60

def _center(k):
    x, y, rot = k
    t = math.radians(rot)
    dx = 50 * math.cos(t) - 50 * math.sin(t)
    dy = 50 * math.sin(t) + 50 * math.cos(t)
    return (x + dx) / 100.0, (y + dy) / 100.0

XY = np.array([_center(k) for k in KEYS])          # centres, key units, y grows downwards

# finger ids: 0 pinky, 1 ring, 2 middle, 3 index, 4 thumb. hand 0 = left, 1 = right
HAND = np.zeros(60, int); FINGER = np.zeros(60, int); COL = np.zeros(60, int); ROW = np.zeros(60, int)  # COL 1 inner .. 6 outer; ROW 1..5; thumbs ROW 6
NAME = [''] * 60
_COLFING = {1: 3, 2: 3, 3: 2, 4: 1, 5: 0, 6: 0}
for p in range(48):
    r, i = divmod(p, 12)
    ROW[p] = r + 1
    if i < 6:
        HAND[p] = 0; COL[p] = 6 - i
    else:
        HAND[p] = 1; COL[p] = i - 5
    FINGER[p] = _COLFING[COL[p]]
for j, p in enumerate(range(48, 54)):
    HAND[p] = 0 if j < 3 else 1
    COL[p] = [4, 3, 2][j] if j < 3 else [2, 3, 4][j - 3]
    ROW[p] = 5; FINGER[p] = _COLFING[COL[p]]
for j, p in enumerate(range(54, 60)):
    HAND[p] = 0 if j < 3 else 1
    COL[p] = 0; ROW[p] = 6; FINGER[p] = 4
THUMB_N = {54: 1, 55: 2, 56: 3, 57: 3, 58: 2, 59: 1}   # T1 = nearest the fingers
for p in range(60):
    h = 'LH' if HAND[p] == 0 else 'RH'
    NAME[p] = '%s T%d' % (h, THUMB_N[p]) if p >= 54 else '%s C%dR%d' % (h, COL[p], ROW[p])

# hand-local x (0 = column C1, growing outward) so left/right are mirrored
def local_x(p):
    x = XY[p, 0]
    return (550 / 100.0 - x) if HAND[p] == 0 else (x - 1200 / 100.0)
LX = np.array([local_x(p) for p in range(60)]); LY = XY[:, 1].copy()
RIGHT_THUMB_LAYER_KEY = 59

# --------------------------------------------------------------------------- keycode -> typed character
_SHIFT_NUM = dict(zip('1234567890', '!@#$%^&*()'))
_PLAIN = {'MINUS': '-', 'EQUAL': '=', 'LBKT': '[', 'RBKT': ']', 'BSLH': '\\', 'SEMI': ';', 'SQT': "'", 'GRAVE': '`', 'COMMA': ',',
          'DOT': '.', 'FSLH': '/', 'SPACE': ' ', 'RET': '\n'}
_SHIFT = {'MINUS': '_', 'EQUAL': '+', 'LBKT': '{', 'RBKT': '}', 'BSLH': '|', 'SEMI': ':', 'SQT': '"', 'GRAVE': '~', 'COMMA': '<',
          'DOT': '>', 'FSLH': '?'}
SPECIAL = {'BSPC': '<BS>', 'DEL': '<DEL>', 'TAB': '<TAB>'}

def _pv(p):
    return p['value'] if isinstance(p, dict) else p

def keycode_char(code):
    """'N5' -> '5'; 'LS(N5)' -> '%'; 'A' -> 'a'; unknown -> None"""
    code = str(code)
    shifted = False
    if code.startswith('LS(') and code.endswith(')'):
        shifted = True; code = code[3:-1]
    if code in SPECIAL:
        return SPECIAL[code]
    if len(code) == 2 and code[0] == 'N' and code[1].isdigit():
        return _SHIFT_NUM[code[1]] if shifted else code[1]
    if len(code) == 1 and code.isalpha():
        return code.upper() if shifted else code.lower()
    d = _SHIFT if shifted else _PLAIN
    return d.get(code)

def binding_char(b):
    """binding dict from the layout editor export -> typed char / special name / None (trans, none, layer, mouse...)"""
    v = b['value']; params = b.get('params', [])
    if v == '&kp' and params:
        return keycode_char(_pv(params[0]) if not params[0].get('params') else _pv(params[0]) + '(' + _pv(params[0]['params'][0]) + ')')
    if v.startswith('&HRM') or v == '&thumb':          # hold-tap: last param is the tapped key
        return keycode_char(_pv(params[-1])) if params else None
    return None

def load_layer_chars(path, layer):
    """-> list of 60 entries: char / None / 'TRANS'"""
    d = json.load(open(path))
    out = []
    for b in d['layers'][layer]:
        if b['value'] == '&trans':
            out.append('TRANS')
        else:
            out.append(binding_char(b))
    return out

def load_layout(path):
    """-> (base: 60 chars, sym: 60 chars). sym entries: char | special name | None | 'TRANS'"""
    return load_layer_chars(path, 0), load_layer_chars(path, 1)

def grid_str(sym):
    """Pretty-print rows in the diagram format used by the brief."""
    def c(x):
        if x in (None,): return '·'
        if x == 'TRANS': return '‥'
        return {'<BS>': '⌫', '<DEL>': '⌦', '<TAB>': '⇥', ' ': '␣', '\n': '⏎'}.get(x, x)
    rows = []
    for a in (12, 24, 36):
        rows.append(' '.join('%-2s' % c(sym[i]) for i in range(a, a + 6)) + '     ' + ' '.join('%-2s' % c(sym[i]) for i in range(a + 6, a + 12)))
    rows.append('      ' + ' '.join('%-2s' % c(sym[i]) for i in (54, 55, 56)))
    return '\n'.join(rows)

if __name__ == '__main__':
    import sys
    for p in (0, 5, 6, 11, 12, 17, 18, 24, 29, 30, 41, 42, 47, 50, 51, 54, 56, 57, 59):
        print(p, NAME[p], 'hand', HAND[p], 'fing', FINGER[p], 'xy', XY[p].round(2), 'lx', round(LX[p], 2))
    base, sym = load_layout(sys.argv[1])
    print(''.join(c if c and len(c) == 1 else '.' for c in base))
    print(grid_str(sym))
