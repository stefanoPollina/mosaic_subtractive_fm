"""Clicks every button in the RESONANT tab and reports anything else on the page that moves or resizes (> 1 px).
python3 elements/tests/layout_shift.py [page.html]"""
import sys, time, http.server, threading, functools, os
from playwright.sync_api import sync_playwright
page = sys.argv[1] if len(sys.argv) > 1 else 'mosaic-formula-trial-53.html'
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=os.getcwd())
class Q(H.func):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=os.getcwd())); threading.Thread(target=srv.serve_forever, daemon=True).start()
BOX = """(() => { const r = {}; document.querySelectorAll('.page.on *').forEach((n, i) => { if (!n.offsetParent && n.tagName !== 'CANVAS') return;
  const b = n.getBoundingClientRect(); r[i] = [n.tagName + '.' + (n.className && n.className.baseVal === undefined ? n.className : '') + ' "' + (n.textContent || '').trim().slice(0, 18) + '"', Math.round(b.x), Math.round(b.y), Math.round(b.width), Math.round(b.height)]; }); return r; })()"""
with sync_playwright() as p:
    br = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = br.new_page(viewport={'width': 1440, 'height': 900})
    pg.goto(f'http://127.0.0.1:{srv.server_port}/{page}'); time.sleep(4); pg.mouse.click(720, 450); time.sleep(4)
    pg.click('nav.tabs>button[data-page="elements"]'); time.sleep(0.8)
    n = pg.evaluate("document.querySelectorAll('.page.on button').length"); bad = 0
    for i in range(n):
        label = pg.evaluate(f"(b => b.offsetParent ? (b.closest('section') ? (b.closest('section').querySelector('h3')||{{}}).textContent + ' / ' : '') + b.textContent.trim() : '')(document.querySelectorAll('.page.on button')[{i}])")
        if not label: continue
        before = pg.evaluate(BOX); pg.evaluate(f"document.querySelectorAll('.page.on button')[{i}].click()"); time.sleep(0.25); after = pg.evaluate(BOX)
        moved = [(before[k][0], before[k][1:], after[k][1:]) for k in before if k in after and before[k][0].split('"')[0] == after[k][0].split('"')[0] and max(abs(a - b) for a, b in zip(before[k][1:], after[k][1:])) > 1]
        if moved:
            bad += 1; print(f'{label!r}: {len(moved)} moved, e.g.', '; '.join(f'{m[0]} {m[1]}->{m[2]}' for m in moved[:3]))
    print('buttons that move other things:', bad)
    br.close()
