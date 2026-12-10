#!/bin/bash
# Fase 1, paso 1: D17 de conducta, bloque 119–121, main 5048a0e frente a la rama. Plazo lógico 40; 3 a la vez.
PY=/f/code/IdA/.venv/Scripts/python.exe
L=/f/code/tmp/paso1/logs; D=F:/code/tmp/paso1/d17
for s in 119 120 121; do
  for arbol in main:/f/code/tmp/ida-p1-main p1:/f/code/tmp/ida-p1; do
    n=${arbol%%:*}; r=${arbol#*:}
    echo "d17_${n}_${s}|cd $r && $PY herramientas/evaluar_crafter.py --pasos 100000 --semilla $s --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --salida $D/${n}_${s}.json"
  done
done | while IFS='|' read -r nombre orden; do
  printf '%s\n' "echo \"\$(date +%T) inicio $nombre\" >> $L/d17.log; ( $orden ) > $L/$nombre.log 2>&1; echo \"\$(date +%T) fin $nombre (código \$?)\" >> $L/d17.log"
done | xargs -d '\n' -P 3 -I{} bash -c "{}"
echo "$(date +%T) FIN" >> $L/d17.log
