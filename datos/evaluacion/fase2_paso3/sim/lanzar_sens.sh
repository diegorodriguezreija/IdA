#!/bin/bash
# Sensibilidad: demora larga, número de vidas, sucesos fallidos y número de sucesos. 3 procesos. Desde la raíz.
export PYTHONIOENCODING=utf-8
S=datos/evaluacion/fase2_paso3/sim; P=.venv/Scripts/python.exe
A=main,ep,ep_070,un_lugar,p4,p4_lesion
( $P $S/sim_ep.py ep 10 120 $A L=300 > $S/sens_L300.txt 2>&1; $P $S/sim_ep.py ep 10 120 main,ep EV=3 > $S/sens_EV3.txt 2>&1 ) &
( $P $S/sim_ep.py ep 10 120 $A L=600 > $S/sens_L600.txt 2>&1; $P $S/sim_ep.py ep 10 120 main,ep EV=4 > $S/sens_EV4.txt 2>&1 ) &
( $P $S/sim_ep.py ep 20 60 $A > $S/sens_60vidas.txt 2>&1; $P $S/sim_ep.py ep 10 120 main,ep P_MISS=0.1 > $S/sens_fallos.txt 2>&1 ) &
wait
