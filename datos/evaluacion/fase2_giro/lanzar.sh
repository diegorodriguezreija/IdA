#!/usr/bin/env bash
# Lote de mediciones del giro: una orden por línea (nombre, herramienta y argumentos), con el contador (medir.py) y 3 procesos
# como máximo. Uso: bash lanzar.sh <ordenes> <árbol> <salida>
ORD=$1; export IDA_RAIZ=$2 T=$3 M=$(cd "$(dirname "$0")" && pwd -W)
export PY=${PY:-$(git rev-parse --show-toplevel)/.venv/Scripts/python.exe}
mkdir -p "$T/cont"
una() {
  nombre=$1; herr=$2; shift 2
  cd "$IDA_RAIZ" && t0=$(date +%s) && "$PY" "$M/medir.py" "$T/cont/$nombre.json" "$herr" "$@" --quiet --salida "$T/$nombre.json" > "$T/log_$nombre.txt" 2>&1
  echo "$nombre salida=$? en $(( $(date +%s) - t0 )) s"
}
export -f una
xargs -P ${NP:-3} -L 1 bash -c 'una "$@"' _ < "$ORD"
echo LOTE TERMINADO
