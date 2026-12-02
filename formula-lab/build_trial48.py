"""Trial 48 = trial 47 + Formula's left column: RANDOM beside the arrows, ABOUT THIS SOUND and RECENT under the presets card."""
SRC, OUT = 'mosaic-formula-trial-47.html', 'mosaic-formula-trial-48.html'
s = open(SRC).read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (old[:90], n); s = s.replace(old, new)

rep('<button id=nextPreset class=fp-nav title=\\"Next\\">\\u25b6</button>',
    '<button id=nextPreset class=fp-nav title=\\"Next\\">\\u25b6</button><button id=randomPreset class=fp-nav title=\\"Load a random sound\\">RANDOM</button>')
rep('  </section>\\n </div>\\n <div class=\\"fp-col fp-mid\\">',
    '  </section>\\n  <section class=\\"card fp-about\\"><div class=ch><h3>About this sound</h3></div><div id=fpAbout class=fp-ab></div></section>\\n'
    '  <section class=\\"card fp-recent\\"><div class=ch><h3>Recent</h3><span class=r><button id=fpRecentClear class=fp-nav title=\\"Clear the list\\">CLEAR</button></span></div><div id=fpRecent class=\\"fp-list fp-rl\\"></div></section>\\n'
    ' </div>\\n <div class=\\"fp-col fp-mid\\">')
rep('.fp-two[hidden]{display:none}\\n";',
    '.fp-two[hidden]{display:none}'
    '.fp-ab{display:flex;flex-direction:column;gap:5px;max-height:118px;overflow:auto;scrollbar-width:thin;scrollbar-color:#3a3d42 transparent;font-size:10.5px;line-height:1.4;color:var(--text)}.fp-ab .t{font-size:12px;color:var(--accent);font-weight:600}.fp-ab .g{font-size:9px;letter-spacing:.12em;color:var(--dim);text-transform:uppercase}'
    '.fp-ab p{margin:0}.fp-ab p b{color:var(--dim);font-weight:600;letter-spacing:.06em;font-size:9px;text-transform:uppercase;margin-right:4px}.fp-ab .e{color:var(--dim)}'
    '#libraryDetail{display:none!important}.fp-lib .fp-kv{margin-top:0}.fp-recent{flex:1;min-height:130px;display:flex;flex-direction:column}.fp-rl{flex:1;min-height:60px}.fp-rl .fp-it{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.fp-rl .none{padding:8px;color:var(--dim);font-size:10px}\\n";')
# recent list, about card, random
rep('function choosePreset(i){if(i==null)return;',
    "let fpRec=[];try{fpRec=JSON.parse(localStorage.getItem('mosaic-formula-recent')||'[]').filter(v=>typeof v==='string'||Number.isInteger(v))}catch(e){fpRec=[]}"
    "function fpRemember(i){if(typeof i==='number'&&i>=MX0)i=MX0+((i-MX0)/24|0)*24;fpRec=[i].concat(fpRec.filter(v=>v!==i)).slice(0,8);try{localStorage.setItem('mosaic-formula-recent',JSON.stringify(fpRec))}catch(e){}fpSide()}"
    "function fpTitle(v){if(typeof v==='string'){const p=alphaPatches.find(p=>'p:'+p[0]===v);return p?p[1]:''}return v>=MX0?names[v].split(' · ')[0]+' (matrix)':names[v]||''}"
    "function fpSide(){const A=$('fpAbout'),Rl=$('fpRecent');if(!A||!Rl)return;"
    "if(typeof libCur==='string'){const p=alphaPatches.find(p=>'p:'+p[0]===libCur);A.innerHTML=`<div class=t>${escapeNote(p?p[1]:'')}</div><div class=g>Rack patch · ${rack.length} instance${rack.length===1?'':'s'}</div>`+rack.map(m=>`<p><b>${m.mode==='modulation'?'MOD':'GEN'}</b>${escapeNote(names[m.f]||'')}</p>`).join('')}"
    "else{const f=rack[0]?rack[0].f:libCur,g=performanceNotes[f];A.innerHTML=`<div class=t>${escapeNote(names[f]||'')}</div><div class=g>${escapeNote(family(f))} · ${escapeNote(category(f))}</div>`+(g?`<p><b>Register</b>${escapeNote(g.register||'')}</p><p><b>Move it</b>${escapeNote(g.modulation||'')}</p>${g.tip?`<p><b>Tip</b>${escapeNote(g.tip)}</p>`:''}`:`<p class=e>Play it from the keys and turn COEF to shape it.</p>`)}"
    "Rl.innerHTML=fpRec.length?fpRec.filter(v=>fpTitle(v)).map(v=>`<button type=button class=\"fp-it${v===libCur?' on':''}\" data-v=\"${v}\" title=\"${escapeNote(fpTitle(v))}\">${escapeNote(fpTitle(v))}</button>`).join(''):'<div class=none>Sounds you pick appear here.</div>'}"
    "function choosePreset(i){if(i==null)return;fpRemember(i);")
rep("$('nextPreset').onclick=()=>stepPreset(1);",
    "$('nextPreset').onclick=()=>stepPreset(1);$('randomPreset').onclick=()=>{const a=filtered0();if(a.length)choosePreset(a[Math.floor(Math.random()*a.length)])};"
    "$('fpRecent').onclick=e=>{const b=e.target.closest('.fp-it');if(!b)return;const v=b.dataset.v;choosePreset(v.startsWith('p:')?v:+v)};$('fpRecentClear').onclick=()=>{fpRec=[];try{localStorage.removeItem('mosaic-formula-recent')}catch(e){}fpSide()};")
# keep ABOUT in step with every render
rep("function renderLibrary(){", "function renderLibrary(){setTimeout(fpSide,0);")
rep('<div class=fp-kv><span class=lbl>Psy</span><div class=segs>', '<div class=fp-kv><div class=segs style=\\"flex:1;grid-column:1/-1;width:100%\\" title=\\"For the Psy engine sounds\\">')
open(OUT, 'w').write(s); print('wrote', OUT, len(s))
