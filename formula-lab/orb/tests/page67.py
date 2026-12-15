# trial 67: the QUADRUPLE SPIRAL pad: wells (N E W S on corners 1-4), DEPTH -> force, ETHER (7/8), double-tap CALLBACK, the skin follows the synth
import sys, http.server, threading, functools, time
from playwright.sync_api import sync_playwright
D = '/home/claude/mosaic_subtractive_fm/formula-lab'; NAME = sys.argv[1] if len(sys.argv) > 1 else 'mosaic-formula-trial-67.html'
h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=D); h.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8878), h); threading.Thread(target=srv.serve_forever, daemon=True).start()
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
    pg.goto(f'http://127.0.0.1:8878/{NAME}'); time.sleep(4); pg.mouse.click(640, 410); time.sleep(3)
    pg.evaluate("() => { const b = [...document.querySelectorAll('nav.tabs>button')].find((x) => x.textContent.trim().startsWith('ORB')); b && b.click(); }"); time.sleep(1)
    pg.evaluate("() => { const s = document.querySelector('.orb-presets'); s.value = 'ORB — Elemental Wells'; s.dispatchEvent(new Event('change', { bubbles: true })); }"); time.sleep(1.6)
    st = pg.evaluate("() => { const o = window.MosaicBank.getState().orb; return [o.skin, o.pc.on, o.pc.engine, [...document.querySelectorAll('.orb-card h3')].map((h) => h.textContent)]; }")
    ok(st[0] == 'spiral4' and st[1] and st[2] == 'e' and [t.split('  ')[1] for t in st[3]] == ['NORTH WELL', 'EAST WELL', 'WEST WELL', 'SOUTH WELL'], f'Elemental Wells loads the QUADRUPLE SPIRAL pad, cards as wells: {st}')
    put = lambda o: pg.evaluate("(o) => window.__orbPut(o)", o)
    S = lambda: pg.evaluate("() => { const E = window.MosaicElements.S, L = window.MosaicORB.live; return [E.rName, +(+E.force).toFixed(3), L.ether, L.depth === undefined ? null : +L.depth.toFixed(2)]; }")
    res = {}
    for n, x, y in [('N', .5, .2), ('E', .8, .5), ('W', .2, .5), ('S', .5, .8)]:
        put({'x': x, 'y': y}); time.sleep(0.7); res[n] = S()
    ok([res[k][0] for k in 'NEWS'] == ['Spirit Gallop', 'Journey Pulse', 'Water Flow 6/8', 'Heartbeat'], f'each well plays its element: {[res[k][0] for k in "NEWS"]}')
    put({'x': .5, 'y': .36}); time.sleep(0.7); rim = S()
    put({'x': .5, 'y': .2}); time.sleep(0.7); eye = S()
    ok(eye[3] > 0.9 and rim[3] < 0.6 and eye[1] > rim[1], f'DEPTH: toward the North eye the force rises: rim {rim} -> eye {eye}')
    put({'x': .5, 'y': .5}); time.sleep(0.7); c = S()
    ok(c[2] and c[0] == 'Odd Meter 7/8 (2+2+3)', f'ETHER in the middle plays 7/8: {c}')
    box = pg.evaluate("() => { const r = document.querySelector('.orb-pad').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
    n0 = pg.evaluate('() => +window.MosaicElements.S.rCall || 0')
    pg.mouse.dblclick(box[0] + box[2] / 2, box[1] + box[3] / 2); time.sleep(0.6)
    n1 = pg.evaluate('() => +window.MosaicElements.S.rCall || 0')
    ok(n1 == n0 + 1, f'double-tap the middle: CALLBACK ({n0} -> {n1})')
    pg.mouse.dblclick(box[0] + box[2] * 0.15, box[1] + box[3] * 0.15); time.sleep(0.5)
    ok(pg.evaluate('() => +window.MosaicElements.S.rCall || 0') == n1, 'a double-tap away from the middle does not call back')
    put({'x': .5, 'y': .22}); time.sleep(0.5)
    pg.evaluate('() => { document.activeElement && document.activeElement.blur(); window.__pk = 0; }'); pg.keyboard.down('KeyF'); time.sleep(1.2)
    pg.screenshot(path=D + '/orb/tests/page67_wells.png'); pg.keyboard.up('KeyF'); time.sleep(0.3)
    ok(pg.evaluate('() => window.__pk') > 0.05, 'the wells sound (a held key)')
    put({'skin': 'grid'}); time.sleep(0.5)
    gg = pg.evaluate("() => { window.__orbPut({ x: 0.5, y: 0.2 }); return new Promise((r) => setTimeout(() => r(window.MosaicORB.live.g.map((v) => +(v * v).toFixed(2))), 500)); }")
    ok(gg[0] == gg[1] and gg[0] > 0.4, f'SKIN GRID: the plain corner blend again (top middle = TL and TR equal): {gg}')
    ok(not errs, f'console errors: {errs[:3]}')
    br.close()
print('all passed' if not fails else f'{fails} FAILED')
