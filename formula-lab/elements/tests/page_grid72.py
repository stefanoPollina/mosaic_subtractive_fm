# trial 72: the grid as boxes (a step's first box = its stroke, the others ghosts; click on / click off), OFF (x), right-click, CLEAR ALL; SETUP fills its frame
import sys, http.server, threading, functools, time, re
from playwright.sync_api import sync_playwright
D = '/home/claude/mosaic_subtractive_fm/formula-lab'; NAME = sys.argv[1] if len(sys.argv) > 1 else 'mosaic-formula-trial-72.html'
h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=D); h.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8874), h); threading.Thread(target=srv.serve_forever, daemon=True).start()
errs = []; fails = 0
def ok(c, m):
    global fails
    print(('ok   ' if c else 'FAIL ') + m)
    if not c: fails += 1
with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = br.new_page(viewport={'width': 1280, 'height': 820})
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:8874/{NAME}'); time.sleep(4); pg.mouse.click(640, 410); time.sleep(2)
    pg.click('nav.tabs>button[data-page="elements"]'); time.sleep(1)
    W = "(o) => { const E = window.MosaicElements; E.bridge.write(Object.assign(JSON.parse(JSON.stringify(E.S)), o)); }"
    view = lambda k: pg.evaluate("(k) => [...document.querySelectorAll('.re-views button')].find((b) => b.textContent.trim() === k).click()", k)
    # SETUP: level columns that fill the frame, no scrolling, for a drum and a flute
    for inst in ('framedrum', 'naf', 'bowl', 'didgeridoo'):
        view('SETUP'); time.sleep(0.2); pg.select_option('.re-inst select', inst); time.sleep(0.6)
        r = pg.evaluate("() => { const p = document.querySelector('.page-elements'), cols = [...document.querySelectorAll('.re-setup>.re-col')].map((c) => Math.round(c.getBoundingClientRect().bottom)), pl = document.querySelector('.re-setup>.re-playpanel').getBoundingClientRect(); return { cols, play: [Math.round(pl.top), Math.round(pl.bottom)], pageBottom: Math.round(p.getBoundingClientRect().bottom), over: p.scrollHeight - p.clientHeight, order: [...document.querySelectorAll('.re-setup>.re-col')].map((c) => [...c.children].filter((x) => x.offsetParent).map((x) => x.querySelector('h3').textContent.split(/\\s/)[0])) }; }")
        ok(max(r['cols']) - min(r['cols']) <= 1 and r['over'] <= 0 and r['pageBottom'] - r['play'][1] < 20, f"SETUP {inst}: level columns {r['cols']}, PLAYING at the bottom {r['play']} (page ends {r['pageBottom']}), no scroll ({r['over']}); {r['order']}")
    pg.select_option('.re-inst select', 'framedrum'); time.sleep(0.4)
    pg.evaluate(W, {'on': True, 'rhythm': True, 'rMode': 'steps', 'rDiv': 4, 'rText': '. . . . | . . . .'}); time.sleep(0.4)
    view('RHYTHM'); time.sleep(0.5)
    pg.evaluate("() => [...document.querySelectorAll('.re-sqgrid button')].find((b) => b.textContent === '4').click()"); time.sleep(0.2)
    T = lambda: pg.evaluate('() => window.MosaicElements.S.rText')
    box = lambda: pg.evaluate("() => { const r = document.querySelector('.re-sqlane canvas').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
    b = box(); sw = b[2] / 8; at = lambda i, k, yf=0.5: (b[0] + sw * (i + (k + 0.5) / 4), b[1] + b[3] * yf)
    pg.mouse.click(*at(2, 0)); time.sleep(0.4)
    ok(T().split()[2].upper() == 'TI', f"a step's first box = its stroke (STROKE TI): {T()!r}")
    pg.select_option('.re-ryseq select >> nth=1', 'DUM'); time.sleep(0.2)
    pg.mouse.click(*at(0, 0)); pg.mouse.click(*at(0, 2, 0.3)); time.sleep(0.4)
    t = T(); ok(t.split()[0].startswith('DUM+(dum)>') and '@' in t.split()[0], f'box 0 = DUM, box 2 = a fingertip ghost there, its loudness from the height: {t!r}')
    pg.mouse.click(*at(0, 2)); time.sleep(0.4); ok(T().split()[0] == 'DUM', f'a lit ghost box clicked: off ({T()!r})')
    pg.mouse.click(*at(2, 0)); time.sleep(0.4); ok(T().split()[2] == '.', f'a lit stroke box clicked: the step is off ({T()!r})')
    # OFF on the cell, right-click, CLEAR ALL
    pg.evaluate(W, {'rText': 'DUM+(ti)>40 ka TEK . | DUM . ka TEK'}); time.sleep(0.5)
    pg.click('.re-sqcell >> nth=0 >> .re-sqoff'); time.sleep(0.4)
    ok(T().split()[0] == '.' and T().split()[1] == 'ka', f'the ✕ on step 1: off, ghosts too, the others stay ({T()!r})')
    pg.click('.re-sqcell >> nth=2', button='right'); time.sleep(0.4); ok(T().split()[2] == '.', f'right-click on step 3: off ({T()!r})')
    n_off = pg.evaluate("() => document.querySelectorAll('.re-sqoff').length"); ok(n_off == 4, f'an ✕ on every step that plays (4): {n_off}')
    pg.evaluate("() => [...document.querySelectorAll('.re-ryseq button')].find((b) => b.textContent === 'CLEAR ALL').click()"); time.sleep(0.4)
    ok(re.fullmatch(r'[.\s|]+', T()) is not None, f'CLEAR ALL: every step off ({T()!r})')
    # a lit box is drawn filled: sample the canvas pixels in a lit box vs an empty one
    pg.evaluate(W, {'rText': 'DUM . . . | . . . .'}); time.sleep(0.6)
    px = pg.evaluate("() => { const c = document.querySelector('.re-sqlane canvas'), g = c.getContext('2d'), d = window.devicePixelRatio || 1, w = c.width / d; const at = (x, y) => [...g.getImageData(Math.round(x * d), Math.round(y * d), 1, 1).data]; return { lit: at(w / 8 * 0.12, 80), empty: at(w / 8 * 1.12, 80) }; }")
    ok(px['lit'][0] > 150 and px['empty'][0] < 60, f"a lit box is filled orange, an empty one dark: {px}")
    # FREE still the free lane
    pg.evaluate("() => [...document.querySelectorAll('.re-sqgrid button')].find((b) => b.textContent === 'FREE').click()"); time.sleep(0.2)
    b = box(); pg.mouse.click(b[0] + b[2] / 8 * 3.37, b[1] + b[3] * 0.6); time.sleep(0.4)
    ok('+(dum)>' in T().split()[3].lower(), f'FREE: a ghost to the ms where clicked ({T()!r})')
    over = pg.evaluate("() => { const p = document.querySelector('.page-elements'); return p.scrollHeight - p.clientHeight; }"); ok(over <= 0, f'RHYTHM page: no scroll ({over})')
    pg.query_selector('.re-ryseq').screenshot(path=D + '/elements/tests/grid72.png')
    ok(not errs, f'no console errors {errs[:3]}')
    br.close()
print('all passed' if not fails else f'{fails} FAILED')
