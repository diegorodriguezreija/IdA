#!/bin/bash
PY=/f/code/IdA/.venv/Scripts/python.exe
for ep in 11 16 22 28 39 54 72; do
  echo "$PY traza_crafter.py F:/code/tmp/ida-b1 $ep > crafter_rama_$ep.json 2>/dev/null"
  echo "$PY traza_crafter.py F:/code/tmp/ida-b1-main $ep > crafter_main_$ep.json 2>/dev/null"
done | xargs -d '\n' -P 4 -I{} bash -c "cd /f/code/tmp/bloque1/it2/etapa2; {}"
