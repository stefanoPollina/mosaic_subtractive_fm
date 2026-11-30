#!/bin/bash
# usage: runall.sh <index.html> <outprefix>
H=$1; O=$2; N=$(python3 -c "import json;print(len(json.load(open('/tmp/mh/states.json'))))"); P=${P:-4}; C=$(( (N+P-1)/P ))
for k in $(seq 0 $((P-1))); do node /tmp/mh/mrender.mjs "$H" /tmp/mh/states.json ${O}_$k.json $((k*C)) $(((k+1)*C)) & done; wait
python3 -c "
import json,glob
r=[];[r.extend(json.load(open(f))) for f in sorted(glob.glob('${O}_[0-9]*.json'),key=lambda s:int(s.rsplit('_',1)[1][:-5]))]
json.dump(r,open('${O}.json','w'));print('total',len(r),'errors',sum(1 for x in r if x['err']),'silent',sum(1 for x in r if x['peak']==0),'nan',sum(1 for x in r if x['nan']))"
