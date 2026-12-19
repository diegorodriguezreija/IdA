#!/bin/bash
# Potencia del paso 4 con 240 vidas, la firma de la selección (pareada) y el paso 4 sin «cuándo».
export PYTHONIOENCODING=utf-8
S=datos/evaluacion/fase2_paso3/sim; P=.venv/Scripts/python.exe
{ echo "ep 10 240 p4_cuota_c"; echo "par 10 120 p4_cuota_c,p4_al_azar"; echo "par 10 240 p4_cuota_c,p4_al_azar"
  echo "par 10 120 p4_cuota_c,p4_cuota_c"; echo "ep 10 120 p4_sin_cuando"; echo "ep 10 240 p4_070"; } |
  xargs -P3 -L1 sh -c "$P $S/sim_ep.py \$0 \$1 \$2 \$3 L=300 NU=4 > $S/v2/\$0_\$3_\$2vidas.txt 2>&1"
