#!/usr/bin/env bash
# Los dos árboles en una sola cola de 3 procesos. Uso: bash lote.sh <árbol main> <árbol rama> <salida> <lista> [...]
# Cada lista es ordenes_<lista>.txt; la salida queda en <salida>/<main|rama>/<lista>.
export A_main=$1 A_rama=$2 T=$3 M=$(cd "$(dirname "$0")" && pwd -W); shift 3
export PY=${PY:-$(git rev-parse --show-toplevel)/.venv/Scripts/python.exe}
una() {
  g=$1; lista=$2; nombre=$3; herr=$4; shift 4; a=A_$g; export IDA_RAIZ=${!a}; D=$T/$g/$lista; mkdir -p "$D/cont"
  cd "$IDA_RAIZ" && t0=$(date +%s) && "$PY" "$M/medir.py" "$D/cont/$nombre.json" "$herr" "$@" --quiet --salida "$D/$nombre.json" > "$D/log_$nombre.txt" 2>&1
  echo "$g $lista $nombre salida=$? en $(( $(date +%s) - t0 )) s"
}
export -f una
for l in "$@"; do for g in main rama; do sed "s/^/$g $l /" "$M/ordenes_$l.txt"; done; done | xargs -P ${NP:-3} -L 1 bash -c 'una "$@"' _
echo LOTE TERMINADO
