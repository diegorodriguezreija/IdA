#!/bin/bash
# Tarea 1: DoorKey-5x5 sin manual, 200 episodios, semillas 31 y 32; main, 5048a0e y main sin primer contacto.
cd /c/Users/aline/Documents/diego/IdA/tmp/p5b
PY=/c/Users/aline/Documents/diego/IdA/IdA/.venv/Scripts/python.exe
{
for s in 31 32; do
  echo "wt_main t1/dk5_main_$s.json --semilla $s"
  echo "wt_ref t1/dk5_ref_$s.json --semilla $s"
  echo "wt_main t1/dk5_main_sinpc_$s.json --semilla $s --sin-primer-contacto"
done
} | xargs -P 2 -L 1 sh -c "$PY scripts/diag_f18.py \$0 \$@ --episodios 200 --sin-manual --plazo-logico 40" > t1/lanzador.log 2>&1
echo FIN >> t1/lanzador.log
