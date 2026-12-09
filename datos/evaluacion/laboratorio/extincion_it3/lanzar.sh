#!/bin/bash
# Lanzador del paso 0b (iteración 3 de la extinción): sintéticos y línea base de IdA, semillas 31 y 32. Plazo lógico 40.
cd /f/code/tmp/ida-0b
PY=/f/code/IdA/.venv/Scripts/python.exe
D=F:/code/tmp/laboratorio_0b/datos
L=/f/code/tmp/laboratorio_0b/logs
mkdir -p $L
tanda() {
  for s in 31 32; do
    for a in positivo borrado habituacion azar referencia_azar ida; do
      echo "ejecutar --prueba extincion --agente $a --semilla $s --plazo-logico 40 --quiet --salida $D/extincion_${a}_${s}.json"
    done
    echo "ejecutar --prueba extincion --agente ida --asistida --semilla $s --plazo-logico 40 --quiet --salida $D/extincion_ida_asistida_${s}.json"
  done
}
correr() { while read -r linea; do n=$(echo "$linea" | tr ' /:' '___' | tail -c 60); echo "$PY herramientas/laboratorio.py $linea > $L/$n.log 2>&1"; done | xargs -P 12 -I{} bash -c "{}"; }
date; tanda | correr; date; echo FIN
