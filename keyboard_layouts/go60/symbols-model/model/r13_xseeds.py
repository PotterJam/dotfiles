"""Cross-seed: re-express each layout found for Backspace on 31 as a Backspace-on-20 layout and vice versa (the symbol on the vacated key moves to the other).  -> results7/xseeds.json"""
import io, contextlib, json
with contextlib.redirect_stdout(io.StringIO()):
    from r13_frontier import *
out = []; seen = set()
isS = lambda x: isinstance(x, str) and len(x) == 1 and x in SYMSET
for r in pool_all(('main', 'left', 'seeds', 'ils', 'ils2', 'ils3', 'ils4', 'polish7')):
    l = r['layout']; b = r['job']['bspc']; t = list(l)
    if b == 31:
        if isS(t[20]): t[31] = t[20]
        else: t[31] = None
        t[20] = '<BS>'; nb = 20
    else:
        if isS(t[31]): t[20] = t[31]
        else: t[20] = None
        t[31] = '<BS>'; nb = 31
    key = (nb, tuple(map(str, t)))
    if key in seen: continue
    seen.add(key); out.append(dict(job=dict(bspc=nb, tag='x'), layout=t))
print(len(out)); os.makedirs('results7', exist_ok=True); json.dump(out, open('results7/xseeds.json', 'w'))
