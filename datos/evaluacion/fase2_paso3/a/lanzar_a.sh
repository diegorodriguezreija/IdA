#!/usr/bin/env bash
# Parte A: identidad de lo apagado, 10 vidas por semilla, plazo lógico 40, 3 procesos. Uso: bash lanzar_a.sh <carpeta temporal>
T="$1"; mkdir -p "$T"
for c in main:ninguno e12:buffer,consolidacion e4:reduccion e5:evocacion; do for s in 31 32; do echo "${c%%:*} ${c#*:} $s"; done; done |
xargs -P 3 -L 1 bash -c '.venv/Scripts/python.exe datos/evaluacion/fase2_paso3/a/ejecutar_apagado.py $1 ejecutar --mundo minigrid --agente ida --semilla $2 --vidas 10 --plazo-logico 40 --quiet --salida '"$T"'/rd_minigrid_$0_$2.json > '"$T"'/log_$0_$2.txt 2>&1; echo "$0 $2 salida=$?"'
