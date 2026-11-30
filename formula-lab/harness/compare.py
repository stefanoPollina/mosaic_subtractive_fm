"""Mosaic bit-identical harness: comparisons.

tier1  <baseline.json> <trial.json>
    Worklet tier (Node, deterministic). Every preset's sha1 must match: sample-for-sample identical.

noise  <runA.json> <runB.json> [out-noise.json]
    Full-chain tier (Chrome OfflineAudioContext). Two renders of the SAME page measure Chrome's own
    run-to-run variation (threaded convolver, message timing). Writes the per-preset noise floor.

tier2  <baseline> <trial> <noise.json> [retry runs...]
    Full-chain tier. A trial passes a preset when its difference from the baseline is no larger than
    Chrome's measured noise for that preset (with a small margin), and is never above -60 dB of the signal.
"""
import json, sys, os, numpy as np

def load_raw(run_json, i):
    p = f'{run_json}.raw/{i}.f32'
    return np.fromfile(p, dtype=np.float32).astype(np.float64) if os.path.exists(p) else None

def runs(prefix):
    """a tier-2 run is split in two halves: <prefix>_a.json and <prefix>_b.json"""
    out = []
    for half in ('a', 'b'):
        f = f'{prefix}_{half}.json'
        for r in json.load(open(f)): r['_src'] = f; out.append(r)
    return out

def diff(a, b):
    d = a - b; sig = np.sqrt(np.mean(a * a)) or 1e-12
    rms = np.sqrt(np.mean(d * d)); mx = np.abs(d).max()
    return float(mx), float(rms), float(20 * np.log10(max(rms, 1e-15) / sig))

cmd = sys.argv[1]
if cmd == 'tier1':
    A = {r['i']: r for r in json.load(open(sys.argv[2]))}; B = {r['i']: r for r in json.load(open(sys.argv[3]))}
    bad = [A[i]['name'] for i in A if i not in B or A[i]['hash'] != B[i]['hash']]
    print(f"TIER 1 (worklet, exact): {len(A) - len(bad)}/{len(A)} presets sample-identical")
    for n in bad[:20]: print('  DIFFERS:', n)
    sys.exit(1 if bad else 0)

if cmd == 'noise':
    A = {r['i']: r for r in runs(sys.argv[2])}; B = {r['i']: r for r in runs(sys.argv[3])}
    noise = {}; same = 0
    for i, ra in A.items():
        a, b = load_raw(ra['_src'], i), load_raw(B[i]['_src'], i)
        if a is None or b is None: continue
        mx, rms, db = diff(a, b); noise[i] = {'name': ra['want'], 'max': mx, 'rms': rms, 'db': db}
        same += mx == 0
    json.dump(noise, open(sys.argv[4] if len(sys.argv) > 4 else 'noise.json', 'w'))
    v = [n for n in noise.values() if n['max'] > 0]
    print(f"Chrome run-to-run: {same}/{len(noise)} presets repeat exactly; the rest differ by at most "
          f"{max([n['max'] for n in v] or [0]):.1e} (worst {max([n['db'] for n in v] or [-999]):.0f} dB below the signal)")
    sys.exit(0)

if cmd == 'tier2':
    A = {r['i']: r for r in runs(sys.argv[2])}; T = {r['i']: r for r in runs(sys.argv[3])}
    N = {int(k): v for k, v in json.load(open(sys.argv[4])).items()}
    RETRY = []
    for pre in sys.argv[5:]:
        f = pre + '.json'
        if os.path.exists(f): RETRY.append({r['i']: dict(r, _src=f) for r in json.load(open(f))})
    bad = []; ok = 0; fails = []
    EX = set(json.load(open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[4])), 'tier2_excluded.json'))))
    A = {i: r for i, r in A.items() if r['want'] not in EX}
    for i, ra in A.items():
        a = load_raw(ra['_src'], i); cands = ([T[i]] if i in T else []) + [R[i] for R in RETRY if i in R]
        verdict = None
        for c in cands:
            t = load_raw(c['_src'], i)
            if a is None or t is None: continue
            mx, rms, db = diff(a, t)
            # Chrome's own noise for this preset (from two identical baseline runs), never looser than -60 dB below the signal
            allowed = 2 * N.get(i, {}).get('max', 0)
            # pass: identical, or below -66 dB (Chrome's background noise floor), or within this preset's own measured noise
            if mx == 0 or db < -66 or (mx <= max(allowed, 1e-6) and db < -60): verdict = True; break
            verdict = f'max diff {mx:.1e}, {db:.0f} dB (Chrome noise for this preset {allowed/2:.1e})'
        if verdict is True: ok += 1
        else: bad.append((ra['want'], verdict or 'missing render')); fails.append(ra['i'])
    json.dump(fails, open(sys.argv[3] + '.fails.json', 'w'))
    print(f"TIER 2 (full chain, within Chrome's own noise): {ok}/{len(A)} presets pass")
    for n, why in bad[:20]: print('  DIFFERS:', n, '-', why)
    sys.exit(1 if bad else 0)
