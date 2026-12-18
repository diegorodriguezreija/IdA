#!/usr/bin/env bash
# Aprovechamiento en Crafter de la opción B (DISENO H.13 y H.14; HOJA, fila 2; puertas del paso 0b, §6.1 y §6.3, fijadas
# antes de medir): main (worktree en 38412e0), la rama y la ablación (la rama con MemoriaTrabajo.ACTIVA = False en el
# proceso, interruptores.py 0 1), semillas 31-33, 230 000 pasos, sin herencia, con la orden de C2 del 0b.
# Una orden por línea: CONF NOMBRE SEMILLA (CONF: main | rama | ablacion); 3 procesos como máximo; plazo lógico 40.
T=C:/Users/aline/Documents/diego/IdA/tmp/encargo27/opcionB/crafter
PY=/c/Users/aline/Documents/diego/IdA/IdA/.venv/Scripts/python.exe
una() {
  conf=$1; nombre=$2; semilla=$3
  pre=""
  if [ "$conf" = main ]; then R=C:/Users/aline/Documents/diego/IdA/tmp/encargo27/wt_main; else R=C:/Users/aline/Documents/diego/IdA/IdA; fi
  if [ "$conf" = ablacion ]; then pre="datos/evaluacion/fase2_paso2/iter2/medicion/interruptores.py 0 1"; fi
  S=$T/$conf; mkdir -p $S
  cd "$R" || exit 1
  ini=$(date +%s)
  $PY $pre herramientas/evaluar_crafter.py --pasos 230000 --semilla $semilla --sin-herencia --vista oficial \
     --manual estricto --perfil Equilibrado --plazo-logico 40 --quiet --salida $S/$nombre.json > $S/log_$nombre.txt 2>&1
  echo "$conf $nombre salida=$? segundos=$(( $(date +%s) - ini ))"
}
export -f una; export T PY
xargs -P 3 -L 1 bash -c 'una "$@"' _ < $1
echo LOTE TERMINADO
