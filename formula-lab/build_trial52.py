"""Trial 52 = trial 51 + drop-down New group and QUAD ENGINE tags + level/load fixes.
Trial 51 = trial 50 + 59 engine-showcase Mosaic presets (from the makeBase notes), presets using all four engines get a small QUAD ENGINE tag
in the preset list and in ABOUT THIS PRESET. All additions in marked blocks; existing presets untouched."""
import json
SRC, OUT = 'mosaic-formula-trial-50.html', 'mosaic-formula-trial-52.html'
s = open(SRC).read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (old[:90], n); s = s.replace(old, new)

RENAME = {
 'Velvet Sub-Moog Solo Lead': 'Velvet Sub Ladder Solo Lead',
 '1991 Orbital Rave Hoover': '1991 Hardcore Rave Hoover',
 '1987 Hybrid Fantasia Bell-Pad': '1987 Hybrid Bell-Pad',
 'Binaural Theta Crystal Choir': 'Phase-Beat Crystal Choir',
 'Ceremonial Waterphone & Mist': 'Ceremonial Hydro-Glass & Mist',
 'High-Voltage Tesla Arc Seq': 'High-Voltage Coil Arc Seq',
}
P = json.load(open('/home/claude/sc/showcase.json'))

# ---- trial 52: lighter versions of the heaviest presets, and level trims so chords stay under full scale ----
TRIM2 = {'Van Der Pol Risset Shepard Drift', 'Continuum Mosaic Quad Symphony #80', 'Elysian Hyperspace Choir Pad',
         'Quantum Quartz Bell-Harp', 'Quad-Engine Gong & Crystal Temple', 'Bio-Telemetry Mirror-Grain Swarm'}
TRIM1 = {'93 Warehouse Filter-Gate Dub Stab'}
GAIN = {'Continuum Mosaic Quad Symphony #80': 0.86, 'Elysian Hyperspace Choir Pad': 0.80, 'Quad-Engine Gong & Crystal Temple': 0.84,
        'Quantum Quartz Bell-Harp': 0.89, 'Bio-Telemetry Mirror-Grain Swarm': 0.95}
def _trim(o, formula_mono):
    t = o.setdefault('top', {})
    if t.get('unison', 1) > 2: t['unison'] = 2
    if t.get('polyphony', 8) > 6: t['polyphony'] = 6
    w = t.get('wtLab') or {}
    if w.get('on'): w['unison'] = 1; w['poly'] = min(w.get('poly', 8), 6)
    f = t.get('formulaLab') or {}
    if formula_mono and f.get('on'): f['voices'] = 1
def _gain(o, k):
    for L in (o.get('layers') or {}).values(): L['level'] = round(L.get('level', 0.8) * k, 3)
    t = o.get('top', {})
    if t.get('wtLab'): t['wtLab']['level'] = round(t['wtLab'].get('level', 0.6) * k, 3)
    if t.get('formulaLab'): t['formulaLab']['volume'] = round(t['formulaLab'].get('volume', 0.25) * k, 3)
for p in P:
    if p['name'] in TRIM2: _trim(p['o'], True)
    if p['name'] in TRIM1: _trim(p['o'], False)
    if p['name'] in GAIN: _gain(p['o'], GAIN[p['name']])
assert TRIM2 | TRIM1 | set(GAIN) <= {p['name'] for p in P}

existing = set()
import re
for m in re.finditer(r"preset\('([^']+)'", s): existing.add(m.group(1))
names = []
for p in P:
    p['name'] = RENAME.get(p['name'], p['name'])
    assert p['name'] not in existing, ('clashes with an existing preset', p['name'])
    names.append(p['name'])
    t = p['o'].get('top', {})
    w = t.get('wtLab')
    if w and w.get('motion'):                       # Mosaic's WAVE motion: steps on a 0-10 scale, targets as {dest, depth}
        M = w['motion']; M['mode'] = 'all'
        for L in M.get('lanes', []):
            if L.get('unit') == 'u': L['steps'] = [round(v * 10, 2) for v in L['steps']]
            L['targets'] = [x if isinstance(x, dict) else {'dest': x, 'depth': 1} for x in L.get('targets', [])]
    if 'seq' in p['o']: p['o']['seq'].pop('ccMap', None)
    fx = p['o'].get('fx', {})
    if 'gcPitch' in fx and fx['gcPitch'] > 2: fx['gcPitch'] = {7: 1.498, 12: 2}.get(fx['gcPitch'], 2)   # GRAIN pitch is a ratio (-OCT / UNISON / +5TH / +OCT)

