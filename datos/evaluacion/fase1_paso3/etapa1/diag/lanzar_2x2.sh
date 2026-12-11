#!/bin/bash
# Paso 3, etapa 1d: ablación 2×2 en la prueba de instinto (legados con contraste), plazo lógico 40.
cd /f/code/tmp/ida-p3
PY=/f/code/IdA/.venv/Scripts/python.exe
for s in 31 32; do
  for c in base:- A:heredar_delante B:heredado_se_prueba AB:heredar_delante,heredado_se_prueba; do
    n=${c%%:*}; i=${c#*:}
    echo "$s $n $i"
  done
done | xargs -P 4 -L 1 bash -c 'arg=""; [ "$2" != "-" ] && arg="--interruptores $2"; '"$PY"' herramientas/laboratorio.py ejecutar --prueba instinto --agente ida --semilla $0 --legados F:/code/tmp/paso3/legados/legados_contraste_$0.json --plazo-logico 40 --quiet $arg --salida F:/code/tmp/paso3/diag/instinto_ida_$1_$0.json > F:/code/tmp/paso3/diag/log_$1_$0.txt 2>&1'
echo FIN
