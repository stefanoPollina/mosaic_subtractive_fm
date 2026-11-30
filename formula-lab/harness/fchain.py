# Full-chain Mosaic render harness: the whole page engine (voice worklet, wavetable engine, FX bus, comp, limiter, master)
# rendered in an OfflineAudioContext, seeded, one fresh page per preset.
# usage: python3 fchain.py <port> <index-file-name> <list.json> <out.json>
import json, sys, time
from playwright.sync_api import sync_playwright
port, page_name, list_path, out_path = sys.argv[1:5]
items = json.load(open(list_path))
INIT = r"""
(()=>{
 const SECS=2.5;
 let s=1;Math.random=()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296};window.__reseed=()=>{s=1};
 class FakeAC extends OfflineAudioContext{constructor(){super(2,Math.round(48000*SECS),48000)}resume(){return Promise.resolve()}suspend(){return Promise.resolve()}close(){return Promise.resolve()}getOutputTimestamp(){return{contextTime:0,performanceTime:0}}get baseLatency(){return 0}get outputLatency(){return 0}}
 window.__ST0=window.setTimeout.bind(window);window.__freeze=()=>{let c=1e6;performance.now=()=>(c+=0.001);let d=1.7e12;Date.now=()=>(d+=1)};window.AudioContext=FakeAC;window.webkitAudioContext=FakeAC;
 const PRE='{let s=1;Math.random=()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296}};\n';
 const add=AudioWorklet.prototype.addModule;
 AudioWorklet.prototype.addModule=async function(url,o){const t=await (await fetch(url)).text();return add.call(this,URL.createObjectURL(new Blob([PRE+t],{type:'application/javascript'})),o)};
 window.__FULLS=__STATE__;try{localStorage.setItem('continuum-mosaic-last-preset','factory:Init');localStorage.setItem('continuum-mosaic-last-state-v2',__STATE__)}catch(e){}
})();
"""
RENDER = r"""async ()=>{
 const st=JSON.parse(window.__FULLS);__reseed();await engine.ensure(st);let w=0;while(!engine.ready&&w<200){await new Promise(r=>setTimeout(r,25));w++}
 if(!engine.ready)return {err:'engine not ready'};
 try{if(typeof sequencer!=='undefined')sequencer.stop()}catch(e){}engine.panic();const mx=setTimeout(()=>{},0);for(let k=0;k<=mx+2000;k++){clearTimeout(k);clearInterval(k)}const ra=requestAnimationFrame(()=>{});for(let k=0;k<=ra+50;k++)cancelAnimationFrame(k);window.requestAnimationFrame=()=>0;window.setTimeout=()=>0;window.setInterval=()=>0;
 __reseed();engine.setState(st);
 const S=[[0.05,'on','a1',48,100,'A'],[0.05,'on','b1',55,90,'B'],[0.4,'on','a2',60,110,'A'],[0.75,'on','b2',67,80,'B'],[1.15,'off','a1'],[1.25,'off','a2'],[1.35,'off','b1'],[1.5,'off','b2'],[1.65,'on','a3',72,127,'A'],[1.95,'off','a3']];
 for(const e of S){if(e[1]==='on')engine.noteOn(e[2],e[3],e[4],{layer:e[5],time:e[0]});else engine.noteOff(e[2],e[0])}
 const wt={on:MosaicWT.S.on,live:MosaicWT.liveVoices()};
 const C=engine.ctx;OfflineAudioContext.prototype.suspend.call(C,0).then(()=>new Promise(r=>__ST0(r,250))).then(()=>OfflineAudioContext.prototype.resume.call(C));
 const buf=await C.startRendering();
 const L=buf.getChannelData(0),R=buf.getChannelData(1),all=new Float32Array(L.length*2);all.set(L);all.set(R,L.length);
 let pk=0,nan=0;for(const v of all){if(!Number.isFinite(v))nan++;else if(Math.abs(v)>pk)pk=Math.abs(v)}
 const h=[...new Uint8Array(await crypto.subtle.digest('SHA-1',all.buffer))].map(b=>b.toString(16).padStart(2,'0')).join('');
 const fp=[];for(let k=0;k<L.length;k+=4800){let a=0;for(let j=k;j<k+4800&&j<L.length;j++)a+=L[j]*L[j];fp.push(+Math.sqrt(a/4800).toFixed(5))}
 const b64=(()=>{const u=new Uint8Array(all.buffer);let t='';for(let i=0;i<u.length;i+=32768)t+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(t)})();
 return {raw:b64,hash:h,peak:+pk.toFixed(4),nan,name:st.name,fp,wt};
}"""
res = []
with sync_playwright() as p:
    b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    for it in items:
        t0 = time.time()
        ctx = b.new_context(); pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:120]))
        pg.add_init_script(INIT.replace('__STATE__', json.dumps(json.dumps(it['full']))))
        try:
            pg.goto(f'http://localhost:{port}/{page_name}'); pg.wait_for_timeout(1800)
            r = pg.evaluate(RENDER)
        except Exception as e:
            r = {'err': str(e)[:160]}
        if r.get('raw'):
            import base64,os
            os.makedirs(out_path+'.raw',exist_ok=True); open(f"{out_path}.raw/{it['i']}.f32",'wb').write(base64.b64decode(r.pop('raw')))
        r.update({'i': it['i'], 'want': it['name'], 'pageErrors': errs[:2], 'secs': round(time.time() - t0, 1)})
        res.append(r); ctx.close()
    b.close()
json.dump(res, open(out_path, 'w'))
print('rendered', len(res), 'errors', sum(1 for r in res if r.get('err')), 'silent', sum(1 for r in res if r.get('peak') == 0),
      'name-mismatch', sum(1 for r in res if r.get('name') and r['name'] != r['want']))
