"""James's four variants (A1, A2, B1, B2) and parents X15 / MS18 as 60-lists.  Imported by r15_*.py"""
import io, contextlib, json
with contextlib.redirect_stdout(io.StringIO()):
    from exp8 import *
    from report import pos
import layouts
X15 = layouts.get('X15'); MS18 = layouts.get('MS18')
BASE_R = {31: '<BS>', 43: '<DEL>', 44: '<TAB>'}
def build(top, home, bot, thumbs):
    """top/home: 11 chars for keys 12-17 and 18-22 / 24-29 and 30-34 (two strings of 6 and 5 symbols joined); bot: 6 chars keys 36-41; thumbs 3 chars"""
    l = blank(COM, 31)
    for p in range(60):
        if isinstance(l[p], str) and len(l[p]) == 1 and l[p] in SYMSET: l[p] = None
    for key, s in ((12, top), (24, home)):
        s = s.replace(' ', '')
        for i, ch in enumerate(s[:6]): l[key + i] = None if ch == '·' else ch
        for i, ch in enumerate(s[6:11]):
            q = key + 6 + i
            l[q] = {'⌫': '<BS>', '␣': ' ', '⏎': '\n'}.get(ch, None if ch == '·' else ch)
    for i, ch in enumerate(bot.replace(' ', '')): l[36 + i] = None if ch == '·' else ch
    for i, ch in enumerate(thumbs.replace(' ', '')): l[54 + i] = ch
    l[31] = '<BS>'; l[43] = '<DEL>'; l[44] = '<TAB>'
    return l
LAY = {
 'A1': build('·?][;!\\^%$`', '#}{="&@⌫)␣⏎', '~<|*>+', '(:-'),
 'A2': build('·!][;&\\^%$`', '#}{="?@⌫)␣⏎', '~<|*>+', '(:-'),
 'B1': build('·*[];#\\^%$`', '?{}="&@⌫)␣⏎', '~!|<>+', '(:-'),
 'B2': build('·*[];&`^%$#', '\\{}="?@⌫)␣⏎', '~!|<>+', '(:-'),
}
if __name__ == '__main__':
    for n, l in LAY.items():
        try: check_complete(l); print(n, 'complete', {v: legal8(l, v) for v in VAR}, 'moves', moves_vs(l, FLASH))
        except Exception as e: print(n, 'ERR', e)
        print(diagram(l))
