# trial 66: the SACRED shapes (menu, dials, retired spirals), the ORB chip and ORB PRESETS menu, the style presets (load + sound)
import sys, http.server, threading, functools, time
from playwright.sync_api import sync_playwright
D = '/home/claude/mosaic_subtractive_fm/formula-lab'; NAME = sys.argv[1] if len(sys.argv) > 1 else 'mosaic-formula-trial-66.html'
h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=D); h.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8877), h); threading.Thread(target=srv.serve_forever, daemon=True).start()
TAP = open(D + '/orb/tests/page65.py').read().split('TAP = """')[1].split('"""')[0]
errs = []; fails = 0
def ok(c, m):
    global fails
    print(('ok   ' if c else 'FAIL ') + m)
    if not c: fails += 1
with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    pg = br.new_page(viewport={'width': 1280, 'height': 820}); pg.add_init_script(TAP)
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:8877/{NAME}'); time.sleep(4); pg.mouse.click(640, 410); time.sleep(3)
    tab = lambda t: pg.evaluate("(t) => { const b = [...document.querySelectorAll('nav.tabs>button')].find((x) => x.textContent.trim().startsWith(t)); b && b.click(); }", t)
    tab('ORB'); time.sleep(1)
    g = pg.evaluate("() => [...document.querySelectorAll('.orb-shape optgroup')].map((o) => [o.label, [...o.children].map((c) => c.textContent)])")
    names = [n for _, l in g for n in l]
    ok(g[1][0] == 'SACRED' and len(g[1][1]) == 11 and not any(x in names for x in ['VOGEL SPIRAL (SUNFLOWER)', 'DOYLE SPIRAL', 'HYPERBOLIC SPIRAL', 'HELIX', 'NIELSEN SPIRAL', 'DOPPLER SPIRAL']),
       f'shape menu: SACRED {g[1][1]}, six spirals gone ({[x for x, _ in g]})')
    put = lambda o: pg.evaluate("(o) => window.__orbPut(o)", o)
    put({'shape': 23, 'orbit': True}); time.sleep(0.5)
    vis = pg.evaluate("() => !!document.querySelector('.orb-sacdials') && !!document.querySelector('.orb-sacdials').offsetParent")
    put({'shape': 0}); time.sleep(0.5)
    hid = pg.evaluate("() => !document.querySelector('.orb-sacdials').offsetParent")
    ok(vis and hid, f'BLOOM / BREATHE / PETALS show for a SACRED shape only ({vis}, {hid})')
    put({'shape': 11}); time.sleep(0.5)
    r = pg.evaluate("() => { const s = document.querySelector('.orb-shape'); return [s.value, s.options[s.selectedIndex].textContent]; }")
    ok(r == ['11', 'HELIX (retired)'], f'a patch with a retired spiral still shows it: {r}')
    # the point moves on each SACRED shape (ORB on)
    moved = []
    for k in range(23, 34):
        put({'on': True, 'shape': k, 'orbit': True, 'div': 6, 'size': 1}); time.sleep(0.25)
        xs = []
        for _ in range(6): xs.append(pg.evaluate("() => [window.MosaicORB.live.x, window.MosaicORB.live.y]")); time.sleep(0.12)
        moved.append(len(set((round(a, 3), round(b, 3)) for a, b in xs)) > 3)
    ok(all(moved), f'the point travels on every SACRED shape: {moved}')
    put({'on': False}); time.sleep(0.4)
    menu = pg.evaluate("() => [...document.querySelectorAll('.orb-presets option')].map((o) => o.textContent).slice(1)")
    ok(len(menu) == 14 and 'Full-On Psy' in menu and 'Shamanic Drum Zones' in menu, f'ORB PRESETS menu on the ORB page ({len(menu)}): {menu}')
    tab('PRESET'); time.sleep(0.8)
    chips = pg.evaluate("() => [...document.querySelectorAll('#bkChips .bk-chip')].map((b) => b.textContent)")
    ok('ORB' in chips, f'ORB chip in the bank: {"ORB" in chips}')
    tab('ORB'); time.sleep(0.6)
    def play(name, seq):
        pg.evaluate("(n) => { const s = document.querySelector('.orb-presets'); s.value = n; s.dispatchEvent(new Event('change', { bubbles: true })); }", name); time.sleep(1.6)
        pg.evaluate('() => { document.activeElement && document.activeElement.blur(); window.__pk = 0; }')
        if seq: pg.keyboard.press('Space'); time.sleep(2.2); pg.keyboard.press('Space')
        else: pg.keyboard.down('KeyF'); time.sleep(2.2); pg.keyboard.up('KeyF')
        time.sleep(0.4); return pg.evaluate("() => [window.__pk, window.MosaicBank.getState().name, window.MosaicBank.getState().category]")
    for n, seq in [('ORB — Full-On Psy', 1), ('ORB — Psybreaks Acid', 1), ('ORB — Psydub Garden', 1), ('ORB — Steppers Skank', 1), ('ORB — One Drop Ritual', 0), ('ORB — Kirtan', 0), ('ORB — Devotional Bloom', 0), ('ORB — Four Winds', 0)]:
        pk, nm, cat = play(n, seq)
        ok(nm == n and pk > 0.08, f'{n}: loaded from the ORB page, sounds {pk:.3f}' + (' (SEQ)' if seq else ' (key)'))
    pg.screenshot(path=D + '/orb/tests/page66_orb.png')
    ok(not errs, f'console errors: {errs[:3]}')
    br.close()
print('all passed' if not fails else f'{fails} FAILED')
