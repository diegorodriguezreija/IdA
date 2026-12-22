#!/bin/bash
# Lote de órdenes, 3 procesos como máximo. Cada línea: <nombre> <árbol> <script relativo al árbol> <args...>
# Uso: bash lote.sh <ordenes> <carpeta de logs>
ORD=$1; export L=$2
export PY=/c/Users/aline/Documents/diego/IdA/IdA/.venv/Scripts/python.exe
mkdir -p "$L"
una() {
  nombre=$1; arbol=$2; shift 2
  [ -f "$L/hecho_$nombre" ] && { echo "$nombre ya hecho"; return; }
  cd "$arbol" && t0=$(date +%s) && "$PY" "$@" > "$L/log_$nombre.txt" 2>&1
  r=$?; [ $r -eq 0 ] && touch "$L/hecho_$nombre"
  echo "$nombre salida=$r en $(( $(date +%s) - t0 )) s"
}
export -f una
echo $$ > "$L/lanzador.pid"
xargs -P ${P:-1} -L 1 bash -c 'una "$@"' _ < "$ORD"
echo LOTE TERMINADO
