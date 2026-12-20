#!/bin/bash
# Respuesta del director (19/12/2026): competición en la recuperación, hito con las dos memorias y control de selección.
export PYTHONIOENCODING=utf-8
S=datos/evaluacion/fase2_paso3/sim; P=.venv/Scripts/python.exe
{ for a in main p3_cuota_c p4_cuota_c p4_al_azar p3_sin_cuando p3_sin_que p3_070 p4_070 un_lugar mt_cap_12 mt_tau_largo; do echo "ep $a"; done
  for a in main p3_cuota_c p4_cuota_c p4_lesion ep; do echo "hito $a"; done; } |
  xargs -P3 -L1 sh -c "$P $S/sim_ep.py \$0 10 120 \$1 L=300 NU=4 > $S/v2/\$0_\$1.txt 2>&1"
