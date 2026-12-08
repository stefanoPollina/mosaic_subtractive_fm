import http.server, threading, functools, time, json
from playwright.sync_api import sync_playwright
D = '/home/claude/mosaic_subtractive_fm/formula-lab'
h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=D); h.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8861), h); threading.Thread(target=srv.serve_forever, daemon=True).start()
TAP = """(() => { const N = window.AudioWorkletNode; window.__re = { params: [], ons: 0, all: 0, nodes: 0 };
  window.AudioWorkletNode = class extends N { constructor(ctx, name, o) { super(ctx, name, o);
    if (name === 'resonant-elements') { window.__re.nodes++; const port = this.port; const pm = this.port.postMessage.bind(this.port); port.postMessage = (m, t) => { window.__re.all++; if (m.type === 'params') window.__re.params.push(m.p.force); if (m.type === 'on') window.__re.ons++; return pm(m, t); }; } } }; })();"""
ok = lambda c: 'PASS' if c else 'FAIL'
with sync_playwright() as p:
    br = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = br.new_page(viewport={'width': 1440, 'height': 900}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.add_init_script(TAP)
    pg.goto('http://127.0.0.1:8861/mosaic-formula-trial-53.html'); time.sleep(4); pg.mouse.click(720, 450); time.sleep(4)
    tab = pg.evaluate("() => document.querySelector('nav.tabs>button[data-page=elements]').innerText.replace(/\\n/g, ' / ')")
    print(ok(tab.strip() == 'RESONANT / Elements'), 'the tab reads:', repr(tab.strip()))
    pg.click('nav.tabs>button[data-page="elements"]'); time.sleep(0.8)
    pg.click('.re-chip >> nth=0'); time.sleep(1.5)
    labels = pg.evaluate("() => [...document.querySelectorAll('.page-elements .knob .kl')].map(k => k.textContent)")
    print(ok(all(x in labels for x in ['OCTAVE', 'POSITION', 'DAMP', 'BEAT', 'WATER', 'RATE'])), 'knobs:', ' '.join(labels))
    segs = pg.evaluate("() => [...document.querySelectorAll('.re-excite .segs button')].map(b => b.textContent)")
    print(ok('FLAM' in segs and 'SCRAPE' in segs and 'WOOD' in segs), 'excite / mallet:', ' '.join(segs))
    print(ok(pg.evaluate("() => [...document.querySelectorAll('#autoDest option')].some(o => o.textContent === 'ELEMENTS FORCE')")), 'SEQ AUTO menu lists ELEMENTS FORCE (group Elements)')
    pg.screenshot(path='elements_v2.png')
    # SEQ: play, ARM, turn FORCE
    pg.click('nav.tabs>button[data-page="seq"]'); time.sleep(0.5)
    for k in [0, 4, 8, 12]: pg.locator('.page-seq .steps .step').nth(k).locator(':scope > *').nth(1).click(); time.sleep(0.1)
    print('steps switched on:', pg.evaluate("() => document.querySelectorAll('.page-seq .steps .step:not(.off)').length"))
    pg.click('.page-seq .transport button.switch:has-text("AUTO")'); time.sleep(0.3)
    pg.click('.page-seq button.play'); time.sleep(0.5)
    pg.click('.page-seq .transport button.switch:has-text("ARM")'); time.sleep(0.3)
    pg.click('nav.tabs>button[data-page="elements"]'); time.sleep(0.3)
    ons0 = pg.evaluate('() => window.__re.ons')
    knob = pg.locator('.page-elements .re-excite .knob:has(.kl:text-is("FORCE"))'); knob.focus()
    for k in range(24): pg.keyboard.press('ArrowUp' if k < 12 else 'ArrowDown'); time.sleep(0.12)
    pg.click('nav.tabs>button[data-page="seq"]'); time.sleep(0.2); pg.click('.page-seq .transport button.switch:has-text("ARM")'); time.sleep(0.3)
    print('debug', pg.evaluate('() => window.__re'), 'play button:', pg.evaluate("() => document.querySelector('.page-seq button.play').className + ' ' + document.querySelector('.page-seq button.play').textContent"), 'steps on:', pg.evaluate("() => JSON.parse(localStorage.getItem('continuum-mosaic-last-state-v2')).seq.steps.filter(s => s.on).length"))
    lane = pg.evaluate("() => { const s = JSON.parse(localStorage.getItem('continuum-mosaic-last-state-v2')); const l = s.seq.auto.lanes['elementsLab.force']; return l ? l.filter(v => v != null).length : 0; }")
    print(ok(lane > 3), 'ARM recorded', lane, 'steps into the lane elementsLab.force while SEQ played')
    print(ok(pg.evaluate('() => window.__re.ons') > ons0), 'SEQ steps play Elements:', pg.evaluate('() => window.__re.ons') - ons0, 'notes')
    # playback: the lane drives FORCE (the engine gets those values) with nobody touching the knob
    pg.evaluate('() => window.__re.params = []'); time.sleep(4)
    vals = pg.evaluate('() => window.__re.params'); distinct = sorted(set(round(v, 3) for v in vals))
    print(ok(len(distinct) > 3), 'playback: the engine got FORCE', len(vals), 'times, values', distinct[:6], '...')
    pg.click('.page-seq button.play') if pg.query_selector('.page-seq button.play') else None
    print('page errors:', errs); br.close()
