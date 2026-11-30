"""Static check: everything outside Formula's marked blocks must be byte-identical to the baseline page.

Formula additions are wrapped as  /*F{*/ ... /*}F*/  (inline or multi-line, in page code and in the worklet source;
inside the JSON-encoded WORKLET_SOURCE the same markers appear as plain text). HTML additions use <!--F{--> ... <!--}F-->.
usage: python3 statcheck.py <baseline index.html> <trial index.html>
"""
import re, sys, difflib
base, trial = (open(p, encoding='utf8').read() for p in sys.argv[1:3])
strip = lambda s: re.sub(r'<!--F\{-->.*?<!--\}F-->', '', re.sub(r'/\*F\{\*/.*?/\*\}F\*/', '', s, flags=re.S), flags=re.S)
blocks = len(re.findall(r'/\*F\{\*/', trial)) + len(re.findall(r'<!--F\{-->', trial))
t = strip(trial)
if t == base:
    print(f'STATIC: identical to the live page outside {blocks} marked Formula blocks'); sys.exit(0)
d = list(difflib.unified_diff(base.splitlines(), t.splitlines(), lineterm='', n=0))
print(f'STATIC: {sum(1 for l in d if l[:1] in "+-" and l[:3] not in ("+++","---"))} changed lines outside Formula blocks')
for l in d[:30]: print('  ', l[:160])
sys.exit(1)
