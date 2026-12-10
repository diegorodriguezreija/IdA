#!/bin/bash
# Fase 1, bloque 1, iteración 2, etapa 4: el hito (laboratorio y cámara, sin asistir, semillas 31 y 32, con las ablaciones),
# los sintéticos con el hash nuevo, la asistida (información) y el control de humo de la rama. Plazo lógico 40, 4 a la vez.
# Sin «cd» dentro de xargs: cada herramienta por su ruta absoluta.
PY=/f/code/IdA/.venv/Scripts/python.exe
R=F:/code/tmp/ida-b1
D=F:/code/tmp/bloque1/it2/etapa4
date
{
for mundo in minigrid camara; do
  if [ $mundo = minigrid ]; then pre=extincion; else pre=camara_extincion; fi
  for s in 31 32; do
    E="$PY $R/herramientas/laboratorio.py ejecutar --prueba extincion --plazo-logico 40 --quiet --mundo $mundo --semilla $s"
    echo "$E --agente ida --salida $D/lab/${pre}_ida_$s.json"
    for ab in sin_r11 sin_r2 sin_primer_contacto; do echo "$E --agente ida --ablacion $ab --salida $D/lab/${pre}_ida_${ab}_$s.json"; done
    echo "$E --agente ida --asistida --salida $D/lab/${pre}_ida_asistida_$s.json"
    for a in positivo borrado habituacion azar referencia_azar; do echo "$E --agente $a --salida $D/lab/${pre}_${a}_$s.json"; done
  done
done
echo "$PY $R/herramientas/evaluar_crafter.py --pasos 20000 --semilla 31 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --quiet --salida $D/humo/rama/crafter_31.json"
for nivel in 1 2 3; do
  echo "$PY $R/herramientas/evaluar_minigrid.py --nivel $nivel --semilla 31 --episodios 50 --plazo-logico 40 --quiet --salida $D/humo/rama/n${nivel}_manual.json"
  echo "$PY $R/herramientas/evaluar_minigrid.py --nivel $nivel --semilla 31 --episodios 50 --plazo-logico 40 --sin-manual --quiet --salida $D/humo/rama/n${nivel}_sinmanual.json"
done
} | xargs -d '\n' -P 4 -I{} bash -c "{} > /dev/null 2>&1 || echo FALLO {}"
date
echo TERMINADO
