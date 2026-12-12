"""Trial 60 = trial 59 + ORB: Mosaic's engines on a pad.

Each corner of the ORB pad is one of Mosaic's engines (MOSAIC, WT, FORMULA, ELEMENTS) playing whatever is loaded into it. ORB ON
makes every engine play every key (in BLEND; switching ORB off puts the engines back as they were) and the point says how much of
each you hear, at equal power. Drag the point, or turn ORBIT on and it travels by itself around the X / Y point, locked to the SEQ:
circle, figure 8, Lissajous, star, spiral, rose, the Lorenz and Rossler attractors, Chaos, a path you draw (in the DRAW box or straight
onto the pad), or SEQ STEPS (one drawn point per step, gliding). DIRECTION, DIVISION, SIZE, ROTATE, CHAOS, GLIDE. The middle of the pad
shows the sound (a spectrum star or spreading rings) in the leading corner's colour; the path, the trail of the last REPEATS turns,
the line to the moving dot, each corner's engine, what it plays and its share. ORB X / Y / SIZE / ROTATE / CHAOS record into SEQ knob
lanes with ARM on (a step path drawn in the SEQ). The ORB tab has an on-light.

How: one gain after each engine's output (before Mosaic's FX or the master, wherever that engine already went), set 30 ms ahead of
the audio clock every 15 ms from orb/orb-core.js (own sine, no Math.random: the plugin uses the same arithmetic).
Sources: orb/orb-core.js, orb/orb.js, orb/orb-page.js, orb/orb.css. Every addition is a marked block (/*F{*//*OR*/ ... /*}F*/ or
<!--F{--><!--OR--> ... <!--}F-->); removing them gives trial 59 byte for byte (checked below). With ORB off nothing sounds different.
"""
import pathlib, re, sys

D = pathlib.Path(__file__).resolve().parent
OB = D / 'orb'
src = (D / 'mosaic-formula-trial-59.html').read_text(encoding='utf-8')
orig = src
JS = lambda body: '/*F{*//*OR*/' + body + '/*}F*/'
HT = lambda body: '<!--F{--><!--OR-->' + body + '<!--}F-->'
def strip(t):
    t = re.sub(r'<!--F\{--><!--OR-->.*?<!--\}F-->', '', t, flags=re.S)
    return re.sub(r'/\*F\{\*//\*OR\*/.*?/\*\}F\*/', '', t, flags=re.S)
rd = lambda n: (OB / n).read_text(encoding='utf-8')
for n in ('orb-core.js', 'orb.js', 'orb-page.js', 'orb.css'):
    t = rd(n)
    for bad in ('</script', '</style', '/*}F*/', '<!--}F-->'):
        if bad in t: sys.exit(f'{n} contains {bad!r}')

def at(anchor, add, before=False):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    src = src.replace(anchor, (add + anchor) if before else (anchor + add), 1)

