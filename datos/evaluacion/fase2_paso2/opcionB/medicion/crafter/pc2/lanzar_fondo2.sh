#!/usr/bin/env bash
# Relanzamiento (3 órdenes restantes) del paso 11 (encargo 27) en el PC2: lanza lanzar_pc2.sh con ordenes_pc2_resto.txt y deja el registro en T.
E=C:/Users/aline/Documents/diego/IdA/tmp/encargo27
T=$E/opcionB/crafter
mkdir -p $T
{
  echo "INICIO $(date '+%Y-%m-%d %H:%M:%S')"
  bash $E/lanzar_pc2.sh $E/ordenes_pc2_resto.txt
  echo "FIN $(date '+%Y-%m-%d %H:%M:%S')"
} > $T/lanzador_2.log 2>&1
