# python3 autocal.py [rounds] : measure (calibrate.js) and correct each instrument's gains in elements-dsp.js until levels match
import json, re, subprocess, sys
rounds = int(sys.argv[1]) if len(sys.argv) > 1 else 3
def g3(x): return float('%.3g' % x)
for r in range(rounds):
    subprocess.run(['node', 'calibrate.js'], check=True, capture_output=True)
    cal = json.load(open('calib.json')); s = open('elements-dsp.js').read(); worst = 0
    for inst, f in cal.items():
        i = s.index('    %s: { name:' % inst); j = s.index('defaults:', i); blk = s[i:j]
        m = re.search(r'transpose: (\d+), gain: ([0-9.e-]+)', blk); fs = f['strike']; worst = max(worst, abs(fs - 1))
        blk = blk.replace(m.group(0), 'transpose: %s, gain: %s' % (m.group(1), g3(float(m.group(2)) * fs)), 1)
        for ex in ('rub', 'breathe', 'scrape'):
            m = re.search(r'(%s: \{[^}]*?gain: )([0-9.e-]+)' % ex, blk); worst = max(worst, abs(f[ex] - 1))
            blk = blk.replace(m.group(0), m.group(1) + str(g3(float(m.group(2)) * f[ex])), 1)
        s = s[:i] + blk + s[j:]
    open('elements-dsp.js', 'w').write(s)
    print('round', r + 1, 'largest correction %.1f%%' % (worst * 100))
subprocess.run(['node', 'calibrate.js'], check=True)
