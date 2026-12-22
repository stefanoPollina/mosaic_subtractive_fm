"""Trial 112 = trial 110 + (tag AR): the SEQ BOUNCE records every time.
- The owner's bounces came out near-empty (4.4 KB where ~5 MB was due) about five times in six, on the live site, with the sound playing.
  The page restarted the sequencer first and only then told the recorder (it runs on the audio thread) which span to keep. When the
  page was busy (a heavy preset, a sound just loaded) that message reached the recorder late, and it kept only the sliver left.
- Now the recorder is running before the sequencer starts: it keeps everything from the moment it is armed (the page waits for it to
  say it has begun), and when the span has played the page cuts the exact span out of it. A late message can no longer lose anything.
- If the recording still does not cover the span (it cannot normally happen), the bounce says so (BOUNCE FAILED, try again) instead of
  saving a short file.
Removing the AR blocks gives trial 110 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
src = (D / 'mosaic-formula-trial-110.html').read_text(encoding='utf-8')
orig = src
TAG = 'AR'
def strip(t):
    out, i, mk = [], 0, '/*F{*//*' + TAG + '*/'
    while True:
        j = t.find(mk, i)
        if j < 0: out.append(t[i:]); break
        out.append(t[i:j]); k = t.find('/*}F*/', j)
        if k < 0: sys.exit('unclosed block')
        i = k + 6
    return ''.join(out)
def at(anchor, add, cut=None):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    i = src.find(anchor) + (len(anchor) if cut is None else cut)
    src = src[:i] + add + src[i:]
B = lambda body: '/*F{*//*' + TAG + '*/' + body + '/*}F*/'
# 1. the armed recorder (inside the capture worklet's source): keeps every frame from its first quantum until told to stop
WK = r"""
class MosaicCaptureArm extends AudioWorkletProcessor {
  constructor(){super();this.a=new Float32Array(4096);this.b=new Float32Array(4096);this.p=0;this.first=-1;this.live=true;
    this.port.onmessage=e=>{const m=e.data||{};if(m.cmd==='stop'&&this.live){this.flush();this.live=false;this.port.postMessage({type:'done'});}};}
  flush(){if(!this.p)return;const a=this.a.slice(0,this.p),b=this.b.slice(0,this.p);this.port.postMessage({type:'chunk',a,b},[a.buffer,b.buffer]);this.p=0;}
  process(inputs){if(!this.live)return false;const input=inputs[0]||[],l=input[0],r=input[1]||l,n=l?l.length:128;
    if(this.first<0){this.first=currentFrame;this.port.postMessage({type:'first',frame:currentFrame});}
    for(let i=0;i<n;i++){this.a[this.p]=l?(l[i]||0):0;this.b[this.p]=r?(r[i]||0):0;this.p++;if(this.p>=4096)this.flush();}
    return true;}
}
registerProcessor('mosaic-capture-arm',MosaicCaptureArm);
"""
at("registerProcessor('mosaic-capture-2026',MosaicCaptureProcessor);\n", B(WK))
# 2. arm / cut / disarm in the recorder; captureSpan uses the armed recording when there is one
FN = r"""
    let bArm=null;   // trial 112: the recorder runs before the sequencer starts, so a late message cannot cut the bounce short
    function captureDisarm(){const A=bArm;bArm=null;if(!A)return;try{engine.master.disconnect(A.n)}catch(e){}try{A.n.port.postMessage({cmd:'stop'})}catch(e){}try{A.n.disconnect()}catch(e){}try{A.mute.disconnect()}catch(e){}}
    async function captureArm(){captureDisarm();if(window.MosaicPlugin)return;   // the plugin records its own output (its C++ capture)
      await onGesture();if(!engine.ctx||!engine.master)throw Error('Mosaic audio engine is not ready.');
      const ctx=engine.ctx;await loadModule(ctx);
      const n=new AudioWorkletNode(ctx,'mosaic-capture-arm',{numberOfInputs:1,numberOfOutputs:1,outputChannelCount:[2]}),mute=ctx.createGain();mute.gain.value=0;n.connect(mute);mute.connect(ctx.destination);engine.master.connect(n);
      const A={ctx,n,mute,parts:[],first:-1,done:null};bArm=A;
      await new Promise((res,rej)=>{const g=setTimeout(()=>rej(new Error('the recorder did not start')),4000);
        n.port.onmessage=(e)=>{const m=e.data||{};if(m.type==='first'){A.first=m.frame;clearTimeout(g);res();}else if(m.type==='chunk')A.parts.push({l:m.a,r:m.b});else if(m.type==='done'&&A.done)A.done();};});}
    async function armedSpan(startSec,endSec){const A=bArm,ctx=A.ctx,sr=ctx.sampleRate,until=Date.now()+Math.max(5000,(endSec-ctx.currentTime+10)*1000);
      while(ctx.currentTime<endSec+0.1){if(Date.now()>until){captureDisarm();throw Error('capture timed out');}await new Promise(r=>setTimeout(r,40));}
      await new Promise((res)=>{const g=setTimeout(res,3000);A.done=()=>{clearTimeout(g);res();};A.n.port.postMessage({cmd:'stop'});});
      bArm=A;captureDisarm();
      let len=0;A.parts.forEach(p=>len+=p.l.length);
      const s0=Math.round(startSec*sr)-A.first,s1=Math.round(endSec*sr)-A.first;
      if(s0<0)throw Error('the recorder started after the bounce began, please bounce again');
      if(len<s1)throw Error('the recording stopped early, please bounce again');
      const l=new Float32Array(s1-s0),r=new Float32Array(s1-s0);let o=0;
      A.parts.forEach(p=>{const a=Math.max(s0,o),b=Math.min(s1,o+p.l.length);if(b>a){l.set(p.l.subarray(a-o,b-o),a-s0);r.set(p.r.subarray(a-o,b-o),a-s0);}o+=p.l.length;});
      return {l,r,rate:sr};}
"""
at("    return {page,captureMidi:recordMidi,captureSpan,", B(FN), cut=0)
at("    return {page,captureMidi:recordMidi,captureSpan,", B("captureArm,captureDisarm,"))
at("async function captureSpan(startSec,endSec){", B("if(bArm)return armedSpan(startSec,endSec);"))
# 3. the SEQ BOUNCE arms the recorder before it starts the sequencer, and disarms it whatever happens
at("      sequencer.start();\n      for (let i = 0; i < 300 && !sequencer.playing", B("      if (recorder.captureArm) { say('GETTING READY…'); await recorder.captureArm(); }   // trial 112: recording before the sequencer starts\n"), cut=0)
at("      engine.noteOn = origOn; engine.noteOff = origOff; sequencer.fire = origFire;\n", B("      if (recorder.captureDisarm) recorder.captureDisarm();\n"))
if strip(src) != orig: sys.exit('CHECK FAILED: trial 112 without its AR blocks differs from trial 110')
out = D / 'mosaic-formula-trial-112.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode('utf-8')), 'bytes;', src.count('/*F{*//*' + TAG + '*/'), 'AR blocks; without them: identical to trial 110')
