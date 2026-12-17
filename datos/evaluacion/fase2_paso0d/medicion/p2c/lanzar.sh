#!/usr/bin/env bash
# P2c: ARBOL NOMBRE TIPO ARGUMENTOS...; 3 procesos como máximo; plazo lógico 40 (traza_camara.py lo fija en 40).
P=F:/code/tmp/fase2_paso0d/p2c
PY=/f/code/IdA/.venv/Scripts/python.exe
una() {
  arbol=$1; nombre=$2; tipo=$3; shift 3
  W=$P/$arbol; S=$P/datos_$arbol; mkdir -p $S
  cd "$W" || exit 1
  ini=$(date +%s)
  case $tipo in
    rd) $PY herramientas/laboratorio_rd.py "$@" --plazo-logico 40 --quiet --salida $S/$nombre.json > $S/log_$nombre.txt 2>&1 ;;
    traza0b) $PY datos/evaluacion/fase2_paso0b/diagnostico/traza_camara.py "$@" $S/$nombre.json.gz > $S/log_$nombre.txt 2>&1 ;;
  esac
  echo "$arbol $nombre salida=$? segundos=$(( $(date +%s) - ini ))"
}
export -f una; export P PY
xargs -P 3 -L 1 bash -c 'una "$@"' _ < $P/ordenes.txt
echo LOTE TERMINADO
