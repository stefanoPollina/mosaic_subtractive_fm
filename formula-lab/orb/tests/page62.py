# trial 62: PRESET CORNERS. The drum-zones patch morphs Elements between its four corners; MOSAIC corners load from the bank and glide.
import sys, http.server, threading, functools, time
from playwright.sync_api import sync_playwright
D = '/home/claude/mosaic_subtractive_fm/formula-lab'; NAME = sys.argv[1] if len(sys.argv) > 1 else 'mosaic-formula-trial-62.html'
h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=D); h.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8866), h); threading.Thread(target=srv.serve_forever, daemon=True).start()
errs = []; fails = 0
def ok(c, m):
    global fails
    print(('ok   ' if c else 'FAIL ') + m)
    if not c: fails += 1
with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    pg = br.new_page(viewport={'width': 1440, 'height': 900})
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:8866/{NAME}'); time.sleep(4); pg.mouse.click(720, 450); time.sleep(3)
    pg.evaluate("() => window.MosaicElements.bridge.load('ORB — Shamanic Drum Zones')"); time.sleep(1.5)
    pg.click('nav.tabs>button[data-page="orb"]'); time.sleep(1)
    st = pg.evaluate("() => { const o = window.__orbState().orb; return [o.on, o.pc.on, o.pc.engine, o.pc.names, o.pc.slots.map(s => s && s.position)]; }")
    ok(st[0] is False and st[1] is True and st[2] == 'e' and st[4] == [0.04, 0.45, 0.96, 0.55], f'drum zones loaded: ORB ON {st[0]}, PRESETS {st[1]}, engine {st[2]}, positions {st[4]}')
    cards = pg.evaluate("() => [...document.querySelectorAll('.orb-pc-name')].map(b => b.textContent)")
    ok(cards == ['Centre heartbeat', 'Wood body', 'Rim slap', 'Rattles on the back'], f'corner cards {cards}')
    # the point at each corner (orbit off, focus sharp): Elements takes that corner's settings
    pg.evaluate("() => window.__orbPut({ orbit: false, focus: 1 })"); time.sleep(0.3)
    for k, (x, y) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)]):
        pg.evaluate("(o) => window.__orbPut({ x: o[0], y: o[1] })", [x, y]); time.sleep(0.6)
        s = pg.evaluate("() => { const S = window.MosaicElements.S; return [S.position, S.mallet, S.back, S.on, S.mode]; }")
        want = [[0.04, 'felt', 'none'], [0.45, 'felt', 'brace'], [0.96, 'hand', 'none'], [0.55, 'felt', 'rattle']][k]
        ok(abs(s[0] - want[0]) < 0.06 and s[1] == want[1] and s[2] == want[2] and s[3] is True and s[4] == 'solo', f'  corner {k + 1}: position {s[0]:.3f}, mallet {s[1]}, back {s[2]} (on {s[3]}, {s[4]})')
    pg.evaluate("() => window.__orbPut({ x: 0.5, y: 0.5, focus: 0.5 })"); time.sleep(0.6)
    pmid = pg.evaluate('() => window.MosaicElements.S.position')
    ok(0.3 < pmid < 0.7, f'middle of the pad: a blend, position {pmid:.3f}')
    gains = pg.evaluate("() => Object.values(window.MosaicORB.gainNodes).map(n => +n.gain.value.toFixed(3))")
    ok(all(abs(g - 1) < 1e-3 for g in gains), f'engine gains untouched: {gains}')
    pg.screenshot(path='page62_drumzones.png')
    # MOSAIC corners from the bank: two presets, the layers' cutoff glides between them
    pg.evaluate("() => window.__orbPut({ pc: { on: true, engine: 'm', slots: [null, null, null, null], names: ['', '', '', ''] } })"); time.sleep(0.4)
    pg.evaluate("""() => { const sels = [...document.querySelectorAll('.orb-pc-slot select')];
      for (const [i, n] of [[0, 'Continuum Pad'], [3, 'Sandworm Sub-Brass & Glass']]) { const s = sels[i]; s.dispatchEvent(new Event('focus')); s.value = n; s.dispatchEvent(new Event('change')); } }"""); time.sleep(0.5)
    names = pg.evaluate("() => window.__orbState().orb.pc.names")
    ok(names[0] == 'Continuum Pad' and names[3] == 'Sandworm Sub-Brass & Glass', f'LOAD into corners: {names}')
    cuts = []
    for x in [0, 0.5, 1]:
        pg.evaluate("(x) => window.__orbPut({ x: x, y: x, focus: 0.5 })", x); time.sleep(0.6)
        cuts.append(pg.evaluate("() => window.__orbState().layers.A.filter.cutoff"))
    ok(cuts[0] != cuts[2] and min(cuts[0], cuts[2]) < cuts[1] < max(cuts[0], cuts[2]), f'MOSAIC layer A cutoff glides corner -> middle -> corner: {[round(c) for c in cuts]}')
    # CAPTURE and CLEAR
    pg.evaluate("() => document.querySelectorAll('.orb-pc-cap')[1].click()"); time.sleep(0.4)
    pg.evaluate("() => document.querySelectorAll('.orb-pc-clr')[0].click()"); time.sleep(0.4)
    sl = pg.evaluate("() => window.__orbState().orb.pc.slots.map(Boolean)")
    ok(sl == [False, True, False, True], f'CAPTURE corner 2, CLEAR corner 1: {sl}')
    pg.evaluate("() => window.__orbPut({ pc: Object.assign({}, window.__orbState().orb.pc, { on: false }) })"); time.sleep(0.3)
    ok(not errs, f'console errors: {errs[:5]}')
    br.close()
print('all passed' if not fails else f'{fails} FAILED')
