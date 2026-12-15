import http.server, threading, functools, time
from playwright.sync_api import sync_playwright
from PIL import Image
D='/home/claude/mosaic_subtractive_fm/formula-lab'
h=functools.partial(http.server.SimpleHTTPRequestHandler,directory=D); h.log_message=lambda *a:None
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8880),h); threading.Thread(target=srv.serve_forever,daemon=True).start()
errs=[]
with sync_playwright() as p:
    br=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--autoplay-policy=no-user-gesture-required']); pg=br.new_page(viewport={'width':1280,'height':820})
    pg.on('pageerror',lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto('http://127.0.0.1:8880/mosaic-formula-trial-68.html'); time.sleep(4); pg.mouse.click(640,410); time.sleep(3)
    pg.evaluate("() => { const b = [...document.querySelectorAll('nav.tabs>button')].find((x) => x.textContent.trim().startsWith('ORB')); b && b.click(); }"); time.sleep(1)
    pg.evaluate("() => { const s = document.querySelector('.orb-presets'); s.value = 'ORB — Full-On Psy'; s.dispatchEvent(new Event('change', { bubbles: true })); }"); time.sleep(1.5)
    pg.evaluate("() => { const s = document.querySelector('.orb-presets'); s.value = 'ORB — Four Winds'; s.dispatchEvent(new Event('change', { bubbles: true })); }"); time.sleep(1.5)
    pg.evaluate("() => window.__orbPut({ orbit: true, view: 'star', focus: 0.3 })"); time.sleep(0.3)
    pg.evaluate('() => document.activeElement && document.activeElement.blur()')
    shots=[]
    for k in ['KeyA','KeyD','KeyG']: pg.keyboard.down(k)
    for i in range(4):
        time.sleep(0.55 if i else 1.2); f=f'/tmp/live{i}.png'; pg.query_selector('.orb-pad').screenshot(path=f); shots.append(f)
    for k in ['KeyA','KeyD','KeyG']: pg.keyboard.up(k)
    cards=pg.evaluate("() => [...document.querySelectorAll('.orb-starrow select')].map((s) => s.value)")
    pg.evaluate("() => { const s = document.querySelectorAll('.orb-starrow select')[1]; s.value = '12/4'; s.dispatchEvent(new Event('change', { bubbles: true })); }"); time.sleep(0.4)
    warn=pg.evaluate("() => [...document.querySelectorAll('.orb-starwarn')].map((w) => w.textContent)")
    pg.evaluate("() => { const s = document.querySelector('.orb-presets'); s.value = 'ORB — Elemental Wells'; s.dispatchEvent(new Event('change', { bubbles: true })); }"); time.sleep(1.5)
    pg.evaluate("() => window.__orbPut({ x: 0.78, y: 0.3 })"); time.sleep(1.2); pg.query_selector('.orb-pad').screenshot(path='/tmp/eye68.png')
    print('star menus', cards, 'warnings after WT -> {12/4}:', warn, 'errors', errs[:3])
    br.close()
ims=[Image.open(f'/tmp/live{i}.png').resize((300,300)) for i in range(4)]
o=Image.new('RGB',(1230,300),'#141210'); [o.paste(im,(i*310,0)) for i,im in enumerate(ims)]; o.save(D+'/orb/tests/living_stars.png')
e=Image.open('/tmp/eye68.png'); w,h=e.size; e.crop((int(w*0.32),int(h*0.32),int(w*0.68),int(h*0.68))).resize((360,360)).save(D+'/orb/tests/eye68.png')
