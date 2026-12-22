#!/bin/bash
# Lote de órdenes, 3 procesos como máximo (como fase3_paso1b/lote.sh). Cada línea: <nombre> <árbol> <script> <args...>
# Uso: P=3 bash lote.sh <ordenes> <carpeta de logs>
# Para cancelar: primero el lanzador (PID en <logs>/lanzador.pid) y después los hijos.
ORD=$1; export L=$2
export PY=/c/Users/aline/Documents/diego/IdA/IdA/.venv/Scripts/python.exe
export PYTHONIOENCODING=utf-8
mkdir -p "$L"
una() {
  nombre=$1; arbol=$2; shift 2
  [ -f "$L/hecho_$nombre" ] && { echo "$nombre ya hecho"; return; }
  cd "$arbol" && t0=$(date +%s) && "$PY" "$@" > "$L/log_$nombre.txt" 2>&1
  r=$?; [ $r -eq 0 ] && touch "$L/hecho_$nombre"
  echo "$nombre salida=$r en $(( $(date +%s) - t0 )) s" | tee -a "$L/lote.log"
}
export -f una
echo $$ > "$L/lanzador.pid"
xargs -P ${P:-1} -L 1 bash -c 'una "$@"' _ < "$ORD"
echo LOTE TERMINADO | tee -a "$L/lote.log"
