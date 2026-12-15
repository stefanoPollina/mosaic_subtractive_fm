# trial 63: the RHYTHM band: folded when off, a library rhythm reaches the engine as arrays, a held key plays it, CALLBACK counts, presets
import sys, http.server, threading, functools, time
from playwright.sync_api import sync_playwright
D = '/home/claude/mosaic_subtractive_fm/formula-lab'; NAME = sys.argv[1] if len(sys.argv) > 1 else 'mosaic-formula-trial-63.html'
h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=D); h.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8868), h); threading.Thread(target=srv.serve_forever, daemon=True).start()
TAP = """(() => { const N = window.AudioWorkletNode; window.__re = { peak: 0, last: null, env: [] };
  window.AudioWorkletNode = class extends N { constructor(ctx, name, o) { super(ctx, name, o);
    if (name === 'resonant-elements') { const a = ctx.createAnalyser(); a.fftSize = 1024; this.connect(a); const buf = new Float32Array(1024);
      setInterval(() => { a.getFloatTimeDomainData(buf); let p = 0; for (const v of buf) p = Math.max(p, isFinite(v) ? Math.abs(v) : 99); window.__re.peak = Math.max(window.__re.peak, p); window.__re.env.push(p); }, 10);
      const pm = this.port.postMessage.bind(this.port); this.port.postMessage = (m, t) => { if (m && m.type === 'params' && m.p) window.__re.last = m.p; return pm(m, t); }; } } }; })();"""
errs = []; fails = 0
def ok(c, m):
    global fails
    print(('ok   ' if c else 'FAIL ') + m)
    if not c: fails += 1
