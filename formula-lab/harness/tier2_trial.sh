#!/bin/bash
# usage: tier2_trial.sh <dir with trial index.html> <tag> <port>   — renders, compares, retries failures twice
D=$1; T=$2; PORT=$3; cd /tmp/mh
./run_t2.sh "$D" index.html $T $PORT > /tmp/mh/$T.log 2>&1
python3 compare.py tier2 /tmp/mh/baseA /tmp/mh/$T /tmp/mh/noise.json > /tmp/mh/$T.result; F=$(python3 -c "import json;print(len(json.load(open('/tmp/mh/$T.fails.json'))))")
for r in 1 2; do
  [ "$F" = "0" ] && break
  python3 -c "import json;f=set(json.load(open('/tmp/mh/$T.fails.json')));S=json.load(open('/tmp/mh/tier2.json'));json.dump([x for x in S if x['i'] in f],open('/tmp/mh/${T}_retry.json','w'))"
  cd "$D" && (python3 -m http.server $PORT >/dev/null 2>&1 &) ; sleep 1; python3 /tmp/mh/fchain.py $PORT index.html /tmp/mh/${T}_retry.json /tmp/mh/${T}_r$r.json >/dev/null; pkill -f "http.server $PORT"; cd /tmp/mh
  python3 compare.py tier2 /tmp/mh/baseA /tmp/mh/$T /tmp/mh/noise.json $(for k in $(seq 1 $r); do echo /tmp/mh/${T}_r$k; done) > /tmp/mh/$T.result
  F=$(python3 -c "import json;print(len(json.load(open('/tmp/mh/$T.fails.json'))))")
done
cat /tmp/mh/$T.result
