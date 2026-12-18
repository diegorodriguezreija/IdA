#!/usr/bin/env bash
# Hito (laboratorio) y cámara del paso 2: la rama (MemoriaTrabajo encendida), una orden por línea; 3 procesos como
# máximo; plazo lógico 40. Uso: bash lanzar_hito.sh <ordenes> <carpeta>
ORD=$1; T=$2
mkdir -p $T
una() {
  nombre=$1; shift
  cd F:/code/IdA && t0=$(date +%s) && .venv/Scripts/python.exe herramientas/laboratorio_rd.py ejecutar "$@" --plazo-logico 40 \
     --quiet --salida $T/$nombre.json > $T/log_$nombre.txt 2>&1
  echo "$nombre salida=$? en $(( $(date +%s) - t0 )) s"
}
export -f una; export T
xargs -P 3 -L 1 bash -c 'una "$@"' _ < $ORD
echo LOTE TERMINADO
