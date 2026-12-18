"""Live build: a trial (python3 build_live.py 70) with the psy-oriented presets taken out (GO_LIVE_NOTES.md). Writes golive-trial-NN.html."""
import pathlib, re, sys
D = pathlib.Path(__file__).resolve().parent
N = sys.argv[1] if len(sys.argv) > 1 else '70'
s = (D / f'mosaic-formula-trial-{N}.html').read_text(encoding='utf-8')
DROP = ['ORB — Rolling Bass & Kit', 'ORB — Gallop Bass & Shaker', 'ORB — Acid Hook & Kit', 'ORB — Full-On Psy', 'ORB — Psybreaks Acid', 'ORB — Psydub Garden', 'Swamp Frog FM Croak']
def call_end(t, i):
    d, q, k = 0, None, i
    while k < len(t):
        ch = t[k]
        if q:
            if ch == '\\': k += 2; continue
            if ch == q: q = None
        elif ch == '/' and t[k + 1:k + 2] == '/': k = t.find('\n', k); continue   # a comment (its apostrophes are not strings)
        elif ch == '/' and t[k + 1:k + 2] == '*': k = t.find('*/', k) + 2; continue
        elif ch in '\'"`': q = ch
        elif ch == '(': d += 1
        elif ch == ')':
            d -= 1
            if d == 0: return k + 1
        k += 1
    sys.exit('unbalanced')
for name in DROP:
    a = "preset('" + name + "'"
    if s.count(a) != 1: sys.exit(f'{name}: found {s.count(a)} times')
    i = s.index(a); j = call_end(s, i)
    m = re.match(r'\s*,', s[j:])
    if m: j += m.end()
    else:   # last in its list: take the comma before it
        b = s[:i].rstrip(); assert b.endswith(','), name; i = len(b) - 1
    # take the line's leading whitespace
    ls = s.rfind('\n', 0, i) + 1
    if s[ls:i].strip() == '': i = ls
    s = s[:i] + s[j:].lstrip(' ') if False else s[:i] + s[j:]
# presets kept back from live until they are reworked (trial 76's LIQUID pair: GO_LIVE_NOTES.md)
HOLD = ['MOSAIC_LIBRARY_PRESETS.push(drops, wash);']
for snip in HOLD:
    c = s.count(snip)
    if c > 1: sys.exit(f'{snip}: found {c} times')
    s = s.replace(snip, '')
out = D / f'golive-trial-{N}.html'; out.write_text(s, encoding='utf-8'); print(out.name, len(s.encode()), 'bytes')
