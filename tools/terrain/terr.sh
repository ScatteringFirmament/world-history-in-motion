ROOT=${WHM_WORK:-work}
# bash terr.sh 名… ：补地形、等高线、海岸
cd "$ROOT"; mkdir -p ter/t app/ter/p; [ $(ls ter/t | grep -cE "^[0-5]_") -ge 1360 ] || venv/bin/python ter/dl.py   # 先备齐全球底图用的低级瓦片
venv/bin/python ter/patch.py "$@" | grep -v "need\|MB" ; venv/bin/python ter/contnew.py "$@"; venv/bin/python ter/coast.py "$@"; venv/bin/python bld/avif.py; venv/bin/python bld/avif_b.py; echo 完
