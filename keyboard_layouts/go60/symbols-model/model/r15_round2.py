import io, contextlib, json, sys, time
from multiprocessing import Pool
with contextlib.redirect_stdout(io.StringIO()):
    from r15_frontier import *
if __name__ == '__main__':
    iters = int(sys.argv[1]); J = []
    for side, kind, ks in (('A', 'dist', (5, 6, 8, 10)), ('A', 'flash', (15, 16, 18, 20)), ('B', 'dist', (5, 6, 8)), ('B', 'flash', (18, 19))):
        for k in ks:
            b = best(side, kind, k) or best(side, kind, k + 6)
            J.append((side, True, False, kind, k, 98000 + k + (side == 'B') * 500, iters, b[1]))
    t0 = time.time(); res = []
    with Pool(2) as p:
        for r in p.imap_unordered(task, J):
            res.append(r); print('%5.0fs %.2f dist %d mv %d ? on %d %s' % (time.time() - t0, r['score'], r['dist'], r['mv'], r['qpos'], r['job']), flush=True)
            os.makedirs('results9', exist_ok=True); json.dump(res, open('results9/s2.json', 'w'))
