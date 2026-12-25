# Medida formal del hito 1, vuelta 2, con el candidato

- **Fecha:** 25/12/2026, de 17:27:56 a 17:38:13 (10 min).
- **Commit:** `nucleo/v2-h2` en `dec63319`, sin cambios en ficheros seguidos. Sello completo `fc98c3026e87`, comprobado antes de medir en Windows (wt-70) y en WSL (`~/tmp/cand`). Protegidos intactos.
- **Orden** (WSL, `~/ida-venv`, 2 procesadores; estado y turno en el `tmp/arnes` de Windows):
  ```
  python -m herramientas.arnes ejecutar hito1 --tipo mejora --procesos 3 \
    --hipotesis "Familiaridad heredada, trazas cortadas y soltar donde hay sitio mejoran las tareas del hito 1 frente a la version confirmada" \
    --espera "KeyRoom 98 o mas; DoorKey 100; UnlockPickup 97 o mas; veredicto HITO" \
    --dir-estado /mnt/c/Users/aline/Documents/diego/IdA/tmp/arnes --dir-tmp /mnt/c/Users/aline/Documents/diego/IdA/tmp
  ```
- **Diseño** (`herramientas/arnes/paradas.toml`): grupos 31 y 32, 30 linajes por grupo, 100 vidas, deciden las vidas 81–100, plazo lógico 40, 0 latidos cortados permitidos.

## Veredicto: HITO

Motivo que da el arnés: «Mejora significativa (IC 95 % > 0 y positiva en cada grupo)». Sin regresiones.

| Tarea | G31 | G32 | Total (IC 95 %) | Umbral | Confirmada (vuelta 1, `8a7186fa025e`) | Diferencia emparejada [IC 95 %] |
| --- | ---: | ---: | --- | ---: | ---: | --- |
| MiniHack-KeyRoom-S5-v0 | 99,8 | 99,7 | 99,8 [99,5; 100,0] | 90 | 97,3 | +2,4 [+1,5; +3,4] |
| MiniGrid-DoorKey-8x8-v0 | 100,0 | 100,0 | 100,0 [100,0; 100,0] | 95 | 100,0 | 0,0 [0,0; 0,0] |
| MiniGrid-UnlockPickup-v0 | 100,0 | 100,0 | 100,0 [100,0; 100,0] | 70 | 81,5 | +18,5 [+13,8; +23,9] |

- **Diferencia del hito que da el arnés** frente a la versión confirmada: +7,0 [+5,2; +8,7]; G31 +4,9, G32 +9,0.
- **Diferencias por tarea:** cálculo propio, no del arnés. Salen de `estado.json` (`confirmado` frente a `mejor`, valores por linaje), emparejadas por grupo y linaje, 60 pares, bootstrap de 10 000 réplicas con semilla 0, percentiles 2,5 y 97,5.
- **Latidos cortados:** 0 en el resultado de las tres tareas (`cortados_max = 0`; si los hubiera, el arnés habría parado con error). El arnés repite una tarea una vez si hay cortes y no deja constancia de la repetición, así que si hubo un primer intento repetido no está verificado.
- **Vueltas gastadas:** 1 en esta orden; el hito 1 lleva 2 de 8.
- **Lo esperado se cumple:** KeyRoom 99,8 (≥ 98), DoorKey 100, UnlockPickup 100 (≥ 97), veredicto HITO.

## Notas

- `estado.json` vuelve a decir «hito actual: hito1» en sus campos generales, porque `ejecutar` los reescribe con el último hito medido. Lo propio del hito 2 sigue en `hitos.hito2`. No lo he tocado.
- No se ha lanzado «aceptar».
