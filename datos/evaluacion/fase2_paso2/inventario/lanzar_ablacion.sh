#!/usr/bin/env bash
# Ablación por identidad (DISENO, D7) y main de hoy de la cámara: una orden por línea de ordenes_ablacion.txt:
# NOMBRE ARBOL(main|rama) MODO(apagada|directa) HERRAMIENTA ARGUMENTOS... 3 procesos como máximo; plazo lógico 40.
T=F:/code/tmp/encargo27/ablacion
mkdir -p $T
una() {
  nombre=$1; arbol=$2; modo=$3; herr=$4; shift 4
  if [ "$arbol" = main ]; then raiz=F:/code/tmp/encargo27/wt_main; else raiz=F:/code/IdA; fi
  if [ "$modo" = apagada ]; then pre="F:/code/IdA/datos/evaluacion/fase2_paso2/inventario/apagada.py"; else pre=""; fi
  cd $raiz && F:/code/IdA/.venv/Scripts/python.exe $pre herramientas/$herr "$@" --plazo-logico 40 --quiet \
     --salida $T/$nombre.json > $T/log_$nombre.txt 2>&1
  echo "$nombre salida=$?"
}
export -f una; export T
xargs -P 3 -L 1 bash -c 'una "$@"' _ < F:/code/IdA/datos/evaluacion/fase2_paso2/inventario/ordenes_ablacion.txt
echo LOTE TERMINADO
