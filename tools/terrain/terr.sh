# bash terr.sh 名… ：补地形、等高线、海岸
cd ${WHM_WORK:-work}; venv/bin/python ter/patch.py "$@" | grep -v "need\|MB" ; venv/bin/python ter/contnew.py "$@"; venv/bin/python ter/coast.py "$@"; echo 完
