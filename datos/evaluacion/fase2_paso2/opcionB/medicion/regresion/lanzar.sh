#!/usr/bin/env bash
# Opción B (H.14): regresión de la fase 1, solo la rama; main, la de iter3/medicion/regresion/main (38412e0 sin cambios).
# Regresión de la fase 1 (DISENO D8, regla b; orden del director, paso 7): las pruebas animales que cambian según el
# inventario, 30 vidas por condición y semilla (60 por prueba), en la rama y en main (worktree en 38412e0), con la
# estructura del paso 0d (IdA; sin R2 en la elección; la referencia al azar en la extinción, solo en la rama: no depende
# del árbol). Una orden por línea: ARBOL SALIDA ARGUMENTOS...; 3 procesos como máximo; plazo lógico 40.
T=F:/code/tmp/encargo27/opcionB/regresion
PY=/f/code/IdA/.venv/Scripts/python.exe
una() {
  arbol=$1; nombre=$2; shift 2
  if [ "$arbol" = rama ]; then R=F:/code/IdA; else R=F:/code/tmp/encargo27/wt_main; fi
  S=$T/$arbol; mkdir -p $S
  cd "$R" || exit 1
  ini=$(date +%s)
  $PY herramientas/laboratorio.py ejecutar "$@" --vidas 30 --plazo-logico 40 --quiet --salida $S/$nombre.json > $S/log_$nombre.txt 2>&1
  echo "$arbol $nombre salida=$? segundos=$(( $(date +%s) - ini ))"
}
export -f una; export T PY
xargs -P 3 -L 1 bash -c 'una "$@"' _ < $1
echo LOTE TERMINADO
