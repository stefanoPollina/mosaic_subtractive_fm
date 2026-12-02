"""Trial 44 = trial 43 + BOUTIQUE formula bank (curated, full set, harmonic matrix) + boutique rack patches.
All edits land inside the Formula lab block, so Mosaic outside the marked blocks is untouched."""
import json, sys
SRC = 'mosaic-formula-trial-43.html'
OUT = 'mosaic-formula-trial-44.html'
DATA = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/bq/final.json'
s = open(SRC).read()
D = json.load(open(DATA))
BQ = [dict(n=P['n'], e=P['e'], p=P['p'], x=P['x'], g=P.get('g', 1), c=P['c'], f=P['fam'], r=P['reg'], m=P['mod'], t=P['tip'], k=1 if P['kind'] == 't' else 0) for P in D]

def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, (old[:80], n)
    s = s.replace(old, new)

# Racks (wired by name, never by position)
G, M = 'generation', 'modulation'
RACKS = {
 'bq_velvet': dict(t='Boutique: Velvet Brass & Shimmer Pad', wave='harmonic morph', mix='both', root=48, i=[['08-CS Velvet Brass',G,'depth',.9,32,.72,.6,-.22,'forward'],['Celestial Harmonic Halo',G,'depth',.85,64,.65,.55,.25,'ping-pong'],[10,M,'scan',.4,64,1,1,0,'forward']]),
 'bq_liquid': dict(t='Boutique: Liquid Pluck & Silk Sub', wave='formula only', mix='lab', root=48, i=[['Liquid Pluck',G,'depth',1,16,.78,.68,.12,'forward'],['Silk Sub & Tube Saturation',G,'depth',.85,16,.62,.4,-.08,'forward']]),
 'bq_dub': dict(t='Boutique: Berlin Tape Dub & Echo', wave='formula only', mix='lab', root=36, i=[['Berlin Minor 9th Dub Stab',G,'depth',1,16,.76,.52,.15,'forward'],[2,M,'feedback',.5,32,1,1,0,'ping-pong']]),
 'bq_seawall': dict(t='Boutique: Seawall & Rain', wave='harmonic morph', mix='both', root=24, i=[['Rain-Soaked Seawall Monolith',G,'depth',.95,32,.78,.65,-.18,'forward'],['Ghost-Vocal & Vinyl Rain',G,'depth',.85,64,.62,.55,.22,'ping-pong'],[10,M,'scan',.45,64,1,1,0,'forward']]),
 'bq_1987': dict(t="Boutique: '87 Digital Stack", wave='harmonic morph', mix='both', root=48, i=[["'87 Arithmetic Bell-Pad",G,'depth',.9,32,.72,.6,-.28,'forward'],['Morphing Alien Choir',G,'depth',.88,64,.68,.58,.28,'ping-pong'],[1,M,'filter',.4,32,1,1,0,'forward']]),
 'bq_sacred': dict(t='Boutique: Sacred Silk & Temple Ensemble', wave='formula only', mix='lab', root=48, i=[['Sarangi Sympathetic Silk',G,'depth',.9,32,.72,.55,-.2,'forward'],['Balafon Gourd Marimba',G,'depth',.85,16,.68,.62,.25,'forward'],['Departure Lounge Bell',G,'depth',.8,64,.6,.5,0,'ping-pong']]),
 'bq_organism': dict(t='Boutique: Organism & Industrial Sub', wave='formula only', mix='both', root=24, i=[['Organismic Choir Drone',G,'depth',.9,32,.7,.65,-.3,'ping-pong'],['Anvil Sub & Hydraulic Piston',G,'depth',.95,16,.78,.5,0,'forward'],[2,M,'feedback',.5,32,1,1,0,'forward']]),
 'bq_chamber': dict(t='Boutique: Neo-Classical Chamber & Felt Piano', wave='harmonic morph', mix='both', root=48, i=[['Prepared Felt Piano',G,'depth',.92,16,.76,.55,0,'forward'],['Dawnlight String Quartet',G,'depth',.88,64,.68,.6,-.24,'forward'],['Celesta & Glass Music Box Tines',G,'depth',.8,32,.55,.5,.26,'ping-pong']]),
 'bq_soundbath': dict(t='Ceremonial: Gong Bath, Crystal Bowl & Tanpura', wave='formula only', mix='lab', root=36, i=[['Planetary Symphonic Gong Bronze Wash',G,'depth',.92,64,.74,.58,-.25,'ping-pong'],['Frosted Quartz Crystal Singing Bowl',G,'depth',.9,64,.7,.62,.25,'forward'],['Tanpura Infinite Sacred Overtone Drone',G,'depth',.85,64,.64,.55,0,'forward'],[10,M,'scan',.4,64,1,1,0,'forward']]),
 'bq_earth': dict(t='Ceremonial: Didgeridoo, Cedar Flute & Rainstick', wave='formula only', mix='lab', root=36, i=[['Eucalyptus Didgeridoo Circular Drone',G,'depth',.9,64,.72,.55,0,'forward'],['Native Cedar Flute Warm Heart-Breath',G,'depth',.88,32,.68,.6,-.26,'forward'],['Cactus Rainstick Seed & Pebble Cascade',G,'depth',.85,64,.58,.5,.28,'ping-pong']]),
 'bq_phasebeat': dict(t='Ceremonial: Phase-Beat Sanctuary & Ocean', wave='formula only', mix='lab', root=36, i=[['Twin-Sine Phase-Beat Sanctuary',G,'depth',.92,64,.74,.58,-.22,'forward'],['Earth Resonance Harmonic Temple',G,'depth',.9,64,.72,.62,.22,'ping-pong'],['Ceremonial Ocean Drum Rolling Wave Surf',G,'depth',.84,64,.6,.5,0,'forward'],[10,M,'scan',.35,64,1,1,0,'forward']]),
 'bq_monochord': dict(t='Ceremonial: Monochord, Alchemy Bowl & Chimes', wave='formula only', mix='lab', root=36, i=[['Monochord Overtone Table Harmonic Wash',G,'depth',.92,64,.74,.58,0,'forward'],['Ruby Alchemy Bowl High-Heart Sing',G,'depth',.9,64,.68,.62,-.26,'ping-pong'],['Sunlit Crystal Chimes',G,'depth',.85,32,.58,.55,.26,'forward'],[10,M,'scan',.35,64,1,1,0,'forward']]),
 'bq_shamanic': dict(t='Ceremonial: Tam-Tam Gong, Frame Drum & Chakapa', wave='formula only', mix='lab', root=24, i=[['Deep Chau Tam-Tam Bronze Eclipse',G,'depth',.94,64,.76,.6,-.2,'ping-pong'],['Bodhrán Frame Drum Deep Celtic Roll',G,'depth',.9,32,.72,.5,0,'forward'],['Chakapa Leaf Bundle Ceremonial Sweep',G,'depth',.84,64,.56,.55,.28,'forward']]),
 'bq_raga': dict(t='Ceremonial: Swarmandal, Aeolian Harp & Stream', wave='formula only', mix='lab', root=48, i=[['Swarmandal Indian Harp Raga Shimmer',G,'depth',.9,32,.72,.58,-.24,'forward'],['Aeolian Wind Harp Harmonic Breeze',G,'depth',.88,64,.68,.6,.24,'ping-pong'],['Sacred Mountain Stream & Crystal Drops',G,'depth',.82,64,.54,.5,0,'forward']]),
 'bq_zen': dict(t='Ceremonial: Shakuhachi, Koto & Tingsha', wave='formula only', mix='lab', root=48, i=[['Japanese Shakuhachi Zen Bamboo & Breath',G,'depth',.9,64,.72,.58,-.22,'forward'],['Japanese Koto Paulownia Wood Pluck',G,'depth',.88,32,.68,.6,.24,'forward'],['Tibetan Tingsha Clearing Prayer Cymbals',G,'depth',.82,64,.52,.55,0,'ping-pong']]),
 'bq_cosmicgong': dict(t='Ceremonial: Sun-Crested Gong, Overtone Choir & Thunder-Sheet', wave='formula only', mix='lab', root=24, i=[['Sun-Crested Golden-Ratio Symphonic Gong',G,'depth',.94,64,.76,.6,-.24,'ping-pong'],['Harmonic Overtone Cathedral Vowel Choir',G,'depth',.9,64,.7,.62,.24,'forward'],['Shamanic Flexible Bronze Thunder-Sheet',G,'depth',.86,64,.64,.55,0,'forward'],[10,M,'scan',.35,64,1,1,0,'forward']]),
}
names = {P['n'] for P in BQ}
for k, R in RACKS.items():
    for inst in R['i']:
        assert isinstance(inst[0], int) or inst[0] in names, (k, inst[0])