# 1. the styles, the ORB core and controller (before the page script: the page builds with them)
at('<style id="mosaic-recorder-styles">', HT('<style id="orb-css">\n' + rd('orb.css') + '</style>\n'), before=True)
at("  window.MosaicElements = E;\n})();\n</script><!--}F-->", HT('<script id="orb-controller">\n' + rd('orb-core.js') + '\n' + rd('orb.js') + '</script>'))
# 2. the page, its tab, its icon; state.orb kept by presets and projects; knobs reach it before it exists
at("    showView(view);\n    return pageNode;\n  }\n/*}F*/", JS('\n' + rd('orb-page.js')))
at("/*F{*//*RE*/['elements', 'RESONANT'], /*}F*/", JS("['orb', 'ORB'], "))
at("/*F{*//*RE*/, elements: 'Elements'/*}F*/", JS(", orb: 'Morph'"))
at("/*F{*//*RE*/, buildElementsPage()/*}F*/", JS(", buildOrbPage()"))
at("/*F{*//*RE*/ elementsIcon(id);/*}F*/", JS(" orbIcon(id);"))
at("n.elementsLab = JSON.parse(JSON.stringify(input.elementsLab));/*}F*/", JS("if (input && input.orb && typeof input.orb === 'object') n.orb = JSON.parse(JSON.stringify(input.orb));"))
ORB_PATH = "\n    if (path.startsWith('orb.') && window.MosaicORBCore && (!state.orb || state.orb[path.slice(4).split('.')[0]] === undefined)) state.orb = window.MosaicORBCore.sane(state.orb || {});   // a patch saved before a setting existed gets its default"
at("  function getPath(path) {", JS(ORB_PATH))
at("  function setPath(path, value) {", JS(ORB_PATH))
# 3. SEQ knob lanes: the point and the path's reach, turn and wander
at("  .map(([k, label]) => ({ path: 'elementsLab.' + k, label: 'ELEMENTS ' + label, min: 0, max: 1, group: 'Elements' })));/*}F*/",
   JS("\nAUTO_DESTS.push(...[['x', 'X', 0, 1], ['y', 'Y', 0, 1], ['size', 'SIZE', 0, 1], ['rot', 'ROTATE', -180, 180], ['tilt', 'TILT', -90, 90], ['chaos', 'CHAOS', 0, 1], ['focus', 'FOCUS', 0, 1], ['osc.ratio', 'OSC RATIO', 0.25, 8], ['osc.index', 'OSC FM', 0, 8], ['osc.pd', 'OSC PD', 0, 1], ['osc.fold', 'OSC FOLD', 0, 1], ['osc.xmod', 'OSC XMOD', 0, 1], ['osc.sub', 'OSC SUB', 0, 1], ['osc.phase', 'OSC PHASE', 0, 1]]\n"
      "  .map(([k, label, min, max]) => ({ path: 'orb.' + k, label: 'ORB ' + label, min, max, group: 'ORB' })));"))
# 4. each engine's output through its ORB gain
at("node.connect(this.gate);", JS(" if (window.MosaicORB) window.MosaicORB.tap('m', node, this.gate);"))
at("source.connect(this.gate);", JS(" if (window.MosaicORB) window.MosaicORB.tap('m', source, this.gate);"))
at("bus.connect(e.gate)", JS(";if(window.MosaicORB)window.MosaicORB.tap('w',bus,e.gate)"))
at("feOut.l.connect(FE.bus?bridge.output():bridge.master())", JS(";if(window.MosaicORB)window.MosaicORB.tap('f',feOut.l,FE.bus?bridge.output():bridge.master())"))
at("out.connect(d); dest = d;", JS(" if (window.MosaicORB) window.MosaicORB.tap('e', out, d);"))
# 5. the SEQ's play state (the ORB follows its beat while it plays), and the engines row's switch (ORB ON uses it)
at("this.playing = true;", JS(" window.__seqOn = true;"))
at("this.playing = false;", JS(" window.__seqOn = false;"))
at("  }finally{busy=false;paint()}\n}\n", JS("window.__engApply=apply;\n"))
# 6. the hooks: every state reaches the ORB; a key after a pause starts the path again
HOOKS = ('<script id="orb-hooks">(function(){const P=Engine.prototype,O=window.MosaicORB;if(!O)return;\n'
         'const s=P.setState;P.setState=function(st){try{O.applyState(this,st)}catch(e){console.error(\'ORB:\',e)}return s.apply(this,arguments)};\n'
         'const n=P.noteOn;P.noteOn=function(){try{O.noteOn(this)}catch(e){}return n.apply(this,arguments)};\n})();</script>')
at('<!--F{--><script id="switch-steady">', HT(HOOKS), before=True)

if strip(src) != orig: sys.exit('CHECK FAILED: trial 60 without its OR blocks differs from trial 59')
out = D / 'mosaic-formula-trial-60.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', src.count('/*F{*//*OR*/') + src.count('<!--F{--><!--OR-->'), 'OR blocks; without them: identical to trial 59')
