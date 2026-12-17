#!/usr/bin/env bash
# Una orden por línea: ARBOL NOMBRE TIPO ARGUMENTOS...; 3 procesos como máximo; plazo lógico 40.
T=F:/code/tmp/fase2_paso0d
PY=/f/code/IdA/.venv/Scripts/python.exe
una() {
  arbol=$1; nombre=$2; tipo=$3; shift 3
  if [ "$arbol" = rama ]; then R=F:/code/IdA; else R=F:/code/tmp/fase2_paso0d/wt_main; fi
  S=$T/lote/$arbol; mkdir -p $S
  cd "$R" || exit 1
  ini=$(date +%s)
  case $tipo in
    traza) $PY F:/code/IdA/datos/evaluacion/fase2_paso0d/traza_p2a.py $R $S/${nombre}_p2a.json.gz -- "$@" --plazo-logico 40 --quiet --salida $S/$nombre.json > $S/log_$nombre.txt 2>&1 ;;
    lab) $PY herramientas/laboratorio.py "$@" --plazo-logico 40 --quiet --salida $S/$nombre.json > $S/log_$nombre.txt 2>&1 ;;
    minigrid) $PY herramientas/evaluar_minigrid.py "$@" --plazo-logico 40 --quiet --salida $S/$nombre.json > $S/log_$nombre.txt 2>&1 ;;
    crafter) $PY herramientas/evaluar_crafter.py "$@" --plazo-logico 40 --quiet --salida $S/$nombre.json > $S/log_$nombre.txt 2>&1 ;;
  esac
  echo "$arbol $nombre salida=$? segundos=$(( $(date +%s) - ini ))"
}
export -f una; export T PY
xargs -P 3 -L 1 bash -c 'una "$@"' _ < ${1:-$T/lote/ordenes.txt}
echo LOTE TERMINADO
