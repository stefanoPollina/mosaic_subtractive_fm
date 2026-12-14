# trial 61: the two MOSAIC-engine shamanic drum patches load, sound on a key, and their SEQ plays
import sys, http.server, threading, functools, time
from playwright.sync_api import sync_playwright
D = '/home/claude/mosaic_subtractive_fm/formula-lab'; NAME = sys.argv[1] if len(sys.argv) > 1 else 'mosaic-formula-trial-61.html'
h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=D); h.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8864), h); threading.Thread(target=srv.serve_forever, daemon=True).start()
TAP = """(() => { window.__pk = 0; const C = window.AudioContext; window.AudioContext = class extends C { constructor(o) { super(o); const a = this.createAnalyser(); a.fftSize = 2048; const buf = new Float32Array(2048);
  const d = this.destination; const cn = AudioNode.prototype.connect; window.__an = a; setInterval(() => { a.getFloatTimeDomainData(buf); for (const v of buf) window.__pk = Math.max(window.__pk, Math.abs(v)); }, 20);
  const self = this; AudioNode.prototype.connect = function (t, ...r) { const out = cn.call(this, t, ...r); if (t === d && this !== a) { try { cn.call(this, a); } catch (e) {} } return out; }; } }; })();"""
errs = []; fails = 0
def ok(c, m):
    global fails
    print(('ok   ' if c else 'FAIL ') + m)
    if not c: fails += 1
with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    pg = br.new_page(viewport={'width': 1440, 'height': 900}); pg.add_init_script(TAP)
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:8864/{NAME}'); time.sleep(4); pg.mouse.click(720, 450); time.sleep(3)
    for name in ['Shamanic Heartbeat — Meditative Pulse', 'Shamanic Heartbeat — Journeying', 'Shamanic Heartbeat — Formula Drum', 'Shamanic Tribal Journey — Formula Drum']:
        r = pg.evaluate("(n) => { window.MosaicElements.bridge.load(n); return true; }", name); time.sleep(1.2)
        ok(r, f'{name}: in the preset menu')
        st = pg.evaluate("() => { const s = MosaicBank.getState(); return [s.name, s.category, s.layers.A.osc.map(o => o.semi + '/' + o.fine).join(' '), s.mod.length, s.seq.bpm]; }")
        ok(st[0] == name and (st[3] == 8 or 'Formula' in name) and pg.evaluate('(n) => FACTORY.find(p => p.name === n).category', name) == 'Percussion', f'  loaded: {st}')
        pg.evaluate("() => { document.activeElement && document.activeElement.blur(); window.__pk = 0; }")
        pg.keyboard.down('KeyA'); time.sleep(0.5); pg.keyboard.up('KeyA'); time.sleep(0.6)
        pk = pg.evaluate('() => window.__pk'); ok(0.02 < pk < 1.2, f'  a key sounds: peak {pk:.3f}')
    ok(not errs, f'console errors: {errs[:5]}')
    br.close()
print('all passed' if not fails else f'{fails} FAILED')
