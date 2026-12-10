#!/bin/bash
# Ajustes del director (fase 1, bloque 1): laboratorio iteración 5 y cámara iteración 2, semillas 31 y 32.
cd /f/code/tmp/ida-b1/herramientas
PY=/f/code/IdA/.venv/Scripts/python.exe
trabajos=()
for mundo in minigrid camara; do
  if [ $mundo = minigrid ]; then dir=/f/code/tmp/bloque1/lab_it5_limpio; pre=extincion; else dir=/f/code/tmp/bloque1/camara_it2_limpio; pre=camara_extincion; fi
  for s in 31 32; do
    trabajos+=("--mundo $mundo --agente ida --asistida --semilla $s --salida $dir/${pre}_ida_asistida_$s.json")
    trabajos+=("--mundo $mundo --agente ida --semilla $s --salida $dir/${pre}_ida_$s.json")
    for a in positivo borrado habituacion azar referencia_azar; do
      trabajos+=("--mundo $mundo --agente $a --semilla $s --salida $dir/${pre}_${a}_$s.json")
    done
  done
done
printf '%s\n' "${trabajos[@]}" | xargs -P 4 -I{} sh -c "$PY laboratorio.py ejecutar --prueba extincion --plazo-logico 40 --quiet {} > /dev/null 2>&1 || echo FALLO {}"
echo TERMINADO
