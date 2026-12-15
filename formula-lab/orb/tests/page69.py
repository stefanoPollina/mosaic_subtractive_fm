# trial 69: RUN WITH SEQ kits, the renamed / new presets, the QUADRUPLE SPIRAL path, Elemental Journey
import sys, http.server, threading, functools, time
from playwright.sync_api import sync_playwright
D = '/home/claude/mosaic_subtractive_fm/formula-lab'; NAME = sys.argv[1] if len(sys.argv) > 1 else 'mosaic-formula-trial-69.html'
h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=D); h.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8883), h); threading.Thread(target=srv.serve_forever, daemon=True).start()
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
    pg.goto(f'http://127.0.0.1:8883/{NAME}'); time.sleep(4); pg.mouse.click(640, 410); time.sleep(3)
    pg.evaluate("() => { const b = [...document.querySelectorAll('nav.tabs>button')].find((x) => x.textContent.trim().startsWith('ORB')); b && b.click(); }"); time.sleep(1)
    menu = pg.evaluate("() => [...document.querySelectorAll('.orb-presets option')].map((o) => o.textContent).slice(1)")
    want = ['Deep Bass Drone', 'Rolling Bass & Kit', 'Gallop Bass & Shaker', 'Acid Hook & Kit', 'Elemental Journey']
    ok(all(w in menu for w in want) and not any('Full-On' in m or 'Psy ' in m for m in menu), f'names: {[m for m in menu if m in want]} ; no "Full-On" / "Psy": {[m for m in menu if "Full-On" in m or "Psy " in m]}')
    load = lambda n: (pg.evaluate("(n) => { const s = document.querySelector('.orb-presets'); s.value = n; s.dispatchEvent(new Event('change', { bubbles: true })); }", n), time.sleep(1.6))
    W = "(o) => { const E = window.MosaicElements; E.bridge.write(Object.assign(JSON.parse(JSON.stringify(E.S)), o)); }"
    def seq(sec=2.4):
        pg.evaluate('() => { document.activeElement && document.activeElement.blur(); window.__pk = 0; }'); pg.keyboard.press('Space'); time.sleep(sec)
        lv = pg.evaluate("() => { const a = window.MosaicORB.analysers.e; if (!a) return -1; const b = new Float32Array(1024); let m = 0; for (let i = 0; i < 6; i++) {} a.getFloatTimeDomainData(b); for (const v of b) m = Math.max(m, Math.abs(v)); return m; }")
        pk = pg.evaluate('() => window.__pk'); pg.keyboard.press('Space'); time.sleep(0.5); return pk
    for n in ['ORB — Rolling Bass & Kit', 'ORB — Gallop Bass & Shaker', 'ORB — Acid Hook & Kit']:
        load(n); st = pg.evaluate("() => { const E = window.MosaicElements.S; return [E.on, E.rhythm, E.rSeq, E.rLowC, E.low]; }")
        pk = seq()
        ok(st == [True, True, True, True, 'kick'] and pk > 0.1, f'{n}: the kit runs with the SEQ ({st}), sounds {pk:.3f}')
    # the kit is heard: with RUN WITH SEQ off the same patch is quieter in the drum's band
    load('ORB — Rolling Bass & Kit')
    def drumLevel(sec=2.0):
        pg.evaluate('() => document.activeElement && document.activeElement.blur()'); pg.keyboard.press('Space'); m = 0
        for _ in range(int(sec / 0.05)):
            m = max(m, pg.evaluate("() => { const a = window.MosaicORB.analysers.e; if (!a) return 0; const b = new Float32Array(1024); a.getFloatTimeDomainData(b); let m = 0; for (const v of b) m = Math.max(m, Math.abs(v)); return m; }")); time.sleep(0.05)
        pg.keyboard.press('Space'); time.sleep(0.6); return m
    on_ = drumLevel(); pg.evaluate(W, {'rSeq': False}); time.sleep(0.3); off_ = drumLevel()
    ok(on_ > 0.05 and off_ < on_ * 0.3, f'the drum plays from the SEQ alone (no key): {on_:.3f}; RUN WITH SEQ off: {off_:.3f}')
    load('ORB — Deep Bass Drone'); ok(pg.evaluate('() => window.MosaicBank.getState().name') == 'ORB — Deep Bass Drone', 'Deep Bass Drone loads')
    # the QUADRUPLE SPIRAL path into every eye
    load('ORB — Elemental Journey'); s0 = pg.evaluate("() => { const o = window.MosaicBank.getState().orb; return [o.shape, o.skin, o.orbit, window.MosaicORBCore ? window.MosaicORBCore.SHAPE_NAMES[o.shape] : '']; }")
    deep = pg.evaluate("""() => { const C = window.MosaicORBCore, R = new C.Orbit(), o = C.sane({ orbit: true, shape: C.QUAD, size: 1, div: 4 }), d = [0, 0, 0, 0]; let eth = 0;
      for (let i = 0; i <= 4000; i++) { const p = R.at(o, i * 16 / 4000); for (let w = 0; w < 4; w++) d[w] = Math.max(d[w], C.wellDepth(p[0], p[1], w)); if (C.inEther(p[0], p[1])) eth++; } return [d.map((v) => +v.toFixed(2)), eth]; }""")
    ok(s0[0] == 34 and s0[1] == 'spiral4' and s0[2] and s0[3] == 'QUADRUPLE SPIRAL' and min(deep[0]) > 0.9 and deep[1] > 0, f'Elemental Journey: {s0}; the path reaches every eye {deep[0]} and passes ETHER {deep[1]}x')
    ok(not errs, f'console errors: {errs[:3]}')
    br.close()
print('all passed' if not fails else f'{fails} FAILED')
