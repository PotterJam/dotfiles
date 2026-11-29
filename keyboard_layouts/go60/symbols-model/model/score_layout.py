#!/usr/bin/env python3
"""Score one Symbols layout with the effort model.

  python3 score_layout.py final                 # a named layout from layouts.py
  python3 score_layout.py --list                # the names in layouts.py
  python3 score_layout.py mylayout.txt          # a file with the 4-row diagram (see layouts.py for the format)
  python3 score_layout.py mylayout.txt --extra '{"47": "\\\\"}'   # symbols on keys the diagram does not show (number row, 47, row 5)

Prints: the score (effort per 1,000 keystrokes on James's mix, lower is better), the score by language, the score at three
right-thumb dock settings, the cost by model term, the worst key pairs, and symbols moved from the flashed layer, the committed
layer (c24777b) and bab2dba.  Run it from this directory (or anywhere: paths are relative to this file).
"""
import json, os, sys
import layouts, report, flash
from experiments3 import make_sc3, dockW
import score as S
from experiments2 import violations

def load(arg, extra):
    if arg in layouts.NAMED: return layouts.get(arg)
    if os.path.exists(arg): return layouts.parse(open(arg, encoding='utf-8').read(), extra)
    sys.exit('unknown layout %r: give a name from `--list` or a file with a 4-row diagram' % arg)

def main(argv):
    if not argv or argv[0] in ('-h', '--help'): print(__doc__); return
    if argv[0] == '--list':
        for n, v in layouts.NAMED.items(): print('%-9s %s' % (n, v['note']))
        return
    extra = json.loads(argv[argv.index('--extra') + 1]) if '--extra' in argv else None
    l = load(argv[0], extra); sc = make_sc3('A')
    tot, br, d = report.seqcosts(l, sc); card = report.rec_card(argv[0], l)
    print('score %.1f  (effort per 1,000 keystrokes, lower is better)' % tot)
    print(layouts.render(l)); off = layouts.symbols_off_diagram(l)
    if off: print('off the diagram:', off)
    print('by language:', {k: round(v, 1) for k, v in card['by_lang'].items()})
    print('dock 0.5 / 1.0 / 1.5 (extra effort on right-hand home keys while the thumb is down):', ' / '.join('%.1f' % make_sc3('A', dockW(x) if x != 0.5 else None).score(l) for x in (0.5, 1.0, 1.5)))
    print('by term:', {k: round(v, 1) for k, v in sorted(br.items(), key=lambda kv: -abs(kv[1])) if abs(v) > 0.05})
    print('worst key pairs:', [(x, round(c, 2), kind) for x, c, f, po, kind in card['worst']][:6])
    for nm, ref in (('flashed layer', flash.FLASH), ('committed c24777b', report.com), ('bab2dba', report.bab)):
        n, pct, mv = report.relearn(l, ref); print('symbols moved from %-17s %2d (%2.0f%% of symbol keystrokes): %s' % (nm + ':', n, pct, ''.join(mv)))
    print('bracket pairs: strict-rule violations %d, loose-rule violations %d' % (violations(l, 'tidyH'), violations(l, 'loose')))

if __name__ == '__main__': main(sys.argv[1:])
