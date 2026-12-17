#!/usr/bin/env bash
# Encargo 23, paso 5: el piloto de P2c (datos/evaluacion/fase2_paso0d/medicion/p2c/ordenes.txt) en el árbol de la rama
# sobre main, solo 10 vidas por mundo y semilla. Copia de p2c/lanzar.sh; 3 procesos como máximo; plazo lógico 40
# (traza_camara.py lo fija en 40).
P=F:/code/tmp/encargo23
PY=/f/code/IdA/.venv/Scripts/python.exe
una() {
  nombre=$1; tipo=$2; shift 2
  W=$P/rama; S=$P/piloto; mkdir -p $S
  cd "$W" || exit 1
  ini=$(date +%s)
  case $tipo in
    rd) $PY herramientas/laboratorio_rd.py "$@" --plazo-logico 40 --quiet --salida $S/$nombre.json > $S/log_$nombre.txt 2>&1 ;;
    traza0b) $PY datos/evaluacion/fase2_paso0b/diagnostico/traza_camara.py "$@" $S/$nombre.json.gz > $S/log_$nombre.txt 2>&1 ;;
  esac
  echo "$nombre salida=$? segundos=$(( $(date +%s) - ini ))"
}
export -f una; export P PY
xargs -P 3 -L 1 bash -c 'una "$@"' _ < /f/code/IdA/datos/evaluacion/fase2_paso0b/sobre_main/ordenes_piloto.txt
echo LOTE TERMINADO
