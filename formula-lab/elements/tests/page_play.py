import sys, json, http.server, threading, functools, os, time
from playwright.sync_api import sync_playwright
D = '/home/claude/mosaic_subtractive_fm/formula-lab'; NAME = sys.argv[1] if len(sys.argv) > 1 else 'mosaic-formula-trial-53.html'
h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=D); h.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8841), h); threading.Thread(target=srv.serve_forever, daemon=True).start()
TAP = """(() => { const N = window.AudioWorkletNode; window.__re = { peak: 0, mosaicOn: 0 };
  window.AudioWorkletNode = class extends N { constructor(ctx, name, o) { super(ctx, name, o);
    if (name === 'resonant-elements') { const a = ctx.createAnalyser(); a.fftSize = 2048; this.connect(a); const buf = new Float32Array(2048);
      setInterval(() => { a.getFloatTimeDomainData(buf); for (const v of buf) window.__re.peak = Math.max(window.__re.peak, Math.abs(v)); }, 20); }
    else { const pm = this.port.postMessage.bind(this.port); this.port.postMessage = (m, t) => { if (m && m.type === 'on') window.__re.mosaicOn++; return pm(m, t); }; } } }; })();"""
errs = []
with sync_playwright() as p:
    br = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    pg = br.new_page(viewport={'width': 1440, 'height': 900}); pg.add_init_script(TAP)
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:8841/{NAME}'); time.sleep(4)
    pg.mouse.click(720, 450); time.sleep(3)   # START
    print('tab:', pg.evaluate("() => { const b = document.querySelector('nav.tabs>button[data-page=elements]'); return b ? b.innerText.replace(/\\n/g,' / ') : null }"))
    print('Elements presets in FACTORY-backed bank:', pg.evaluate("() => [...document.querySelectorAll('*')].length && (window.MosaicElements ? 'controller ok' : 'no controller')"))
    pg.click('nav.tabs>button[data-page="elements"]'); time.sleep(1)
    pg.screenshot(path='elements_page.png')
    chips = pg.evaluate("() => [...document.querySelectorAll('.re-chip')].map(b => b.textContent)"); print('bowl preset chips:', chips)
    pg.click('.re-chip >> nth=0'); time.sleep(1.5)
    print('after preset:', pg.evaluate("() => ({ name: document.querySelector('.brand') && document.title, S: window.MosaicElements.S, status: document.querySelector('.re-status').textContent })"))
    base = pg.evaluate('() => window.__re.mosaicOn')
    pg.keyboard.press('KeyA'); time.sleep(0.2); pg.keyboard.down('KeyG'); time.sleep(1.2); pg.keyboard.up('KeyG'); time.sleep(1)
    print('SOLO: Elements peak %.3f, Mosaic note-ons sent %d' % (pg.evaluate('() => window.__re.peak'), pg.evaluate('() => window.__re.mosaicOn') - base))
    pg.screenshot(path='elements_playing.png')
    # BLEND: Mosaic plays too
    pg.click('.re-engine .segs >> nth=1 >> button >> nth=0'); time.sleep(0.6)
    base = pg.evaluate('() => window.__re.mosaicOn'); pg.keyboard.press('KeyD'); time.sleep(0.6)
    print('BLEND: Mosaic note-ons sent %d' % (pg.evaluate('() => window.__re.mosaicOn') - base))
    # a preset without Elements switches it off (it was switched on by a preset)
    pg.evaluate("() => { const b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()==='▶'||x.getAttribute('aria-label')==='Next preset'); }")
    for name in ['Gong — Ceremony Strike', 'Frame Drum — Heartbeat', 'Ocean Drum — Single Wave', 'Rainstick — Turn']:
        pg.select_option('.re-inst select', {'Gong — Ceremony Strike': 'gong', 'Frame Drum — Heartbeat': 'framedrum', 'Ocean Drum — Single Wave': 'oceandrum', 'Rainstick — Turn': 'rainstick'}[name]); time.sleep(0.6)
        pg.evaluate("(n) => [...document.querySelectorAll('.re-chip')].find(b => n.endsWith(b.textContent)).click()", name); time.sleep(1.2)
        pg.evaluate('() => window.__re.peak = 0'); pg.keyboard.press('KeyF'); time.sleep(1.5)
        print(f'{name:28s} space={pg.evaluate("() => window.MosaicElements.S.space")} reverbWet={pg.evaluate("() => JSON.parse(localStorage.getItem(\'continuum-mosaic-last-state-v2\')||\'{}\').fx?.reverbWet")} peak={pg.evaluate("() => window.__re.peak"):.3f}')
    pg.screenshot(path='elements_rain.png')
    print('console errors:', errs[:8])
    br.close()
