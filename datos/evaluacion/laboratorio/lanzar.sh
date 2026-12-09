#!/bin/bash
# Lanzador de la línea base del laboratorio animal (paso 0 de la fase 1). Plazo lógico 40.
cd /f/code/IdA
PY=.venv/Scripts/python.exe
D=F:/code/tmp/laboratorio
L=/f/code/tmp/laboratorio/logs
mkdir -p $L
tanda1() {
  for s in 31 32; do
    for a in positivo borrado habituacion azar referencia_azar ida; do
      echo "ejecutar --prueba extincion --agente $a --semilla $s --plazo-logico 40 --quiet --salida $D/extincion_${a}_${s}.json"
    done
    echo "ejecutar --prueba extincion --agente ida --asistida --semilla $s --plazo-logico 40 --quiet --salida $D/extincion_ida_asistida_${s}.json"
    echo "legados --semilla $s --plazo-logico 40 --quiet --salida $D/legados_${s}.json"
  done
  echo "diagnostico --semilla 31 --vidas 10 --plazo-logico 40 --quiet --salida $D/diagnostico_31.json"
}
tanda2() {
  for s in 31 32; do
    for a in positivo obediente sin_herencia azar ida; do
      echo "ejecutar --prueba instinto --agente $a --semilla $s --legados $D/legados_${s}.json --plazo-logico 40 --quiet --salida $D/instinto_${a}_${s}.json"
    done
  done
}
correr() { while read -r linea; do n=$(echo "$linea" | tr ' /:' '___' | tail -c 60); echo "$PY herramientas/laboratorio.py $linea > $L/$n.log 2>&1"; done | xargs -P 12 -I{} bash -c "{}"; }
date; tanda1 | correr; date; tanda2 | correr; date; echo FIN
