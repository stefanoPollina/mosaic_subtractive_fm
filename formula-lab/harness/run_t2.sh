#!/bin/bash
# usage: run_t2.sh <dir-with-index.html> <html-name> <tag> <port>
cd "$1" && (python3 -m http.server $4 >/dev/null 2>&1 &) ; sleep 1
python3 /tmp/mh/fchain.py $4 "$2" /tmp/mh/t2a.json /tmp/mh/$3_a.json &
python3 /tmp/mh/fchain.py $4 "$2" /tmp/mh/t2b.json /tmp/mh/$3_b.json &
wait; pkill -f "http.server $4"; echo "done $3"
