#!/bin/bash
PY=/f/code/IdA/.venv/Scripts/python.exe
L=/f/code/tmp/paso1/logs
for arbol in main:/f/code/tmp/ida-p1-main c1:/f/code/tmp/ida-p1-c1 p1:/f/code/tmp/ida-p1; do
  n=${arbol%%:*}; r=${arbol#*:}
  echo "$(date +%T) inicio equiv_$n" >> $L/serie.log
  (cd $r && $PY herramientas/equivalencia.py) > $L/serie_equiv_$n.log 2>&1
  echo "$(date +%T) fin equiv_$n ($?)" >> $L/serie.log
  echo "$(date +%T) inicio inv_$n" >> $L/serie.log
  (cd $r && $PY herramientas/invariancia.py) > $L/serie_inv_$n.log 2>&1
  echo "$(date +%T) fin inv_$n ($?)" >> $L/serie.log
done
echo "$(date +%T) FIN" >> $L/serie.log
