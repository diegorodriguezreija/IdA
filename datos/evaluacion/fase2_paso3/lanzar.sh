#!/usr/bin/env bash
# Lote de mediciones del paso 3: una orden por línea del fichero (nombre, herramienta y argumentos); 3 procesos como
# máximo. El plazo lógico va en cada orden que lo necesite (IdA). Uso: bash lanzar.sh <ordenes> <árbol> <salida>
ORD=$1; export ARBOL=$2 T=$3
export PY=${PY:-$(git rev-parse --show-toplevel)/.venv/Scripts/python.exe}
mkdir -p "$T"
una() {
  nombre=$1; shift
  cd "$ARBOL" && t0=$(date +%s) && "$PY" "herramientas/$1" "${@:2}" --quiet --salida "$T/$nombre.json" > "$T/log_$nombre.txt" 2>&1
  echo "$nombre salida=$? en $(( $(date +%s) - t0 )) s"
}
export -f una
xargs -P ${NP:-3} -L 1 bash -c 'una "$@"' _ < "$ORD"
echo LOTE TERMINADO
