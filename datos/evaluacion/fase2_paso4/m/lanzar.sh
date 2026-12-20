#!/usr/bin/env bash
# Lote de mediciones del paso 4: como fase2_paso3/lanzar.sh, con la condición de medir.py. Una orden por línea: nombre,
# condición, herramienta y argumentos. 3 procesos. Uso: bash lanzar.sh <ordenes> <árbol> <salida>
ORD=$1; export IDA_RAIZ=$2 T=$3 M=$(cd "$(dirname "$0")" && pwd -W)
export PY=${PY:-$(git rev-parse --show-toplevel)/.venv/Scripts/python.exe}
mkdir -p "$T/cont"
una() {
  nombre=$1; cond=$2; herr=$3; shift 3
  cd "$IDA_RAIZ" && t0=$(date +%s) && "$PY" "$M/medir.py" "$cond" "$T/cont/$nombre.json" "$herr" "$@" --quiet --salida "$T/$nombre.json" > "$T/log_$nombre.txt" 2>&1
  echo "$nombre salida=$? en $(( $(date +%s) - t0 )) s"
}
export -f una
xargs -P ${NP:-3} -L 1 bash -c 'una "$@"' _ < "$ORD"
echo LOTE TERMINADO
