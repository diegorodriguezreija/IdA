#!/bin/bash
# lote.sh ARBOL(main|rama) FICHERO_DE_ORDENES : cada línea "nombre|argumentos de la herramienta"
set -u
ARBOL=$1; ORD=$2
PY=F:/code/IdA/.venv/Scripts/python.exe
SONDA=F:/code/tmp/fase2_paso0c/wt_rama/datos/evaluacion/fase2_paso0c/sonda_cambiante.py
D=${DSAL:-F:/code/tmp/fase2_paso0c/d/$ARBOL}
cd F:/code/tmp/fase2_paso0c/wt_$ARBOL
correr() {
  nombre=${1%%|*}; args=${1#*|}
  args=${args//@D/$D}
  $PY $SONDA --raiz . --salida $D/sonda_$nombre.json -- $args > $D/log_$nombre.txt 2>&1
  echo "$nombre fin $?"
}
export -f correr; export PY SONDA D
tr -d '\r' < $ORD | grep -v '^$' | xargs -P ${P:-3} -I{} bash -c 'correr "$@"' _ {}
