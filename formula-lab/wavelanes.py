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
