import json, re
d = json.load(open('/home/claude/bq/raw.json'))

R = {  # raw index -> new name
 0:"08-CS Velvet Brass", 1:"Liquid Pluck", 2:"Celestial Harmonic Halo", 3:"Silk Sub & Tube Saturation",
 4:"Bowed Glass Strings", 5:"Sandworm Sub-Brass", 6:"Interstellar Cathedral Organ", 7:"Berlin Minor 9th Dub Stab",
 8:"Prepared Felt Piano", 9:"Tine Electric Piano", 10:"Funk Clav", 11:"Liquid Foghorn Bass",
 12:"UK 2-Step Organ Stab", 13:"Persian Santoor", 14:"Ngoni Gourd Lute", 15:"Metallic Rubber FM",
 16:"Shortwave Ionosphere", 17:"Bowed Water-Glass", 18:"Bamboo & Silk Kalimba", 19:"Organismic Choir Drone",
 20:"Industrial Kick & Rim", 21:"Quantum Violin Tremolo", 22:"Monolith Throat Drone", 23:"Modal Bell Cloud",
 24:"Tape Splice Arp", 25:"Melodic Supersaw", 26:"Pulse Piano & Sub", 27:"Stepped Glass Choir",
 28:"Laser Harp Ensemble", 29:"Wavetable Bark", 30:"8-Bit Orch-Breath", 31:"Vector Morph Pad",
 32:"Liquid FM Squelch", 33:"Neuro-Hop Wet Granular Bass", 34:"Drill 'n' Bass Acid Line", 35:"Vowel Psy-Guitar",
 36:"Psydub Melodica & Echo", 37:"Armenian Duduk Lament", 38:"Sarangi Sympathetic Silk", 39:"Bowed Psaltery Zither",
 40:"Balafon Gourd Marimba", 41:"Biwa Sawari Buzz Lute", 42:"Departure Lounge Bell", 43:"Chamber Brass & Sub Cloud",
 44:"Oxide Dissolve Loop", 45:"Arctic Glacier Drone", 46:"Chamber Strings & Piano Halo",
 50:"Majestic Choral Brass Swell", 51:"West-Coast Bouncing Fold", 52:"'82 Analog Bell-Piano", 53:"Modular Sine Arp",
 54:"Vapor-Choir & MIDI Harp", 55:"Dawnlight String Quartet", 56:"Ghost-Vocal & Vinyl Rain", 57:"'87 Arithmetic Bell-Pad",
 58:"Morphing Alien Choir", 59:"Shaper String Harp", 60:"Additive Glass Organ", 61:"Hybrid FM Brass",
 62:"Rain-Soaked Seawall Monolith", 63:"Anvil Sub & Hydraulic Piston", 64:"Tape-Shredded Industrial Lead",
 65:"Elastomer & Glass Whip", 67:"Fretless Bridge-Pickup Mwah", 68:"Stem-Muted Trumpet", 69:"Wind-Synth & Tenor Growl",
 70:"8-Bit Ring-Mod & PWM Lead", 71:"16-Bit FM Slap Bass", 72:"Handheld 4-Bit Wave Arp",
 79:"'78 16-Band Vocoder", 81:"Reed Piano Bark & Tremolo", 82:"Tape-Replay Flutes", 83:"4-Track Cassette Tines",
 85:"Neurofunk Reese Notch", 86:"Snarling FM Vowel Growl", 87:"Riddim Metallic Comb",
 96:"Rolling Psy-Bass & Sub", 97:"Laser FM Psy-Lead", 104:"Twin-Pickup Clank Bass", 162:"Saw-Fifth Rave Rip",
 188:"Midnight Highway Arpeggio", 189:"Neon Skyline Brass", 190:"Chrome Horizon Bass", 191:"Cassette Sunset Pad",
 192:"Arcade Laser Tom", 193:"Subterranean Warehouse Bass", 194:"Hypnotic Modular Blip", 195:"Dub-Techno Chord Wash",
 196:"Industrial Turbine Drone", 197:"Syncopated Acid-Tech Arp", 198:"Cathedral Celesta & Choir",
 199:"Contralto Chamber Strings", 200:"Bowed Vibraphone", 201:"Subterranean Brass Monolith", 202:"Glass & Silk Harp",
 203:"Liquid DnB Piano-Pad", 204:"Hyperpop Metallic Bubble", 205:"Granular Glass Shards", 206:"Neural Reese Growl",
 207:"Quantum Crystal Drone",
 208:"Infinite-Sustain Feedback Swell", 213:"Sticky-Pad Reed Piano", 223:"Wave-Multiplier Odd Choir",
 268:"Scrap-Metal Tension Drone", 269:"Hydro-Glass Whisper Shimmer", 284:"Shift-Register Stepped Bell Arp",
 293:"Precision Phase-Beat Tuning Fork", 294:"Elemental Wind Chimes", 297:"Melodic Steel Tongue-Drum",
 315:"Twin-Sine Phase-Beat Sanctuary", 316:"Deep-Rest Sub-Harmonic Cradle", 317:"Ten-Second Breath Swell",
 319:"Earth Resonance Harmonic Temple", 328:"Octave Tuning Forks", 329:"Sunlit Crystal Chimes",
 356:"Sub-Harmonic Earth Grounding Gong", 370:"Amethyst Crown Chalice Sing", 373:"Low-F Bass Handpan Ding",
 376:"Subterranean Cavern Earth Drone", 419:"Mosaic Grand Sanctuary",
 430:"Kyoto Temple Bell & Reverse Shimmer", 431:"Tracking-Error VHS", 432:"Sub-Aquarian Sonar & Granular Plucks",
 433:"Berlin Dub Techno Tape-Loop Horizon", 434:"Glass Harmonica & Reverse Bow Swell", 435:"Clockwork Automaton",
}
DROP = {324, 410, 218, 340, 368}   # near-duplicates (second of each pair)

