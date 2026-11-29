"""Seed pool: every earlier layout (results3/5/6 + named ones), re-expressed for the flashed slot sets.  python3 r13_seeds.py -> results7/seeds.json
For Backspace on 31 a symbol sitting on 31 is moved to key 20 (the key Backspace vacates)."""
import io, contextlib, json, glob
with contextlib.redirect_stdout(io.StringIO()):
    from r13_frontier import *
    from r13_base import NAMED
seen = set(); out = []
def add(l, tag):
    for bspc in (31, 20):
        t = list(l)
        for p in (20, 31):
            if not (isinstance(t[p], str) and len(t[p]) == 1 and t[p] in SYMSET): t[p] = None
        if bspc == 31 and isinstance(t[31], str) and t[31] in SYMSET:
            if isinstance(t[20], str) and t[20] in SYMSET: continue
            t[20], t[31] = t[31], None
        t[bspc] = '<BS>'; t[43] = '<DEL>'; t[44] = '<TAB>'
        key = (bspc, tuple(map(str, t)))
        if key in seen: continue
        seen.add(key); out.append(dict(job=dict(bspc=bspc, tag=tag), layout=t))
def walk(o, tag):
    if isinstance(o, dict):
        if 'layout' in o and isinstance(o['layout'], list) and len(o['layout']) == 60: add(o['layout'], tag)
        for v in o.values(): walk(v, tag)
    elif isinstance(o, list):
        if len(o) == 60 and all((x is None) or isinstance(x, str) for x in o): add(o, tag)
        else:
            for v in o: walk(v, tag)
for n, l in NAMED.items(): add(l, 'named ' + n)
for f in glob.glob('results3/*.json') + glob.glob('results5/*.json') + glob.glob('results6/*.json') + glob.glob('results2/*.json') + glob.glob('results4/*.json'):
    try: walk(json.load(open(f)), f)
    except Exception as e: pass
good = []
for r in out:
    try: check_complete(r['layout']); good.append(r)
    except Exception: pass
print(len(out), 'seed layouts', len(good), 'complete')
os.makedirs('results7', exist_ok=True); json.dump(good, open('results7/seeds.json', 'w'))
