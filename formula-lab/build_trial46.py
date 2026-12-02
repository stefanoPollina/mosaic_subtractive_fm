"""Trial 46 = trial 45 + Formula's sound list as a WAVE-style menu that opens over its own panel with full titles."""
SRC, OUT = 'mosaic-formula-trial-45.html', 'mosaic-formula-trial-46.html'
s = open(SRC).read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (old[:90], n); s = s.replace(old, new)

# markup: the list, search and filters move into an overlay; the card keeps a one-line current-sound button
rep('   <div class=fp-two><select id=libraryCategory></select><select id=libraryFamily></select></div>\\n   <input id=librarySearch type=search placeholder=\\"Find a formula\\">\\n   <div class=fp-list id=fpList role=listbox aria-label=\\"Formula presets\\"></div>\\n',
    '   <div class=fp-two hidden><select id=libraryCategory></select><select id=libraryFamily></select></div>\\n   <button id=fpOpen class=fp-open type=button title=\\"Browse every Formula sound\\"><span id=fpCur>Choose a sound</span><b>\\u25be</b></button>\\n')
rep('<div class=fp-grid>\\n',
    '<div class=fp-grid>\\n<div class=fp-drop id=fpDrop hidden><div class=fp-dh><span class=fp-dt>FORMULA SOUNDS</span><input id=librarySearch type=search placeholder=\\"Find a formula\\"><small id=fpCount></small><button id=fpClose class=fp-nav type=button title=\\"Close (Esc)\\">\\u2715</button></div><div class=fp-list id=fpList role=listbox aria-label=\\"Formula presets\\"></div></div>\\n')
# styles
rep('max-width:150px}\\n";\nconst FORMULA_LAB_HTML',
    'max-width:150px}\\n'
    '.fp-grid{position:relative}.fp-drop{position:absolute;left:0;top:0;bottom:0;width:min(620px,100%);z-index:40;display:flex;flex-direction:column;gap:6px;padding:8px;background:#0b0c0e;border:1px solid var(--accent);border-radius:10px;box-shadow:0 10px 34px rgba(0,0,0,.7)}.fp-drop[hidden]{display:none}'
    '.fp-dh{display:flex;gap:8px;align-items:center}.fp-dh input{flex:1;min-width:0}.fp-dt{font-size:10px;letter-spacing:.16em;color:var(--accent);font-weight:700;white-space:nowrap}.fp-dh small{color:var(--dim);font-size:9px;white-space:nowrap}'
    '.fp-drop .fp-list{flex:1;min-height:0}.fp-drop .fp-it{white-space:normal;overflow:visible;text-overflow:clip;padding:4px 10px;font-size:11.5px}'
    '.fp-open{width:100%;display:flex;justify-content:space-between;align-items:center;gap:8px;text-align:left;padding:7px 9px;background:#090a0c;color:var(--text);border:1px solid var(--line-2);border-radius:6px;font-size:11px;cursor:pointer}.fp-open:hover{border-color:var(--accent)}.fp-open span{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.fp-open b{color:var(--accent);font-weight:400}'
    '.fp-lib{flex:none;min-height:0}.fp-two[hidden]{display:none}\\n";\nconst FORMULA_LAB_HTML')

# grouped menu: CURATED first, then the boutique categories, MATRIX, the original families, rack patches
rep("let ids=filtered(),sel=$('presetChoice');sel.innerHTML=ids.map(",
    "let ids=filtered(),sel=$('presetChoice');const gOf=i=>typeof i==='string'?'Rack patches':i>=MX0?'Matrix · 24 variants each':i>=BQ0?(BQ[i-BQ0].f==='Boutique · Curated'?'Curated · '+BQ[i-BQ0].c:'Boutique · '+BQ[i-BQ0].c):family(i),"
    "gR=g=>g.startsWith('Curated')?0:g.startsWith('Boutique')?1:g.startsWith('Matrix')?2:g==='Rack patches'?4:3,G=new Map();for(const i of ids){const g=gOf(i);if(!G.has(g))G.set(g,[]);G.get(g).push(i)}"
    "const opt=");
rep(").join('');sel.value=ids.includes(libCur)?String(libCur):'';",
    ";sel.innerHTML=[...G.entries()].sort((a,b)=>gR(a[0])-gR(b[0])).map(([g,a])=>`<optgroup label=\"${escapeNote(g)}\">${a.map(opt).join('')}</optgroup>`).join('');"
    "{const c=typeof libCur==='string'?(alphaPatches.find(p=>'p:'+p[0]===libCur)||[0,''])[1]:names[libCur];const e=$('fpCur');if(e&&c)e.textContent=c;const n=$('fpCount');if(n)n.textContent=ids.length+' sounds'}"
    "sel.value=ids.includes(libCur)?String(libCur):(libCur>=MX0&&ids.includes(MX0+((libCur-MX0)/24|0)*24)?String(MX0+((libCur-MX0)/24|0)*24):'');")
# open / close
rep("$('fpList').addEventListener('click',e=>{const b=e.target.closest('.fp-it');if(!b)return;const s=$('presetChoice');s.value=b.dataset.v;s.dispatchEvent(new Event('change'));fpMark(true)});",
    "$('fpList').addEventListener('click',e=>{const b=e.target.closest('.fp-it');if(!b)return;const s=$('presetChoice');s.value=b.dataset.v;s.dispatchEvent(new Event('change'));fpMark(true);$('fpDrop').hidden=true});"
    "$('fpOpen').onclick=()=>{$('fpDrop').hidden=false;fpMark(true);$('librarySearch').focus()};$('fpClose').onclick=()=>{$('fpDrop').hidden=true};"
    "$('fpDrop').addEventListener('keydown',e=>{if(e.key==='Escape'){e.stopPropagation();$('fpDrop').hidden=true;$('fpOpen').focus()}});")
open(OUT, 'w').write(s); print('wrote', OUT, len(s))
