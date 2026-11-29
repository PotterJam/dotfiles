"""Label how common code bigrams are typed under each layout (verifies the by-hand roll / same-finger claims)."""
import json
import numpy as np
import go60
from go60 import HAND, FINGER, COL, ROW
from score import *

FN = ['pinky', 'ring', 'middle', 'index']
def rel(p, q):
    if p == q: return 'same key'
    if HAND[p] != HAND[q]: return 'alt-hand'
    if p >= 54 or q >= 54: return 'thumb-finger'
    fp, fq = FINGER[p], FINGER[q]
    if fp == fq: return 'SFB'
    dr = abs(ROW[p] - ROW[q]); adj = abs(fp - fq) == 1
    if adj and dr >= 2: return 'scissor'
    if not adj and dr >= 2: return 'wide jump'
    inward = fq > fp
    if adj and abs(go60.LX[p] - go60.LX[q]) >= 2.0: return 'stretch'
    tag = 'in-roll' if inward else 'out-roll'
    if dr == 0: return tag
    return tag + ' (row±1)'

BIGRAMS = ['%{', '#{', '|>', '->', '=>', '<-', '<>', '!=', '==', '&&', '||', '()', '{}', '[]', '{:', ');', '};', '":', '",', '")', "')", '<%', '%>', '+=', '=~', '@d' ]
BIGRAMS = [b for b in BIGRAMS if all(c in SYMSET for c in b)]

def table(layouts):
    out = {}
    for name, sym in layouts.items():
        pos = {sym[p]: p for p in range(60) if isinstance(sym[p], str) and len(sym[p]) == 1 and sym[p] in SYMSET}
        out[name] = {b: rel(pos[b[0]], pos[b[1]]) for b in BIGRAMS}
    return out

if __name__ == '__main__':
    C = json.load(open('results/candidates.json'))
    names = ['Committed (c24777b)', 'bab2dba (muscle memory)', 'Last proposal (rejected)', 'REC 1 Patch', 'REC 2 Balanced', 'REC 3 Redesign']
    t = table({n: C[n] for n in names})
    print('| bigram | ' + ' | '.join(n.split(' (')[0] for n in names) + ' |')
    print('|---|' + '---|' * len(names))
    for b in BIGRAMS:
        print('| `%s` | ' % b + ' | '.join(t[n][b] for n in names) + ' |')
    json.dump(t, open('results/classify.json', 'w'))
