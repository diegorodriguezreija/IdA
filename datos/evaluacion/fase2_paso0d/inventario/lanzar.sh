#!/usr/bin/env bash
# Una orden por línea de ordenes.txt: NOMBRE HERRAMIENTA ARGUMENTOS...; 3 procesos como máximo.
cd /f/code/IdA
T=F:/code/tmp/fase2_paso0d
una() {
  nombre=$1; herr=$2; shift 2
  .venv/Scripts/python.exe datos/evaluacion/fase2_paso0d/traza_encuentros.py $herr $T/inv/$nombre.json.gz -- "$@" --plazo-logico 40 --quiet --salida $T/datos/$nombre.json > $T/log_$nombre.txt 2>&1
  echo "$nombre salida=$?"
}
export -f una; export T
xargs -P 3 -L 1 bash -c 'una "$@"' _ < $T/ordenes.txt
echo LOTE TERMINADO
