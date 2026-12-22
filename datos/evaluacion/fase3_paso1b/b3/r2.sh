cd /c/Users/aline/Documents/diego/IdA/IdA
T=$1
mkdir -p C:/Users/aline/AppData/Local/Temp/claude/s/876909203776/scratchpad/e47/b3/r2_$T
for t in positivo como_main constante azar; do for r in 0 1 2 3 4; do
  [ -f C:/Users/aline/AppData/Local/Temp/claude/s/876909203776/scratchpad/e47/b3/r2_$T/B_${t}_r$r.json ] || .venv/Scripts/python.exe datos/evaluacion/fase3_paso1b/lab_paso1b.py $T sinteticos B $t $r C:/Users/aline/AppData/Local/Temp/claude/s/876909203776/scratchpad/e47/b3/r2_$T/B_${t}_r$r.json
done; done
.venv/Scripts/python.exe datos/evaluacion/fase3_paso1b/lab_paso1b.py $T veredictos_B C:/Users/aline/AppData/Local/Temp/claude/s/876909203776/scratchpad/e47/b3/r2_$T C:/Users/aline/AppData/Local/Temp/claude/s/876909203776/scratchpad/e47/b3/r2_$T/veredictos.json
.venv/Scripts/python.exe datos/evaluacion/fase3_paso1b/lab_paso1b.py $T techo C:/Users/aline/AppData/Local/Temp/claude/s/876909203776/scratchpad/e47/b3/r2_$T > C:/Users/aline/AppData/Local/Temp/claude/s/876909203776/scratchpad/e47/b3/r2_$T/techo.json
echo FIN R2 $T
