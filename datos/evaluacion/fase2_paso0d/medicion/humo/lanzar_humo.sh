#!/bin/bash
# Fase 2, paso 0d: control de humo estándar de Crafter (PUERTAS_CONDUCTA 8.4), rama frente a main, 2 procesos.
# Cada herramienta se llama por su ruta absoluta (su raíz sale de __file__).
PY=/f/code/IdA/.venv/Scripts/python.exe
D=F:/code/tmp/fase2_paso0d/humo
date '+%F %H:%M:%S'
{
for arbol in main:F:/code/tmp/fase2_paso0d/humo/wt_main rama:F:/code/tmp/fase2_paso0d/humo/wt_rama; do
  n=${arbol%%:*}; r=${arbol#*:}
  echo "$PY $r/herramientas/evaluar_crafter.py --pasos 20000 --semilla 31 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --quiet --salida $D/$n/crafter_31.json > $D/$n/log_crafter_31.txt 2>&1 || echo FALLO $n"
done
} | xargs -d '\n' -P 2 -I{} bash -c "{}"
date '+%F %H:%M:%S'
echo TERMINADO
