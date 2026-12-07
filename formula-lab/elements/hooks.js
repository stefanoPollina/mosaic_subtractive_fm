(function(){
/* Connects RESONANT ELEMENTS to Mosaic's engine, outside the WAVE and FORMULA hooks: every note, release, sustain and panic,
   and every state (so presets and page changes reach it). SOLO: Mosaic's (and WAVE's and FORMULA's) note-ons are not passed on. */
const P=Engine.prototype,E=window.MosaicElements;if(!E)return;
const o={noteOn:P.noteOn,noteOff:P.noteOff,panic:P.panic,sustain:P.sustain,setState:P.setState};
const safe=(fn)=>{try{fn()}catch(e){console.error('Resonant Elements:',e)}};
P.noteOn=function(id,note,vel,opts){const r=E.replaces()?undefined:o.noteOn.apply(this,arguments);safe(()=>E.noteOn(this,id,note,vel===undefined?100:vel,opts||{}));return r};
P.noteOff=function(id,time){const r=o.noteOff.apply(this,arguments);safe(()=>E.noteOff(this,id,time));return r};
P.panic=function(){const r=o.panic.apply(this,arguments);safe(()=>E.panic());return r};
P.sustain=function(on){const r=o.sustain.apply(this,arguments);safe(()=>E.sustain(on));return r};
// the mod wheel and pitch bend also reach Elements: pressure on the held gestures, and POSITION
if(typeof P.mod==='function'){const m=P.mod;P.mod=function(v){const r=m.apply(this,arguments);safe(()=>E.mod(v));return r}}
if(typeof P.bend==='function'){const b=P.bend;P.bend=function(v){const r=b.apply(this,arguments);safe(()=>E.bend(v));return r}}
P.setState=function(s){const was=E.replaces();safe(()=>E.applyState(this,s));const r=o.setState.apply(this,arguments);
 if(E.replaces()&&!was)safe(()=>o.panic.call(this));   // SOLO from now: Mosaic's sounding notes stop (Elements' do not)
 return r};
})();
