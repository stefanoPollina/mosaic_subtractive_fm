import http.server, threading, functools, time, json
from playwright.sync_api import sync_playwright
D = __import__('pathlib').Path(__file__).resolve().parents[2].as_posix() + ''; NAME = __import__('sys').argv[1] if len(__import__('sys').argv) > 1 else 'mosaic-formula-trial-60.html'
h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=D); h.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8864), h); threading.Thread(target=srv.serve_forever, daemon=True).start()
errs = []; fails = 0
def ok(c, m):
    global fails
    print(('ok   ' if c else 'FAIL ') + m); fails += 0 if c else 1
MEAS = """async (ms) => { const e = window.__eng; if (!e) return -1; if (!window.__an) { window.__an = e.ctx.createAnalyser(); window.__an.fftSize = 2048; e.master.connect(window.__an); }
  const b = new Float32Array(2048); let pk = 0; const t0 = performance.now(); while (performance.now() - t0 < ms) { window.__an.getFloatTimeDomainData(b); for (const v of b) pk = Math.max(pk, Math.abs(v)); await new Promise(r => setTimeout(r, 20)); } return pk; }"""
with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    pg = br.new_page(viewport={'width': 1440, 'height': 900})
    pg.add_init_script("""(() => { const iv = setInterval(() => { try { if (typeof Engine !== 'undefined' && !window.__hooked) { window.__hooked = 1; const s = Engine.prototype.setState; Engine.prototype.setState = function () { window.__eng = this; return s.apply(this, arguments); }; } } catch (e) {} }, 5); })();""")
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:8864/{NAME}'); time.sleep(4); pg.mouse.click(720, 450); time.sleep(3)
    ok(pg.evaluate("() => !!document.querySelector('nav.tabs>button[data-page=\"orb\"]') && !!window.MosaicORB && !!window.MosaicORBCore"), 'ORB tab and ORB loaded')
    pg.click('nav.tabs>button[data-page="orb"]'); time.sleep(1)
    ok(pg.evaluate("() => document.querySelector('.page-orb').classList.contains('on') && document.querySelectorAll('.orb-card').length === 4"), 'ORB page shows: pad and four engine corners')
    before = pg.evaluate("() => ({ w: MosaicWT.S.on, f: MosaicFormula.engine().on, e: MosaicElements.S.on })")
    pg.click('.orb-on'); time.sleep(4)
    eng = pg.evaluate("() => ({ orb: __orbState().orb && __orbState().orb.on, w: MosaicWT.S.on, wm: MosaicWT.S.mode, f: MosaicFormula.engine().on, fm: MosaicFormula.engine().mode, e: MosaicElements.S.on, em: MosaicElements.S.mode, act: MosaicORB.live.active })")
    ok(eng['orb'] and eng['w'] and eng['f'] and eng['e'] and eng['em'] == 'blend' and eng['fm'] == 'blend' and eng['wm'] != 'replace' and all(eng['act']), f'ORB ON: every engine plays in BLEND {eng}')
    # hold a key: every engine's output reaches its ORB gain
    pg.evaluate('() => document.activeElement && document.activeElement.blur()'); pg.keyboard.down('KeyA'); time.sleep(1.5)
    keys = pg.evaluate("() => Object.keys(MosaicORB.gainNodes).sort().join('')")
    ok(keys == 'efmw', f'each engine goes through its ORB gain: {keys}')
    # each corner alone: that engine's gain 1, the others 0, and it is heard
    for k, (x, y) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)]):
        pg.evaluate(f"() => {{ __orbPut({{ x: {x}, y: {y}, orbit: false }}); }}"); time.sleep(0.5)
        g = pg.evaluate("() => { const G = MosaicORB.gainNodes, c = __orbState().orb.corners; return c.map(e => +G[e].gain.value.toFixed(3)); }")
        pk = pg.evaluate(MEAS, 600)
        ok(abs(g[k] - 1) < 0.02 and sum(g) - g[k] < 0.03 and pk > 0.003, f'corner {k + 1} ({pg.evaluate("() => __orbState().orb.corners")[k]}) alone: gains {g}, heard (peak {pk:.3f})')
    pg.evaluate("() => { __orbPut({ x: 0.5, y: 0.5 }); }"); time.sleep(0.5)
    g = pg.evaluate("() => Object.values(MosaicORB.gainNodes).map(n => n.gain.value)")
    ok(abs(sum(v * v for v in g) - 1) < 0.02, f'centre: equal power {[round(v, 3) for v in g]}')
    # ORBIT: the point travels
    pg.evaluate("() => { __orbPut({ orbit: true, shape: 1, div: 6, size: 1 }); }"); xs = []
    for i in range(12): xs.append(pg.evaluate("() => MosaicORB.live.x")); time.sleep(0.12)
    ok(max(xs) - min(xs) > 0.3, f'ORBIT figure 8 at 1/4: the point travels ({min(xs):.2f}..{max(xs):.2f})')
    pg.keyboard.up('KeyA'); time.sleep(0.3)
    # SEQ: the ORB follows its beat
    pg.evaluate('() => document.activeElement && document.activeElement.blur()'); pg.keyboard.press('Space'); time.sleep(1.5)
    sb = pg.evaluate("() => { const e = window.__eng, bpm = __orbState().seq.bpm; return [window.__seqOn, MosaicORB.live.beat, (e.ctx.currentTime + 0.03 - e.l8anchor) * bpm / 60]; }")
    pg.evaluate('() => document.activeElement && document.activeElement.blur()'); pg.keyboard.press('Space'); time.sleep(0.3)
    ok(sb[0] and abs(sb[1] - sb[2]) < 0.15, f'SEQ playing: the ORB is on its beat ({sb[1]:.2f} vs {sb[2]:.2f})')
    # drawing on the pad
    pg.click('.orb-small'); pg.locator('.orb-pad').scroll_into_view_if_needed(); bx = pg.locator('.orb-pad').bounding_box()
    pg.mouse.move(bx['x'] + bx['width'] * 0.2, bx['y'] + bx['height'] * 0.2); pg.mouse.down()
    for i in range(1, 30): pg.mouse.move(bx['x'] + bx['width'] * (0.2 + 0.6 * (i / 29)), bx['y'] + bx['height'] * (0.2 + 0.6 * ((i % 10) / 9)))
    pg.mouse.up(); time.sleep(0.4)
    d = pg.evaluate("() => ({ n: __orbState().orb.draw.length / 2, shape: __orbState().orb.shape, size: __orbState().orb.size })")
    ok(d['n'] >= 8 and d['shape'] == 20 and d['size'] == 1, f'drawn on the pad: {d}')
    pg.select_option('.orb-shape', '21'); time.sleep(1.0)
    w = pg.evaluate("() => ({ shape: __orbState().orb.shape, n: __orbState().orb.path.length / 3, wt: __orbState().orb.wt })")
    ok(w['shape'] == 21 and w['n'] >= 200 and w['wt'], f'WAVETABLE path from a WT table: {w}')
    pg.select_option('.orb-orbit .orb-row select >> nth=1', 'WT050') if False else None
    pg.evaluate("() => __orbPut({ shape: 5, motion: 1, step: 2, div: 4, glide: 0 })"); time.sleep(0.3); xs = []
    for i in range(40): xs.append(round(pg.evaluate("() => MosaicORB.live.x"), 4)); time.sleep(0.02)
    ok(len(set(xs)) >= 2 and len(set(xs)) <= 30, f'SEQ STEPS on the Archimedean spiral: the point holds, then steps ({len(set(xs))} positions in 0.8 s)')
    pg.evaluate("() => __orbPut({ shape: 17, motion: 0, tilt: 20, size: 0.9 })"); time.sleep(1.5)
    pg.screenshot(path='/home/claude/work/page60_orb.png')
    # a preset loaded while ORB is on: ORB stays on
    pg.evaluate("() => { const s = JSON.parse(JSON.stringify(__orbState())); delete s.orb; window.__eng.setState(s); window.__s2 = s; }"); time.sleep(0.3)
    ok(pg.evaluate("() => !!(window.__s2.orb && window.__s2.orb.on)"), 'a patch without ORB settings, loaded with ORB on: ORB stays on')
    # ORB OFF: the engines as they were, the gains back to 1
    pg.click('.orb-on'); time.sleep(4)
    aft = pg.evaluate("() => ({ w: MosaicWT.S.on, f: MosaicFormula.engine().on, e: MosaicElements.S.on, g: Object.values(MosaicORB.gainNodes).map(n => +n.gain.value.toFixed(3)) })")
    ok(aft['w'] == before['w'] and aft['f'] == before['f'] and aft['e'] == before['e'], f'ORB OFF: engines back as they were {before} -> {aft}')
    pg.evaluate("() => window.__engApply({ m: true, w: true, f: true })"); time.sleep(2); pg.evaluate('() => document.activeElement && document.activeElement.blur()'); pg.keyboard.down('KeyA'); time.sleep(1); pg.keyboard.up('KeyA')
    g2 = pg.evaluate("() => Object.entries(MosaicORB.gainNodes).map(([k, n]) => [k, +n.gain.value.toFixed(3)])")
    ok(all(abs(v - 1) < 0.01 for k, v in g2 if k != 'e'), f'ORB OFF, engines playing again: every ORB gain at 1 {g2}')
    ok(not errs, f'console errors: {errs[:4]}')
    br.close()
print('all passed' if not fails else f'{fails} FAILED')