HELPER = r'''/*F{*/function mosaicShowcase(s,cat,o){const C={'Ceremonial':'Atmosphere','Brass & Keys':'Keys','Cinematic':'Soundscape','Strings & Pads':'Pad','Pads':'Pad','Plucks & Arps':'Pluck','Leads':'Lead','Leads & Rave':'Lead','Chords & Stabs':'Pluck','Bass':'Bass'};
  s.category=C[cat]||'Experimental';const t=o.top||{};['unison','detune','polyphony','glide'].forEach((k)=>{if(t[k]!=null)s[k]=t[k];});
  if(t.wtLab)s.wtLab=JSON.parse(JSON.stringify(t.wtLab));if(t.formulaLab)s.formulaLab=JSON.parse(JSON.stringify(t.formulaLab));
  if(t.lfo)t.lfo.forEach((c,i)=>{if(s.lfo[i])Object.assign(s.lfo[i],c);});
  if(t.lfoSeq){const q=Object.assign({},t.lfoSeq),g=q.grid||[];q.grid=Array.from({length:64},(_,k)=>g.length?g[k%g.length]:0);s.lfoSeq=q;}
  ['A','B'].forEach((L)=>{const p=o.layers&&o.layers[L];if(!p)return;const q=JSON.parse(JSON.stringify(p));if(q.fmMode==='phase')q.fmMode='pd';if(q.pdCurve==='res')q.pdCurve='res1';s.layers[L]=layer(q);});
  if(o.mod)s.mod=o.mod.map((m)=>Object.assign({},m));if(o.fx)Object.assign(s.fx,o.fx);if(o.seq)Object.assign(s.seq,o.seq);oscFilterDefaults(s);}
/*}F*/'''
rep('const FACTORY = [', HELPER + 'const FACTORY = [')
entries = ',\n'.join("  preset(%s, (s) => mosaicShowcase(s, %s, %s))" % (json.dumps(p['name']), json.dumps(p['cat']), json.dumps(p['o'], separators=(',', ':'))) for p in P)
rep("\n/*}F*/\n];\n\nconst BANK = [];", ",\n" + entries + "\n/*}F*/\n];\n\nconst BANK = [];")

ANCHOR = '<!--F{--><script id="formula-hooks">'
def is_quad(p):
    t=p['o'].get('top',{});ly=p['o'].get('layers',{})
    return bool((t.get('wtLab') or {}).get('on') and (t.get('formulaLab') or {}).get('on') and all((ly.get(k) or {}).get('enabled') for k in 'AB'))
quad=[p['name'] for p in P if is_quad(p)]
EXTRA=json.load(open('boutique/engine-tags-52.json'))   # 3-engine presets across the whole bank (from a load-every-preset scan) and the 13 trial-45 presets
ICON = r'''<!--F{--><style id="quad-css">.qe-tag{display:inline-block;margin-left:6px;padding:1px 5px;font-size:8px;letter-spacing:.8px;line-height:normal;color:rgb(160,165,175);border:1px solid rgb(58,61,66);border-radius:4px;vertical-align:baseline;white-space:nowrap}</style><script id="quad-tag">
(function(){
  const Q=new Set(__QUAD__),T=new Set(__TRI__);window.MOSAIC_QUAD=Q;window.MOSAIC_TRI=T;window.MOSAIC_NEW=new Set(__NEW__);
  const nameOf=(e)=>(e.firstChild&&e.firstChild.nodeType===3?e.firstChild.textContent:e.textContent).trim();
  const tag=(n)=>{const t=document.createElement('span');t.className='qe-tag';const q=Q.has(n);t.textContent=q?'QUAD ENGINE':'3 ENGINE';t.title=q?'Uses Layer A, Layer B, Wave and Formula together':'Uses three of the four engines (Layer A, Layer B, Wave, Formula)';return t};
  const has=(n)=>Q.has(n)||T.has(n);
  function mark(){for(const nm of document.querySelectorAll('.bk-r .bk-nm')){const k=nameOf(nm);if(nm.querySelector('.qe-tag')||!has(k))continue;nm.appendChild(tag(k))}
    const n=document.querySelector('.bka-nm');if(n){const k=nameOf(n),e=n.querySelector('.qe-tag');if(e&&!has(k))e.remove();else if(e&&e.textContent!==(Q.has(k)?'QUAD ENGINE':'3 ENGINE')){e.replaceWith(tag(k))}else if(!e&&has(k))n.appendChild(tag(k))}}
  setInterval(mark,500);
})();
</script><!--}F-->'''.replace('__QUAD__', json.dumps(quad)).replace('__TRI__', json.dumps(EXTRA['tri'])).replace('__NEW__', json.dumps(names + EXTRA['new45'] + [n + ' · Psy' for n in EXTRA['new45']]))
print(len(quad),'quad-engine presets')
rep(ANCHOR, ICON + ANCHOR)