# tips: strip brand/artist/claims
SCRUB = [
 (r"Jean-Michel Jarre's signature ", ""), (r"(the )?iconic 1982 PPG ", ""), (r"Classic 1982 Commodore 64 ", "Classic 8-bit "),
 (r"\bCommodore 64\b", "8-bit home computer"), (r"\bWurlitzer\b", "reed-piano"), (r"\bRhodes\b", "tine piano"),
 (r"\bMellotron\b", "tape-replay"), (r"\bKraftwerk\b|\bHerbie Hancock\b", ""), (r"\bBuchla\b", "West-Coast"),
 (r"\bSerge\b", "West-Coast"), (r"\bCS-80\b", "vintage poly"), (r"\bBlade Runner\b", "noir"), (r"\bOppenheimer\b", ""),
 (r"binaural phase beating", "slow phase beating"), (r"\bbinaural\b", "phase-beat"), (r"\bBinaural\b", "Phase-beat"),
 (r"\bSolfeggio\b", ""), (r"Milestone #\d+: ", ""), (r"classic Dyno bell", "classic bell"), (r"\bTheta Phase Beat\b", "Slow Phase Beat"), (r"\bLaunchpad\b", "clip-launcher"), (r"\bAbleton\b", "DAW"),
 (r"\s{2,}", " "),
]
def scrub(s):
    for a,b in SCRUB: s=re.sub(a,b,s)
    return s.strip()

CATS = ['Bass','Keys & organs','Leads & brass','Atmospheric','Acoustic & world','Percussion','Cinematic',
        'Experimental & rhythmic','Ceremonial & sound bath','Nature & foley']
