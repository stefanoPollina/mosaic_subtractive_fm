"""Trial 47 = trial 46 + WAVE's table menu in the same style as Formula's sound menu (opens over its own panel,
full names, group headings, search). Add-on script in a marked block; the native select stays as the source of truth."""
SRC, OUT = 'mosaic-formula-trial-46.html', 'mosaic-formula-trial-47.html'
s = open(SRC).read()
ANCHOR = '<!--F{--><script id="formula-hooks">'
assert s.count(ANCHOR) == 1
ADDON = r'''<!--F{--><style id="wt-menu-css">
.wtm-open{width:100%;height:auto;margin:0;font-weight:400;letter-spacing:normal;text-transform:none;display:flex;justify-content:space-between;align-items:center;gap:8px;text-align:left;padding:7px 9px;background:#090a0c;color:#e6ebf4;border:1px solid #2a2d33;border-radius:6px;font:11px/1.2 inherit;cursor:pointer;box-sizing:border-box}
.wtm-open:hover{border-color:var(--accent,#e2a84a)}.wtm-open span{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.wtm-open b{color:var(--accent,#e2a84a);font-weight:400}
.wtm-drop{position:absolute;left:0;top:0;bottom:0;width:min(620px,100%);z-index:40;display:flex;flex-direction:column;gap:6px;padding:8px;background:#0b0c0e;border:1px solid var(--accent,#e2a84a);border-radius:10px;box-shadow:0 10px 34px rgba(0,0,0,.7);box-sizing:border-box}
.wtm-drop[hidden]{display:none}.wtm-dh{display:flex;gap:8px;align-items:center}.wtm-dh input{flex:1;min-width:0;background:#090a0c;color:#e6ebf4;border:1px solid #2a2d33;border-radius:5px;padding:5px 8px;font-size:11px}
.wtm-dh input:focus{outline:none;border-color:var(--accent,#e2a84a)}.wtm-dt{font-size:10px;letter-spacing:.16em;color:var(--accent,#e2a84a);font-weight:700;white-space:nowrap}.wtm-dh small{color:#8a909b;font-size:9px;white-space:nowrap}
.wtm-x{display:inline-flex;align-items:center;background:#18191b;color:#e6ebf4;border:1px solid #2a2d33;border-radius:5px;padding:4px 7px;font-size:9px;letter-spacing:.1em;cursor:pointer}.wtm-x:hover{border-color:var(--accent,#e2a84a)}
.wtm-list{flex:1;min-height:0;overflow:auto;border:1px solid #2a2d33;border-radius:6px;background:#090a0c;scrollbar-width:thin;scrollbar-color:#3a3d42 transparent}
.wtm-h{position:sticky;top:0;z-index:1;padding:5px 8px 3px;font-size:9px;letter-spacing:.14em;color:#d9a441;font-weight:700;background:#10141c;border-bottom:1px solid #2a3142;text-transform:uppercase}
.wtm-drop .wtm-it{display:block;width:100%;height:auto;min-height:0;margin:0;text-align:left;padding:4px 10px!important;font-size:11.5px!important;font-weight:400!important;letter-spacing:normal!important;text-transform:none!important;line-height:1.35;border:0!important;border-bottom:1px solid #171c28!important;border-radius:0!important;box-shadow:none!important;background:none!important;color:#e6ebf4!important;white-space:normal;cursor:pointer}
.wtm-drop .wtm-it:hover{background:#14161a!important}.wtm-drop .wtm-it.is-on{color:var(--accent,#e2a84a)!important;background:rgba(226,168,74,.12)!important}
</style><script id="wt-menu">
(function(){
  function install(){
    const sel=document.getElementById('wt-table'); if(!sel||sel.dataset.wtm)return false;
    const host=sel.closest('.wtp-body')||sel.closest('.wtp')||sel.parentElement; if(!host)return false;
    sel.dataset.wtm='1'; sel.style.display='none';
    if(getComputedStyle(host).position==='static')host.style.position='relative';
    const open=document.createElement('button'); open.type='button'; open.className='wtm-open'; open.title='Browse every wavetable';
    open.innerHTML='<span></span><b>▾</b>'; sel.insertAdjacentElement('afterend',open);
    const drop=document.createElement('div'); drop.className='wtm-drop'; drop.hidden=true;
    drop.innerHTML='<div class=wtm-dh><span class=wtm-dt>WAVETABLES</span><input type=search placeholder="Find a wavetable"><small></small><button type=button class=wtm-x title="Close (Esc)">✕</button></div><div class=wtm-list role=listbox aria-label="Wavetables"></div>';
    host.appendChild(drop);
    const q=drop.querySelector('input'),list=drop.querySelector('.wtm-list'),count=drop.querySelector('small');
    const label=()=>{const o=sel.options[sel.selectedIndex];open.firstChild.textContent=o?o.textContent.replace(/\s+/g,' ').trim():'Choose a wavetable'};
    function build(){
      const f=q.value.trim().toLowerCase();list.textContent='';let n=0;
      const add=(o,g)=>{const t=o.textContent.replace(/\s+/g,' ').trim();if(f&&!(t+' '+g).toLowerCase().includes(f))return null;const b=document.createElement('button');b.type='button';b.className='wtm-it'+(o.value===sel.value?' is-on':'');b.dataset.v=o.value;b.textContent=t;n++;return b};
      for(const c of sel.children){
        if(c.tagName==='OPTGROUP'){const items=[...c.children].map(o=>add(o,c.label)).filter(Boolean);if(!items.length)continue;const h=document.createElement('div');h.className='wtm-h';h.textContent=c.label+'  '+items.length;list.appendChild(h);items.forEach(b=>list.appendChild(b))}
        else{const b=add(c,'');if(b)list.appendChild(b)}
      }
      count.textContent=n+' tables';
    }
    function show(){build();drop.hidden=false;const on=list.querySelector('.wtm-it.is-on');if(on)list.scrollTop=on.offsetTop-list.clientHeight/3;q.focus()}
    function hide(){drop.hidden=true;open.focus()}
    open.addEventListener('click',show); drop.querySelector('.wtm-x').addEventListener('click',hide);
    q.addEventListener('input',build);
    drop.addEventListener('keydown',e=>{if(e.key==='Escape'){e.stopPropagation();hide()}});
    list.addEventListener('click',e=>{const b=e.target.closest('.wtm-it');if(!b)return;sel.value=b.dataset.v;sel.dispatchEvent(new Event('change',{bubbles:true}));label();drop.hidden=true});
    sel.addEventListener('change',label);
    new MutationObserver(()=>{label();if(!drop.hidden)build()}).observe(sel,{childList:true,subtree:true});
    setInterval(()=>{if(document.visibilityState==='visible')label()},400);
    label(); return true;
  }
  let n=0;const t=setInterval(()=>{if(install()||++n>200)clearInterval(t)},30);
})();
</script><!--}F-->
'''
s = s.replace(ANCHOR, ADDON + ANCHOR)
open(OUT, 'w').write(s); print('wrote', OUT, len(s))
