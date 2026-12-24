ROOT=${WHM_WORK:-work}
cd "$ROOT"/ter; ../venv/bin/python - <<'P'
import json,os,subprocess
V=list(json.load(open('views.json'))); print(len(V))
subprocess.run(['../venv/bin/python','patch.py']+V)
P
