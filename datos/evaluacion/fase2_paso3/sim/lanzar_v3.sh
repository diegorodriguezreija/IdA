#!/bin/bash
# La regla decidida el 19/12/2026 (parada del punto 1): el almacén guarda cada suceso, los nulos compiten y no promueven;
# 5 sucesos valiosos y 0 vacíos. ``p3_cuota_c`` es la regla anterior, para comparar.
export PYTHONIOENCODING=utf-8
R=$(git rev-parse --show-toplevel); S=$R/datos/evaluacion/fase2_paso3/sim; P=$R/.venv/Scripts/python.exe
cd "$S" && mkdir -p v3
{ echo "hito_p3_todo sim_ep.py hito 10 120 p3_todo L=300"
  echo "hito_p3_cuota_c sim_ep.py hito 10 120 p3_cuota_c L=300"
  echo "pendiente_p3_todo pendiente_c.py p3_todo 100"
  for a in p3_todo p3_todo_070 p3_cuota_c p3_todo_sin_que p3_todo_sin_cuando main mt_tau_largo mt_cap_12 un_lugar; do
    echo "ep_$a sim_ep.py ep 10 120 $a L=300 NU=0"; done
  for a in p3_todo p3_todo_070; do echo "real_$a edad_real.py 0 0.02 20 $a 0"; done; } |
  xargs -P3 -L1 sh -c "n=\$0; $P \$@ > v3/\$n.txt 2>&1"
