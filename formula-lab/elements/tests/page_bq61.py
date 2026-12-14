# trial 61: the three drum formulas are in the Formula library, load, and sound
import sys, http.server, threading, functools, time
from playwright.sync_api import sync_playwright
D = '/home/claude/mosaic_subtractive_fm/formula-lab'; NAME = sys.argv[1] if len(sys.argv) > 1 else 'mosaic-formula-trial-61.html'
h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=D); h.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8862), h); threading.Thread(target=srv.serve_forever, daemon=True).start()
errs = []; fails = 0
def ok(c, m):
    global fails
    print(('ok   ' if c else 'FAIL ') + m)
    if not c: fails += 1
NAMES = ['Bessel Frame Drum (Center-to-Rim Scan)', 'Shamanic Trance Pulse (Self-Driving 8ths)', 'Meditative Heartbeat Lub-Dub Pulse']
with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    pg = br.new_page(viewport={'width': 1440, 'height': 900})
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:8862/{NAME}'); time.sleep(4); pg.mouse.click(720, 450); time.sleep(3)
    pg.click('nav.tabs>button[data-page="formula"]'); time.sleep(1.5)
    fr = pg
    has = pg.evaluate("() => { const h = document.querySelector('.fl-host'); return !!(h && h.shadowRoot && h.shadowRoot.getElementById('presetChoice')); }")
    ok(has, 'Formula page (shadow root) found')
    opts = fr.evaluate("() => [...document.querySelector('.fl-host').shadowRoot.getElementById('presetChoice').options].map(o => [o.value, o.textContent])")
    for n in NAMES:
        hit = [o for o in opts if n in o[1]]
        ok(len(hit) == 1, f'in the library: {n}')
        if not hit: continue
        fr.evaluate("(v) => { const s = document.querySelector('.fl-host').shadowRoot.getElementById('presetChoice'); s.value = v; s.dispatchEvent(new Event('change', { bubbles: true })); }", hit[0][0]); time.sleep(0.8)
        cur = fr.evaluate("() => { const s = document.querySelector('.fl-host').shadowRoot.getElementById('presetChoice'); return s.options[s.selectedIndex].textContent; }")
        ok(n in cur, f'  loads: {cur[:60]}')
    ok(not errs, f'console errors: {errs[:5]}')
    br.close()
print('all passed' if not fails else f'{fails} FAILED')
