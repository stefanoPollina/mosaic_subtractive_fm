"""Trial 45 = trial 44 + harmonic matrix folded into option-based selection (+ Mosaic preset add-on, see below)."""
import sys
SRC, OUT = 'mosaic-formula-trial-44.html', 'mosaic-formula-trial-45.html'
s = open(SRC).read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, (old[:90], n)
    s = s.replace(old, new)

# Matrix: 18 cores x 6 voicings x 4 articulations stay as separate indices (saved patches keep working),
# but the library lists one entry per core and the rack card offers VOICING and ARTICULATION choices.
rep('/*BQ{*/let BQ0=1e9;', "/*BQ{*/let BQ0=1e9,MX0=1e9;const MXV=['PURE','SUB','5TH','WIDE','MIN7','PHI'],MXA=['PLUCK','SWELL','DRIFT','DUB'];")
rep("for(const [k,R] of Object.entries(BQR))alphaPatches.push([k,R.t]);",
    "for(const [k,R] of Object.entries(BQR))alphaPatches.push([k,R.t]);MX0=BQ0+BQ.findIndex(P=>P.f==='Boutique · Matrix');"
    "function isMx(f){return f>=MX0&&f<names.length}"
    "function mxRow(m){if(!isMx(m.f))return '';const j=m.f-MX0,o={id:m.id,mxv:String((j%24)/4|0),mxa:String(j%4)};"
    "return `<div class=row><span class=tag>Voicing</span>${segs(o,'mxv',MXV.map((n,i)=>[String(i),n]))}<span class=tag>Articulation</span>${segs(o,'mxa',MXA.map((n,i)=>[String(i),n]))}</div>`}"
    "function mxSet(m,k,v){const j=m.f-MX0,c=j/24|0;let vi=(j%24)/4|0,ai=j%4;if(k==='mxv')vi=v;else ai=v;m.f=MX0+c*24+vi*4+ai;delete m.expression;delete m.edited;"
    "if(rack[0]===m){const [tempo,cycle,root]=profiles[m.f];m.cycle=cycle;$('root').value=root;if(held)note=root}libCur=MX0+c*24;reset++}")
# rack card row
rep("<div class=knobs>${range(m,'depth',0,1,.01)}${range(m,'coef',0,m.f>=17?1:3,.01)}",
    "${mxRow(m)}<div class=knobs>${range(m,'depth',0,1,.01)}${range(m,'coef',0,m.f>=17?1:3,.01)}")
rep("if(d.seg){const m=rack.find(x=>x.id===+d.seg);if(m){m[d.key]=d.v;sync();render()}return}",
    "if(d.seg){const m=rack.find(x=>x.id===+d.seg);if(m){if(d.key==='mxv'||d.key==='mxa')mxSet(m,d.key,+d.v);else m[d.key]=d.v;sync();render()}return}")
# library: one entry per core
rep("function filtered0(){return names.map((n,i)=>i).filter(i=>(",
    "function filtered0(){return names.map((n,i)=>i).filter(i=>!(i>=MX0&&(i-MX0)%24)&&(")
rep(":`<option value=\"${i}\">${i+1} · ${escapeNote(names[i])}</option>`",
    ":`<option value=\"${i}\">${i+1} · ${escapeNote(i>=MX0?names[i].split(' · ')[0]+' · 24 variants':names[i])}</option>`")

rep("ids.length+' of '+(names.length+alphaPatches.length)+' resources'", "ids.length+' of '+(names.length+alphaPatches.length-(MX0<1e9?(names.length-MX0)/24*23:0))+' resources'")
# Mosaic presets: 10 from the recipe notes + 3 translated bank presets, appended to FACTORY inside a marked block.
import json, re
BQN=[P['n'] for P in json.load(open('/home/claude/bq/final.json'))]
BQ0=196  # names before the boutique bank (checked in the browser test)
js=open('boutique/mosaic-presets-45.js').read()
js=re.sub(r'\{\{([^}]+)\}\}', lambda m: str(BQ0+BQN.index(m.group(1))), js)
anchor="      slide: i % 5 === 4\n    }));\n  })\n];\n\nconst BANK = [];"
rep(anchor, anchor.replace("  })\n];", "  })/*F{*/,\n"+js.rstrip()+"\n/*}F*/\n];"))
open(OUT, 'w').write(s)
print('wrote', OUT, len(s))