# ---- drop-down: a NEW group under LIBRARY, and QUAD ENGINE tags on menu rows (marked blocks inside the menu code) ----
import re as _re
m = _re.search(r"\n    'User': \[170, [^\n]*\n", s); assert m
s = s[:m.end()-1] + """/*F{*/\n    'New': [18, '<path d="M9 3.5c.5 3.2 2.4 5.1 5.5 5.5-3.1.4-5 2.3-5.5 5.5-.5-3.2-2.4-5.1-5.5-5.5 3.1-.4 5-2.3 5.5-5.5z"/><path d="M15.5 2.5v3.4M13.8 4.2h3.4M15 13.5v2.6M13.7 14.8h2.6"/>'],/*}F*/""" + s[m.end()-1:]
rep("if (buckets.has('Imported')) cats.push({ key: 'Imported', rows: buckets.get('Imported') });",
    "if (buckets.has('Imported')) cats.push({ key: 'Imported', rows: buckets.get('Imported') });/*F{*/if(window.MOSAIC_NEW){const nw=all.filter((e)=>!e.user&&window.MOSAIC_NEW.has(e.name));if(nw.length)cats.push({key:'New',rows:nw});}/*}F*/")
rep("if (keysOnly(r.e)) it.append(keysIcon(r.e)); b.append(it); }",
    "if (keysOnly(r.e)) it.append(keysIcon(r.e));/*F{*/if(window.MOSAIC_QUAD&&window.MOSAIC_QUAD.has(r.e.name)){const q=el('span','qe-tag','QUAD ENGINE');q.title='Uses Layer A, Layer B, Wave and Formula together';it.append(q);}else if(window.MOSAIC_TRI&&window.MOSAIC_TRI.has(r.e.name)){const q=el('span','qe-tag','3 ENGINE');q.title='Uses three of the four engines (Layer A, Layer B, Wave, Formula)';it.append(q);}/*}F*/ b.append(it); }")

# ---- Formula: switch off when the next preset has no Formula settings (only if a preset switched it on), and idle when silent ----
rep("applyPreset(st){const j=st&&st.formulaLab?JSON.stringify(st.formulaLab):'';if(!j||j===lastApplied)return;lastApplied=j;applyLab(JSON.parse(j))},",
    "applyPreset(st){const j=st&&st.formulaLab?JSON.stringify(st.formulaLab):'';if(!j){if(presetOn&&FE.on){presetOn=false;lastApplied='';FE.on=false;for(const v of voices){v.note=null;v.id=null}held=false;$('hold').classList.remove('active');sync();paintEngine()}else presetOn=false;return}if(j===lastApplied)return;lastApplied=j;const a=JSON.parse(j);presetOn=!!a.on;applyLab(a)},")
rep("async setEngine(on,mode){", "async setEngine(on,mode){presetOn=false;")
rep("function applyLab(a){", "let presetOn=false;function applyLab(a){")
rep("process(i,o){let out=o[0],T=2*Math.PI",
    "process(i,o){const out0=o[0];if(this.note===null&&this.env<1e-4&&(this.qz|0)>32){for(const ch of out0)ch.fill(0);return true}const r=this.process0(i,o);let mx=0;const c0=out0[0];for(let k=0;k<c0.length;k+=2){const v=c0[k];if(v>mx)mx=v;else if(-v>mx)mx=-v}this.qz=(this.note===null&&mx<1e-5)?(this.qz|0)+1:0;return r}process0(i,o){let out=o[0],T=2*Math.PI")

open(OUT, 'w').write(s); print('wrote', OUT, len(s), len(P), 'showcase presets')
