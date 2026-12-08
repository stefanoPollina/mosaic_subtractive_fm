import http.server, threading, functools, time
from playwright.sync_api import sync_playwright
D = '/home/claude/mosaic_subtractive_fm/formula-lab'
h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=D); h.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8845), h); threading.Thread(target=srv.serve_forever, daemon=True).start()
ok = lambda c: 'PASS' if c else 'FAIL'
with sync_playwright() as p:
    br = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = br.new_page(viewport={'width': 1440, 'height': 900}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://127.0.0.1:8845/mosaic-formula-trial-53.html'); time.sleep(4); pg.mouse.click(720, 450); time.sleep(5)
    pg.click('nav.tabs>button[data-page="elements"]'); time.sleep(0.8)
    S = lambda: pg.evaluate('() => window.MosaicElements.S')
    fx = lambda: pg.evaluate("() => JSON.parse(localStorage.getItem('continuum-mosaic-last-state-v2')).fx")
    nxt = lambda: pg.click('header button:has-text("▶"), button[aria-label*="ext"]') if pg.query_selector('button[aria-label*="ext"]') else pg.evaluate("() => [...document.querySelectorAll('button')].find(b => b.textContent.trim() === '▶').click()")
    # 1. preset-switched-on, then a Mosaic preset: off
    pg.click('.re-chip >> nth=0'); time.sleep(1.2); a = S()['on']
    pg.evaluate("() => window.MosaicElements.bridge.load('Init')"); time.sleep(1.2)
    print(ok(a and not S()['on']), '1. Elements preset, then Init: Elements on ->', S()['on'])
    # 2. by hand: stays on across presets
    pg.click('.re-engine .re-row >> nth=0 >> button.switch >> nth=0'); time.sleep(0.8); a = S()['on']
    pg.evaluate("() => window.MosaicElements.bridge.load('Acid Line')"); time.sleep(1.2); b = S()['on']
    pg.evaluate("() => window.MosaicElements.bridge.load('Init')"); time.sleep(1.2); c = S()['on']
    print(ok(a and b and c), '2. switched on by hand, then Acid Line and Init: on', a, b, c)
    # 3. SPACE: cave -> Mosaic reverb
    pg.click('.re-space .segs button:text-is("GROTTO")'); time.sleep(1.2); f = fx()
    print(ok(f['reverbWet'] == 0.42 and f['reverbDecay'] == 6 and f['rvLp'] == 3200), '3. SPACE cave (GROTTO) -> reverbWet', f['reverbWet'], 'decay', f['reverbDecay'], 'high cut', f['rvLp'])
    pg.click('.re-space .segs button:has-text("DRY")'); time.sleep(1.2); f = fx()
    print(ok(f['reverbWet'] == 0 and f['delayWet'] == 0), '   SPACE dry -> reverbWet', f['reverbWet'], 'delayWet', f['delayWet'])
    # 4. the ENGINES row button
    pg.click('.page-elements .eng-row [data-re]'); time.sleep(1); a = S()['on']
    pg.click('.page-elements .eng-row [data-re]'); time.sleep(1); b = S()['on']
    print(ok(not a and b), '4. ELEMENTS button in the ENGINES row: off ->', a, 'on ->', b)
    # 5. instrument change loads that instrument's starting settings
    pg.select_option('.re-inst select', 'framedrum'); time.sleep(1); s = S()
    print(ok(s['inst'] == 'framedrum' and s['material'] == 0.4 and s['force'] == 0.6), '5. instrument -> its starting settings:', s['inst'], s['force'], s['material'])
    print('page errors:', errs); br.close()
