const fs=require('fs');const t=fs.readFileSync('/mnt/user-data/uploads/d283d3a9-attachment.txt','utf8').replace(/^Use code with caution.s*$/gm,'').replace(/fgSteps:s*,/g,'fgSteps:[1,0,1,1,0,1,1,0,1,1,0,1,1,1,0,1],');
const DEFAULT_CC_MAP={};const out=[];const seen=new Set();
function makeBase(name,cat,tags,o){return {name,cat,tags,o}}
let i=0;while((i=t.indexOf('makeBase(',i))>=0){let d=0,j=i+8;for(;j<t.length;j++){const c=t[j];if(c==='(')d++;else if(c===')'){d--;if(d===0)break}}
 const src=t.slice(i,j+1);try{const r=eval(src);if(!seen.has(r.name)){seen.add(r.name);out.push(r)}}catch(e){console.error('FAIL at',t.slice(i,i+60),e.message)}i=j+1}
fs.writeFileSync('showcase.json',JSON.stringify(out,null,1));console.log(out.length,'presets');
const keys=new Set();out.forEach(p=>{Object.keys(p.o).forEach(k=>keys.add(k));Object.keys(p.o.top||{}).forEach(k=>keys.add('top.'+k));Object.keys(p.o.fx||{}).forEach(k=>keys.add('fx.'+k));Object.keys(p.o.seq||{}).forEach(k=>keys.add('seq.'+k))});console.log([...keys].sort().join(' '));
