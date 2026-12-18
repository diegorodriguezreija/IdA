#!/usr/bin/env bash
# Identidad por ejecución (regla a) de la opción B (DISENO, H.14): las pruebas animales de la fase 1 (órdenes de
# ../../inventario/ordenes.txt, 10 vidas por prueba y semilla) en la rama, con los dos interruptores encendidos. main: los
# datos del inventario de la iteración 1 (main 38412e0 sin cambios), en F:/code/tmp/encargo27/inventario/main.
# 3 procesos como máximo; plazo lógico 40.
T=F:/code/tmp/encargo27/opcionB/inventario
mkdir -p $T/ambos
una() {
  nombre=$1; shift 1
  cd F:/code/IdA && F:/code/IdA/.venv/Scripts/python.exe herramientas/laboratorio.py ejecutar "$@" --plazo-logico 40 \
     --quiet --salida $T/ambos/$nombre.json > $T/ambos/log_$nombre.txt 2>&1
  echo "ambos $nombre salida=$?"
}
export -f una; export T
xargs -P ${PAR:-3} -L 1 bash -c 'una "$@"' _ < F:/code/IdA/datos/evaluacion/fase2_paso2/inventario/ordenes.txt
echo LOTE TERMINADO
