"""SEQ waveform lanes: all six oscillator waves (SAW SQR TRI SIN NSE PNK). Old lane values 0-3 keep their meaning."""
import sys
p=sys.argv[1]; s=open(p,encoding='utf8').read()
def R(a,b,n=1):
    global s; c=s.count(a); assert c==n,(a[:70],c); s=s.replace(a,b)
R("const AUTO_WAVES = ['saw', 'square', 'triangle', 'sine'];","const AUTO_WAVES = ['saw', 'square', 'triangle', 'sine', 'noise', 'pink'];")
R("// Discrete waveform automation: lane values 0–3 map to the existing oscillator choices.","// Discrete waveform automation: lane values 0–5 map to the six oscillator choices (0–3 as before, 4 = NSE, 5 = PNK).")
R("WAVE', min: 0, max: 3, step: 1 }","WAVE', min: 0, max: 5, step: 1 }",6)
R("if (isAutoWave(path)) return Math.min(3, Math.floor(t * 4));","if (isAutoWave(path)) return Math.min(AUTO_WAVES.length - 1, Math.floor(t * AUTO_WAVES.length));")
R("if (isAutoWave(path)) return (autoWaveIndex(value) + 0.5) / 4;","if (isAutoWave(path)) return (autoWaveIndex(value) + 0.5) / AUTO_WAVES.length;")
R("const ccRatio = (path, v) => isAutoWave(path) ? (v + 0.5) / 4 :","const ccRatio = (path, v) => isAutoWave(path) ? (v + 0.5) / AUTO_WAVES.length :")
R("AUTO_WAVES[clamp(v | 0, 0, 3)]","AUTO_WAVES[clamp(v | 0, 0, AUTO_WAVES.length - 1)]")
R("Waveform lanes switch between SAW, SQR, TRI and SIN.","Waveform lanes switch between SAW, SQR, TRI, SIN, NSE and PNK.")
R("// null = vertical drag selects one of four waveform bands","// null = vertical drag selects one of six waveform bands")
R("'WAVEFORM LANE · SAW / SQR / TRI / SIN'","'WAVEFORM LANE · SAW / SQR / TRI / SIN / NSE / PNK'")
R("['SAW', 'SQR', 'TRI', 'SIN'].forEach((name, i) => {","['SAW', 'SQR', 'TRI', 'SIN', 'NSE', 'PNK'].forEach((name, i) => {")
R("/* Waveform automation: four explicit choices for each of the six oscillator lanes. */","/* Waveform automation: six explicit choices for each of the six oscillator lanes. */")
open(p,'w',encoding='utf8').write(s); print('patched',p)
# per-oscillator PW / HOLD lanes (HOLD is the same setting when the wave is NSE or PNK)
s=open(p,encoding='utf8').read()
a="  { path: 'layers.B.osc.2.wave', label: 'B OSC 3 WAVE', min: 0, max: 5, step: 1 },\n"
assert s.count(a)==1
add=''.join("  { path: 'layers.%s.osc.%d.pwm', label: '%s OSC %d PW / HOLD', min: 0.05, max: 0.95 },\n"%(L,i,L,i+1) for L in 'AB' for i in range(3))
s=s.replace(a,a+add); open(p,'w',encoding='utf8').write(s); print('added PW/HOLD lanes')
# CC / host-parameter mapping for wave lanes: SAW/SQR/TRI/SIN keep their old CC bands and values; NSE and PNK sit at the top
s=open(p,encoding='utf8').read()
def R2(a,b):
    global s; assert s.count(a)==1,(a[:70],s.count(a)); s=s.replace(a,b)
R2("function isAutoWave(path) { return AUTO_WAVE_PATH.test(path); }",
   "function isAutoWave(path) { return AUTO_WAVE_PATH.test(path); }\n"
   "// MIDI CC / host parameter (0..1) for wave lanes. SAW, SQR, TRI keep their old quarters and SIN keeps its old value (CC 111),\n"
   "// so earlier bounces and DAW automation read the same; NSE and PNK take the top of SIN's old quarter.\n"
   "const AUTO_WAVE_CC_TOP = [0.25, 0.5, 0.75, 0.9, 0.95, Infinity], AUTO_WAVE_CC_MID = [0.125, 0.375, 0.625, 0.875, 0.925, 0.975];\n"
   "function waveFromCC(r) { for (let i = 0; i < AUTO_WAVES.length; i++) if (r < AUTO_WAVE_CC_TOP[i]) return i; return AUTO_WAVES.length - 1; }\n"
   "function ccFromWave(i) { return AUTO_WAVE_CC_MID[autoWaveIndex(i)]; }")
R2("const ccRatio = (path, v) => isAutoWave(path) ? (v + 0.5) / AUTO_WAVES.length :","const ccRatio = (path, v) => isAutoWave(path) ? ccFromWave(v) :")
R2("    const v = laneFromRatio(path, clamp(ratio, 0, 1));\n    try { setPath(path, isAutoWave(path) ? AUTO_WAVES[clamp(v | 0, 0, AUTO_WAVES.length - 1)] : v); }",
   "    const v = isAutoWave(path) ? waveFromCC(clamp(ratio, 0, 1)) : laneFromRatio(path, clamp(ratio, 0, 1));\n    try { setPath(path, isAutoWave(path) ? AUTO_WAVES[clamp(v | 0, 0, AUTO_WAVES.length - 1)] : v); }")
open(p,'w',encoding='utf8').write(s); print('CC mapping kept')
