#!/bin/bash
cd /c/Users/aline/Documents/diego/IdA/IdA
S=C:/Users/aline/AppData/Local/Temp/claude/s/876909203776/scratchpad/e44/d1
P=.venv/Scripts/python.exe
D=datos/evaluacion/fase3_paso1
( for ag in ninguna_sin i_sin ii_sin dos_sin ninguna_con i_con ii_con dos_con buscador_sin; do for r in 0 1 2 3 4; do
    $P $D/sinteticos_pradera.py vidas $ag $r $S/pradera/${ag}_r$r.json || echo FALLO $ag $r; done; done > $S/log_pradera.txt 2>&1 ) &
for celda in N B; do
  ( for tipo in positivo como_main constante azar; do for r in 0 1 2 3 4; do
      $P $D/lab_paso1.py sinteticos $celda $tipo $r $S/lab/${celda}_${tipo}_r$r.json || echo FALLO $celda $tipo $r; done; done > $S/log_$celda.txt 2>&1 ) &
done
wait
echo TERMINADO
