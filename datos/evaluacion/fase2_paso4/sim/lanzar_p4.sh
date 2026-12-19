#!/bin/bash
# Todas las simulaciones del paso 4. Uso: bash lanzar_p4.sh <carpeta de salida temporal>
export PYTHONIOENCODING=utf-8 T=$1
R=$(git rev-parse --show-toplevel); S=$R/datos/evaluacion/fase2_paso4/sim; export P=$R/.venv/Scripts/python.exe S
{ for a in main p3 p4 p4_azar_almacen p4_azar_lote p4_070 p3_070; do echo "ep 2 10 240 $a"; done
  for a in azar main p3 p4; do echo "hito 0 10 120 $a"; done
  for n in 0 4; do for a in main p3 p4 p4_azar_almacen p4_azar_lote; do echo "ep $n 10 240 $a"; done; done
  for a in p4_otra_vez p4_085 p4_sin_cuando p4_sin_que mt_cap_12 mt_tau_largo un_lugar; do echo "ep 2 10 240 $a"; done; } |
  xargs -P 3 -L 1 sh -c '"$P" "$S/sim_p4.py" corre "$0" "$1" "$2" "$3" "$4" "$T"'
echo TERMINADO
