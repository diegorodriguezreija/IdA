#!/bin/bash
# Iteración 2, etapa 1: validación de los sintéticos con los instrumentos nuevos (commit HEAD, controles positivos q_min 0,2). Sin «cd» en xargs.
PY=/f/code/IdA/.venv/Scripts/python.exe
L=F:/code/tmp/ida-b1/herramientas/laboratorio.py
D=F:/code/tmp/bloque1/it2/etapa1c
date
{
for mundo in minigrid camara; do
  if [ $mundo = minigrid ]; then pre=extincion; else pre=camara_extincion; fi
  for s in 31 32; do for a in positivo borrado habituacion azar referencia_azar; do
    echo "$PY $L ejecutar --prueba extincion --plazo-logico 40 --quiet --mundo $mundo --semilla $s --agente $a --salida $D/${pre}_${a}_$s.json"
  done; done
done
} | xargs -d '\n' -P 4 -I{} bash -c "{} > /dev/null 2>&1 || echo FALLO {}"
date; echo TERMINADO