CER_SRC = {'dea02265','a6c77ff4','e34bb0cb','c4162ee4','2baf3e60','9da728b1'}
OVR={'Oxide Dissolve Loop':'Atmospheric','Fretless Bridge-Pickup Mwah':'Bass','Departure Lounge Bell':'Atmospheric','Wavetable Bark':'Leads & brass',
 'West-Coast Bouncing Fold':'Experimental & rhythmic','Elastomer & Glass Whip':'Experimental & rhythmic','Cyberpunk Neon Transformer & Arc':'Cinematic',
 'Wind-Synth & Tenor Growl':'Leads & brass','Riddim Metallic Comb':'Bass','Pulsar Magnetar Radio-Beam Sweep':'Experimental & rhythmic',
 'Sound-System Sweeping Tube Dub Siren':'Experimental & rhythmic','92 Warehouse Hoover Pitch-Drop':'Leads & brass','Granular Glass Shards':'Experimental & rhythmic',
 'Distant Warehouse Dubstep Siren':'Atmospheric','Principal & Mod Sine-Fold Liquid Bell':'Experimental & rhythmic','Triple-Stage Diode Wavefolder Reed':'Experimental & rhythmic',
 'Slope-Generator Sub-Harmonic Pendulum':'Atmospheric','Concrete Echo Industrial Dub Resonance':'Experimental & rhythmic','Midnight Autobahn Fifths & Tape Air':'Atmospheric',
 'Melodic Breakbeat Detuned Saw-Bell':'Leads & brass','Hydro-Glass Whisper Shimmer':'Cinematic','Sunset Progressive Pluck & Fifths':'Leads & brass',
 '2-Step Future Garage Pitch-Drop Bell':'Experimental & rhythmic','Liquid FM Squelch':'Leads & brass','Gregorian Bass Monks Stone Cloister':'Atmospheric',
 'Sub-Aquarian Stealth Roller Atmosphere':'Atmospheric','Bristol Dub-Roller Minor-9th Stab':'Experimental & rhythmic','Hypnotic Triplet-Gate Sub & Fifth Bed':'Experimental & rhythmic',
 'Organismic Choir Drone':'Atmospheric','Chamber Brass & Sub Cloud':'Atmospheric','Clockwork Orrery Brass Escapement':'Experimental & rhythmic',
 'Astral Choir & Horn Horizon Swell':'Cinematic','Nordic Kulning Mountain Horn Call':'Acoustic & world','Persian Setar Wire-Course & Drone':'Acoustic & world',
 'Pedal Steel Volume Swell & Fifth Glide':'Acoustic & world','Bowed Cymbal & Tam-Tam Shimmer Swell':'Cinematic','Celtic Uilleann Pipes & Drone':'Acoustic & world',
 'Sanskrit Gayatri Harmonium & Tanpura':'Ceremonial & sound bath','Rudra Veena Twin-Gourd Bass & Chikari':'Ceremonial & sound bath'}
def cat(i,x):
    n=x['n'].lower()
    if x['n'] in OVR: return OVR[x['n']]
    if x['kind']=='t': return 'Experimental & rhythmic'
    if re.search(r'kick|drum|tom\b|hi-hat|cajón|rimshot|claves|shaker|rattle|conga|bongo|\budu\b|woodblock|mokugyo|taiko|djembe|kendang|perc|\bamen\b|log-drum|break-chop|tongue-drum|handpan', n) and 'ocean drum' not in n: return 'Percussion'
    if re.search(r'whale|cicada|ember|woodfire|ice shelf|thunder(?!-sheet)|stream|birdsong|rainstick|rain-stick|geyser|ocean drum|bullroarer|airlock|sonar|wind harp|waterfall', n): return 'Nature & foley'
    if re.search(r'kick|drum|tom\b|hi-hat|cajón|rimshot|claves|shaker|rattle|conga|bongo|\budu\b|woodblock|mokugyo|taiko|djembe|kendang|tabla|perc|\bamen\b|log-drum|break-chop|loop\b|tongue-drum|handpan', n): return 'Percussion'
    if re.search(r'bass|sub-bass|sub &|reese|808|donk|roller|wobble|sub-pulse|sub-mid|foghorn|sub-glide|squelch|acid line|acid bass', n) and not re.search(r'flute|clarinet|viol|contrabass|sax|psaltery', n): return 'Bass'
    if re.search(r'piano|organ|clav|harpsichord|tines|celesta|harmonium|pianet|vibraphone|electric piano|keys', n): return 'Keys & organs'
    if re.search(r'trailer|braaam|impact|monolith|cinematic|tension|seawall|event horizon|derelict|cryosleep|interface|apprehension|scrap-metal|gravitational|airlock|ostinato|anvil', n): return 'Cinematic'
    if x['src'] in CER_SRC: return 'Ceremonial & sound bath'
    if re.search(r'brass|lead|horn|trumpet|supersaw|fanfare|sax|vocoder|talkbox|trombone|psy-guitar|fuzz', n): return 'Leads & brass'
    if re.search(r'\barp\b|stab|sequen|euclid|polyrhythm|shift-register|gate|glitch|bubble|blip|s&h|splice|rave|laser|8-bit|4-bit|ring-mod|squelch|fm\b|clockwork|chaotic|attractor|wave-multiplier|ferrofluid|plasma|telemetry|ionosphere|vhs|loop', n): return 'Experimental & rhythmic'
    if re.search(r'pad|drone|choir|cloud|halo|swell|wash|atmosphere|glacier|nebula|beacon|aurora|whistler|lattice|ensemble|vox|dream|ghost', n): return 'Atmospheric'
    return 'Acoustic & world'

