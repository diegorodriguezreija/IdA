# Paso 3, etapa 1: diagnóstico (11/12/2026)

Rama `conducta/herencia-previo`. Código: `cf435b3` (donantes con contraste) y `a0b364f` (interruptores de la parte A de L2c
y de `requiere_delante` heredado, apagados por defecto). Plazo lógico 40; 0 latidos cortados en todo.

- `legados/`: legados de donantes con contraste (`laboratorio.py legados --contraste --semilla S --plazo-logico 40`).
- `diag/`: la ablación 2×2 en la prueba de instinto (`lanzar_2x2.sh`; `tabla_2x2.py` da `tabla_2x2.json`).
  Celdas: `base` (main), `A` (`--interruptores heredar_delante`), `B` (`heredado_se_prueba`), `AB` (los dos).
- `31h/`: traza de `s3.estrategias_completadas` en 31h (`traza_31h.py RAIZ {apagado|parte_a} SALIDA`), con los
  parámetros de `herramientas/equivalencia.py`: cierres de estrategias de S3 y la intensidad de «saber» por latido.

Lectura e interpretación: `datos/evaluacion/fase1_paso3/INFORME.md`.
