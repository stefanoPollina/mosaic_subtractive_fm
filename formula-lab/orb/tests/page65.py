# trial 65: the Wavetable INIT state and the ORB rollout presets (each loads, sets its engines, sounds; corners morph)
import sys, http.server, threading, functools, time
from playwright.sync_api import sync_playwright
D = '/home/claude/mosaic_subtractive_fm/formula-lab'; NAME = sys.argv[1] if len(sys.argv) > 1 else 'mosaic-formula-trial-65.html'
h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=D); h.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8873), h); threading.Thread(target=srv.serve_forever, daemon=True).start()
TAP = """(() => { window.__pk = 0; const c0 = AudioNode.prototype.connect;
  AudioNode.prototype.connect = function (d, ...r) { const out = c0.call(this, d, ...r);
    if (d && d === this.context.destination && !this.__tapped) { this.__tapped = 1; const a = this.context.createAnalyser(); a.fftSize = 2048; c0.call(this, a); const b = new Float32Array(2048);
      setInterval(() => { a.getFloatTimeDomainData(b); for (const v of b) if (isFinite(v)) window.__pk = Math.max(window.__pk, Math.abs(v)); }, 20); }
    return out; }; })();"""
errs = []; fails = 0
def ok(c, m):
    global fails
    print(('ok   ' if c else 'FAIL ') + m)
    if not c: fails += 1
with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    pg = br.new_page(viewport={'width': 1280, 'height': 820}); pg.add_init_script(TAP)
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:8873/{NAME}'); time.sleep(4); pg.mouse.click(640, 410); time.sleep(3)
    # ---- WT: a fresh page opens on the init, not MonsterX
    pg.evaluate("() => { const b = [...document.querySelectorAll('nav.tabs>button')].find((x) => /WAVE/.test(x.textContent)); b && b.click(); }"); time.sleep(1)
    v = pg.evaluate("() => [document.getElementById('wt-table').value, !!document.getElementById('wt-init'), window.__WT_STARTERS_STATES[0].name, window.__WT_STARTERS_STATES[0].wtLab.table]")
    ok(v == ['WT02', True, 'WT Init', 'WT02'], f'WT opens on the init (AnalogSaw), INIT button, WT Init first starter: {v}')
    pg.evaluate("() => { const t = document.getElementById('wt-table'); t.value = 'WT17'; t.dispatchEvent(new Event('change', { bubbles: true })); }"); time.sleep(0.6)
    pre = pg.evaluate('() => (window.MosaicBank.getState().wtLab || {}).table')
    pg.click('#wt-init'); time.sleep(0.6)
    st = pg.evaluate("() => { const s = window.MosaicBank.getState().wtLab || {}; return [document.getElementById('wt-table').value, s.table, s.cutoff, s.M1, s.M2]; }")
    ok(pre == 'WT17' and st[0] == 'WT02' and st[1] == 'WT02' and st[2] == 16000 and st[3] == 0 and st[4] == 0, f'INIT after MonsterX ({pre}): {st}')
    v = pg.evaluate("() => [...document.querySelectorAll('#wt-table option')].some((o) => o.value === 'WT17')")
    ok(v, 'MonsterX is still in the TABLE BANK')
    # ---- ORB presets
    load = lambda n: pg.evaluate("(n) => window.MosaicElements.bridge.load(n)", n)
    def sound(sec=1.6, key='KeyF'):
        pg.evaluate('() => { document.activeElement && document.activeElement.blur(); window.__pk = 0; }')
        pg.keyboard.down(key); time.sleep(sec); pg.keyboard.up(key); time.sleep(0.4); return pg.evaluate('() => window.__pk')
    for name, chk in [('ORB — Four Winds', "s.orb.on && s.orb.orbit && s.wtLab.table === 'WT90' && s.formulaLab.rack[0].f === 259 && s.elementsLab.inst === 'bowl'"),
                      ('ORB — Lorenz Weather', "s.orb.on && s.orb.shape === 15 && s.wtLab.table === 'WT88' && s.elementsLab.inst === 'chimes'"),
                      ('ORB — Sunflower Steps', "s.orb.on && s.orb.shape === 7 && s.orb.motion === 1 && s.seq.steps.filter((x) => x.on).length === 7 && s.elementsLab.inst === 'kalimba'"),
                      ('ORB — Mosaic Four Moods', "s.orb.pc && s.orb.pc.on && s.orb.pc.engine === 'm' && s.orb.pc.slots.length === 4"),
                      ('ORB — Table Travels', "s.orb.pc && s.orb.pc.on && s.orb.pc.engine === 'w' && s.wtLab.on && ['WT02', 'WT33', 'WT88', 'WT69'].includes(s.wtLab.table)")]:
        load(name); time.sleep(1.5)
        good = pg.evaluate("() => { const s = window.MosaicBank.getState(); return !!(" + chk + "); }")
        pk = sound()
        ok(good and pk > 0.1, f'{name}: loads its engines ({good}), sounds (peak {pk:.3f})')
    # the corners morph: Four Moods (Mosaic) and Table Travels (WT)
    load('ORB — Mosaic Four Moods'); time.sleep(1.2)
    pg.evaluate("() => window.__orbPut({ orbit: false, focus: 1, x: 1, y: 0 })"); time.sleep(0.8); a = pg.evaluate('() => window.MosaicBank.getState().layers.A.filter.cutoff')
    pg.evaluate("() => window.__orbPut({ x: 1, y: 1 })"); time.sleep(0.8); b = pg.evaluate('() => window.MosaicBank.getState().layers.A.filter.cutoff')
    ok(round(a) == 7000 and round(b) == 700, f'Four Moods: BRIGHT corner cutoff {a}, DARK corner {b}')
    load('ORB — Table Travels'); time.sleep(1.2)
    pg.evaluate("() => window.__orbPut({ orbit: false, focus: 1, x: 0, y: 1 })"); time.sleep(0.8)
    t = pg.evaluate('() => window.MosaicBank.getState().wtLab.table'); pk = sound()
    ok(t == 'WT88' and pk > 0.1, f'Table Travels at OVERTONE: table {t}, sounds {pk:.3f}')
    load('ORB — Shamanic Drum Zones'); time.sleep(1.2)
    n = pg.evaluate('() => window.MosaicBank.getState().seq.steps.filter((x) => x.on).map((x) => x.note)')
    ok(n == [40, 40, 40, 40, 40], f'Drum Zones heartbeat now in the SEQ: {n}')
    ok(not errs, f'console errors: {errs[:3]}')
    br.close()
print('all passed' if not fails else f'{fails} FAILED')
