#!/bin/bash
cd /f/code/tmp/ida-b1/herramientas
PY=/f/code/IdA/.venv/Scripts/python.exe
D=/f/code/tmp/bloque1/it1
{
for mundo in minigrid camara; do for s in 31 32; do
  echo "--mundo $mundo --agente ida --semilla $s --salida $D/${mundo}_ida_$s.json"
  echo "--mundo $mundo --agente ida --asistida --semilla $s --salida $D/${mundo}_ida_asistida_$s.json"
done; done
} | xargs -P 4 -I{} sh -c "$PY laboratorio.py ejecutar --prueba extincion --plazo-logico 40 --quiet {} > /dev/null 2>&1 || echo FALLO {}"
echo TERMINADO
