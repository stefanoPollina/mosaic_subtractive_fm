"""Trial 65 = trial 64 + a Wavetable INIT state (tag WI) + ORB rollout presets (tag OP).

WI: the WAVETABLE KIT no longer opens on MonsterX. Its default is an init: the AnalogSaw table, filter open, nothing moving; an INIT button
on the WT page puts it back (the table, its dials, envelopes and FM; ON, LAYER and ROUTE stay); 'WT Init' heads the WT starter presets.
MonsterX stays where it was in the TABLE BANK and its starter preset.
OP: five ORB presets (FOUR WINDS, LORENZ WEATHER, SUNFLOWER STEPS, MOSAIC FOUR MOODS, TABLE TRAVELS) and the Drum Zones heartbeat
filled in (steps() ignores a map: its SEQ was empty).
Removing the WI and OP blocks gives trial 64 byte for byte (checked).
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent
OB = D / 'orb'
src = (D / 'mosaic-formula-trial-64.html').read_text(encoding='utf-8')
orig = src
TAGS = ('WI', 'OP')
JS = lambda tag, body: '/*F{*//*' + tag + '*/' + body + '/*}F*/'
def strip(t):
    for tag in TAGS:
        out, i, mk = [], 0, '/*F{*//*' + tag + '*/'
        while True:
            j = t.find(mk, i)
            if j < 0: out.append(t[i:]); break
            out.append(t[i:j]); k = t.find('/*}F*/', j)
            if k < 0: sys.exit('unclosed ' + tag + ' block')
            i = k + 6
        t = ''.join(out)
    return t
def swap(path):
    global src
    new = path.read_text(encoding='utf-8').rstrip('\n'); old = strip(new)
    n = src.count(old)
    if n != 1: sys.exit(f'{path.name}: its trial 64 copy found {n} times (expected 1)')
    src = src.replace(old, new, 1)
def at(anchor, add, before=False):
    global src
    n = src.count(anchor)
    if n != 1: sys.exit(f'anchor found {n} times (expected 1): {anchor[:90]!r}')
    src = src.replace(anchor, add + anchor if before else anchor + add, 1)
# ---- WI: the init state
INIT = "{table:'WT02',scan:.5,M1:0,M2:0,M3:0,M4:0,level:.6,attack:.01,decay:.35,sustain:.75,release:.4,cutoff:16000,res:.8,unison:1,detune:14,octave:0,fmDepth:0,selfFm:0,fmRatio:2}"
at("const D={on:false,table:", JS('WI', "'WT02'||"))                        # 'WT02'||'WT17' = 'WT02'
at("decay:.35,sustain:.75,release:.4,cutoff:", JS('WI', '16000||'))        # the filter open (16000||9000)
at('<button id="wt-reset" type="button" hidden>RELOAD STARTER</button>', JS('WI', '<button id="wt-init" type="button" title="INIT: the plain analog saw table, filter open, nothing moving (ON, LAYER and ROUTE stay as they are)">INIT</button>'))
at("commit('reset');rebuildSoon()}})", JS('WI', ";$('wt-init').addEventListener('click',()=>{Object.assign(S," + INIT + ",{motion:defaultMotion()});lastName='WT Init';auto=true;save();syncUI();commit('init');rebuildSoon()})"))
at("const starters=", JS('WI', "[{name:'WT Init',table:BANKJSON.tables.find(t=>t.id==='WT02'),dest:'Wavetable',cfg:" + INIT + "}].concat("))
at("const starters=" + JS('WI', "[{name:'WT Init',table:BANKJSON.tables.find(t=>t.id==='WT02'),dest:'Wavetable',cfg:" + INIT + "}].concat(") + "BANKJSON.tables.map(t=>Object.assign({name:'WT '+t.name,table:t},starterCfg(t)))", JS('WI', ')'))
# ---- OP: the drum zones fix (inside the PC block) and the rollout presets after the rhythm presets
swap(OB / 'orb_presets.js'); swap(OB / 'orb.js')
RP = (D / 'elements' / 'rhythm_presets.js').read_text(encoding='utf-8')
OPR = (OB / 'rollout_presets.js').read_text(encoding='utf-8')
if '/*}F*/' in OPR or '</script' in OPR: sys.exit('rollout_presets.js contains a marker')
at(RP + '/*}F*/', JS('OP', ',\n' + OPR))
if strip(src) != orig: sys.exit('CHECK FAILED: trial 65 without its WI/OP blocks differs from trial 64')
out = D / 'mosaic-formula-trial-65.html'
out.write_text(src, encoding='utf-8')
print(out.name, len(src.encode()), 'bytes;', ', '.join(f"{src.count('/*F{*//*' + t + '*/')} {t}" for t in TAGS), 'blocks; without them: identical to trial 64')
