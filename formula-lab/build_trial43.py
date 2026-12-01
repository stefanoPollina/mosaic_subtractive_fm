"""Trial 43: the Formula trial line plus the Fourier editor from fourier-module.js (fourier-dev), inlined so the roll-out is one file.
usage: python3 build_trial43.py <live index.html> <lab032.html> <lab worklet js> <lab meta json> <fourier-module.js> <out html>
"""
import subprocess, sys
live, labhtml, labw, labmeta, fmod, out = sys.argv[1:7]
subprocess.run(['python3', '/tmp/mh/w43/b36.py', live, labhtml, labw, labmeta, '/tmp/mh/w43/_t36.html'], check=True, capture_output=True)
s = open('/tmp/mh/w43/_t36.html', encoding='utf8').read()

def R(a, b, n=1):
    global s
    c = s.count(a); assert c == n, (a[:80], c); s = s.replace(a, b)

# the Fourier module, inlined before the wavetable core, and its hooks (the same hooks index.html has on fourier-dev)
MOD = open(fmod, encoding='utf8').read()
assert '</script' not in MOD
R('<script id="wt-core">', '<!--F{--><script id="fourier-module">' + MOD + '</script><!--}F--><script id="wt-core">')
R("const E={};", "const E={};/*F{*/if(root.FourierModule)root.FourierModule.engine(E,(A,P)=>fromHarmonics(A,P));/*}F*/")
R("fmRatio:2,motion:null};", "fmRatio:2,motion:null/*F{*/,harm:null/*}F*/};")
R("const waveSignature=()=>JSON.stringify([S.table,S.scan,S.M1,S.M2,S.M3,S.M4]);",
  "const waveSignature=()=>JSON.stringify([S.table,S.scan,S.M1,S.M2,S.M3,S.M4/*F{*/,S.table==='FOURIER'?S.harm:0/*}F*/]);")
R("root.__WT_STARTER_NAMES=new Set(starters.map(s=>s.name));",
  "root.__WT_STARTER_NAMES=new Set(starters.map(s=>s.name));/*F{*/if(root.FourierModule)root.FourierModule.tables({getS:()=>S,D,BANKJSON,bank,starters,starterByName,starterCfg,key:k});/*}F*/")
R("function syncUI(){if(!page)return;",
  "/*F{*/root.__WT_H={S,bank,sync(){syncUI()},changed(light){save();commit('harm');if(light)root.__WT_H.fallLater=true;else dirty=fallDirty=true;rebuildSoon()},fall(){if(root.__WT_H.fallLater){root.__WT_H.fallLater=false;dirty=fallDirty=true}}};/*}F*/function syncUI(){if(!page)return;")

# ON/OFF switches keep one width, so the controls beside them do not shift when clicked
SW = """<!--F{--><script id="switch-steady">(function(){function fix(){for(const s of document.querySelectorAll('.switch')){if(s.dataset.steady)continue;const t=s.textContent.trim();if(t==='ON'||t==='OFF'){s.dataset.steady='1';s.style.minWidth='43px'}}}document.addEventListener('click',()=>setTimeout(fix,0),true);window.addEventListener('load',()=>setTimeout(fix,500));setTimeout(fix,1500)})();</script><!--}F-->"""
R('<script id="user-safety">', SW + '<script id="user-safety">')

# the remaining visible "Alpha" wording in the Formula page (preset names were done in the page build)
_i = s.index('<script id="formula-engine">'); _j = s.index('</script>', _i)
_blk = s[_i:_j]
for _a, _b in [("Average (Alpha 001)", "Average"),
               ("Average: Alpha 001 carrier-plus-formula averaging", "Average: carrier-plus-formula averaging"),
               ("Average: Alpha 001 \\u2014 the carrier", "Average: the carrier"),
               ("Average = Alpha 001 carrier-plus-formula averaging", "Average = carrier-plus-formula averaging"),
               ("Cross-functional destinations (Alpha 001):", "Cross-functional destinations:"),
               ("<small>Alpha 001 patches / Patches</small>", "<small>Rack patches</small>"),
               ("['alpha','ALPHA']", "['alpha','CROSS']")]:
    assert _blk.count(_a) >= 1, _a
    _blk = _blk.replace(_a, _b)
s = s[:_i] + _blk + s[_j:]

open(out, 'w', encoding='utf8').write(s)
print('built', out, len(s))

# Formula: "Nonexistence — Endless Cascade": NONEXISTENCE's harmonic cascade climbing all the way to H32 (or the highest below Nyquist), then back down to H1, and round again
s = open(out, encoding='utf8').read()
for _a, _b in [(" if(id===14||id===15){const n=Math.floor(b*4)", " if(id===15&&st.aloop){const K=Math.max(2,Math.min(32,Math.floor(sr*.45/Math.max(1,hz)))),L=2*K-2,n=((Math.floor(b*4)%L)+L)%L,k=n<K?n:L-n;return .76*S((k+1)*x)*Math.pow(k+1,-.12)}\n if(id===14||id===15){const n=Math.floor(b*4)"),
               ("else if(m.variant==='alpha'&&m.f<17){y=alphaVoice(st,m.f,", "else if(m.variant==='alpha'&&m.f<17){st.aloop=m.loop?1:0;y=alphaVoice(st,m.f,"),
               ("const alphaPatches=[['startup','Aether Liquid Fractal Rack']].concat(originalNames.slice(0,17).map((n,i)=>['a'+i,tcName(n)]));",
                "const alphaPatches=[['startup','Aether Liquid Fractal Rack']].concat(originalNames.slice(0,17).map((n,i)=>['a'+i,tcName(n)]),[['a15e','Nonexistence \\u2014 Endless Cascade']]);"),
               ("else{const id=+key.slice(1);", "else if(key==='a15e'){wave='formula only';const m=alphaInstance(15,'generation','depth',.8,16);m.loop=true;rack=[m]}else{const id=+key.slice(1);"),
               ("` <small>· ${tcName(originalNames[m.f])}</small>`:''}`;", "` <small>· ${tcName(originalNames[m.f])}${m.loop?' · endless':''}</small>`:''}`;")]:
    assert s.count(_a) == 1, _a
    s = s.replace(_a, _b)
open(out, 'w', encoding='utf8').write(s)
print('endless cascade added')

# a saved or exported Mosaic preset keeps the Formula state (normalize() drops keys it does not know)
s = open(out, encoding='utf8').read()
_a = "  if (input && input.dnbOverlay && input.dnbOverlay.base) n.dnbOverlay = JSON.parse(JSON.stringify(input.dnbOverlay));\n  return n;"
assert s.count(_a) == 1
s = s.replace(_a, "  if (input && input.dnbOverlay && input.dnbOverlay.base) n.dnbOverlay = JSON.parse(JSON.stringify(input.dnbOverlay));/*F{*/if (input && input.formulaLab && typeof input.formulaLab === 'object') n.formulaLab = JSON.parse(JSON.stringify(input.formulaLab));/*}F*/\n  return n;")
open(out, 'w', encoding='utf8').write(s)
print('formula state kept in presets')
