#!/bin/bash
# uso: crafter.sh ETIQUETA WORKTREE SEMILLA
SP="C:/Users/aline/AppData/Local/Temp/claude/s/768846015829/scratchpad"
PY="C:/Users/aline/Documents/diego/IdA/IdA/.venv/Scripts/python.exe"
D="C:/Users/aline/Documents/diego/IdA/IdA/datos/evaluacion/g5_preparacion"
T0=$(date +%s)
cd "$SP/$2" && "$PY" herramientas/evaluar_crafter.py --pasos 100000 --semilla $3 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --salida "$D/crafter_$1_$3.json" > "$SP/crafter_$1_$3.log" 2>&1
echo "$1 $3 rc=$? $(( $(date +%s) - T0 )) s"
