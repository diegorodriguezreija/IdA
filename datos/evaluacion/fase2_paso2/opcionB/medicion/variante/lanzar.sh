#!/usr/bin/env bash
# Variante reservada del laboratorio (DISENO, H.9 f), una sola vez: semillas 5090-5099, 12 vidas por semilla, rama y main.
# Una orden por línea: ARBOL NOMBRE HERRAMIENTA ARGUMENTOS...; 3 procesos como máximo; plazo lógico 40.
T=F:/code/tmp/encargo27/opcionB/variante
PY=/f/code/IdA/.venv/Scripts/python.exe
una() {
  arbol=$1; nombre=$2; herr=$3; shift 3
  if [ "$arbol" = rama ]; then R=F:/code/IdA; else R=F:/code/tmp/encargo27/wt_main; fi
  S=$T/$arbol; mkdir -p $S
  cd "$R" || exit 1
  ini=$(date +%s)
  $PY herramientas/$herr "$@" --plazo-logico 40 --variante-reservada --quiet --salida $S/$nombre.json > $S/log_$nombre.txt 2>&1
  echo "$arbol $nombre salida=$? segundos=$(( $(date +%s) - ini ))"
}
export -f una; export T PY
xargs -P 3 -L 1 bash -c 'una "$@"' _ < $1
echo LOTE TERMINADO