# 1) data + state at the top of the Formula lab scope
rep('const originalNames=["Phase Recoil"',
    '/*BQ{*/let BQ0=1e9;const BQT=new Set(),BQ=' + json.dumps(BQ, ensure_ascii=False, separators=(',', ':')) +
    ',BQR=' + json.dumps(RACKS, ensure_ascii=False, separators=(',', ':')) + ';/*}BQ*/const originalNames=["Phase Recoil"')

# 2) library labels
rep("function family(i){return i>=152?'Psy engine'", "function family(i){return i>=BQ0?BQ[i-BQ0].f:i>=152?'Psy engine'")
rep("function category(i){let n=names[i].toLowerCase();", "function category(i){if(i>=BQ0)return BQ[i-BQ0].c;let n=names[i].toLowerCase();")
rep("function famTag(f){return f>=152?", "function famTag(f){return f>=BQ0?escapeNote(BQ[f-BQ0].f).toUpperCase()+' · '+escapeNote(BQ[f-BQ0].c).toUpperCase():f>=152?")

# 3) inspector / controls
rep("function temporalControls(m){if(m.f>=152)return psyInspector(m);",
    "function temporalControls(m){if(m.f>=BQ0&&!BQT.has(m.f))return '';if(m.f>=152&&m.f<BQ0)return psyInspector(m);")
