#!/bin/bash
# Fase 1, paso 1 (el juicio del efecto): firmas y prueba dirigida. Plazo lógico 40 en todo; como mucho 3 a la vez.
# Árboles: main (origin/main 5048a0e), c1 (commit 1 d3527b1, solo reenvío del dato) y p1 (rama, commit 2).
PY=/f/code/IdA/.venv/Scripts/python.exe
MAIN=/f/code/tmp/ida-p1-main; C1=/f/code/tmp/ida-p1-c1; P1=/f/code/tmp/ida-p1
D=F:/code/tmp/paso1
L=/f/code/tmp/paso1/logs
mkdir -p $L /f/code/tmp/paso1/minigrid/main /f/code/tmp/paso1/minigrid/c1 /f/code/tmp/paso1/minigrid/p1 /f/code/tmp/paso1/lab /f/code/tmp/paso1/traza
etapa1() {
  for arbol in main:$MAIN c1:$C1 p1:$P1; do
    n=${arbol%%:*}; r=${arbol#*:}
    echo "equiv_$n|cd $r && $PY herramientas/equivalencia.py"
  done
  for arbol in c1:$C1 p1:$P1; do
    n=${arbol%%:*}; r=${arbol#*:}
    echo "inv_$n|cd $r && $PY herramientas/invariancia.py"
  done
  for arbol in main:$MAIN c1:$C1 p1:$P1; do
    n=${arbol%%:*}; r=${arbol#*:}
    for nivel in 1 2 3; do
      echo "mg_${n}_n${nivel}_manual|cd $r && $PY herramientas/evaluar_minigrid.py --nivel $nivel --semilla 31 --episodios 50 --plazo-logico 40 --quiet --salida $D/minigrid/$n/n${nivel}_manual.json"
      echo "mg_${n}_n${nivel}_sinmanual|cd $r && $PY herramientas/evaluar_minigrid.py --nivel $nivel --semilla 31 --episodios 50 --plazo-logico 40 --sin-manual --quiet --salida $D/minigrid/$n/n${nivel}_sinmanual.json"
    done
  done
  for s in 31 32; do
    for a in positivo borrado habituacion azar referencia_azar ida; do
      echo "lab_ext_${a}_${s}|cd $P1 && $PY herramientas/laboratorio.py ejecutar --prueba extincion --agente $a --semilla $s --plazo-logico 40 --quiet --salida $D/lab/extincion_${a}_${s}.json"
    done
    echo "lab_ext_ida_asistida_${s}|cd $P1 && $PY herramientas/laboratorio.py ejecutar --prueba extincion --agente ida --asistida --semilla $s --plazo-logico 40 --quiet --salida $D/lab/extincion_ida_asistida_${s}.json"
    echo "lab_legados_${s}|cd $P1 && $PY herramientas/laboratorio.py legados --semilla $s --plazo-logico 40 --quiet --salida $D/lab/legados_${s}.json"
  done
}
etapa2() {
  for s in 31 32; do
    for a in positivo obediente sin_herencia azar ida; do
      echo "lab_ins_${a}_${s}|cd $P1 && $PY herramientas/laboratorio.py ejecutar --prueba instinto --agente $a --semilla $s --legados $D/lab/legados_${s}.json --plazo-logico 40 --quiet --salida $D/lab/instinto_${a}_${s}.json"
    done
    # informativo: IdA con los legados del paso 0 (generados con main), para separar el legado del juicio en vida
    echo "lab_ins_ida_legados0_${s}|cd $P1 && $PY herramientas/laboratorio.py ejecutar --prueba instinto --agente ida --semilla $s --legados $P1/datos/evaluacion/laboratorio/legados_${s}.json --plazo-logico 40 --quiet --salida $D/lab_legados0/instinto_ida_${s}.json"
    for modo in sin_asistir asistida; do
      echo "traza_${modo}_${s}|cd $P1 && $PY $D/traza_juicio.py F:/code/tmp/ida-p1 $s $modo $D/traza/traza_${modo}_${s}.json $D/lab"
    done
  done
}
correr() {
  while IFS='|' read -r nombre orden; do
    printf '%s\n' "echo \"\$(date +%T) inicio $nombre\" >> $L/lanzador.log; ( $orden ) > $L/$nombre.log 2>&1; echo \"\$(date +%T) fin $nombre (código \$?)\" >> $L/lanzador.log"
  done | xargs -d '\n' -P 3 -I{} bash -c "{}"
}
mkdir -p /f/code/tmp/paso1/lab_legados0
echo "$(date) ETAPA 1" >> $L/lanzador.log; etapa1 | correr
echo "$(date) ETAPA 2" >> $L/lanzador.log; etapa2 | correr
echo "$(date) FIN" >> $L/lanzador.log
