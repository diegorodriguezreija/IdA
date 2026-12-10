#!/bin/bash
PY=/f/code/IdA/.venv/Scripts/python.exe; P1=F:/code/tmp/ida-p1; D=F:/code/tmp/paso1/recuento; L=/f/code/tmp/paso1/logs
cd /f/code/tmp/ida-p1
echo "$(date +%T) inicio crafter" >> $L/recuento.log
$PY F:/code/tmp/paso1/contar_juicio.py $P1 $D/crafter_31.json crafter --pasos 20000 --semilla 31 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --salida $D/crafter_31_eval.json > $L/recuento_crafter.log 2>&1
echo "$(date +%T) fin crafter ($?)" >> $L/recuento.log
for n in 1 2 3; do for m in manual sinmanual; do
  extra=""; [ $m = sinmanual ] && extra="--sin-manual"
  $PY F:/code/tmp/paso1/contar_juicio.py $P1 $D/minigrid_n${n}_${m}.json minigrid --nivel $n --semilla 31 --episodios 50 --plazo-logico 40 $extra --quiet --salida $D/minigrid_n${n}_${m}_eval.json > $L/recuento_mg_n${n}_${m}.log 2>&1
  echo "$(date +%T) fin minigrid n$n $m ($?)" >> $L/recuento.log
done; done
echo "$(date +%T) FIN" >> $L/recuento.log
