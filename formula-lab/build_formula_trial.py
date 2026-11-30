"""Builds the Formula trial from the live Mosaic page. Every addition is wrapped in Formula markers:
/*F{*/ ... /*}F*/ in code (inside the encoded WORKLET_SOURCE too), <!--F{--> ... <!--}F--> in HTML.
usage: python3 build_formula_trial.py <live index.html> <lab worklet js> <lab meta json> <out html>
"""
import json, re, sys
live, labw, labmeta, out = sys.argv[1:5]
s = open(live, encoding='utf8').read()
w = open(labw, encoding='utf8').read()
names = json.load(open(labmeta))['names'][:111]

def R(a, b, n=1):
    global s
    c = s.count(a); assert c == n, (a[:70], c); s = s.replace(a, b)
enc = lambda code: json.dumps(code)[1:-1]          # text as it must appear inside the JSON-encoded WORKLET_SOURCE

# ---------- 1. audio engine (inside WORKLET_SOURCE) ----------
i = w.index('function direct(i,u,v){'); depth = 0
for j in range(i, len(w)):
    if w[j] == '{': depth += 1
    elif w[j] == '}':
        depth -= 1
        if depth == 0: break
direct = w[i:j + 1].replace('function direct(i,u,v){', 'function fxDirect(i,u,v){', 1)
IDENT = r"""function fxIdentity(id,S,x,b,p,P,k,d,f,sr,cyc){const s=Math.sin,c=Math.cos,T=2*Math.PI,PI=Math.PI,frac=v=>v-Math.floor(v),cl=(v,a,z)=>v<a?a:v>z?z:v;let y=0;switch(id){
case 0:y=(.15+.85*s(4*PI*b)**4)*s(x+(3+2*s(8*PI*b))*k*s(5*x+T*s(T*b)));break;
case 1:{const w=.5+.5*s(6*PI*p+1.2*s(T*p));y=(1-w)*s(x)+w*s(x+2*s(3*x));break}
case 2:y=(s(x)+.4*s(2*x))*Math.exp(-7*frac(b/2));break;
case 3:y=(.76+.12*s(T*P))*s(x)*.5+(.2+.75*s(PI*P))*(1-d+d*s(4*PI*b+.5)**4)*s(3*x)*.3+(.12+.75*P*P)*(1-d+d*s(4*PI*b)**2)*s(7*x)*.2;break;
case 4:y=Math.tanh((1+k*p**5)*s(x+(.5+12*p**3)*s(2*x)))*(.5+.5*s(T*b*(.5+15.5*p**3))**2);break;
case 5:for(let n=1;n<=4;n++)y+=s(n*x)/n*Math.exp(-12*n*Math.max(0,p-.68-(n-1)*.025));y*=.5;break;
case 6:for(let n=0;n<4;n++){S.q[n]=frac(S.q[n]+f*2**(n*k/12)/sr);y+=s(T*S.q[n])*.65**n*s(PI*frac(4*3**n*p))**4}y*=.45;break;
case 7:y=(.2+.8*s(4*PI*b)**4)*Math.tanh((1.5+2.5*s(PI*b/16)**2)*s(x+(3+2*s(4*PI*b+2*s(PI*b/8)))*k*s(3*x+T*s(T*b+1.8*s(PI*b/4)))));break;
case 8:for(let n=1;n<=8;n++)y+=(.65+.35*s(T*b/64+n*PI/8))*s(n*x+.3*s(T*b/32+n*PI/6))/n**1.8;y*=.65;break;
case 9:y=(frac(b)>.25?1:0)*s(4*PI*b)**2*Math.tanh(1.8*(s(x)+(.35+.25*s(T*b/32))*s(2*x)));break;
case 10:{const r=[1,1.498307,2.002],w=[(1+s(T*p))/2,(1+s(2*T*p+PI/3))/2,(1+s(T*p+2*s(3*T*p)))/2];for(let n=0;n<3;n++){S.q[n]=frac(S.q[n]+f*r[n]/sr);const a=T*S.q[n];y+=((1-w[n])*s(a)+w[n]*(s(a)+.45*s(2*a)+.25*s(5*a)))/3}break}
case 11:{let g=0,z=0;for(let n=0;n<3;n++){g+=.45**n*((1+c(T*2*3**n*b))/2)**6;z+=.45**n}y=s(x)*g/z;break}
case 12:y=(1-P)*s(x)+P*s(x+2*s(3*x));break;
case 13:for(let n=0;n<7;n++){const a=n-3+p;S.q[n]=frac(S.q[n]+Math.min(f*2**a,sr/4)/sr);y+=Math.exp(-a*a/2)*s(PI*(n+p)/7)**2*s(T*S.q[n])}y*=.3;break;
case 14:case 15:{const st=Math.floor(b*4);if(S.last!==st){S.last=st;const h=S.h;S.h=h.map((v,n)=>id===14?Math.tanh(.85*v+.35*h[(n+1)%4]+.1*s(st*.17+n)):.94*h[(n+1)%4]);if(id===15&&frac(b/cyc)<.02)S.h=[1,.4,.2,.1]}y=S.h.reduce((a,v,n)=>a+v*s((n+1)*x),0)*.5;break}
case 16:{let q=p,dt=.18;while(q>dt&&dt>.003){q-=dt;dt*=.78}const g=cl((dt*.65-q)/.002,0,1);y=.35*s(x)+g*(.4*s(3*x)+.25*s(7*x));break}}return y}""".replace('\n', '')
VOICE = r"""function fxVoice(v,F,hz,sr,bpm,mc,md,ml){let S=v.fxs;if(!S||v.age<S.age){S=v.fxs={ph:0,age:0,q:[0,0,0,0,0,0,0],h:[1,.4,.2,.1],last:-1,cyc:0,beat:0,out:0}}S.age=v.age;const id=F.id|0,f=hz<sr*.45?hz:sr*.45;let ph=S.ph+f/sr;ph-=Math.floor(ph);S.ph=ph;const b=v.age/sr*bpm/60,cyc=Math.max(.25,+F.cycle||16),p=b/cyc-Math.floor(b/cyc),P=(1-Math.cos(2*Math.PI*p))/2;let co=(F.coef==null?.5:+F.coef)+mc;co=co<0?0:co>1?1:co;let d=(F.depth==null?1:+F.depth)+md;d=d<0?0:d>1?1:d;let y=+(id>=17?fxDirect(id,ph,co):fxIdentity(id,S,2*Math.PI*ph,b,p,P,co*2,d,f,sr,cyc));if(!(y>-4&&y<4))y=0;S.out=y;S.cyc=2*p-1;S.beat=2*(b-Math.floor(b))-1;let L=(F.level==null?.8:+F.level)+ml;L=L<0?0:L>1.6?1.6:L;return y*L}"""
FUNCS = '/*F{*/' + direct + ';' + IDENT + ';' + VOICE + '/*}F*/'
assert '\n' not in FUNCS
R(enc('\nclass MosaicProcessor extends AudioWorkletProcessor'), enc('\n' + FUNCS + 'class MosaicProcessor extends AudioWorkletProcessor'))
# matrix sources: Formula cycle, beat and wave (the same names are added to the page's source list)
R('function sourceValue(name, voice, l1, l2, wheel, lv) {\\n', 'function sourceValue(name, voice, l1, l2, wheel, lv) {\\n' + enc("/*F{*/if (voice.fxs && name.charCodeAt(0) === 102) { if (name === 'fcycle') return voice.fxs.cyc; if (name === 'fbeat') return voice.fxs.beat; if (name === 'fwave') return voice.fxs.out; }/*}F*/"))
# matrix destinations: Formula coefficient, depth and level
R('          let lev2 = 0;\\n', '          let lev2 = 0;' + enc('/*F{*/let fxC = 0, fxD = 0, fxL = 0;/*}F*/') + '\\n')
R("else if (dest === 'osc3') lev2 += a;\\n", "else if (dest === 'osc3') lev2 += a;" + enc("/*F{*/ else if (dest === 'fcoef') fxC += a; else if (dest === 'fdepth') fxD += a; else if (dest === 'flevel') fxL += a;/*}F*/") + "\\n")
# the source itself: added to the oscillator sum, before the layer's filter, envelopes and pan
R('          mix *= 0.5;', '          ' + enc('/*F{*/if (layer.formula && layer.formula.on) mix += fxVoice(voice, layer.formula, base, sr, (this.state && this.state.bpm) || 120, fxC, fxD, fxL);/*}F*/') + 'mix *= 0.5;')

