import http.server, threading, functools, time, json, sys
from playwright.sync_api import sync_playwright
D = '/home/claude/mosaic_subtractive_fm/formula-lab'
h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=D); h.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), h); threading.Thread(target=srv.serve_forever, daemon=True).start()
U=f'http://127.0.0.1:{srv.server_port}/mosaic-formula-trial-56.html'
TAP = """(() => { const N = window.AudioWorkletNode; window.__re = { force: [], ons: 0 };
  window.AudioWorkletNode = class extends N { constructor(ctx, name, o) { super(ctx, name, o);
    if (name === 'resonant-elements') { const port = this.port, pm = port.postMessage.bind(port); port.postMessage = (m, t) => { if (m.type === 'params') window.__re.force.push(m.p.force); if (m.type === 'on') window.__re.ons++; return pm(m, t); }; }
    if (name === 'mosaic-voice') { window.__mv = this; } } }; })();"""
ok = lambda c: 'PASS' if c else 'FAIL'
SET = """(cfg) => { const st = MosaicBank.getState(); st.mod[0] = Object.assign({}, st.mod[0], cfg.route);
  if (cfg.el) st.elementsLab = Object.assign(JSON.parse(JSON.stringify(MosaicElements.S)), cfg.el);
  if (cfg.wt) st.wtLab = Object.assign(JSON.parse(JSON.stringify(MosaicWT.S)), cfg.wt);
  const a = MosaicBank.adapter; a.set('chorus', a.get('chorus')); }"""
def key(pg, down=True):
    (pg.keyboard.down if down else pg.keyboard.up)('KeyA')
with sync_playwright() as p:
    br = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = br.new_page(viewport={'width': 1440, 'height': 900}); errs=[]
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.add_init_script(TAP)
    pg.goto(U); time.sleep(4); pg.mouse.click(720, 450); time.sleep(3)
    menus = pg.evaluate("() => { const o = [...document.querySelectorAll('select option')].map(o => o.value); return ['elforce','elreso','wtm1','wtcut','wtlevel','ellevel'].map(v => o.includes(v)); }")
    print(ok(all(menus)), 'matrix menus list the new entries', menus)
    # 1. LFO 1 -> Elements FORCE, Elements SOLO (ghost voices)
    pg.evaluate(SET, {'route': {'src': 'lfo1', 'dest': 'elforce', 'amount': 0.8}, 'el': {'on': True, 'mode': 'solo', 'force': 0.4}})
    time.sleep(1); pg.evaluate("() => { document.activeElement && document.activeElement.blur(); window.__re.force = []; }")
    key(pg); time.sleep(2.5)
    f = pg.evaluate('() => window.__re.force'); d = sorted(set(round(x, 2) for x in f if x is not None))
    print(ok(len(d) > 5), f'Elements SOLO, LFO 1 -> FORCE: the engine got FORCE {len(f)} times, {len(d)} distinct values {d[:3]}..{d[-3:]}', 'ons', pg.evaluate('() => window.__re.ons'))
    knob = pg.evaluate("() => MosaicElements.S.force"); print(ok(abs(knob - 0.4) < 1e-9), 'the FORCE knob stays at', knob)
    key(pg, False); time.sleep(0.3)
    # removing the route: back to the knob
    pg.evaluate(SET, {'route': {'src': 'off', 'dest': 'elforce', 'amount': 0}}); time.sleep(0.6)
    last = pg.evaluate('() => window.__re.force.slice(-1)[0]'); print(ok(abs(last - 0.4) < 1e-6), 'route removed: FORCE back to', last)
    # 2. LFO 1 -> WT CUTOFF and WT MOVEMENT, TABLE ONLY
    pg.evaluate(SET, {'route': {'src': 'lfo1', 'dest': 'wtcut', 'amount': 0.5}, 'el': {'on': False}, 'wt': {'on': True, 'mode': 'replace', 'cutoff': 1000}})
    time.sleep(1); key(pg); vals = []
    for k in range(12): time.sleep(0.15); vals.append(pg.evaluate("() => MosaicBank.getState().wtLab.cutoff"))
    key(pg, False)
    d = sorted(set(round(v) for v in vals)); print(ok(len(d) > 4 and min(d) < 1000 < max(d)), 'TABLE ONLY, LFO 1 -> WT CUTOFF moves it around 1000 Hz:', d)
    pg.evaluate(SET, {'route': {'src': 'off', 'dest': 'wtcut', 'amount': 0}}); time.sleep(0.8)
    print(ok(abs(pg.evaluate("() => MosaicBank.getState().wtLab.cutoff") - 1000) < 1e-6), 'route removed: WT CUTOFF back to', pg.evaluate("() => MosaicBank.getState().wtLab.cutoff"))
    pg.evaluate(SET, {'route': {'src': 'lfo1', 'dest': 'wtm1', 'amount': 0.4}, 'wt': {'on': True, 'mode': 'replace', 'M1': 0.5}})
    time.sleep(1); key(pg); vals = []
    for k in range(10): time.sleep(0.15); vals.append(pg.evaluate("() => MosaicWT.S.M1"))
    key(pg, False); d = sorted(set(round(v, 2) for v in vals)); print(ok(len(d) > 3), 'LFO 1 -> WT MOVEMENT reaches the wavetable engine:', d)
    pg.evaluate(SET, {'route': {'src': 'off', 'dest': 'wtm1', 'amount': 0}, 'wt': {'on': False}}); time.sleep(0.5)
    # 3. Elements LEVEL as a source -> filter cutoff (BLEND): the worklet sees it
    pg.evaluate(SET, {'route': {'src': 'ellevel', 'dest': 'cutoff', 'amount': 0.5}, 'el': {'on': True, 'mode': 'blend'}})
    pg.evaluate("() => { window.__lv = []; const n = window.__mv; const pm = n.port.postMessage.bind(n.port); n.port.postMessage = (m, t) => { if (m && m.type === 'xisrc') window.__lv.push(m.el); return pm(m, t); }; }")
    time.sleep(0.5); key(pg); time.sleep(1.2); key(pg, False); time.sleep(1)
    lv = pg.evaluate('() => window.__lv'); print(ok(lv and max(lv) > 0.02), f'EL LEVEL follows Elements: {len(lv)} updates, peak {max(lv) if lv else 0:.3f}, last {lv[-1] if lv else 0:.3f}')
    print(ok(not errs), 'page errors:', errs); br.close()
