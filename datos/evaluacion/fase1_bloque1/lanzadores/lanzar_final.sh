#!/bin/bash
# Fase 1, bloque 1, parte C: lote final sobre el commit fec89a4 (árbol limpio). Semillas 31 y 32, plazo lógico 40.
cd /f/code/tmp/ida-b1/herramientas
PY=/f/code/IdA/.venv/Scripts/python.exe
D=/f/code/tmp/bloque1/final
date
{
for s in 31 32; do echo "legados --semilla $s --plazo-logico 40 --quiet --salida $D/legados_$s.json"; done
for mundo in minigrid camara; do
  if [ $mundo = minigrid ]; then pre=extincion; else pre=camara_extincion; fi
  for s in 31 32; do
    E="ejecutar --prueba extincion --plazo-logico 40 --quiet --mundo $mundo --semilla $s"
    echo "$E --agente ida --salida $D/${pre}_ida_$s.json"
    echo "$E --agente ida --asistida --salida $D/${pre}_ida_asistida_$s.json"
    for ab in sin_r11 sin_r2 sin_primer_contacto; do echo "$E --agente ida --ablacion $ab --salida $D/${pre}_ida_${ab}_$s.json"; done
    for a in positivo borrado habituacion azar referencia_azar; do echo "$E --agente $a --salida $D/${pre}_${a}_$s.json"; done
  done
done
} | xargs -P 4 -I{} sh -c "$PY laboratorio.py {} > /dev/null 2>&1 || echo FALLO {}"
date
{
for s in 31 32; do for a in ida positivo azar obediente sin_herencia; do
  echo "ejecutar --prueba instinto --plazo-logico 40 --quiet --semilla $s --agente $a --legados $D/legados_$s.json --salida $D/instinto_${a}_$s.json"
done; done
} | xargs -P 4 -I{} sh -c "$PY laboratorio.py {} > /dev/null 2>&1 || echo FALLO {}"
date
echo TERMINADO
