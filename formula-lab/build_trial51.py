"""Trial 51 = trial 50 + 59 engine-showcase Mosaic presets (from the makeBase notes), each marked with a SHOWCASE icon
in the preset list and in ABOUT THIS PRESET. All additions in marked blocks; existing presets untouched."""
import json
SRC, OUT = 'mosaic-formula-trial-50.html', 'mosaic-formula-trial-51.html'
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
ICON = r'''<!--F{--><style id="showcase-css">.sc-ico{display:inline-flex;align-items:center;margin-left:7px;color:#4fd1c5;vertical-align:-3px;filter:drop-shadow(0 0 3px rgba(79,209,197,.45))}.sc-ico svg{display:block;width:15px;height:15px}
.bk-chip.sc-chip{color:#4fd1c5;border-color:rgba(79,209,197,.55)}.bk-chip.sc-chip svg{width:13px;height:13px;vertical-align:-2px}.bk-chip.sc-chip.sc-on{background:#4fd1c5;color:#0d1416;border-color:#4fd1c5}
#bkChips.sc-on .bk-chip.on:not(.sc-chip){background:transparent;color:inherit;opacity:.7}.bk-list.sc-only .bk-r:not(:has(.sc-ico)){display:none}.bk-list.sc-only .bk-h.sc-empty{display:none}.bk-list.sc-only .bk-h span{display:none}
.bka-sc{display:inline-flex;align-items:center;margin-left:7px;color:#4fd1c5;vertical-align:-2px;filter:drop-shadow(0 0 3px rgba(79,209,197,.45))}</style><script id="showcase-icon">
(function(){
  const SET=new Set(__NAMES__);window.MOSAIC_SHOWCASE=SET;
  const SVG='<svg viewBox="0 0 12 12" width="12" height="12" aria-hidden="true"><path d="M6 .8l4.5 2.6v5.2L6 11.2 1.5 8.6V3.4z" fill="none" stroke="currentColor" stroke-width="1.1" stroke-linejoin="round"/><circle cx="6" cy="6" r="1.7" fill="currentColor"/></svg>';
  function mark(){for(const nm of document.querySelectorAll('.bk-r .bk-nm')){if(nm.querySelector('.sc-ico'))continue;const t=(nm.firstChild&&nm.firstChild.nodeType===3?nm.firstChild.textContent:nm.textContent).trim();
    if(!SET.has(t))continue;const i=document.createElement('span');i.className='sc-ico';i.title='A good example of what Mosaic’s engines can do';i.setAttribute('aria-label','Engine example');i.innerHTML=SVG;nm.appendChild(i)}
    const n=document.querySelector('.bka-nm');if(n&&!n.querySelector('.bka-sc')&&SET.has(n.textContent.trim())){const b=document.createElement('span');b.className='bka-sc';b.innerHTML=SVG;b.title='A good example of what Mosaic’s engines can do';n.appendChild(b)}}
  let only=false;
  function chip(){const c=document.getElementById('bkChips');if(!c)return;let b=c.querySelector('.sc-chip');
    if(!b){b=document.createElement('button');b.type='button';b.className='bk-chip sc-chip';b.title='Show only presets marked with this icon';b.innerHTML=SVG;b.setAttribute('aria-label','Show only presets marked with this icon');
      const fav=[...c.children].find(x=>/FAV/.test(x.textContent));fav?fav.after(b):c.appendChild(b);
      b.addEventListener('click',(e)=>{e.stopPropagation();only=!only;if(only){const all=[...c.children].find(x=>x.textContent.trim()==='ALL');if(all&&!all.classList.contains('on'))all.click()}apply()});}
    if(!c.dataset.scHook){c.dataset.scHook=1;c.addEventListener('click',(e)=>{const t=e.target.closest('.bk-chip');if(t&&!t.classList.contains('sc-chip')&&only){only=false;apply()}})}}
  function apply(){const c=document.getElementById('bkChips'),l=document.querySelector('.bk-list');if(!c||!l)return;
    const b=c.querySelector('.sc-chip');if(b)b.classList.toggle('sc-on',only);c.classList.toggle('sc-on',only);l.classList.toggle('sc-only',only);
    if(only){let h=null,n=0;const fin=()=>{if(h)h.classList.toggle('sc-empty',!n)};for(const e of l.children){if(e.classList.contains('bk-h')){fin();h=e;n=0}else if(e.querySelector('.sc-ico'))n++}fin()}}
  setInterval(()=>{mark();chip();if(only)apply()},500);
})();
</script><!--}F-->'''.replace('__NAMES__', json.dumps(names))
rep(ANCHOR, ICON + ANCHOR)
open(OUT, 'w').write(s); print('wrote', OUT, len(s), len(P), 'showcase presets')
