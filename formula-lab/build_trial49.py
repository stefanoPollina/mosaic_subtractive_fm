"""Trial 49 = trial 48 + PRESET page: under SIMILAR SOUNDS, ABOUT THIS PRESET and a live waveform / spectrum strip.
Add-on in a marked block; reads Mosaic's state and the existing listen-only scope analyser, writes nothing."""
SRC, OUT = 'mosaic-formula-trial-48.html', 'mosaic-formula-trial-49.html'
s = open(SRC).read()
ANCHOR = '<!--F{--><script id="formula-hooks">'
assert s.count(ANCHOR) == 1
ADDON = r'''<!--F{--><style id="bk-about-css">
.bka{margin-top:8px;display:flex;flex-direction:column;gap:8px}
.bka-card{border:1px solid #2a2d33;border-radius:8px;background:#0b0d11;padding:7px 10px}
.bka-hd{font-size:9.5px;letter-spacing:.16em;color:#d9a441;font-weight:700;margin-bottom:4px;display:flex;justify-content:space-between;gap:8px}
.bka-hd small{color:#8a909b;letter-spacing:.08em;font-weight:400;text-transform:none}
.bka-nm{font-size:13px;color:#e6ebf4;margin-bottom:4px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.bka-row{display:flex;gap:8px;font-size:10.5px;line-height:1.5;color:#cfd5df}.bka-row b{flex:none;width:58px;color:#8a909b;font-weight:600;font-size:9px;letter-spacing:.1em;padding-top:1px}
.bka-chips{display:flex;flex-wrap:wrap;gap:4px}.bka-chip{font-size:9px;letter-spacing:.08em;padding:2px 6px;border:1px solid #3a3d42;border-radius:4px;color:#cfd5df}
.bka-chip.on{border-color:var(--accent,#e2a84a);color:var(--accent,#e2a84a)}.bka-chip.off{opacity:.35}
.bka-viz{display:grid;grid-template-columns:1fr 1fr;gap:8px}.bka-viz canvas{width:100%;height:58px;display:block;background:#06080b;border:1px solid #1c2028;border-radius:5px}
.bka-viz small{display:block;font-size:8.5px;letter-spacing:.14em;color:#8a909b;margin-bottom:3px}
</style><script id="bk-about">
(function(){
  const W={sine:'SIN',saw:'SAW',square:'SQR',triangle:'TRI',noise:'NSE',pink:'PNK'};
  const F=[['drive','DRIVE',v=>v>0.05],['tapeOn','TAPE'],['tcOn','TUBE'],['compOn','COMP'],['chorusOn','CHORUS'],['ensOn','ENSEMBLE'],['phaserOn','PHASER'],
    ['delayWet','DELAY',v=>v>0.02],['ppOn','PING-PONG'],['dubOn','DUB ECHO'],['multiOn','MULTI-TAP'],['reverbWet','REVERB',v=>v>0.05],['shimmerOn','SHIMMER'],['springOn','SPRING'],
    ['combOn','COMB'],['fsOn','FREQ SHIFT'],['vowOn','VOWEL'],['rotOn','ROTARY'],['tremOn','TREMOLO'],['fgOn','FILTER GATE'],['duckOn','DUCK'],['envOn','ENV FILTER'],
    ['crushOn','CRUSH'],['lofiOn','LO-FI'],['gcOn','GRANULAR'],['sirOn','SIREN'],['widthOn','WIDTH'],['djOn','DJ'],['mstOn','MASTER']];
  const esc=t=>String(t==null?'':t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const hz=v=>v>=1000?(v/1000).toFixed(v>=10000?0:1)+'k':Math.round(v)+'';
  function layerLine(L){if(!L||L.enabled===false)return null;const o=(L.osc||[]).filter(x=>x&&x.level>0.02).map(x=>(W[x.wave]||String(x.wave||'').toUpperCase())+(x.octave?(x.octave>0?'+':'')+x.octave:''));
    const f=L.filter||{};let t=(o.join(' · ')||'—')+'  ·  '+String(f.type||'lowpass').toUpperCase()+' '+hz(f.cutoff||0);if(L.fmMode&&L.fmMode!=='off')t+='  ·  '+L.fmMode.toUpperCase();return t}
  function category(){const on=document.querySelector('.bk-r.on');if(!on)return '';let e=on.previousElementSibling;while(e&&!e.classList.contains('bk-h'))e=e.previousElementSibling;return e?e.firstChild&&e.firstChild.nodeType===3?e.firstChild.textContent:e.textContent.replace(/\d+$/,''):''}
  function render(box,st){
    const A=layerLine(st.layers&&st.layers.A),B=layerLine(st.layers&&st.layers.B),fx=st.fx||{};
    const wt=!!(st.wtLab&&st.wtLab.on),fo=!!(st.formulaLab&&st.formulaLab.on);
    const steps=((st.seq&&st.seq.steps)||[]).slice(0,(st.seq&&st.seq.length)||16).filter(x=>x&&x.on).length;
    const lseq=(st.lfo||[]).some(l=>l&&l.seq&&l.seq.on),macro=/MACRO[\s_-]?ACTIVE/i.test(st.name||'');
    const eng=[['LAYER A',!!A],['LAYER B',!!B],['WAVE',wt],['FORMULA',fo]].map(([n,on])=>`<span class="bka-chip ${on?'on':'off'}">${n}</span>`).join('');
    const fxs=F.filter(([k,,t])=>t?t(+fx[k]||0):!!fx[k]).map(([,n])=>`<span class=bka-chip>${n}</span>`).join('')||'<span class=bka-chip>DRY</span>';
    const motion=[steps?steps+'-STEP PATTERN':'',lseq?'LFO SEQUENCE':'',macro?'MACRO MOTION':''].filter(Boolean);
    box.innerHTML=`<div class=bka-hd>ABOUT THIS PRESET<small>${esc(category())}</small></div><div class=bka-nm>${esc(st.name||'')}</div>`+
      `<div class=bka-row><b>ENGINES</b><div class=bka-chips>${eng}</div></div>`+
      (A?`<div class=bka-row><b>LAYER A</b><span>${esc(A)}</span></div>`:'')+(B?`<div class=bka-row><b>LAYER B</b><span>${esc(B)}</span></div>`:'')+
      `<div class=bka-row><b>FX</b><div class=bka-chips>${fxs}</div></div>`+
      `<div class=bka-row><b>MOTION</b><span>${esc(motion.join(' · ')||'Play from the keys')}  ·  ${Math.round((st.seq&&st.seq.bpm)||120)} BPM</span></div>`;
  }
  let wrap=null,simRef=null;
  function sim(){return document.querySelector('.bk-pane .bk-sim')}
  function install(){
    if(!sim()||!window.MosaicBank)return false;
    wrap=document.createElement('div');wrap.className='bka';
    const about=document.createElement('div');about.className='bka-card';
    const viz=document.createElement('div');viz.className='bka-card';
    viz.innerHTML='<div class=bka-hd>LISTEN<small>live output</small></div><div class=bka-viz><div><small>WAVEFORM</small><canvas width=320 height=58></canvas></div><div><small>SPECTRUM</small><canvas width=320 height=58></canvas></div></div>';
    wrap.append(about,viz);
    const [cw,cs]=viz.querySelectorAll('canvas');let sig='',buf=null,fb=null;
    setInterval(()=>{const sm=sim();if(sm&&(wrap.previousElementSibling!==sm||!wrap.isConnected)){sm.insertAdjacentElement('afterend',wrap);sig=''}if(!sm){return}wrap.style.display=sm.offsetParent?'':'none';if(!sm.offsetParent)return;let st;try{st=MosaicBank.getState()}catch(e){return}if(!st)return;
      const k=JSON.stringify([st.name,st.layers,st.fx,st.seq&&st.seq.bpm,st.wtLab&&st.wtLab.on,st.formulaLab&&st.formulaLab.on,category()]);if(k!==sig){sig=k;render(about,st)}},400);
    const acc=()=>getComputedStyle(document.documentElement).getPropertyValue('--accent').trim()||'#e2a84a';
    function draw(){requestAnimationFrame(draw);if(!wrap.isConnected||!wrap.offsetParent)return;const S=window.MosaicScope&&MosaicScope.SC;try{MosaicScope.tap()}catch(e){}
      const a=S&&S.anL,g=cw.getContext('2d'),h=cs.getContext('2d'),c=acc();g.clearRect(0,0,320,58);h.clearRect(0,0,320,58);
      g.strokeStyle='#1c2028';g.beginPath();g.moveTo(0,29);g.lineTo(320,29);g.stroke();if(!a)return;
      if(!buf||buf.length!==a.fftSize)buf=new Float32Array(a.fftSize);a.getFloatTimeDomainData(buf);
      let z=0;for(let i=1;i<buf.length/2;i++)if(buf[i-1]<0&&buf[i]>=0){z=i;break}const n=Math.min(1024,buf.length-z);
      g.strokeStyle=c;g.lineWidth=1.4;g.beginPath();for(let x=0;x<320;x++){const v=buf[z+Math.floor(x*n/320)]||0;const y=29-v*26;x?g.lineTo(x,y):g.moveTo(x,y)}g.stroke();
      if(!fb||fb.length!==a.frequencyBinCount)fb=new Uint8Array(a.frequencyBinCount);a.getByteFrequencyData(fb);
      const sr=a.context.sampleRate,N=fb.length;h.fillStyle='#8eb7ff';for(let x=0;x<320;x+=3){const f=20*Math.pow(1000,x/320),i=Math.min(N-1,Math.round(f/(sr/2)*N)),v=fb[i]/255;h.fillRect(x,58-v*55,2,v*55)}}
    requestAnimationFrame(draw);return true;
  }
  const t=setInterval(()=>{if(install())clearInterval(t)},500);
})();
</script><!--}F-->'''
s = s.replace(ANCHOR, ADDON + ANCHOR)
open(OUT, 'w').write(s); print('wrote', OUT, len(s))
