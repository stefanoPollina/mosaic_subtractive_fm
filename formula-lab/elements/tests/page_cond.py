# trial 61: the CONDITIONS panel (HEAT, DAMP, HIDE) on skin drums; BODY's DAMP reads MUTE; the values reach the engine; SEQ lanes
import sys, json, http.server, threading, functools, time
from playwright.sync_api import sync_playwright
D = '/home/claude/mosaic_subtractive_fm/formula-lab'; NAME = sys.argv[1] if len(sys.argv) > 1 else 'mosaic-formula-trial-61.html'
h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=D); h.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8861), h); threading.Thread(target=srv.serve_forever, daemon=True).start()
TAP = """(() => { const N = window.AudioWorkletNode; window.__re = { peak: 0, last: null };
  window.AudioWorkletNode = class extends N { constructor(ctx, name, o) { super(ctx, name, o);
    if (name === 'resonant-elements') { const a = ctx.createAnalyser(); a.fftSize = 2048; this.connect(a); const buf = new Float32Array(2048);
      setInterval(() => { a.getFloatTimeDomainData(buf); for (const v of buf) window.__re.peak = Math.max(window.__re.peak, isFinite(v) ? Math.abs(v) : 99); }, 20);
      const pm = this.port.postMessage.bind(this.port); this.port.postMessage = (m, t) => { if (m && m.type === 'params' && m.p) { window.__re.last = m.p; (window.__re.heats = window.__re.heats || []).push(m.p.heat); } return pm(m, t); }; } } }; })();"""
errs = []; fails = 0
def ok(c, m):
    global fails
    print(('ok   ' if c else 'FAIL ') + m)
    if not c: fails += 1
