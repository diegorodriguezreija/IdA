#!/bin/bash
# Fase 1, bloque 1, parte C: control de humo, main (d293ddb) frente a la rama (fec89a4). Plazo lógico 40, 4 a la vez.
# Sin «cd»: cada herramienta se llama por su ruta absoluta (su raíz sale de __file__). El primer intento con «cd» dentro
# de xargs corrió el código de F:\code\IdA (commit 6238971) en los dos casos: humo_invalido_sin_cd/.
PY=/f/code/IdA/.venv/Scripts/python.exe
D=F:/code/tmp/bloque1/humo
mkdir -p /f/code/tmp/bloque1/humo/main /f/code/tmp/bloque1/humo/rama
date
{
for arbol in main:F:/code/tmp/ida-b1-main rama:F:/code/tmp/ida-b1; do
  n=${arbol%%:*}; r=${arbol#*:}
  echo "$PY $r/herramientas/evaluar_crafter.py --pasos 20000 --semilla 31 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --quiet --salida $D/$n/crafter_31.json"
  for nivel in 1 2 3; do
    echo "$PY $r/herramientas/evaluar_minigrid.py --nivel $nivel --semilla 31 --episodios 50 --plazo-logico 40 --quiet --salida $D/$n/n${nivel}_manual.json"
    echo "$PY $r/herramientas/evaluar_minigrid.py --nivel $nivel --semilla 31 --episodios 50 --plazo-logico 40 --sin-manual --quiet --salida $D/$n/n${nivel}_sinmanual.json"
  done
done
} | xargs -d '\n' -P 4 -I{} bash -c "{} > /dev/null 2>&1 || echo FALLO {}"
date
echo TERMINADO
