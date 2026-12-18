#!/usr/bin/env bash
# Control de humo de la opción B (PUERTAS 8.4, modificado el 17/12/2026): Crafter sin herencia, semillas 31-33, 20 000
# pasos; MiniGrid niveles 1-3, semilla 31, 50 episodios, con y sin manual. Rama y main (worktree en 38412e0).
# Una orden por línea: ARBOL NOMBRE HERRAMIENTA ARGUMENTOS...; 3 procesos como máximo; plazo lógico 40.
T=F:/code/tmp/encargo27/opcionB/humo
PY=/f/code/IdA/.venv/Scripts/python.exe
una() {
  arbol=$1; nombre=$2; herr=$3; shift 3
  if [ "$arbol" = rama ]; then R=F:/code/IdA; else R=F:/code/tmp/encargo27/wt_main; fi
  S=$T/$arbol; mkdir -p $S
  cd "$R" || exit 1
  ini=$(date +%s)
  $PY herramientas/$herr "$@" --plazo-logico 40 --quiet --salida $S/$nombre.json > $S/log_$nombre.txt 2>&1
  echo "$arbol $nombre salida=$? segundos=$(( $(date +%s) - ini ))"
}
export -f una; export T PY
xargs -P 3 -L 1 bash -c 'una "$@"' _ < $1
echo LOTE TERMINADO
