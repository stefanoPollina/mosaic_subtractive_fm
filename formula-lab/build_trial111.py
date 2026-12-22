"""Trial 111 = trial 110 + (tag SV): the SEQ BOUNCE's WAV is saved by a click, never started by the page.
- On the live site the bounce played through, then handed over a 4.4 KB file instead of the ~5 MB WAV: the page started the WAV's
  download by itself when the bounce ended, and a browser that blocks a site's automatic downloads drops that one silently (the
  status still says Saved), so the next click, SAVE MIDI, gave the MIDI clip. Locally (another site to the browser) it worked.
- Now every file waits for a click: when the bounce ends the button reads SAVE WAV, the WAV downloads on that click, then SAVE MIDI
  for the clip. Downloads that come from a click are never blocked. The plugin saves through its own dialog, as before.
Removing the SV blocks gives trial 110 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-110.html').read_text(encoding='utf-8')
orig = src
TAG = 'SV'
def strip(t):
    out, i, mk = [], 0, '/*F{*//*' + TAG + '*/'
    while True:
        j = t.find(mk, i)
        if j < 0: out.append(t[i:]); break
        out.append(t[i:j]); k = t.find('/*}F*/', j)
        if k < 0: sys.exit('unclosed block')
        i = k + 6
    return ''.join(out)
def at(anchor, add, cut=None):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    i = src.find(anchor) + (len(anchor) if cut is None else cut)
    src = src[:i] + add + src[i:]
B = lambda body: '/*F{*//*' + TAG + '*/' + body + '/*}F*/'
at("  function deliver(files, btn, label) {\n",
   B("    if (!window.MosaicPlugin && files.length) { bouncePending = { files: files.slice(), label }; statusNode.textContent = 'Bounce ready · click SAVE ' + kindOf(files[0]); return offerNext(btn, label); }   // trial 111: every file on a click (a download the page starts itself can be blocked)\n"))
if strip(src) != orig: sys.exit('CHECK FAILED: trial 111 without its SV blocks differs from trial 110')
out = D / 'mosaic-formula-trial-111.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode('utf-8')), 'bytes;', src.count('/*F{*//*' + TAG + '*/'), 'SV blocks; without them: identical to trial 110')