with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    pg = br.new_page(viewport={'width': 1440, 'height': 900}); pg.add_init_script(TAP)
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:8861/{NAME}'); time.sleep(4)
    pg.mouse.click(720, 450); time.sleep(3)
    pg.click('nav.tabs>button[data-page="elements"]'); time.sleep(1)
    pg.select_option('.re-inst select', 'framedrum'); time.sleep(0.6)
    vis = pg.evaluate("() => { const c = document.querySelector('.re-cond'); return { shown: !!c && getComputedStyle(c).display !== 'none', text: c ? c.textContent : '', body: document.querySelector('.re-body').textContent }; }")
    ok(vis['shown'] and all(w in vis['text'] for w in ['CONDITIONS', 'HEAT', 'DAMP', 'HIDE', 'MILD', 'NORMAL', 'CALF']), f"frame drum: CONDITIONS shown: {vis['text'][:90]!r}")
    ok('MUTE' in vis['body'] and 'DAMP' not in vis['body'], 'BODY: DAMP reads MUTE')
    st = pg.evaluate("() => { const S = window.MosaicElements.S; return [S.heat, S.wet, S.hide]; }")
    ok(st == [0.5, 0.5, 0.4], f'defaults heat/wet/hide {st}')
    chips = pg.evaluate("() => [...document.querySelectorAll('.re-chip')].map(b => b.textContent)")
    ok('Meditative Pulse' in chips and 'Journeying' in chips, f'frame drum presets: {chips}')
    i = chips.index('Journeying'); pg.evaluate("(i) => document.querySelectorAll('.re-chip')[i].click()", i); time.sleep(1.0)
    st = pg.evaluate("() => { const S = window.MosaicElements.S; return [S.hide, S.back, S.hold, S.rate, S.space, S.on]; }")
    ok(st == [0, 'rattle', 'roll', 0.2, 'sweat', True], f'Journeying loads: {st}')
    pg.evaluate('() => { document.activeElement && document.activeElement.blur(); window.__re.peak = 0; }'); pg.keyboard.down('KeyF'); time.sleep(1.5); pg.keyboard.up('KeyF'); time.sleep(0.3)
    ok(pg.evaluate('() => window.__re.peak') > 0.02, 'Journeying: hold a key, it rolls and sounds')
    # a hot, damp, buffalo-hide drum: reaches the engine, and it still sounds
    pg.evaluate("() => { const E = window.MosaicElements; E.bridge.write(Object.assign(JSON.parse(JSON.stringify(E.S)), { on: true, mode: 'solo', heat: 0.9, wet: 0.8, hide: 1 })); }"); time.sleep(0.4)
    txt = pg.evaluate("() => document.querySelector('.re-cond').textContent")
    ok(all(w in txt for w in ['HOT', 'WET', 'BUFFALO']), f'read-outs follow: {txt!r}')
    last = pg.evaluate('() => window.__re.last')
    ok(last is not None and abs(last['heat'] - 0.9) < 1e-9 and abs(last['wet'] - 0.8) < 1e-9 and last['hide'] == 1, f'engine gets heat/wet/hide: {last and [last["heat"], last["wet"], last["hide"]]}')
    pg.evaluate('() => window.__re.peak = 0'); pg.keyboard.press('KeyF'); time.sleep(1.2)
    pk = pg.evaluate('() => window.__re.peak'); ok(0.02 < pk < 1.01, f'it sounds: peak {pk:.3f}')
    pg.screenshot(path='page61_conditions.png')
    lanes = pg.evaluate("() => AUTO_DESTS.filter(d => /elementsLab\\.(heat|wet|hide|damp)$/.test(d.path)).map(d => d.label)")
    ok(sorted(lanes) == sorted(['ELEMENTS HEAT', 'ELEMENTS DAMP', 'ELEMENTS HIDE', 'ELEMENTS MUTE']), f'SEQ lanes {lanes}')
    # an old patch (no CONDITIONS keys) loads as the drum as voiced
    pg.evaluate("() => { const E = window.MosaicElements, s = JSON.parse(JSON.stringify(E.S)); delete s.heat; delete s.wet; delete s.hide; E.bridge.write(s); }"); time.sleep(0.3)
    st = pg.evaluate("() => { const S = window.MosaicElements.S; return [S.heat, S.wet, S.hide]; }")
    ok(st == [0.5, 0.5, 0.4], f'old patch: defaults {st}')
    # FUR and BACK reach the engine
    pg.evaluate("() => { const E = window.MosaicElements; E.bridge.write(Object.assign(JSON.parse(JSON.stringify(E.S)), { fur: true, back: 'rattle' })); }"); time.sleep(0.4)
    last = pg.evaluate('() => window.__re.last'); txt = pg.evaluate("() => document.querySelector('.re-cond').textContent")
    ok(last['fur'] is True and last['back'] == 'rattle' and all(w in txt for w in ['FUR', 'BACK', 'OPEN', 'BRACE', 'LACING', 'RATTLES']), f"FUR / BACK: {last['fur']} {last['back']}")
    # the MOD matrix: HEAT / DAMP / HIDE destinations, Elements Mute, and an offset reaching the engine
    d = pg.evaluate("() => DESTS.filter(x => /^el(heat|wet|hide|damp)$/.test(x[0])).map(x => x[1])")
    ok(sorted(d) == sorted(['Elements Mute', 'Elements Heat', 'Elements Damp', 'Elements Hide']), f'matrix destinations {d}')
    SET = """(cfg) => { const st = MosaicBank.getState(); st.mod[0] = Object.assign({}, st.mod[0], cfg); const a = MosaicBank.adapter; a.set('chorus', a.get('chorus')); }"""
    pg.evaluate(SET, {'src': 'lfo1', 'dest': 'elheat', 'amount': 0.8}); time.sleep(1)
    pg.evaluate("() => { document.activeElement && document.activeElement.blur(); window.__re.heats = []; }")
    pg.keyboard.down('KeyF'); time.sleep(2.5); pg.keyboard.up('KeyF')
    hs = pg.evaluate('() => window.__re.heats'); dd = sorted(set(round(x, 2) for x in hs if x is not None))
    knob = pg.evaluate('() => MosaicElements.S.heat')
    ok(len(dd) > 5 and abs(knob - 0.5) < 1e-9, f'LFO 1 -> Elements Heat: {len(hs)} updates, {len(dd)} distinct ({dd[:2]}..{dd[-2:]}); the knob stays at {knob}')
    pg.evaluate(SET, {'src': 'off', 'dest': 'elheat', 'amount': 0}); time.sleep(1.2)
    ok(abs(pg.evaluate('() => window.__re.last.heat') - 0.5) < 1e-9, 'route removed: back to the knob')
    # ENHANCE: shown, reaches the engine, sounds; its SEQ lanes
    txt = pg.evaluate("() => { const e = document.querySelector('.re-tone'); return e && getComputedStyle(e).display !== 'none' ? e.textContent : ''; }")
    ok(all(w in txt for w in ['ENHANCE', '808', 'KICK', 'SUB', 'BASS', 'SKIN', 'PRESENCE', 'WARMTH', 'TAIL', 'FLAT', 'CLEAN']), 'TONE · ENHANCE panel shown, flat by default')
    pg.evaluate("() => { const E = window.MosaicElements; E.bridge.write(Object.assign(JSON.parse(JSON.stringify(E.S)), { low: '808', lowAmt: 0.8, skin: 0.7, presence: 0.4, warmth: 0.3, tail: 0.7 })); }"); time.sleep(0.4)
    last = pg.evaluate('() => window.__re.last')
    ok([last['low'], last['lowAmt'], last['skin'], last['presence'], last['warmth'], last['tail']] == ['808', 0.8, 0.7, 0.4, 0.3, 0.7], 'ENHANCE reaches the engine')
    pg.evaluate('() => { document.activeElement && document.activeElement.blur(); window.__re.peak = 0; }'); pg.keyboard.press('KeyF'); time.sleep(1.0)
    pk = pg.evaluate('() => window.__re.peak'); ok(0.02 < pk < 1.01, f'808 under the drum sounds: peak {pk:.3f}')
    pg.screenshot(path='page61_enhance.png')
    ln = pg.evaluate("() => AUTO_DESTS.filter(d => /elementsLab\\.(lowAmt|skin|presence|warmth|tail)$/.test(d.path)).length")
    ok(ln == 5, f'ENHANCE SEQ lanes: {ln}')
    # ROOM: a space is its own preset; RESHAPE scales it; neutral is the room exactly
    W = "(o) => { const E = window.MosaicElements; E.bridge.write(Object.assign(JSON.parse(JSON.stringify(E.S)), o)); }"
    FX = "() => { const f = MosaicBank.getState().fx; return [f.reverbWet, f.reverbDecay, f.delayFb, f.delayWet, f.rvLp]; }"
    pg.evaluate(W, {'space': 'cave'}); time.sleep(0.4); base = pg.evaluate(FX)
    sp = pg.evaluate("() => { const f = MosaicElements.SPACES.cave.fx; return [f.reverbWet, f.reverbDecay, f.delayFb, f.delayWet, f.rvLp]; }")
    ok(base == sp, f'GROTTO: its own settings {base}')
    pg.evaluate(W, {'rsEcho': 1, 'rsTone': 0.2, 'rsSize': 0.8}); time.sleep(0.4); sh = pg.evaluate(FX)
    ok(sh[2] > base[2] and sh[3] > base[3] and sh[1] > base[1] and sh[4] < base[4], f'RESHAPE (more echo, longer, darker): {sh}')
    pg.evaluate(W, {'rsEcho': 0.5, 'rsTone': 0.5, 'rsSize': 0.5}); time.sleep(0.4)
    ok(pg.evaluate(FX) == sp, 'RESHAPE back to the middle: the room exactly')
    ok('ECHO' in pg.evaluate("() => document.querySelector('.re-space').textContent"), 'RESHAPE dials in SPACE')
    pg.select_option('.re-inst select', 'bowl'); time.sleep(0.5)
    ok(pg.evaluate("() => getComputedStyle(document.querySelector('.re-cond')).display") == 'none', 'singing bowl: CONDITIONS hidden')
    for pid in ['synth', 'fx', 'seq', 'mod', 'orb']:
        b = pg.query_selector(f'nav.tabs>button[data-page="{pid}"]')
        if b: b.click(); time.sleep(0.4)
    ok(not errs, f'console errors: {errs[:5]}')
    br.close()
print('all passed' if not fails else f'{fails} FAILED')
