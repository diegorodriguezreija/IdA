#!/usr/bin/env bash
# La prueba del paso 4, en tres carriles de un proceso. Uso: bash lote_p4.sh <árbol de la rama> <árbol con el código de main> <salida>
M=$(cd "$(dirname "$0")" && pwd -W); R=$1 B=$2 T=$3; export NP=1; mkdir -p $T
L="bash $M/lanzar.sh"
for s in 31 32; do grep "rds_ida_$s " $M/ordenes_p4_paso3.txt > $T/paso3_$s.txt; done
( $L $M/ordenes_p4_rama.txt $R $T/rama; $L $M/ordenes_p4_ablacion.txt $R $T/ablacion ) &
( $L $M/ordenes_p4_azar.txt $R $T/azar; $L $T/paso3_31.txt $B $T/paso3 ) &
( $L $M/ordenes_p4_sin_episodica.txt $R $T/sin_episodica; $L $T/paso3_32.txt $B $T/paso3 ) &
wait
