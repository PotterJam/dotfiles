"""Layer layouts as text diagrams, and the code that turns a diagram into the 60-entry key list the scorer uses.

A diagram has four rows (see NAMED below for examples):
    top   : 6 left-hand tokens (keys 12-17), then 5 right-hand tokens (keys 18-22)
    home  : 6 left tokens (keys 24-29), then 5 right tokens (keys 30-34)
    bottom: 6 left tokens (keys 36-41), then 3 right tokens (keys 42-44: Delete, Tab, Shift-Tab; not scored)
    thumbs: 3 tokens, the left thumb keys 54, 55, 56
Tokens are separated by whitespace.  A token is one of the 27 layer symbols, a dot (empty, or a key that holds no layer symbol),
and for the keys the model knows about: ⌫ Backspace, ␣ Space, ⏎ Enter, ⌦ Delete, ⇥ Tab, ⇤ Shift-Tab.
Symbols on keys outside the diagram (number row 2/3, key 47, row 5 = 48-50) go in `extra`, a dict {key: symbol}.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score as S
from score import SYMSET, LAYOUTS

SPECIAL = {'⌫': '<BS>', '␣': ' ', '⏎': '\n', '⌦': '<DEL>', '⇥': '<TAB>', '⇤': '<TAB>', '·': None, '.': None}
_KEYS = [list(range(12, 18)) + list(range(18, 23)), list(range(24, 30)) + list(range(30, 35)), list(range(36, 42)) + [42, 43, 44], [54, 55, 56]]

def parse(rows, extra=None):
    """diagram text (4 rows) [+ extra {key: symbol}] -> list of 60 entries (symbol / special / None), same format as score.LAYOUTS"""
    base = LAYOUTS['committed c24777b']
    l = list(base)
    for p in range(60):
        if isinstance(l[p], str) and len(l[p]) == 1 and l[p] in SYMSET: l[p] = None
    for p in list(range(18, 23)) + list(range(30, 35)) + [42, 43, 44, 2, 3, 47, 48, 49, 50, 54, 55, 56]: l[p] = None
    lines = [r for r in (rows.split('\n') if isinstance(rows, str) else rows) if r.strip()]
    assert len(lines) == 4, 'a diagram has 4 rows (top, home, bottom, thumbs), got %d' % len(lines)
    for keys, line in zip(_KEYS, lines):
        toks = line.split()
        assert len(toks) == len(keys), 'row %r has %d tokens, expected %d' % (line, len(toks), len(keys))
        for k, t in zip(keys, toks):
            l[k] = SPECIAL[t] if t in SPECIAL else t
            assert l[k] is None or l[k] in ('<BS>', ' ', '\n', '<DEL>', '<TAB>') or l[k] in SYMSET, 'unknown token %r' % t
    for k, ch in (extra or {}).items(): l[int(k)] = ch
    S.check_complete(l)           # every one of the 27 layer symbols exactly once
    return l

def render(l):
    """60-entry list -> the same 4-row diagram text (the number row / key 47 / row 5 are not shown; see symbols_off_diagram)"""
    def tok(i):
        c = l[i]
        if isinstance(c, str) and len(c) == 1 and c in SYMSET: return c
        return {'<BS>': '⌫', ' ': '␣', '\n': '⏎', '<DEL>': '⌦', '<TAB>': '⇤' if i == 44 else '⇥'}.get(c, '·')
    return '\n'.join('  '.join(tok(k) for k in ks[:6]) + '     ' + '  '.join(tok(k) for k in ks[6:]) if len(ks) > 3 else '      ' + '  '.join(tok(k) for k in ks) for ks in _KEYS)

def symbols_off_diagram(l):
    return {k: l[k] for k in (2, 3, 47, 48, 49, 50) if isinstance(l[k], str) and len(l[k]) == 1 and l[k] in SYMSET}

def get(name):
    n = NAMED[name]; return parse(n['rows'], n['extra'])

"""Named layouts as 4-row diagrams (top, home, bottom, left thumbs 54/55/56) plus symbols on the keys the diagram does not show
(number row 2/3, key 47, row 5 = 48-50).
Rows: top = keys 12-17 then 18-22; home = 24-29 then 30-34; bottom = 36-41 then 42-44 (Delete, Tab, Shift-Tab; not scored); thumbs = 54, 55, 56.
Tokens: a symbol, a dot for an empty key or one that holds no layer symbol, ⌫ Backspace, ␣ Space, ⏎ Enter, ⌦ Delete, ⇥ Tab, ⇤ Shift-Tab."""
NAMED = {
    'current': dict(note='a2a0c6a8 with - moved to the right ring top key and ; to the outer thumb (James, after the hyphen study)',
        rows='·  *  ]  [  ?  `     %  ^  -  $  \\\n!  }  {  =  "  &     #  ⌫  )  ␣  ⏎\n~  @  |  <  >  +     ·  ⌦  ⇤\n      (  :  ;',
        extra={}),
    'a2a0c6a8': dict(note='the layer James flashed before the hyphen study (export a2a0c6a8): final with # @ \\ rearranged on the right',
        rows='·  *  ]  [  ;  `     \\  ^  %  $  @\n!  }  {  =  "  &     #  ⌫  )  ␣  ⏎\n~  ?  |  <  >  +     ·  ⌦  ⇤\n      (  :  -',
        extra={}),
    'elixir': dict(note='elixir_search.py --prefs: Elixir-heavy mix, no } on a thumb, - on the left, tidy brackets (Elixir 428.8, C# 308.2)',
        rows='$  !  ?  [  ]  &     \\  #  %  @  ^\n*  {  }  =  :  ;     `  ⌫  )  ␣  ⏎\n·  ~  <  |  >  +     ·  ⌦  ⇤\n      (  "  -',
        extra={}),
    'elixir_free': dict(note='elixir_search.py without --prefs: Elixir-heavy mix, unconstrained best (Elixir 426.3, C# 309.4)',
        rows='$  !  ?  `  ]  &     \\  [  -  @  ^\n*  %  {  =  :  ;     #  ⌫  )  ␣  ⏎\n·  ~  <  |  >  +     ·  ⌦  ⇤\n      (  "  }',
        extra={}),
    'final': dict(note='the layer James chose, committed in his repo at 5e8e5ef',
        rows='·  *  ]  [  ;  `     #  ^  %  $  \\\n!  }  {  =  "  &     @  ⌫  )  ␣  ⏎\n~  ?  |  <  >  +     ·  ⌦  ⇤\n      (  :  -',
        extra={}),
    'flashed': dict(note='the layer on the keyboard before round 4 (export PotterJam-GO60-Gallium.json)',
        rows='%  {  (  )  ;  }     ·  ·  ·  ·  ·\n#  ?  -  =  "  &     ·  ⌫  ·  ␣  ⏎\n~  <  |  *  >  +     ·  ⌦  ⇤\n      !  :  @',
        extra={2: '[', 3: ']', 47: '\\', 48: '`', 49: '^', 50: '$'}),
    'committed': dict(note='repo layer at c24777b',
        rows='%  {  [  ]  }  *     ·  ^  ⌫  $  @\n;  ?  -  =  "  &     \\  (  )  ␣  ⏎\n~  <  |  `  >  #     ·  ⇥  ⌦\n      !  :  +',
        extra={}),
    'bab2dba': dict(note='repo layer at bab2dba',
        rows='%  {  [  ]  ;  }     `  ^  ⌫  $  \\\n#  ?  -  =  "  &     ·  (  )  ␣  ⏎\n~  <  |  *  >  +     ·  ·  ⌦\n      !  :  @',
        extra={}),
    '3-lite': dict(note='round 3 / section 9 (moves counted from bab2dba then)',
        rows='·  ?  [  ]  ;  #     `  ^  ⌫  $  \\\n*  {  }  =  "  &     @  %  )  ␣  ⏎\n~  !  |  <  >  +     ·  ⇥  ⌦\n      (  :  -',
        extra={}),
    '4-lite': dict(note='round 3 / section 9',
        rows='·  ?  [  ]  @  #     `  ^  ⌫  $  \\\n*  {  }  =  ;  &     %  (  )  ␣  ⏎\n~  !  |  <  >  +     ·  ⇥  ⌦\n      "  :  -',
        extra={}),
    'option 3': dict(note='round 3 section 8',
        rows='^  !  [  ]  ;  &     \\  %  ⌫  #  $\n*  {  }  =  "  ?     @  `  )  ␣  ⏎\n·  ~  |  <  >  +     ·  ⇥  ⌦\n      (  :  -',
        extra={}),
    'C1': dict(note='round 2 conventional-brackets track',
        rows='^  ?  @  [  ]  &     \\  %  ⌫  #  $\n~  {  }  =  ;  *     `  (  )  ␣  ⏎\n·  !  |  <  >  +     ·  ⇥  ⌦\n      :  "  -',
        extra={}),
    'R2': dict(note='round 3 section 6',
        rows='^  ?  @  [  ]  &     \\  %  ⌫  #  $\n~  {  }  =  "  *     `  (  )  ␣  ⏎\n·  !  |  <  >  +     ·  ⇥  ⌦\n      ;  :  -',
        extra={}),
    'F10': dict(note='round 4 (row 5 used, superseded)',
        rows='·  ·  ]  [  ;  !     ·  %  -  ·  ·\n#  ?  {  =  "  &     @  ⌫  )  ␣  ⏎\n~  <  |  *  >  +     ·  ⌦  ⇤\n      (  :  }',
        extra={47: '\\', 48: '`', 49: '^', 50: '$'}),
    'F14': dict(note='round 4 (row 5 used, superseded)',
        rows='·  !  ]  [  ;  *     \\  %  -  @  ·\n#  ?  {  =  "  &     `  ⌫  )  ␣  ⏎\n~  ·  |  <  >  +     ·  ⌦  ⇤\n      (  :  }',
        extra={49: '^', 50: '$'}),
    'S18': dict(note='round 4 strict layout, no row 5',
        rows='·  *  [  ]  ;  ?     `  #  %  $  \\\n^  {  }  =  "  &     @  ⌫  )  ␣  ⏎\n~  !  |  <  >  +     ·  ⌦  ⇤\n      (  :  -',
        extra={}),
    'M9': dict(note='',
        rows='%  $  [  )  ;  !     ·  `  (  ]  ·\n#  ?  -  =  "  &     ^  ⌫  {  ␣  ⏎\n~  <  |  *  >  +     ·  ⌦  ⇤\n      }  :  @',
        extra={47: '\\'}),
    'M12': dict(note='',
        rows='·  $  {  }  ;  !     %  ]  [  \\  ^\n#  ?  -  =  "  &     `  ⌫  )  ␣  ⏎\n~  <  |  *  >  +     ·  ⌦  ⇤\n      (  :  @',
        extra={}),
    'M13': dict(note='',
        rows='·  !  ]  [  ;  ^     $  %  -  @  ·\n#  ?  {  =  "  &     `  ⌫  )  ␣  ⏎\n~  <  |  *  >  +     ·  ⌦  ⇤\n      (  :  }',
        extra={47: '\\'}),
    'M15': dict(note='',
        rows='·  $  ]  [  ;  !     #  %  -  @  \\\n^  ?  {  =  "  &     `  ⌫  )  ␣  ⏎\n~  <  |  *  >  +     ·  ⌦  ⇤\n      (  :  }',
        extra={}),
    'M16': dict(note='',
        rows='·  !  ]  [  ;  *     \\  %  -  @  ^\n#  ?  {  =  "  &     `  ⌫  )  ␣  ⏎\n~  $  |  <  >  +     ·  ⌦  ⇤\n      (  :  }',
        extra={}),
    'M18': dict(note='',
        rows='·  !  `  ;  ]  *     $  [  -  #  \\\n^  ?  {  =  "  &     @  ⌫  )  ␣  ⏎\n~  %  |  <  >  +     ·  ⌦  ⇤\n      (  :  }',
        extra={}),
    'N9': dict(note='',
        rows='·  ·  }  {  ;  !     ^  `  %  ·  ·\n#  ?  -  =  "  &     $  ⌫  )  ␣  ⏎\n~  <  |  *  >  +     ·  ⌦  ⇤\n      (  :  @',
        extra={2: '[', 3: ']', 47: '\\'}),
    'X15': dict(note='round 4 update "A"',
        rows='·  !  ]  [  ;  ?     $  `  %  \\  ^\n#  }  {  =  "  &     @  ⌫  )  ␣  ⏎\n~  <  |  *  >  +     ·  ⌦  ⇤\n      (  :  -',
        extra={}),
    'X16': dict(note='',
        rows='·  !  ?  ]  ;  `     \\  %  [  #  $\n^  {  }  =  "  &     @  ⌫  )  ␣  ⏎\n~  <  |  *  >  +     ·  ⌦  ⇤\n      (  :  -',
        extra={}),
    'X18': dict(note='',
        rows='·  *  ?  ]  ;  #     \\  %  [  @  $\n^  {  }  =  "  &     `  ⌫  )  ␣  ⏎\n~  !  |  <  >  +     ·  ⌦  ⇤\n      (  :  -',
        extra={}),
    'MS18': dict(note='round 4 update "B"',
        rows='·  *  [  ]  ;  ?     \\  `  %  #  $\n^  {  }  =  "  &     @  ⌫  )  ␣  ⏎\n~  !  |  <  >  +     ·  ⌦  ⇤\n      (  :  -',
        extra={}),
    'A1': dict(note='update 2, hand-built',
        rows='·  ?  ]  [  ;  !     \\  ^  %  $  `\n#  }  {  =  "  &     @  ⌫  )  ␣  ⏎\n~  <  |  *  >  +     ·  ⌦  ⇤\n      (  :  -',
        extra={}),
    'A2': dict(note='update 2, hand-built',
        rows='·  !  ]  [  ;  &     \\  ^  %  $  `\n#  }  {  =  "  ?     @  ⌫  )  ␣  ⏎\n~  <  |  *  >  +     ·  ⌦  ⇤\n      (  :  -',
        extra={}),
    'B1': dict(note='update 2, hand-built',
        rows='·  *  [  ]  ;  #     \\  ^  %  $  `\n?  {  }  =  "  &     @  ⌫  )  ␣  ⏎\n~  !  |  <  >  +     ·  ⌦  ⇤\n      (  :  -',
        extra={}),
    'B2': dict(note='update 2, hand-built',
        rows='·  *  [  ]  ;  &     `  ^  %  $  #\n\\  {  }  =  "  ?     @  ⌫  )  ␣  ⏎\n~  !  |  <  >  +     ·  ⌦  ⇤\n      (  :  -',
        extra={}),
    'A15': dict(note='',
        rows='·  !  ?  ]  ;  @     %  ^  [  $  \\\n#  }  {  =  "  &     `  ⌫  )  ␣  ⏎\n~  <  |  *  >  +     ·  ⌦  ⇤\n      (  :  -',
        extra={}),
    'A18': dict(note='',
        rows='~  !  ?  ]  ;  *     %  ^  [  $  \\\n#  }  {  =  "  &     `  ⌫  )  ␣  ⏎\n·  @  |  <  >  +     ·  ⌦  ⇤\n      (  :  -',
        extra={}),
    'Ad6': dict(note='update 2, search: A-min',
        rows='·  !  ]  [  ;  &     `  ^  %  $  \\\n#  }  {  =  "  ?     @  ⌫  )  ␣  ⏎\n~  <  |  *  >  +     ·  ⌦  ⇤\n      (  :  -',
        extra={}),
    'Ad8': dict(note='update 2, search: A-best',
        rows='·  !  ]  [  ;  *     @  ^  %  $  \\\n#  }  {  =  "  &     `  ⌫  )  ␣  ⏎\n~  ?  |  <  >  +     ·  ⌦  ⇤\n      (  :  -',
        extra={}),
    'B18': dict(note='',
        rows='·  ?  [  ]  ;  @     #  ^  %  $  \\\n*  {  }  =  "  &     `  ⌫  )  ␣  ⏎\n~  !  |  <  >  +     ·  ⌦  ⇤\n      (  :  -',
        extra={}),
    'Bd6': dict(note='update 2, search: B-min',
        rows='·  *  [  ]  ;  `     #  ^  %  $  \\\n?  {  }  =  "  &     @  ⌫  )  ␣  ⏎\n~  !  |  <  >  +     ·  ⌦  ⇤\n      (  :  -',
        extra={}),
    'Bd8': dict(note='update 2, search: B-best',
        rows='·  ?  [  ]  ;  &     #  ^  %  $  \\\n*  {  }  =  "  `     @  ⌫  )  ␣  ⏎\n~  !  |  <  >  +     ·  ⌦  ⇤\n      (  :  -',
        extra={}),
}
