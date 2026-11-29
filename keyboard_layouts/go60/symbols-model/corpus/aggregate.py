#!/usr/bin/env python3
"""Merge per-repo npz into per-language dense counts: agg/<lang>.<variant>.npz ; print summary."""
import glob, json, os, sys, numpy as np
import build_corpus as bc
src = sys.argv[1] if len(sys.argv) > 1 else 'per_repo'
os.makedirs('agg', exist_ok=True)
manifest = json.load(open(os.path.join(src, 'manifest.json')))
langs = ['elixir', 'csharp', 'ts', 'js', 'prose']
A = bc.ALPHA
for lang in langs:
    files = sorted(glob.glob(os.path.join(src, '*.%s.npz' % lang)))
    for v in ('all', 'nocs'):
        uni = np.zeros(bc.B, np.int64); bi = np.zeros(bc.B ** 2, np.int64); tri = np.zeros(bc.B ** 3, np.int64)
        for f in files:
            z = np.load(f); uni += z[v + '_uni']; bi += z[v + '_bi']; tri += z[v + '_tri']
        np.savez_compressed('agg/%s.%s.npz' % (lang, v), uni=uni, bi=bi, tri=tri)
        if v == 'all':
            tot = uni.sum()
            punct = sorted(((uni[i], A[i]) for i in range(len(A)) if not A[i].isalnum() and A[i] not in ' \n'), reverse=True)
            print('%-7s repos=%2d chars=%10d  newline/100=%.2f space/100=%.1f' % (lang, len(files), tot, 100 * uni[1] / tot, 100 * uni[0] / tot))
            print('   ', ' '.join('%s:%.2f' % (c, 100 * n / tot) for n, c in punct[:24]))
