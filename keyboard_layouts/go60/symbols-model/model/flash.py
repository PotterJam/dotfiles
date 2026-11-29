"""The layout James actually types on (export PotterJam-GO60-Gallium.json), Symbols layer, as a 60-list in the model's format."""
import io, contextlib, json
with contextlib.redirect_stdout(io.StringIO()):
    from experiments3 import *
FL_SPEC = {2: '[', 3: ']', 12: '%', 13: '{', 14: '(', 15: ')', 16: ';', 17: '}', 24: '#', 25: '?', 26: '-', 27: '=', 28: '"', 29: '&',
           36: '~', 37: '<', 38: '|', 39: '*', 40: '>', 41: '+', 47: '\\', 48: '`', 49: '^', 50: '$', 54: '!', 55: ':', 56: '@'}
def blank(base, bspc=31):
    l = list(base)
    for p in range(60):
        if isinstance(l[p], str) and len(l[p]) == 1 and l[p] in SYMSET: l[p] = None
    for p in (19, 20, 21, 22, 30, 31, 32, 42, 43, 44): l[p] = None       # right-hand keys the flashed layer uses for mods / Backspace / Tab / Delete / Shift-Tab
    l[bspc] = '<BS>'; l[43] = '<DEL>'; l[44] = '<TAB>'                    # 44 is Shift-Tab on the keyboard; shown as Tab
    return l
FLASH = blank(COM, 31)
for p, ch in FL_SPEC.items(): FLASH[p] = ch
EXTRA = [2, 3, 47, 48, 49, 50]       # slots outside the usual set: a symbol may only STAY where the flashed layer has it
if __name__ == '__main__':
    check_complete(FLASH); print(diagram(FLASH))
