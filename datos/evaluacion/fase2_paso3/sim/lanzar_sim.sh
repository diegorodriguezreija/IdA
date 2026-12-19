#!/bin/bash
# Todos los agentes en el aparato propuesto (10 réplicas × 120 vidas), 3 procesos. Desde la raíz del repositorio.
export PYTHONIOENCODING=utf-8
S=datos/evaluacion/fase2_paso3/sim; P=.venv/Scripts/python.exe
$P $S/sim_ep.py ep 10 120 main,mt_tau_largo,mt_cap_12,un_lugar,azar > $S/ep_a.txt 2>&1 &
$P $S/sim_ep.py ep 10 120 ep,ep_exp,ep_sin_cuando,ep_sin_que,ep_070 > $S/ep_b.txt 2>&1 &
$P $S/sim_ep.py ep 10 120 ep_050,p4,p4_lesion,prefiere_sucesos,evita_sucesos > $S/ep_c.txt 2>&1 &
wait
$P $S/sim_ep.py hito 10 120 main,azar > $S/validacion_hito.txt 2>&1
$P $S/sim_ep.py hito 10 120 main FIJ=0 > $S/validacion_hito_sin_defecto.txt 2>&1