rep("<small>${m.f>=152?'Psy engine · '", "<small>${m.f>=BQ0?escapeNote(BQ[m.f-BQ0].f+' · '+BQ[m.f-BQ0].c):m.f>=152?'Psy engine · '")
rep('<p class=note>${m.f>=152?"Psy engine voice',
    '<p class=note>${m.f>=BQ0?(BQT.has(m.f)?"Boutique time composition · macro and grain shape it":"Boutique voice · envelope, z-motion and echo built in · coefficient offsets z"):m.f>=152?"Psy engine voice')
rep("function psyLockSource(){if(selected>=PSY_N0&&", "function psyLockSource(){if(selected>=PSY_N0&&selected<BQ0&&")
rep("x.f>=PSY_N0&&!PSY[x.f-PSY_N0].layers", "x.f>=PSY_N0&&x.f<BQ0&&!PSY[x.f-PSY_N0].layers")
rep("let a=new Float32Array(512);if(m.f>=152){",
    "let a=new Float32Array(512);if(m.f>=BQ0&&!BQT.has(m.f)){const fn=bqFn(m.f-BQ0);for(let i=0;i<a.length;i++){const v=fn(2*i/a.length-1,Math.max(0,Math.min(1,m.coef)));a[i]=Number.isFinite(v)?v:0}}else if(m.f>=152&&m.f<BQ0){")

# 4) racks load by name
rep("function loadAlphaPatch(key){if(!key)return;", "function loadAlphaPatch(key){if(!key)return;if(BQR[key])return loadBqRack(key);")

