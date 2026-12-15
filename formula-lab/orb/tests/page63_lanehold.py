import sys, time; sys.path.insert(0, '.')
from playwright.sync_api import sync_playwright
import http.server, threading, functools
h = functools.partial(http.server.SimpleHTTPRequestHandler, directory='.'); h.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8765), h); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = b.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://127.0.0.1:8765/'+(sys.argv[1] if len(sys.argv)>1 else 'mosaic-formula-trial-63.html')+''); time.sleep(4)
    pg.evaluate("() => window.MosaicElements.bridge.load('ORB — Elemental Drum')"); time.sleep(1.5)
    def at(x, y): pg.evaluate("(o) => window.__orbPut(Object.assign({ orbit: false, focus: 1 }, o))", {'x': x, 'y': y}); time.sleep(0.7); return pg.evaluate('() => +window.MosaicElements.S.heat.toFixed(3)')
    h0 = [at(1, 0), at(0, 1)]
    # a SEQ lane on heat: the morph leaves heat alone
    pg.evaluate("""() => { const s = window.MosaicBank.getState(); s.seq.auto = Object.assign(s.seq.auto || {}, { on: true });
      s.seq.auto.lanes = Object.assign(s.seq.auto.lanes || {}, { 'elementsLab.heat': Array.from({ length: 512 }, (_, i) => i ? null : 0.5) }); }""")
    pg.evaluate("() => { const E = window.MosaicElements; E.bridge.write(Object.assign(JSON.parse(JSON.stringify(E.S)), { heat: 0.42 })); }"); time.sleep(0.3)
    h1 = [at(1, 0), at(0, 1)]
    hide = pg.evaluate('() => +window.MosaicElements.S.hide.toFixed(2)')
    print('no lane, heat follows the corners:', h0, '| lane on heat, heat held:', h1, '| hide still morphs:', hide, '| errors:', errs)
    print('PASS' if h0[0] != h0[1] and h1 == [0.42, 0.42] and hide == 1 and not errs else 'FAIL')
    b.close()
