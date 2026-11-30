"""Capture every preset in Mosaic's ▶ catalog from a page:
  states.json      the exact state message each preset sends to the audio engine (tier 1)
  fullstates.json  the full page state of each preset (tier 2)
Steps through the catalog with Mosaic's own ▶ button. Rerun whenever the live preset bank changes.
usage: python3 capture.py <dir containing index.html> [port]
"""
import json, sys, subprocess, time
from playwright.sync_api import sync_playwright
W = '/tmp/mh'; root = sys.argv[1]; port = sys.argv[2] if len(sys.argv) > 2 else '8790'
srv = subprocess.Popen(['python3', '-m', 'http.server', port], cwd=root, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
HOOK = """(()=>{const o=MessagePort.prototype.postMessage;window.__st=[];MessagePort.prototype.postMessage=function(m,...r){try{if(m&&m.type==='state')window.__st.push(JSON.stringify(m.state))}catch(e){};return o.call(this,m,...r)}})()"""
try:
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = b.new_page(viewport={'width': 1300, 'height': 840})
        pg.add_init_script(HOOK); pg.goto(f'http://localhost:{port}/index.html'); pg.wait_for_timeout(2500)
        pg.evaluate("document.querySelectorAll('.overlay').forEach(o=>o.remove())"); pg.evaluate("engine.ensure()"); pg.wait_for_timeout(2500)
        nav = pg.locator('.presets button.nav').nth(1); slim, full = [], []; first = None
        pg.evaluate("engine.setState(MosaicBank.getState())")
        for i in range(2000):
            name, st, fs = pg.evaluate("""(()=>{const s=__st[__st.length-1];__st.length=0;return [document.querySelector('.presets .preset-name').textContent,s,JSON.stringify(MosaicBank.getState())]})()""")
            if st is None:
                pg.evaluate("engine.setState(MosaicBank.getState())"); st = pg.evaluate("(()=>{const s=__st[__st.length-1];__st.length=0;return s})()")
            if i == 0: first = name
            elif name == first: break
            slim.append({'i': i, 'name': name, 'state': json.loads(st)}); full.append({'i': i, 'name': name, 'full': json.loads(fs)})
            nav.click(); pg.wait_for_timeout(30); pg.evaluate("engine.panic()")
        b.close()
finally:
    srv.terminate()
json.dump(slim, open(f'{W}/states.json', 'w')); json.dump(full, open(f'{W}/fullstates.json', 'w'))
print('captured', len(slim), 'presets')
