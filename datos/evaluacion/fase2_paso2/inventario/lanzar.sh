#!/usr/bin/env bash
# Inventario (regla a) del paso 2: cada orden de ordenes.txt en main (worktree) y en la rama (interruptor encendido).
# 3 procesos como máximo; plazo lógico 40. Uso: bash lanzar.sh <main|rama>
ARBOL=$1
T=F:/code/tmp/encargo27/inventario
if [ "$ARBOL" = main ]; then RAIZ=F:/code/tmp/encargo27/wt_main; else RAIZ=F:/code/IdA; fi
mkdir -p $T/$ARBOL
una() {
  nombre=$1; shift
  cd $RAIZ && F:/code/IdA/.venv/Scripts/python.exe herramientas/laboratorio.py ejecutar "$@" --plazo-logico 40 --quiet \
     --salida $T/$ARBOL/$nombre.json > $T/$ARBOL/log_$nombre.txt 2>&1
  echo "$nombre salida=$?"
}
export -f una; export T RAIZ ARBOL
xargs -P 3 -L 1 bash -c 'una "$@"' _ < F:/code/IdA/datos/evaluacion/fase2_paso2/inventario/ordenes.txt
echo LOTE TERMINADO
