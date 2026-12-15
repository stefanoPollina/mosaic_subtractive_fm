# trial 70: the STEP SEQUENCER GRID: 16/8/4/2 slots per step, snapping, click-toggle, QUANTISE, FREE still free
import sys, http.server, threading, functools, time, re
from playwright.sync_api import sync_playwright
D = '/home/claude/mosaic_subtractive_fm/formula-lab'; NAME = sys.argv[1] if len(sys.argv) > 1 else 'mosaic-formula-trial-70.html'
h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=D); h.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8872), h); threading.Thread(target=srv.serve_forever, daemon=True).start()
errs = []; fails = 0
def ok(c, m):
    global fails
    print(('ok   ' if c else 'FAIL ') + m)
    if not c: fails += 1
with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    pg = br.new_page(viewport={'width': 1280, 'height': 820})
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:8872/{NAME}'); time.sleep(4); pg.mouse.click(640, 410); time.sleep(3)
    pg.click('nav.tabs>button[data-page="elements"]'); time.sleep(1)
    W = "(o) => { const E = window.MosaicElements; E.bridge.write(Object.assign(JSON.parse(JSON.stringify(E.S)), o)); }"
    view = lambda k: pg.evaluate("(k) => [...document.querySelectorAll('.re-views button')].find((b) => b.dataset.v === k || b.textContent.trim() === k).click()", k)
    pg.select_option('.re-inst select', 'framedrum'); time.sleep(0.5)
    pg.evaluate(W, {'on': True, 'mode': 'solo', 'hold': 'none', 'rhythm': True, 'rMode': 'steps', 'rDiv': 4, 'rText': 'DUM . . . | TEK . . .'}); time.sleep(0.5)
    pg.evaluate("() => window.MosaicApp && window.MosaicApp.state && window.MosaicApp.state.seq && (window.MosaicApp.state.seq.bpm = 120)")
    view('RHYTHM'); time.sleep(0.6)
    grid = pg.evaluate("() => [...document.querySelectorAll('.re-sqgrid button')].map((b) => b.textContent + (b.classList.contains('on') ? '*' : ''))")
    ok(grid == ['16', '8', '4*', '2', 'FREE'], f'GRID choices, 4 by default: {grid}')
    box = pg.evaluate("() => { const r = document.querySelector('.re-sqlane canvas').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
    n = 8; sw = box[2] / n
    T = lambda: pg.evaluate('() => window.MosaicElements.S.rText')
    bpm = pg.evaluate("() => +(window.MosaicApp && window.MosaicApp.state && window.MosaicApp.state.seq && window.MosaicApp.state.seq.bpm) || 120")
    sm = 60000 / bpm / 4; print('bpm', bpm)
    def ghosts(t):
        steps = re.split(r'[\s|]+', t.strip()); steps = [s for s in steps if s]; out = []
        for i, s in enumerate(steps):
            for g in s.split('+')[1:]:
                m = re.search(r'>(\d+)', g); out.append(round(i + (int(m.group(1)) if m else 0) / sm, 3))
        return out
    for N in (16, 8, 4, 2):
        pg.evaluate("(N) => [...document.querySelectorAll('.re-sqgrid button')].find((b) => b.textContent === String(N)).click()", N); time.sleep(0.2)
        pg.evaluate(W, {'rText': 'DUM . . . | TEK . . .'}); time.sleep(0.4)
        # click inside step 2 (index 1), slot k = N//2 (+ a bit, not on the line)
        box = pg.evaluate("() => { const r = document.querySelector('.re-sqlane canvas').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }"); sw = box[2] / n
        k = N // 2; x = box[0] + sw * (1 + (k + 0.4) / N); y = box[1] + box[3] * 0.6
        pg.mouse.click(x, y); time.sleep(0.5); g = ghosts(T())
        ok(len(g) == 1 and abs(g[0] - (1 + k / N)) < 0.02, f'GRID {N}: a click lands on slot {k} of step 2: {g} ({T()!r})')
        pg.mouse.click(x, y); time.sleep(0.5)
        ok(ghosts(T()) == [], f'GRID {N}: clicking it again removes it ({T()!r})')
    # a slot clicked three times: on, off, on (never two on one slot), at every tempo rounding
    for N in (16, 4):
        pg.evaluate("(N) => [...document.querySelectorAll('.re-sqgrid button')].find((b) => b.textContent === String(N)).click()", N); time.sleep(0.2)
        pg.evaluate(W, {'rText': 'DUM . . . | TEK . . .'}); time.sleep(0.4)
        res = []
        for k in range(N):
            x = box[0] + sw * (5 + (k + 0.5) / N)
            for _ in range(3): pg.mouse.click(x, y); time.sleep(0.12)
        time.sleep(0.4); g = ghosts(T())
        ok(len(g) == N and len(set(g)) == len(g), f'GRID {N}: three clicks on each slot = one ghost each ({len(g)} ghosts, slot 0 holds the stroke)' if False else f'GRID {N}: 3 clicks per slot leave one ghost per slot: {len(g)} ghosts, {len(set(g))} distinct')
    # drag snaps (GRID 4)
    pg.evaluate("() => [...document.querySelectorAll('.re-sqgrid button')].find((b) => b.textContent === '4').click()"); time.sleep(0.2)
    pg.evaluate(W, {'rText': 'DUM . . . | TEK . . .'}); time.sleep(0.4)
    x = box[0] + sw * (2 + 0.3 / 4); y = box[1] + box[3] * 0.6
    pg.mouse.click(x, y); time.sleep(0.4)
    pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.move(x + sw * 0.37, y, steps=6); pg.mouse.up(); time.sleep(0.5)
    g = ghosts(T()); ok(len(g) == 1 and abs(g[0] * 4 - round(g[0] * 4)) < 0.08, f'drag snaps to the slots: {g}')
    # QUANTISE pulls a free ghost onto the grid
    pg.evaluate(W, {'rText': 'DUM+(ti)>37@20 . . . | TEK . . .'}); time.sleep(0.5)
    pg.click('.re-sqq'); time.sleep(0.5); g = ghosts(T())
    ok(len(g) == 1 and abs(g[0] - 0.25) < 0.02, f'QUANTISE: 37 ms -> slot 1 of 4: {g} ({T()!r})')
    # FREE: the free groove (no snapping)
    pg.evaluate("() => [...document.querySelectorAll('.re-sqgrid button')].find((b) => b.textContent === 'FREE').click()"); time.sleep(0.2)
    pg.evaluate(W, {'rText': 'DUM . . . | TEK . . .'}); time.sleep(0.4)
    box = pg.evaluate("() => { const r = document.querySelector('.re-sqlane canvas').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }"); sw = box[2] / n
    pg.mouse.click(box[0] + sw * 3.37, box[1] + box[3] * 0.6); time.sleep(0.5); g = ghosts(T())
    ok(len(g) == 1 and abs(g[0] - 3.37) < 0.03, f'FREE: placed where clicked: {g}')
    pg.reload(); time.sleep(4); pg.mouse.click(640, 410); time.sleep(2); pg.click('nav.tabs>button[data-page="elements"]'); time.sleep(0.6); view('RHYTHM'); time.sleep(0.4)
    on = pg.evaluate("() => [...document.querySelectorAll('.re-sqgrid button.on')].map((b) => b.textContent)")
    ok(on == ['FREE'], f'the GRID choice is remembered: {on}')
    pg.evaluate("() => [...document.querySelectorAll('.re-sqgrid button')].find((b) => b.textContent === '16').click()"); time.sleep(0.2)
    pg.evaluate(W, {'inst': 'framedrum', 'on': True, 'rhythm': True, 'rMode': 'steps', 'rDiv': 4, 'rText': 'DUM+(ti)>31@30+(ka)>94@18 . TEK . | DUM . (ka)@40 TEK+(ti)>62@22'}); time.sleep(0.6)
    pg.query_selector('.re-ryseq').screenshot(path=D + '/elements/tests/grid70.png')
    ok(not errs, f'no console errors {errs[:3]}')
    br.close()
print('all passed' if not fails else f'{fails} FAILED')
