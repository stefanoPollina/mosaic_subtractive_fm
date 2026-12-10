import sys, json, http.server, threading, functools, time
from playwright.sync_api import sync_playwright
D = '/home/claude/mosaic_subtractive_fm/formula-lab'; NAME = sys.argv[1] if len(sys.argv) > 1 else 'mosaic-formula-trial-57.html'
h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=D); h.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8857), h); threading.Thread(target=srv.serve_forever, daemon=True).start()
TAP = """(() => { const N = window.AudioWorkletNode; window.__re = { peak: 0, mosaicOn: 0 };
  window.AudioWorkletNode = class extends N { constructor(ctx, name, o) { super(ctx, name, o);
    if (name === 'resonant-elements') { const a = ctx.createAnalyser(); a.fftSize = 2048; this.connect(a); const buf = new Float32Array(2048);
      setInterval(() => { a.getFloatTimeDomainData(buf); for (const v of buf) window.__re.peak = Math.max(window.__re.peak, isFinite(v) ? Math.abs(v) : 99); }, 20); }
    else { const pm = this.port.postMessage.bind(this.port); this.port.postMessage = (m, t) => { if (m && m.type === 'on') window.__re.mosaicOn++; return pm(m, t); }; } } }; })();"""
errs = []; fails = 0
def ok(c, m):
    global fails
    print(('ok   ' if c else 'FAIL ') + m)
    if not c: fails += 1
with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    pg = br.new_page(viewport={'width': 1440, 'height': 900}); pg.add_init_script(TAP)
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:8857/{NAME}'); time.sleep(4)
    pg.mouse.click(720, 450); time.sleep(3)
    pg.click('nav.tabs>button[data-page="elements"]'); time.sleep(1)
    opts = pg.evaluate("() => [...document.querySelectorAll('.re-inst select option')].map(o => o.value)")
    ok(opts[-5:] == ['naf', 'fujara', 'shakuhachi', 'didgeridoo', 'conch'], f'instrument menu: {opts}')
    lane = pg.evaluate("() => { const g = AUTO_DESTS.find(d => d.path === 'elementsLab.gesture'); return [g && g.max, AUTO_DESTS.filter(d => /elementsLab\\.(air|overblow|vibrato|vowel|growl)$/.test(d.path)).length]; }")
    ok(lane == [10, 5], f'SEQ: GESTURE lane max {lane[0]}, breath lanes {lane[1]}')
    for inst in ['naf', 'fujara', 'shakuhachi', 'didgeridoo', 'conch']:
        pg.select_option('.re-inst select', inst); time.sleep(0.6)
        vis = pg.evaluate("() => ({ breath: getComputedStyle(document.querySelector('.re-breath')).display !== 'none', mallet: document.querySelectorAll('.re-excite .re-row')[1].style.display, S: window.MosaicElements.S.excite })")
        ok(vis['breath'] and vis['mallet'] == 'none', f'{inst}: BREATH panel shown, MALLET hidden, gesture {vis["S"]}')
        chips = pg.evaluate("() => [...document.querySelectorAll('.re-chip')].map(b => b.textContent)")
        ok(2 <= len(chips) <= (6 if inst == 'didgeridoo' else 3), f'{inst}: preset chips {chips}')
        for i, c in enumerate(chips):
            pg.evaluate("(i) => document.querySelectorAll('.re-chip')[i].click()", i); time.sleep(1.0)
            st = pg.evaluate("() => ({ ex: window.MosaicElements.S.excite, on: window.MosaicElements.S.on, inst: window.MosaicElements.S.inst, space: window.MosaicElements.S.space, wet: (JSON.parse(localStorage.getItem('continuum-mosaic-last-state-v2') || '{}').fx || {}).reverbWet, sp: window.MosaicElements.SPACES[window.MosaicElements.S.space].fx.reverbWet })")
            pg.evaluate('() => window.__re.peak = 0'); base = pg.evaluate('() => window.__re.mosaicOn')
            pg.keyboard.down('KeyF'); time.sleep(1.6); pg.keyboard.up('KeyF'); time.sleep(0.4)
            pk = pg.evaluate('() => window.__re.peak'); mo = pg.evaluate('() => window.__re.mosaicOn') - base
            ok(st['ex'] in ('blow', 'swell', 'sigh', 'pulse', 'cascade') and st['on'] and st['inst'] == inst and st['wet'] == st['sp'] and 0.02 < pk < 1.01 and mo == 0, f'  {c:22s} {st["ex"]:8s} space {st["space"]:10s} peak {pk:.3f} (Mosaic notes {mo})')
        pg.screenshot(path=f'page57_{inst}.png')
    # back to a struck instrument: struck gestures and MALLET return, BREATH hides, and it still sounds
    pg.select_option('.re-inst select', 'bowl'); time.sleep(0.6)
    vis = pg.evaluate("() => getComputedStyle(document.querySelector('.re-breath')).display")
    pg.evaluate('() => window.__re.peak = 0'); pg.keyboard.press('KeyF'); time.sleep(1.2)
    ok(vis == 'none' and pg.evaluate('() => window.__re.peak') > 0.02, f'bowl again: BREATH hidden ({vis}), sounds')
    # the GESTURE lane value 10 (CASCADE) reaches the engine through the state
    pg.select_option('.re-inst select', 'fujara'); time.sleep(0.5)
    pg.evaluate("() => { const E = window.MosaicElements; E.bridge.write(Object.assign(JSON.parse(JSON.stringify(E.S)), { gesture: 10 })); }"); time.sleep(0.3)
    ok(pg.evaluate('() => window.MosaicElements.S.excite') == 'cascade', 'GESTURE lane 10 = CASCADE')
    # other pages still open without errors
    for pid in ['synth', 'fx', 'seq', 'mod']:
        b = pg.query_selector(f'nav.tabs>button[data-page="{pid}"]')
        if b: b.click(); time.sleep(0.4)
    ok(not errs, f'console errors: {errs[:5]}')
    br.close()
print('all passed' if not fails else f'{fails} FAILED')
