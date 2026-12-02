import json
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg=b.new_page(viewport={'width':1440,'height':900})
    pg.goto('file:///tmp/t44/t52.html'); pg.wait_for_timeout(4000); pg.evaluate("document.querySelectorAll('.overlay').forEach(o=>o.remove())"); pg.mouse.click(300,40); pg.wait_for_timeout(500)
    pg.click('button.preset-name'); pg.wait_for_timeout(500)
    cats=pg.evaluate("[...document.querySelectorAll('.pm-cat')].map(b=>b.querySelector('span').textContent)")
    seen={}; 
    for c in cats:
        if c in ('Favourites','Recent','User','New'): continue
        pg.evaluate(f"[...document.querySelectorAll('.pm-cat')].find(b=>b.querySelector('span').textContent==={json.dumps(c)}).click()"); pg.wait_for_timeout(200)
        n=pg.evaluate("document.querySelectorAll('.pm-item').length")
        for i in range(n):
            r=pg.evaluate(f"""(()=>{{const it=document.querySelectorAll('.pm-item')[{i}];if(!it)return null;const nm=it.querySelector('.pm-it').firstChild.textContent.trim();it.click();
               const s=MosaicBank.getState();return [nm,s.name,!!(s.wtLab&&s.wtLab.on),!!(s.formulaLab&&s.formulaLab.on),!!(s.layers&&s.layers.A&&s.layers.A.enabled!==false),!!(s.layers&&s.layers.B&&s.layers.B.enabled)]}})()""")
            if r: seen[r[1]]=r+[c]
    quad=sorted(n for n,r in seen.items() if r[2] and r[3] and r[4] and r[5])
    wf=sorted(n for n,r in seen.items() if r[2] and r[3])
    json.dump({'seen':seen,'quad':quad},open('/tmp/t44/allquad.json','w'))
    print(len(seen),'presets checked;',len(quad),'use all four;',len(wf),'use Wave+Formula')
    for n in quad: print('  ',n,'·',seen[n][6])
    b.close()
