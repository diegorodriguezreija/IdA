#!/bin/bash
# traza.sh ARBOL : el trazador de 0b en Dynamic-Obstacles, semillas 31 y 32, 200 episodios
ARBOL=$1
PY=F:/code/IdA/.venv/Scripts/python.exe
T=F:/code/tmp/fase2_paso0c/wt_rama/datos/evaluacion/fase2_paso0c/traza_minigrid.py
D=F:/code/tmp/fase2_paso0c/d/$ARBOL
for s in 31 32; do
  IDA_RAIZ=F:/code/tmp/fase2_paso0c/wt_$ARBOL $PY $T MiniGrid-Dynamic-Obstacles-8x8-v0 $s 200 $D/mg_MiniGrid-Dynamic-Obstacles-8x8-v0_$s.json.gz > $D/log_traza_$s.txt 2>&1 &
done
wait
