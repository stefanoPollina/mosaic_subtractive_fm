import json, base64, subprocess, http.server, threading, functools, numpy as np
from playwright.sync_api import sync_playwright
h = functools.partial(http.server.SimpleHTTPRequestHandler, directory='/home/claude/retest'); h.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8846), h); threading.Thread(target=srv.serve_forever, daemon=True).start()
cases = [(dict(inst=i, excite=x, force=.5, size=.5, material=.6, decay=.5, level=.8, voices=6), [[0.0107, 'on', 'a', 36, 100], [0.4003, 'on', 'b', 43, 80], [1.2, 'off', 'a'], [1.5, 'off', 'b']], 3)
         for i in ['bowl', 'gong', 'framedrum', 'oceandrum', 'rainstick', 'handpan', 'kalimba', 'chimes', 'tingsha'] for x in ['strike', 'rub', 'breathe']]
node = """const {RECore}=require('/home/claude/retest/elements-dsp.js');const [p,ev,secs]=JSON.parse(process.argv[1]);const SR=48000,N=Math.round(secs*SR);
const c=new RECore(SR,0x5eed1234);c.setParams(p);const L=new Float32Array(N),R=new Float32Array(N);
const q=ev.map(e=>[Math.round(e[0]*SR)].concat(e.slice(1)));
for(let f0=0;f0<N;f0+=128){let pos=0;const n=128;while(q.length){const at=q[0][0]-f0;if(at>=n)break;const k=Math.max(pos,at);if(k>pos){c.render(L.subarray(f0),R.subarray(f0),pos,k-pos);pos=k}const e=q.shift();if(e[1]==='on')c.noteOn(e[2],e[3],e[4]);else c.noteOff(e[2])}
 if(pos<n){if(c.activeVoices()===0){}else c.render(L.subarray(f0),R.subarray(f0),pos,n-pos)}}
const o=new Float32Array(N*2);o.set(L);o.set(R,N);process.stdout.write(Buffer.from(o.buffer).toString('base64'))"""
with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(); pg.goto('http://127.0.0.1:8846/off.html'); worst = 0
    for prm, ev, secs in cases:
        a = np.frombuffer(base64.b64decode(pg.evaluate('([p,e,s]) => render(p,e,s)', [prm, ev, secs])), dtype=np.float32)
        b = np.frombuffer(base64.b64decode(subprocess.run(['node', '-e', node, json.dumps([prm, ev, secs])], capture_output=True, text=True, check=True).stdout), dtype=np.float32)
        d = float(np.abs(a - b).max()); worst = max(worst, d)
        print(f"{prm['inst']:10s} {prm['excite']:8s} peak {np.abs(a).max():.3f}  max difference {d:.3g}{'  (bit-identical)' if d == 0 else ''}")
    print('worst difference:', worst); br.close()
