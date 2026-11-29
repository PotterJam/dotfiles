import numpy as np, go60, effort, score
from score import *
def tokname(t):
    t = int(t)
    return {SPS: '␣ʟ', NLS: '⏎ʟ', 0: '␣', 1: '⏎'}.get(t) or A[t]

def top_pairs(sc, sym, k=12):
    tot, br, t, (a, b, c, w) = sc.score(sym, True)
    pair = t['sfb'] + t['scissor'] + t['lsb'] + t['outer'] + t['roll']
    d = {}; cnt = {}
    for x, y, v, ww in zip(a, b, pair, w):
        d[(x, y)] = d.get((x, y), 0) + v; cnt[(x, y)] = cnt.get((x, y), 0) + ww
    rows = sorted(d.items(), key=lambda kv: -kv[1])[:k]
    return [(tokname(x) + tokname(y), v, cnt[(x, y)], v / cnt[(x, y)]) for (x, y), v in rows]

def top_other(sc, sym, term, k=8):
    tot, br, t, (a, b, c, w) = sc.score(sym, True)
    d = {}
    for x, y, z, v in zip(a, b, c, t[term]):
        key = (x, z) if term == 'sfs' else (x, y, z)
        d[key] = d.get(key, 0) + v
    rows = sorted(d.items(), key=lambda kv: -kv[1])[:k]
    return [(''.join(tokname(i) for i in key) if term != 'sfs' else tokname(key[0]) + '·' + tokname(key[1]), v) for key, v in rows]

def key_table():
    T = effort.tables()
    W = T['W']
    print('effective single-key effort (E1 + HC when held), rows R2..R4, left | right; thumbs')
    for a in (12, 24, 36):
        print(' '.join('%4.1f' % T['E1'][i] for i in range(a, a + 6)), ' | ', ' '.join('%4.1f' % (T['E1'][i] + T['HC'][i]) for i in range(a + 6, a + 12)))
    print('thumbs', T['E1'][54:57], 'RH', T['E1'][57:60])

if __name__ == '__main__':
    key_table()
    sc = Scorer('james')
    for name, sym in LAYOUTS.items():
        print('==', name)
        for r in top_pairs(sc, sym): print('  pair %-6s total %.3f  freq/1000 %.3f  per-occ %.2f' % r)
        print('  sfs', [(n, round(v, 2)) for n, v in top_other(sc, sym, 'sfs')])
        print('  redirect', [(n, round(v, 2)) for n, v in top_other(sc, sym, 'redirect')])
    # symbol frequencies per language (per 1000 chars)
    print('\nsymbol freq per 1000 chars')
    langs = ['elixir', 'csharp', 'ts', 'js', 'english']
    ps = {l: lang_prob(l, 'all') for l in langs}
    import build_corpus as bc
    for l in langs:
        z = np.load('../corpus/agg/%s.all.npz' % (l if l != 'english' else 'prose'))
    uni = {}
    for l in langs:
        if l == 'english':
            u = .5 * np.load('../corpus/agg/prose.all.npz')['uni'] / np.load('../corpus/agg/prose.all.npz')['uni'].sum() + .5 * np.load('../corpus/agg/chat.all.npz')['uni'] / np.load('../corpus/agg/chat.all.npz')['uni'].sum()
        else:
            z = np.load('../corpus/agg/%s.all.npz' % l)['uni']; u = z / z.sum()
        uni[l] = u
    syms = sorted(SYMSET, key=lambda ch: -sum(uni[l][A.index(ch)] for l in langs))
    print('sym  ' + ' '.join('%7s' % l for l in langs))
    for ch in syms:
        print('%-4s ' % ch + ' '.join('%7.2f' % (1000 * uni[l][A.index(ch)]) for l in langs))