CURATED = [9,10,8,120,81,214,215,108, 3,5,157,156,170,85,67,95, 0,50,101,183,276,265,68,125,
           2,6,45,143,225,228,134,42, 1,37,41,13,258,148,93,298, 233,99,177,296,110,168,153,
           234,126,236,268,62,142, 284,283,24,7,204,430,223,72, 290,291,299,304,307,345]

items=[]
for i,x in enumerate(d):
    if i in DROP: continue
    y=dict(x); y['raw']=i
    y['n']=R.get(i, x['n'])
    y['tip']=scrub(x['tip']); y['mod']=scrub(x['mod']); y['reg']=x['reg']
    y['c']=cat(i,y)
    items.append(y)
cur=[y for i in CURATED for y in items if y['raw']==i]
assert len(cur)==len(CURATED), [i for i in CURATED if not any(y['raw']==i for y in items)]
rest=[y for y in items if y['raw'] not in CURATED]
rest.sort(key=lambda y:(CATS.index(y['c']), y['raw']))
for y in cur: y['fam']='Boutique · Curated'
for y in rest: y['fam']='Boutique'

# Harmonic Matrix (432) - exactly the supplied generator
cores=[["Velvet Analog Brass","0.6*x + 0.45*sin(pi*x*1.003 + z*0.5)",1.55],["West-Coast Wavefolder","sin(pi*x + (1.8*z)*sin(pi*x*2.0))",1.75],["Crystalline Glass Bar","0.7*sin(pi*x) + 0.45*sin(pi*x*2.756)*z",1.35],["Warm Tube Sub-Sine","0.85*sin(pi*x) + 0.3*z*sin(pi*x*2.0 + 0.2)",1.9],["Bowed Chamber String","(x - 0.26*sin(pi*x*2)) * (1 - 0.2*abs(x))",1.45],["Hollow Reed Clarinet","0.78*sin(pi*x) + 0.42*sin(pi*x*3.0)*z",1.55],["Metallic FM Bell","sin(pi*x + (1.5*exp(-z*2.5))*sin(pi*x*3.5))",1.5],["Vintage PWM Ensemble","((x > (sin(z*pi)*0.4)) ? 0.65 : -0.65)",1.65],["Additive Organ Drawbars","0.65*sin(pi*x) + 0.5*sin(pi*x*2.0) + 0.35*sin(pi*x*4.0)*z",1.5],["Vocal Formant Choir","sin(pi*x) * pow(0.5 + 0.5*cos(pi*x*(3 + floor(z*5))), 1.8)",1.6],["Tape-Saturated Saw","x * (1 - 0.14*abs(x))",2.1],["Plucked Nylon String","0.78*sin(pi*x) + 0.45*sin(pi*x*2.001)*exp(-z*3.0)",1.4],["Deep Reese Phase-Bass","0.7*sin(pi*x*1.006 + z*2*pi) + 0.7*sin(pi*x*0.994 - z*2*pi)",2.3],["Baroque Harpsichord","0.6*sin(pi*x) + 0.5*sin(pi*x*2.0) + 0.4*sin(pi*x*3.0)*z",1.65],["Breath & Air Flute","sin(pi*x) + 0.08*z*sin(pi*x*23)*sin(pi*x*37)",1.4],["Resonant Acid Core","(0.55*x + 0.45*(x > 0 ? 0.7 : -0.7))",2.4],["Bronze Temple Gong","0.65*sin(pi*x) + 0.5*sin(pi*x*1.414)*z + 0.35*sin(pi*x*2.414)*pow(z,1.5)",1.55],["Electric Tine Piano","sin(pi*x) + 0.4*z*sin(pi*x*2.0) + 0.25*exp(-abs(x)*6)*sin(pi*x*14)*z",1.5]]
voic=[["Pure",lambda c:c,0],["Sub-Octave",lambda c:f"({c}) + 0.55*sin(pi*x*0.5)",-12],["Fifth-Harmonic",lambda c:f"({c}) + 0.42*sin(pi*x*1.498 + z*0.5)*z",0],["Stereo Chorus",lambda c:f"({c}) + 0.45*sin(pi*x*1.004 + z*2*pi)",0],["Minor-7th Chord",lambda c:f"({c}) + 0.55*sin(pi*x*1.189) + 0.5*sin(pi*x*1.498) + 0.4*sin(pi*x*1.781)*z",0],["Golden-Ratio Halo",lambda c:f"({c}) + 0.38*sin(pi*x*1.61803 + z*2*pi)*pow(z, 1.3)",12]]
arts=[["Pluck",["e",0,0.002,0.34,0.05,0.5,0,48],[0.375,0.46,0.28]],["Swell Pad",["a",0,0.36,0,1,0,0,48],[1.5,0.62,0.38]],["LFO Drift",["s",0.14,0.25,0,1,0,0,48],[0.75,0.56,0.34]],["Dub Echo",["e",0,0.003,0.26,0,0.75,0,36],[0.75,0.66,0.42]]]
MC={'Velvet Analog Brass':'Leads & brass','West-Coast Wavefolder':'Experimental & rhythmic','Crystalline Glass Bar':'Acoustic & world','Warm Tube Sub-Sine':'Bass','Bowed Chamber String':'Acoustic & world','Hollow Reed Clarinet':'Acoustic & world','Metallic FM Bell':'Experimental & rhythmic','Vintage PWM Ensemble':'Atmospheric','Additive Organ Drawbars':'Keys & organs','Vocal Formant Choir':'Atmospheric','Tape-Saturated Saw':'Leads & brass','Plucked Nylon String':'Acoustic & world','Deep Reese Phase-Bass':'Bass','Baroque Harpsichord':'Keys & organs','Breath & Air Flute':'Acoustic & world','Resonant Acid Core':'Bass','Bronze Temple Gong':'Ceremonial & sound bath','Electric Tine Piano':'Keys & organs'}
mx=[]
for cn,ce,dr in cores:
    for vn,vw,sh in voic:
        for an,pr,ec in arts:
            p=list(pr); p[7]=max(24,min(72,pr[7]+sh))
            mx.append(dict(n=f"{cn} · {vn} ({an})",e=f"tanh({dr} * ({vw(ce)})) * (1 - 0.15*abs(x))",p=p,x=ec,reg="C1 - G3" if p[7]<=36 else "C2 - C6",
                mod=f"{an} envelope / LFO",tip=f"{cn} voiced as {vn} with {an} articulation.",kind='x',c=MC[cn],fam='Boutique · Matrix',raw=-1))
allx=cur+rest+mx
print(len(cur),len(rest),len(mx),len(allx))
from collections import Counter
print(Counter(y['c'] for y in cur+rest))
json.dump(allx,open('/home/claude/bq/staged.json','w'),ensure_ascii=False)
