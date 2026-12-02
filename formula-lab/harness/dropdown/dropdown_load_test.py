"""Load each named preset from the top-bar drop-down, hold a C-E-G chord for 4 s (or run its pattern),
and look for: silence, cut-outs, dropout gaps (runs of exact zeros), clicks, and layer-engine CPU."""
import json, sys
from playwright.sync_api import sync_playwright
HTML = sys.argv[1]; NAMES = json.load(open(sys.argv[2])); OUT = sys.argv[3]
HOOK = """(()=>{const oc=AudioNode.prototype.connect;window.__an=null;AudioNode.prototype.connect=function(d,...a){
 if(d instanceof AudioDestinationNode){if(!window.__an||window.__an.context!==this.context){window.__an=this.context.createAnalyser();window.__an.fftSize=4096}oc.call(this,window.__an)}
 return oc.call(this,d,...a)}})()"""
MEAS = """(async(ms)=>{const a=window.__an;if(!a)return null;const d=new Float32Array(a.fftSize);const w=[];let pk=0,gaps=0,clicks=0,cpu=0,cn=0;
 const t0=performance.now();while(performance.now()-t0<ms){a.getFloatTimeDomainData(d);let s=0,run=0;
  for(let i=0;i<d.length;i++){const v=d[i];s+=v*v;pk=Math.max(pk,Math.abs(v));if(v===0){run++;if(run===96)gaps++}else run=0;
   if(i>1){const dd=Math.abs(d[i]-2*d[i-1]+d[i-2]);if(dd>0.5)clicks++}}
  w.push(Math.sqrt(s/d.length));const c=document.querySelector('.cpubox .meter i');if(c){cpu=Math.max(cpu,parseFloat(c.style.width)||0);cn++}
  await new Promise(r=>setTimeout(r,90))}
 const ctx=a.context;return {w:w.map(x=>+x.toFixed(3)),pk:+pk.toFixed(3),gaps,clicks,cpu,state:ctx.state,voices:document.querySelector('.voicebox span')?.textContent}})"""
res = []
with sync_playwright() as p:
    b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)[:200]))
    pg.on('console', lambda m: m.type == 'error' and errs.append(m.text[:200]))
    ctx.add_init_script(open('/tmp/t44/probe.js').read()); ctx.add_init_script(HOOK)
    pg.goto('file://' + HTML); pg.wait_for_timeout(4000)
    pg.evaluate("document.querySelectorAll('.overlay').forEach(o=>o.remove())"); pg.mouse.click(300, 40); pg.wait_for_timeout(500)
    pg.keyboard.down('a'); pg.wait_for_timeout(1500); pg.keyboard.up('a'); pg.wait_for_timeout(800)   # start audio
    OPEN = "(()=>{const m=document.querySelector('.menu.pm');return !!m&&getComputedStyle(m).display!=='none'&&m.getBoundingClientRect().height>50})()"
    for n in NAMES:
        (pg.evaluate(OPEN) or pg.click('button.preset-name')); pg.wait_for_timeout(300); pg.fill('.pm-search', n); pg.wait_for_timeout(350)
        ok = pg.evaluate(f"""(()=>{{const r=[...document.querySelectorAll('.pm-item')].find(x=>{{const e=x.querySelector('.pm-it');return e&&e.firstChild.textContent.trim()==={json.dumps(n)}}});if(r){{r.click();return true}}return false}})()""")
        pg.wait_for_timeout(250)
        if pg.evaluate(OPEN): pg.mouse.click(700, 860)
        pg.wait_for_timeout(700)
        st = pg.evaluate("(()=>{const s=MosaicBank.getState();return [s.name,(s.seq.steps||[]).slice(0,s.seq.length||16).some(x=>x&&x.on)]})()")
        if st[1]: pg.keyboard.press('Space')
        else:
            for k in 'adg': pg.keyboard.down(k)
        pa = pg.evaluate("window.__probe()"); r = pg.evaluate(MEAS, 4000); pb = pg.evaluate("window.__probe()")
        if st[1]: pg.keyboard.press('Space')
        else:
            for k in 'adg': pg.keyboard.up(k)
        try:
            a, z = pa[0], pb[0]; dt = (z['t'] - a['t']) * 1000
            r['load'] = round(100 * (z['busy'] - a['busy']) / dt, 1)
            r['by'] = {k: round(100 * (z['names'].get(k, 0) - a['names'].get(k, 0)) / dt, 1) for k in z['names']}
        except Exception as e: r['load'] = None
        pg.wait_for_timeout(1200)
        res.append({'name': n, 'clicked': ok, 'loaded': st[0] == n, 'seq': st[1], **(r or {})})
        print(json.dumps({k: v for k, v in res[-1].items() if k != 'w'}), flush=True)
    json.dump({'res': res, 'errs': errs}, open(OUT, 'w'))
    b.close()
