"""Trial 51 = trial 50 + 59 engine-showcase Mosaic presets (from the makeBase notes), each marked with a SHOWCASE icon
in the preset list and in ABOUT THIS PRESET. All additions in marked blocks; existing presets untouched."""
import json
SRC, OUT = 'mosaic-formula-trial-50.html', 'mosaic-formula-trial-51.html'
s = open(SRC).read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (old[:90], n); s = s.replace(old, new)

RENAME = {
    '94 Spiral Acid-Tekno Gate Squelch': '94 Free-Party Acid-Tekno Gate Squelch',
 'Velvet Sub-Moog Solo Lead': 'Velvet Sub Ladder Solo Lead',
 '1991 Orbital Rave Hoover': '1991 Hardcore Rave Hoover',
 '1987 Hybrid Fantasia Bell-Pad': '1987 Hybrid Bell-Pad',
 'Binaural Theta Crystal Choir': 'Phase-Beat Crystal Choir',
 'Ceremonial Waterphone & Mist': 'Ceremonial Hydro-Glass & Mist',
 'High-Voltage Tesla Arc Seq': 'High-Voltage Coil Arc Seq',
}
P = json.load(open('/home/claude/sc/showcase.json'))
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
ICON = r'''<!--F{--><style id="showcase-css">.sc-ico{display:inline-flex;align-items:center;margin-left:6px;color:var(--accent,#e2a84a);vertical-align:-1px}.sc-ico svg{display:block}
.bka-sc{display:inline-flex;align-items:center;gap:5px;font-size:9px;letter-spacing:.14em;color:var(--accent,#e2a84a);border:1px solid var(--accent,#e2a84a);border-radius:4px;padding:2px 6px;margin-left:6px;vertical-align:2px}</style><script id="showcase-icon">
(function(){
  const SET=new Set(__NAMES__);window.MOSAIC_SHOWCASE=SET;
  const SVG='<svg viewBox="0 0 12 12" width="12" height="12" aria-hidden="true"><path d="M6 .8l4.5 2.6v5.2L6 11.2 1.5 8.6V3.4z" fill="none" stroke="currentColor" stroke-width="1.1" stroke-linejoin="round"/><circle cx="6" cy="6" r="1.7" fill="currentColor"/></svg>';
  function mark(){for(const nm of document.querySelectorAll('.bk-r .bk-nm')){if(nm.querySelector('.sc-ico'))continue;const t=(nm.firstChild&&nm.firstChild.nodeType===3?nm.firstChild.textContent:nm.textContent).trim();
    if(!SET.has(t))continue;const i=document.createElement('span');i.className='sc-ico';i.title='Engine showcase: built to show what Mosaic’s engines can do';i.setAttribute('aria-label','Engine showcase');i.innerHTML=SVG;nm.appendChild(i)}
    const n=document.querySelector('.bka-nm');if(n&&!n.querySelector('.bka-sc')&&SET.has(n.textContent.trim())){const b=document.createElement('span');b.className='bka-sc';b.innerHTML=SVG+'ENGINE SHOWCASE';n.appendChild(b)}}
  setInterval(mark,500);
})();
</script><!--}F-->'''.replace('__NAMES__', json.dumps(names))
rep(ANCHOR, ICON + ANCHOR)
open(OUT, 'w').write(s); print('wrote', OUT, len(s), len(P), 'showcase presets')
