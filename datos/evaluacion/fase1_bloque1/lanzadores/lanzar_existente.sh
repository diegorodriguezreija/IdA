#!/bin/bash
# Parte C, principio 1: lo existente (sesgo de la experiencia, F1, E1). Solo información.
cd /f/code/tmp/ida-b1/herramientas
PY=/f/code/IdA/.venv/Scripts/python.exe
D=/f/code/tmp/bloque1/existente
declare -A P=( [sesgo]='{"peso_experiencia":1.0}' [f1]='{"mecanismos":{"expectativa":true}}' [e1]='{"mecanismos":{"buffer":true}}' [todo]='{"peso_experiencia":1.0,"mecanismos":{"expectativa":true,"buffer":true}}' )
trabajos=()
for v in sesgo f1 e1 todo; do for mundo in minigrid camara; do for s in 31 32; do
  trabajos+=("$v|$mundo|$s")
done; done; done
printf '%s\n' "${trabajos[@]}" | xargs -P 4 -I{} bash -c 'IFS="|" read v mundo s <<< "{}"; declare -A P=( [sesgo]='"'"'{"peso_experiencia":1.0}'"'"' [f1]='"'"'{"mecanismos":{"expectativa":true}}'"'"' [e1]='"'"'{"mecanismos":{"buffer":true}}'"'"' [todo]='"'"'{"peso_experiencia":1.0,"mecanismos":{"expectativa":true,"buffer":true}}'"'"' ); '"$PY"' laboratorio.py ejecutar --mundo $mundo --prueba extincion --agente ida --semilla $s --plazo-logico 40 --quiet --condiciones normal --perfil "${P[$v]}" --salida '"$D"'/${v}_${mundo}_$s.json > /dev/null 2>&1 || echo FALLO {}'
echo TERMINADO
