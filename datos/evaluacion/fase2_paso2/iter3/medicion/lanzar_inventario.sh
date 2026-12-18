#!/usr/bin/env bash
# Inventario por ejecución (regla a) de la iteración 2 con el lector (H.13): las pruebas animales de la fase 1 (órdenes de
# ../../inventario/ordenes.txt) en la rama con los dos interruptores encendidos («ambos») y con solo la comparación
# («comparacion»: MemoriaTrabajo.ACTIVA = False en el proceso, con interruptores.py). main: los datos de la iteración 1
# (main 38412e0 sin cambios). 3 procesos como máximo; plazo lógico 40.
T=F:/code/tmp/encargo27/iter3/inventario
mkdir -p $T/ambos $T/comparacion
una() {
  conf=$1; nombre=$2; shift 2
  if [ "$conf" = comparacion ]; then pre="datos/evaluacion/fase2_paso2/iter2/medicion/interruptores.py 0 1"; else pre=""; fi
  cd F:/code/IdA && F:/code/IdA/.venv/Scripts/python.exe $pre herramientas/laboratorio.py ejecutar "$@" --plazo-logico 40 \
     --quiet --salida $T/$conf/$nombre.json > $T/$conf/log_$nombre.txt 2>&1
  echo "$conf $nombre salida=$?"
}
export -f una; export T
( sed 's/^/ambos /' F:/code/IdA/datos/evaluacion/fase2_paso2/inventario/ordenes.txt;
  sed 's/^/comparacion /' F:/code/IdA/datos/evaluacion/fase2_paso2/inventario/ordenes.txt ) | xargs -P ${PAR:-3} -L 1 bash -c 'una "$@"' _
echo LOTE TERMINADO
