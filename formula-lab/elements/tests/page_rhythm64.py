# trial 64: the RHYTHM page, the STEP SEQUENCER and micro ghosts, ENHANCE strips per instrument, no scrolling SETUP
import sys, http.server, threading, functools, time
from playwright.sync_api import sync_playwright
D = '/home/claude/mosaic_subtractive_fm/formula-lab'; NAME = sys.argv[1] if len(sys.argv) > 1 else 'mosaic-formula-trial-64.html'
h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=D); h.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8871), h); threading.Thread(target=srv.serve_forever, daemon=True).start()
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
    pg.goto(f'http://127.0.0.1:8871/{NAME}'); time.sleep(4); pg.mouse.click(640, 410); time.sleep(3)
    pg.click('nav.tabs>button[data-page="elements"]'); time.sleep(1)
    W = "(o) => { const E = window.MosaicElements; E.bridge.write(Object.assign(JSON.parse(JSON.stringify(E.S)), o)); }"
    view = lambda k: pg.evaluate("(k) => [...document.querySelectorAll('.re-views button')].find((b) => b.dataset.v === k || b.textContent.trim() === k).click()", k)
    view('SETUP'); time.sleep(0.4)
    # SETUP fits: no part of the page below the window (each family)
    over = {}
    for inst in ('framedrum', 'naf', 'didgeridoo', 'bowl', 'oceandrum'):
        pg.select_option('.re-inst select', inst); time.sleep(0.6)
        over[inst] = pg.evaluate("() => { const se = document.scrollingElement; let m = se.scrollHeight - se.clientHeight; document.querySelectorAll('*').forEach((e) => { const cs = getComputedStyle(e); if (/(auto|scroll)/.test(cs.overflowY) && e.scrollHeight > e.clientHeight + 2 && e.offsetParent) m = Math.max(m, e.scrollHeight - e.clientHeight); }); return m; }")
    ok(all(v <= 2 for v in over.values()), f'SETUP does not scroll (px over the window): {over}')
    ok(pg.evaluate("() => !document.querySelector('.re-rhythm').closest('.re-v-rhythm') ? false : true"), 'RHYTHM band lives on the RHYTHM page')
    ok(pg.evaluate("() => !!document.querySelector('.re-mouth').closest('.re-v-rhythm')"), 'PHRASE lives on the RHYTHM page')
    pg.select_option('.re-inst select', 'framedrum'); time.sleep(0.5)
    pg.evaluate(W, {'on': True, 'mode': 'solo', 'hold': 'none'}); time.sleep(0.3)
    view('RHYTHM'); time.sleep(0.5)
    vis = pg.evaluate("() => ['.re-rhythm', '.re-ryseq', '.re-mouth'].map((s) => !!document.querySelector(s).offsetParent)")
    ok(vis == [True, True, False], f'RHYTHM page on the drum: band, sequencer, no PHRASE {vis}')
    pg.select_option('.re-rysel', 'Heartbeat'); time.sleep(0.6)
    cells = pg.evaluate("() => [...document.querySelectorAll('.re-sqcell')].map((b) => b.textContent)")
    ok(cells == ['DUM', 'dub', '·', '·'], f'Heartbeat as steps: {cells}')
    pg.click('.re-sqcell >> nth=2'); time.sleep(0.5)
    t = pg.evaluate('() => window.MosaicElements.S.rText')
    ok(t == 'DUM dub>20 DUM .', f'a cell click: {t!r}')
    # the lane: a click in an empty place adds a fingertip ghost there
    box = pg.evaluate("() => { const r = document.querySelector('.re-sqlane canvas').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
    pg.mouse.click(box[0] + box[2] * 0.6, box[1] + box[3] * 0.75); time.sleep(0.6)
    t = pg.evaluate('() => window.MosaicElements.S.rText'); last = pg.evaluate('() => window.__re.last')
    ok('+(ti)>' in t and 2 in last['rKind'], f'lane click adds a ghost: {t!r}, kinds {last["rKind"]}')
    ms0 = int(t.split('+(ti)>')[1].split('@')[0])
    gx = box[0] + box[2] * 0.6
    pg.mouse.move(gx, box[1] + box[3] * 0.75); pg.mouse.down(); pg.mouse.move(gx + 12, box[1] + box[3] * 0.4, steps=5); pg.mouse.up(); time.sleep(0.6)
    t2 = pg.evaluate('() => window.MosaicElements.S.rText'); ms1 = int(t2.split('+(ti)>')[1].split('@')[0]); lv1 = int(t2.split('@')[-1].split()[0])
    ok(ms1 > ms0 and lv1 > 50, f'drag: later and louder: {ms0} -> {ms1} ms, {lv1} %  ({t2!r})')
    pg.mouse.dblclick(gx + 12, box[1] + box[3] * 0.4); time.sleep(0.6)
    t3 = pg.evaluate('() => window.MosaicElements.S.rText')
    ok('+' not in t3, f'double-click removes it: {t3!r}')
    # the verbal system: text with micro ghosts
    pg.fill('.re-rytext', 'DUM+(ta)>40@20+(ti)>90@12 . (ka)@15 . | dub>20 . (tek)@10 .'); pg.press('.re-rytext', 'Enter'); time.sleep(0.6)
    last = pg.evaluate('() => window.__re.last'); gd = pg.evaluate("() => [...document.querySelectorAll('.re-sqcell')].map((b) => b.dataset.gh || '')")
    ok(last['rMs'][:3] == [0, 40, 90] and last['rKind'][:3] == [0, 2, 2] and abs(last['rVel'][2] - 0.12) < 1e-9 and gd[0] == '2', f'typed micro ghosts reach the engine and the grid: ms {last["rMs"][:3]}, kinds {last["rKind"][:3]}, ghosts on step 1: {gd[0]}')
    pg.evaluate(W, {'rGhost': 0.6, 'rGhLvl': 0.3, 'rGhFeel': 8}); time.sleep(0.4)
    last = pg.evaluate('() => window.__re.last')
    ok(last['rGhost'] == 0.6 and last['rGhFeel'] == 8 and last['rGhDiv'] == 4, 'GHOST dials reach the engine')
    pg.evaluate('() => { document.activeElement && document.activeElement.blur(); window.__re.peak = 0; window.__re.env = []; }')
    pg.keyboard.down('KeyF'); time.sleep(1.6); pg.keyboard.up('KeyF'); time.sleep(0.3)
    env = pg.evaluate('() => window.__re.env'); pk = max(env) if env else 0
    ok(pk > 0.02, f'a held key plays the rhythm with its ghosts: peak {pk:.3f}')
    pg.screenshot(path='page64_rhythm.png')
    # ENHANCE strips: each instrument keeps its own
    view('SETUP'); time.sleep(0.3)
    pg.evaluate(W, {'skin': 0.9, 'low': 'kick'}); time.sleep(0.3)
    pg.select_option('.re-inst select', 'naf'); time.sleep(0.6)
    a = pg.evaluate('() => [window.MosaicElements.S.skin, window.MosaicElements.S.low]')
    pg.evaluate(W, {'warmth': 0.7}); time.sleep(0.3)
    pg.select_option('.re-inst select', 'framedrum'); time.sleep(0.6)
    b = pg.evaluate('() => [window.MosaicElements.S.skin, window.MosaicElements.S.low, window.MosaicElements.S.warmth]')
    pg.select_option('.re-inst select', 'naf'); time.sleep(0.6)
    c = pg.evaluate('() => [window.MosaicElements.S.warmth, window.MosaicElements.S.skin]')
    ok(a == [0.5, 'off'] and b == [0.9, 'kick', 0] and c == [0.7, 0.5], f'ENHANCE strips: naf starts flat {a}, the drum gets its own back {b}, the naf keeps its warmth {c}')
    view('RHYTHM'); time.sleep(0.4)
    vis = pg.evaluate("() => ['.re-rhythm', '.re-ryseq', '.re-mouth'].map((s) => !!document.querySelector(s).offsetParent)")
    ok(vis == [False, False, True], f'RHYTHM page on the naf: PHRASE only {vis}')
    pg.screenshot(path='page64_phrase.png')
    ok(not errs, f'console errors: {errs[:3]}')
    br.close()
print('all passed' if not fails else f'{fails} FAILED')
