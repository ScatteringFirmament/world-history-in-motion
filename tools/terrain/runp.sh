cd ${WHM_WORK:-work}/ter; ../venv/bin/python - <<'P'
import json,os,subprocess
V=list(json.load(open('views.json'))); print(len(V))
subprocess.run(['../venv/bin/python','patch.py']+V)
P