# ---------- 2. page: matrix lists, tab, page ----------
R("['dguard', 'Drip Edge']];", "['dguard', 'Drip Edge']];/*F{*/DESTS.push(['fcoef', 'Formula Coef'], ['fdepth', 'Formula Depth'], ['flevel', 'Formula Level']); SOURCES.push(['fcycle', 'Formula Cycle'], ['fbeat', 'Formula Beat'], ['fwave', 'Formula Wave']);/*}F*/")
R("['rec', 'REC']].forEach", "['rec', 'REC']/*F{*/, ['formula', 'FORMULA']/*}F*/].forEach")
R("rec: 'Live' })[id]", "rec: 'Live'/*F{*/, formula: 'Theorem'/*}F*/ })[id]")
R("buildBank());", "buildBank()/*F{*/, buildFormulaPage()/*}F*/);")
PAGE = r"""/*F{*/
  /* FORMULA | THEOREM: a mathematical source in each layer, beside oscillators 1-3. It goes through the layer's filter, envelopes, pan, the effects and the bus like any oscillator. Off unless switched on. */
  const FORMULA_NAMES = __NAMES__;
  function formulaDefaults() { return { on: false, id: 0, level: 0.8, coef: 0.5, depth: 1, cycle: 16 }; }
  function ensureFormula() { for (const L of ['A', 'B']) { const lay = state.layers && state.layers[L]; if (lay && (!lay.formula || typeof lay.formula !== 'object')) lay.formula = formulaDefaults(); } }
  let formulaMath = null;
  function formulaPreview(canvas) {
    try {
      if (!formulaMath) { const m = WORKLET_SOURCE.match(/\/\*F\{\*\/(function fxDirect[\s\S]*?)\/\*\}F\*\//); formulaMath = new Function(m[1] + ';return {fxDirect, fxIdentity}')(); }
      const F = state.layers[editLayer].formula, g = canvas.getContext('2d'), W = canvas.width, H = canvas.height, S = { q: [0, 0, 0, 0, 0, 0, 0], h: [1, .4, .2, .1], last: -1 };
      g.clearRect(0, 0, W, H); g.strokeStyle = 'rgba(160,165,175,.25)'; g.beginPath(); g.moveTo(0, H / 2); g.lineTo(W, H / 2); g.stroke();
      g.strokeStyle = F.on ? '#e2a84a' : '#6b6f78'; g.lineWidth = 1.6; g.beginPath();
      const pts = [];
      for (let i = 0; i < W; i++) { const ph = (i / W * 2) % 1, id = F.id | 0; let y = id >= 17 ? formulaMath.fxDirect(id, ph, F.coef) : formulaMath.fxIdentity(id, S, 2 * Math.PI * ph, 1.37, 0.4, 0.5, F.coef * 2, F.depth, 220, 48000, F.cycle || 16); y = +y; pts.push(Number.isFinite(y) ? y : 0); }
      const pk = Math.max(1, ...pts.map(Math.abs));
      pts.forEach((y, i) => { const Y = H / 2 - y / pk * H * 0.42; i ? g.lineTo(i, Y) : g.moveTo(i, Y); }); g.stroke();
    } catch (err) { console.warn('Formula preview', err); }
  }
  function buildFormulaPage() {
    ensureFormula();
    widgets.unshift({ path: '', paint: ensureFormula });          // presets loaded later get the (off) defaults before anything paints
    const pageNode = el('div', 'page page-formula');
    pageNode.dataset.page = 'formula';
    const grid = el('div', 'fx-formula-grid');
    const src = el('section', 'panel fx-formula-src');
    const head = el('h3', '', 'FORMULA SOURCE');
    const layerTag = el('span', 'fx-formula-layer', '');
    head.append(layerTag);
    const top = el('div', 'fx-formula-row');
    addSwitch(top, { path: 'layers.$.formula.on', label: 'ON', liveLabel: true });
    addSelect(top, { path: 'layers.$.formula.id', numeric: true, options: FORMULA_NAMES.map((n, i) => [String(i), (i + 1) + ' · ' + n]) });
    const canvas = el('canvas', 'fx-formula-wave'); canvas.width = 560; canvas.height = 120;
    src.append(head, top, canvas);
    const shape = el('section', 'panel fx-formula-shape');
    shape.append(el('h3', '', 'SHAPE'));
    const knobs = el('div', 'fx-formula-knobs');
    addKnob(knobs, { path: 'layers.$.formula.level', label: 'LEVEL', min: 0, max: 1.6, def: 0.8, format: (v) => Math.round(v * 100) + '%' });
    addKnob(knobs, { path: 'layers.$.formula.coef', label: 'COEF', min: 0, max: 1, def: 0.5, format: (v) => v.toFixed(2) });
    addKnob(knobs, { path: 'layers.$.formula.depth', label: 'DEPTH', min: 0, max: 1, def: 1, format: (v) => v.toFixed(2) });
    addKnob(knobs, { path: 'layers.$.formula.cycle', label: 'CYCLE', min: 0.25, max: 64, log: true, def: 16, format: (v) => (v < 1 ? v.toFixed(2) : Math.round(v)) + ' b' });
    shape.append(knobs);
    const route = el('section', 'panel fx-formula-route');
    route.append(el('h3', '', 'ROUTING'));
    route.append(el('p', 'fx-formula-note', 'Formula sits beside oscillators 1-3 in the layer you are editing (LAYER A / B), so the layer’s filter, envelopes, pan, unison, the effects and the bus all apply. In MOD › Matrix it is a destination (Formula Coef, Depth, Level) and a source (Formula Cycle, Beat, Wave) for anything else in Mosaic. CYCLE follows Mosaic’s tempo.'));
    grid.append(src, shape, route);
    pageNode.append(grid);
    widgets.push({ path: 'layers.$.formula', paint: () => { layerTag.textContent = 'LAYER ' + editLayer; formulaPreview(canvas); } });
    return pageNode;
  }
/*}F*/""".replace('__NAMES__', json.dumps(names))
R("  function showPage(id) {", PAGE + "  function showPage(id) {")
CSS = """<!--F{--><style id="formula-trial">
.page-formula .fx-formula-grid{display:grid;grid-template-columns:1.5fr 1fr;grid-template-rows:auto auto;gap:10px;align-content:start}
.page-formula .panel{display:flex;flex-direction:column;gap:8px}
.page-formula .fx-formula-route{grid-column:1/-1}
.page-formula .fx-formula-layer{margin-left:10px;color:var(--dim,#a0a5af);font-size:9px;letter-spacing:.14em}
.page-formula .fx-formula-row{display:flex;gap:8px;align-items:center}.page-formula .fx-formula-row select{flex:1;min-width:0}
.page-formula .fx-formula-wave{width:100%;height:120px;background:#090a0c;border:1px solid #232831;border-radius:6px;display:block}
.page-formula .fx-formula-knobs{display:flex;justify-content:space-evenly;gap:6px;flex-wrap:wrap}
.page-formula .fx-formula-note{margin:0;font-size:11px;line-height:1.5;color:var(--dim,#a0a5af)}
</style><!--}F-->"""
R("</head>", CSS + "</head>")
open(out, 'w', encoding='utf8').write(s)
print('built', out)