with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    pg = br.new_page(viewport={'width': 1280, 'height': 820}); pg.add_init_script(TAP)
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:8868/{NAME}'); time.sleep(4); pg.mouse.click(640, 410); time.sleep(3)
    pg.click('nav.tabs>button[data-page="elements"]'); time.sleep(1); pg.select_option('.re-inst select', 'framedrum'); time.sleep(0.6)
    st = pg.evaluate("() => { const r = document.querySelector('.re-rhythm'); return [getComputedStyle(r).display !== 'none', r.classList.contains('re-folded'), getComputedStyle(r.querySelector('.re-rytext')).display]; }")
    ok(st[0] and st[1] and st[2] == 'none', f'frame drum: RHYTHM band shown, folded while off {st}')
    W = "(o) => { const E = window.MosaicElements; E.bridge.write(Object.assign(JSON.parse(JSON.stringify(E.S)), o)); }"
    pg.evaluate(W, {'on': True, 'mode': 'solo', 'hold': 'none'}); time.sleep(0.3)
    pg.select_option('.re-rysel', 'Journey Pulse'); time.sleep(0.5)
    last = pg.evaluate('() => window.__re.last')
    ok(last['rhythm'] and len(last['rPos']) == 4 and last['rCycle'] == 2 and last['rZone'][0] == 0.04, f"Journey Pulse reaches the engine: rhythm {last['rhythm']}, {len(last['rPos'])} strokes over {last['rCycle']} beats")
    unf = pg.evaluate("() => getComputedStyle(document.querySelector('.re-rytext')).display !== 'none' && !document.querySelector('.re-rhythm').classList.contains('re-folded')")
    ok(unf, 'on: the band opens (text, grid, accel, timer, callback, human)')
    # a held key: the rhythm plays (several separate hits within 1.6 s)
    pg.evaluate('() => { document.activeElement && document.activeElement.blur(); window.__re.peak = 0; window.__re.env = []; }')
    pg.keyboard.down('KeyF'); time.sleep(1.6); pg.keyboard.up('KeyF'); time.sleep(0.3)
    env = pg.evaluate('() => window.__re.env'); pk = max(env) if env else 0
    rises = sum(1 for i in range(1, len(env)) if env[i] > 0.6 * pk and env[i - 1] < 0.5 * env[i])
    ok(pk > 0.02 and rises >= 3, f'a held key plays the rhythm: peak {pk:.3f}, {rises} separate hits in 1.6 s')
    # custom text with ms placement
    pg.fill('.re-rytext', 'DUM dub>20 . . | TA~ . KA* M_'); pg.press('.re-rytext', 'Enter'); time.sleep(0.6)
    last = pg.evaluate('() => window.__re.last'); S = pg.evaluate('() => [window.MosaicElements.S.rName, window.MosaicElements.S.rText]')
    ok(S[0] == 'Custom' and 20 in last['rMs'] and -25 in last['rMs'] and 1 in last['rKind'] and len(last['rPos']) == 8, f"custom rhythm: {S[0]}, ms {sorted(set(last['rMs']))}, {len(last['rPos'])} strokes")
    c0 = pg.evaluate('() => window.MosaicElements.S.rCall'); pg.click('.re-callback'); time.sleep(0.4)
    ok(pg.evaluate('() => window.__re.last.rCall') == c0 + 1, 'CALLBACK: the counter reaches the engine')
    pg.screenshot(path='page63_rhythm.png')
    lanes = pg.evaluate("() => AUTO_DESTS.filter(d => /elementsLab\\.(rHuman|rhythm)$/.test(d.path)).length"); ok(lanes == 2, f'SEQ lanes: {lanes}')
    chips = pg.evaluate("() => [...document.querySelectorAll('.re-chip')].map(b => b.textContent)")
    ok(sum(1 for c in chips if '(rhythm)' in c) == 4, f'rhythm presets: {[c for c in chips if "rhythm" in c]}')
    # the SEQ RHYTHM lane: a step writing rSel switches the rhythm
    pg.evaluate("(o) => { const E = window.MosaicElements; E.bridge.write(Object.assign(JSON.parse(JSON.stringify(E.S)), o)); }", {'rSel': 5}); time.sleep(0.5)
    S2 = pg.evaluate('() => [window.MosaicElements.S.rName, window.__re.last.rCycle, window.__re.last.rPos.length]')
    ok(S2[0] == 'Water Flow 6/8' and S2[2] == 6, f'RHYTHM lane step 5: {S2}')
    # the cross-engine patches
    pg.evaluate("() => window.MosaicElements.bridge.load('ORB — Elemental Drum')"); time.sleep(1.5)
    o = pg.evaluate("() => { const o = window.__orbState().orb; return [o.pc.on, o.pc.engine, o.pc.names, o.pc.slots.map(s => s.rName), o.orbit]; }")
    ok(o[0] and o[1] == 'e' and o[3] == ['Spirit Gallop', 'Journey Pulse', 'Earth (centre & rim)', 'Water Flow 6/8'] and o[4], f'ORB — Elemental Drum: corners {o[3]}')
    pg.evaluate("() => window.__orbPut({ orbit: false, focus: 1, x: 1, y: 0 })"); time.sleep(0.7)
    f1 = pg.evaluate('() => [window.MosaicElements.S.rName, +window.MosaicElements.S.heat.toFixed(2), window.__re.last.rName === undefined]')
    pg.evaluate("() => window.__orbPut({ x: 0, y: 1 })"); time.sleep(0.7)
    f2 = pg.evaluate('() => [window.MosaicElements.S.rName, +window.MosaicElements.S.hide.toFixed(2)]')
    ok(f1[0] == 'Journey Pulse' and f1[1] == 0.8 and f2[0] == 'Earth (centre & rim)' and f2[1] == 1, f'the point at FIRE then EARTH: {f1[:2]} -> {f2}')
    pg.evaluate("() => window.MosaicElements.bridge.load('Shamanic Journey Session')"); time.sleep(1.5)
    js = pg.evaluate("() => { const s = window.__orbState(); return [s.elementsLab.rhythm, s.elementsLab.rTimer, s.formulaLab && s.formulaLab.on, s.formulaLab && s.formulaLab.rack[0].f]; }")
    ok(js == [True, 15, True, 259], f'Shamanic Journey Session: rhythm, 15-min timer, Formula drone #259: {js}')
    pg.select_option('.re-inst select', 'naf'); time.sleep(0.5)
    ok(pg.evaluate("() => getComputedStyle(document.querySelector('.re-rhythm')).display") == 'none', 'breath instrument: no RHYTHM band')
    ok(not errs, f'console errors: {errs[:5]}')
    br.close()
print('all passed' if not fails else f'{fails} FAILED')
