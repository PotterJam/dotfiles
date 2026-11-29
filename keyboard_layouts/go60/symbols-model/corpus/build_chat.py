#!/usr/bin/env python3
"""Conversational English sample: 2026 GitHub issue/PR comments (see fetch_comments.sh) -> agg/chat.all.npz"""
import glob, re, sys, numpy as np
import build_corpus as bc
src = sys.argv[1] if len(sys.argv) > 1 else '/tmp/corpus/chat'
txt = []
for f in sorted(glob.glob(src + '/*.txt')):
    raw = open(f, encoding='utf-8', errors='ignore').read()
    # comments are concatenated; gh --jq prints each body raw, separated by newlines: split heuristically on blank-line boundaries
    txt.append(raw)
text = '\n\n'.join(txt).replace('\r\n', '\n')
text = '\n'.join(l for l in text.split('\n') if not l.startswith('>'))
text = re.sub(r'@[\w-]+(/[\w-]+)?', ' ', text)          # @mentions
text = re.sub(r'#\d+', ' ', text)                          # issue refs
s = bc.normalise(bc.prose_text(text))
c = bc.encode(s)
u, b, t = bc.ngrams(c)
np.savez_compressed('agg/chat.all.npz', uni=u, bi=b, tri=t)
np.savez_compressed('agg/chat.nocs.npz', uni=u, bi=b, tri=t)
A = bc.ALPHA
punct = sorted(((u[i], A[i]) for i in range(len(A)) if not A[i].isalnum() and A[i] not in ' \n'), reverse=True)
print('chat chars', u.sum()); print(' '.join('%s:%.2f' % (ch, 100 * n / u.sum()) for n, ch in punct[:18]))
