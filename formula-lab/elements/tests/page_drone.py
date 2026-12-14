# trial 61: the drone flutes: in the menu, DRONE controls, presets, a key sounds the melody with its drones (Elements node voices)
import sys, http.server, threading, functools, time
from playwright.sync_api import sync_playwright
D = '/home/claude/mosaic_subtractive_fm/formula-lab'; NAME = sys.argv[1] if len(sys.argv) > 1 else 'mosaic-formula-trial-61.html'
h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=D); h.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8865), h); threading.Thread(target=srv.serve_forever, daemon=True).start()
TAP = """(() => { const N = window.AudioWorkletNode; window.__re = { peak: 0, last: null };
  window.AudioWorkletNode = class extends N { constructor(ctx, name, o) { super(ctx, name, o);
    if (name === 'resonant-elements') { const a = ctx.createAnalyser(); a.fftSize = 2048; this.connect(a); const buf = new Float32Array(2048);
      setInterval(() => { a.getFloatTimeDomainData(buf); for (const v of buf) window.__re.peak = Math.max(window.__re.peak, isFinite(v) ? Math.abs(v) : 99); }, 20);
      const pm = this.port.postMessage.bind(this.port); this.port.postMessage = (m, t) => { if (m && m.type === 'params' && m.p) window.__re.last = m.p; return pm(m, t); }; } } }; })();"""
errs = []; fails = 0
def ok(c, m):
    global fails
    print(('ok   ' if c else 'FAIL ') + m)
    if not c: fails += 1
with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    pg = br.new_page(viewport={'width': 1440, 'height': 900}); pg.add_init_script(TAP)
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:8865/{NAME}'); time.sleep(4); pg.mouse.click(720, 450); time.sleep(3)
    pg.click('nav.tabs>button[data-page="elements"]'); time.sleep(1)
    opts = pg.evaluate("() => [...document.querySelectorAll('.re-inst select option')].map(o => o.value)")
    ok(opts[-2:] == ['droneflute', 'tripleflute'] and not any('~' in o for o in opts), f'menu ends {opts[-3:]} (drone pipes hidden)')
    for inst, n in [('droneflute', 1), ('tripleflute', 2)]:
        pg.select_option('.re-inst select', inst); time.sleep(0.6)
        vis = pg.evaluate("() => { const b = document.querySelector('.re-breath'); const t = b.textContent; return [getComputedStyle(b).display !== 'none', t.includes('DRONE 1'), [...b.querySelectorAll('.re-row')].filter(r => /DRONE 2/.test(r.textContent))[0].style.display !== 'none'] }")
        ok(vis[0] and vis[1] and vis[2] == (n == 2), f'{inst}: BREATH panel with DRONE 1' + (' and DRONE 2' if n == 2 else ' (no DRONE 2)'))
        chips = pg.evaluate("() => [...document.querySelectorAll('.re-chip')].map(b => b.textContent)")
        ok(len(chips) == 2, f'  presets: {chips}')
        pg.evaluate("(i) => document.querySelectorAll('.re-chip')[i].click()", 0); time.sleep(1.0)
        last = pg.evaluate('() => window.__re.last'); ok(last['inst'] == inst and last['drone1'] in ('tonic', 'oct'), f"  engine: {last['inst']} drone1 {last['drone1']} drone2 {last.get('drone2')} lvl {last['droneLvl']}")
        pg.evaluate('() => { document.activeElement && document.activeElement.blur(); window.__re.peak = 0; }'); pg.keyboard.down('KeyF'); time.sleep(1.5); pg.keyboard.up('KeyF'); time.sleep(0.4)
        pk = pg.evaluate('() => window.__re.peak'); ok(0.02 < pk < 1.01, f'  a key sounds the melody and its drones: peak {pk:.3f}')
    pg.screenshot(path='page61_drone.png')
    ok(not errs, f'console errors: {errs[:5]}')
    br.close()
print('all passed' if not fails else f'{fails} FAILED')
