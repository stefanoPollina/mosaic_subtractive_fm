const d=require('./staged.json');
const H='const {sin,cos,tan,tanh,exp,abs,floor,round,pow,sqrt,max,min,asin,acos,atan,sign,log,PI}=Math;const pi=PI,fract=a=>a-floor(a);';
const sr=24000,T=2*Math.PI,cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),frac=x=>x-Math.floor(x);
function render(P,note,k=.5,secs=4,bpm=120){
  const fn=new Function('x','z',H+'return ('+P.e+');');
  const [kind,rate,at,dec,sus,rep,drop]=P.p;let st={x:0,age:0},b=0,buf=null,pos=0,peak=0,sq=0,n=0,bad=0;
  const base=440*2**((note-69)/12);
  for(let j=0;j<secs*sr;j++){b+=bpm/60/sr;const age=st.age,period=rep*60/bpm,t=rep?age%period:age,phase=frac(rate<0?b/(-rate):age*rate),attack=cl(t/Math.max(.003,at)),fall=dec?Math.exp(-Math.max(0,t-at)*4/dec):1;
    let vg=attack*(sus+(1-sus)*fall);if(rep)vg*=cl((period-t)/.008);
    let z=kind==='r'?phase:kind==='s'?(1-Math.cos(T*phase))/2:kind==='t'?1-Math.abs(2*phase-1):kind==='h'?frac(Math.sin(Math.floor(age*Math.max(1,rate))*127.1+19)*43758.5453):kind==='a'?attack*(sus+(1-sus)*fall):kind==='u'?1-fall:fall;
    let vz=cl(z+k-.5);st.vz=(st.vz??vz)+.015*(vz-(st.vz??vz));vz=st.vz;let f=base;if(drop)f*=2**(drop*Math.exp(-t/.045)/12);
    st.x=frac(st.x+Math.min(f,sr/8)/sr);st.age+=1/sr;
    let y=fn(2*st.x-1,vz);if(!Number.isFinite(y)){bad++;y=0}y*=vg;
    if(P.x){const [db,fb,wet]=P.x,N=Math.max(1,Math.round(sr*60/bpm*db));if(!buf||buf.length!==N){buf=new Float32Array(N);pos=0}const old=buf[pos];buf[pos]=Math.tanh(y+fb*old);pos=(pos+1)%N;y+=wet*old}
    const a=Math.abs(y);if(a>peak)peak=a;if(a>1e-4){sq+=y*y;n++}}
  return {peak,rms:Math.sqrt(sq/Math.max(1,n)),bad};
}
const out=[];let errs=[];
d.forEach((P,i)=>{if(P.kind==='t'){out.push({i,peak:1,rms:.3,t:1});return}
  try{let pk=0,r=[];for(const nt of [P.p[7],P.p[7]+12])for(const k of [.2,.5,.8]){const q=render(P,nt,k);pk=Math.max(pk,q.peak);r.push(q.rms);if(q.bad)errs.push([i,P.n,'nan',q.bad])}
    out.push({i,peak:pk,rms:r.reduce((a,b)=>a+b)/r.length})}catch(e){errs.push([i,P.n,String(e)]);out.push({i,peak:0,rms:0,err:1})}
});
require('fs').writeFileSync('levels.json',JSON.stringify(out));
const rs=out.filter(o=>!o.t&&!o.err).map(o=>o.rms).sort((a,b)=>a-b),pk=out.filter(o=>!o.t).map(o=>o.peak).sort((a,b)=>a-b);
console.log('rms p10/50/90',rs[~~(rs.length*.1)],rs[~~(rs.length*.5)],rs[~~(rs.length*.9)],'peak max',pk[pk.length-1],'peaks>1:',pk.filter(x=>x>1).length);
console.log('errors',errs.length,JSON.stringify(errs.slice(0,20)));