# 5) registration after the psy bank, plus worklet helpers
rep("function isTemporal(f){return (f>=111&&f<126)||(f>=146&&f<152)}",
    "/*BQ{*/BQ0=names.length;BQ.forEach((P,j)=>{const i=BQ0+j;names.push(P.n);equations.push(P.e);if(P.k){BQT.add(i);profiles.push([120,10,48])}else{voiceProfiles[i]=P.p;profiles.push([120,Math.max(1,P.p[1]<0?-P.p[1]:16),P.p[7]])}"
    "performanceNotes[i]={number:i+1,register:P.r||'Play anywhere',modulation:P.m||'Coefficient / built-in motion',tip:P.t||'',batch:P.f+' · '+P.c}});"
    "for(const [k,R] of Object.entries(BQR))alphaPatches.push([k,R.t]);"
    "function bqFn(j){const C=bqFn.c||(bqFn.c={});if(!C[j]){try{C[j]=new Function('x','z','const {sin,cos,tan,tanh,exp,abs,floor,round,pow,sqrt,max,min,asin,acos,atan,sign,log,PI}=Math;const pi=PI,fract=a=>a-floor(a);return ('+BQ[j].e+');')}catch(e){C[j]=()=>0}}return C[j]}"
    "function loadBqRack(key){const R=BQR[key];libCur='p:'+key;rack=R.i.map(([nm,mode,dest,depth,cycle,level,coef,pan,dir])=>({id:++serial,f:typeof nm==='number'?nm:BQ0+BQ.findIndex(P=>P.n===nm),mode,target:0,dest,depth,cycle,level,coef,pan,direction:dir,on:true}));"
    "$('bpm').value=120;bridge.setTempo(120);$('wave').value=R.wave;$('inversion').value=0;$('mix').value=R.mix;$('root').value=R.root;if(held)note=R.root;reset++;render();$('status').textContent='Loaded '+R.t}"
    "function bqVoice(st,m,fd,vz,vg,b,bpm,sr){if(BQT.has(m.f)){const y=m.fn?temporalSample(m.fn,st.age,m.macro||5,m.grainHz||30,m.direction):0;return Number.isFinite(y)?y:0}const j=m.f-BQ0,C=bqVoice.c||(bqVoice.c={});let fn=C[j];if(!fn){try{fn=new Function('x','z','const {sin,cos,tan,tanh,exp,abs,floor,round,pow,sqrt,max,min,asin,acos,atan,sign,log,PI}=Math;const pi=PI,fract=a=>a-floor(a);return ('+BQE[j]+');')}catch(e){fn=()=>0}C[j]=fn}"
    "const u=2*st.x-1,E=.06;let y=fn(u,vz);if(u>1-E){const t=(u-1+E)/E*.5;y=(1-t)*y+t*fn(u-2,vz)}else if(u<E-1){const t=(E-1-u)/E*.5;y=(1-t)*y+t*fn(u+2,vz)}if(!Number.isFinite(y))y=0;if(fd)return y;y*=vg*BQG[j];const X=BQX[j];if(X){const N=Math.max(1,Math.round(sr*60/bpm*X[0]));if(!st.bqe||st.bqe.length!==N){st.bqe=new Float32Array(N);st.bqp=0}const o=st.bqe[st.bqp];st.bqe[st.bqp]=Math.tanh(y+X[1]*o);st.bqp=(st.bqp+1)%N;y+=X[2]*o}return y}/*}BQ*/"
    "function isTemporal(f){return (f>=111&&f<126)||(f>=146&&f<152)||BQT.has(f)}")
rep("const worklet=`${isTemporal.toString()};",
    "const worklet=`const BQ0=${BQ0},BQT=new Set(${JSON.stringify([...BQT])}),BQE=${JSON.stringify(BQ.map(P=>P.k?'0':P.e))},BQG=${JSON.stringify(BQ.map(P=>P.g))},BQX=${JSON.stringify(BQ.map(P=>P.x))};${bqVoice.toString()};${isTemporal.toString()};")

# 6) worklet dispatch
rep("if(m.f>=152){y=psyVoice(", "if(m.f>=BQ0){y=bqVoice(st,m,foundation,vz,vg,b,bpm,sampleRate)}else if(m.f>=152){y=psyVoice(")
rep("||m.f>=152){sl=NaN}", "||(m.f>=152&&m.f<BQ0)){sl=NaN}")

open(OUT, 'w').write(s)
print('wrote', OUT, len(s), 'bytes;', len(BQ), 'boutique entries,', len(RACKS), 'racks')
