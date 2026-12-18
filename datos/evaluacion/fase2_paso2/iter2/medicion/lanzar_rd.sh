#!/usr/bin/env bash
# Respuesta demorada de la iteración 2: una orden por línea: NOMBRE CONF(ambos|comparacion) ARGUMENTOS...
# «ambos»: el código de la rama (los dos interruptores encendidos); «comparacion»: MemoriaTrabajo.ACTIVA = False en el
# proceso (interruptores.py 0 1). 3 procesos como máximo; plazo lógico 40. Uso: bash lanzar_rd.sh <ordenes> <carpeta>
ORD=$1; T=$2
mkdir -p $T
una() {
  nombre=$1; conf=$2; shift 2
  if [ "$conf" = comparacion ]; then pre="datos/evaluacion/fase2_paso2/iter2/medicion/interruptores.py 0 1"; else pre=""; fi
  cd F:/code/IdA && t0=$(date +%s) && .venv/Scripts/python.exe $pre herramientas/laboratorio_rd.py ejecutar "$@" \
     --plazo-logico 40 --quiet --salida $T/$nombre.json > $T/log_$nombre.txt 2>&1
  echo "$nombre salida=$? en $(( $(date +%s) - t0 )) s"
}
export -f una; export T
xargs -P 3 -L 1 bash -c 'una "$@"' _ < $ORD
echo LOTE TERMINADO
