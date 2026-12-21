# Fase 3: desempate de `Huir` entre salidas igual de seguras (`conducta/huir-valor`) — Diseño

> **Encargo 49.** Fecha: 21/12/2026. Rama: `conducta/huir-valor` desde `origin/main` (`945a3572`).
> Escrito **antes** de aplicar el arreglo y **antes** de medir.

---

## 1. Causa del defecto

En `ida/s1/comun.py:26-29`, `_salida(ctx, peligro)` selecciona el lugar al que huye `Huir` (`ida/s1/reaccionar/estrategias/huir.py:23-36`):

```python
def _salida(ctx: Contexto, peligro: float) -> Optional[Pieza]:
    salida = mejor(lugares(ctx), lambda lugar: -lugar.rasgo("peligro"))
    return salida if salida is not None and salida.rasgo("peligro") < peligro else None
```

Cuando varias salidas empatan en el peligro mínimo (por ejemplo, `peligro = 0,0`), `mejor` (`ida/sistemas/piezas.py:39-41`) se queda con la **primera en el orden de percepción** (`lugares(ctx)`, `piezas.py:17-27`), ignorando por completo el valor (`nutritivo` / `Valoracion.orden_lugares`) y la `novedad` de cada salida. Como `Huir` propone con `arousal = 0,75 + 0,25·peligro` y `confianza = 0,85` (`huir.py:36`), vence sistemáticamente en el `Tribunal` a `Alimentarse` (`confianza = 0,60`) y fuerza una salida arbitraria aunque exista otra igual de segura y mucho más valiosa.

## 2. El arreglo (D18 y D20)

- **Regla general:** la seguridad sigue siendo la **prioridad estricta** (nunca se sacrifica seguridad por valor ni por novedad). Entre salidas igual de seguras, se elige la mejor según `Valoracion.orden_lugares(ctx, candidatos)` (que combina `nutritivo` y memoria de trabajo/episódica cuando existen) y, en tercer lugar, `lugar.rasgo("novedad")`:
  ```python
  candidatos = lugares(ctx)
  orden = Valoracion.orden_lugares(ctx, candidatos)
  salida = mejor(candidatos, lambda lugar: (-lugar.rasgo("peligro"), orden[lugar.id], lugar.rasgo("novedad")))
  ```
- **Por qué no es «obedecer al sensor»:** no altera el Tribunal, ni la personalidad (`arquetipo.umbral_miedo`), ni `Explorar`, ni `Memoria.sesgo`; solo elimina un desempate arbitrario por orden de lista dentro de `Huir`, usando exactamente el mismo criterio de valoración de lugares que ya usan `_destino_comida` y `SeguirEnMovimiento` (`Valoracion.orden_lugares`, `novedad`).
- **Balance D18:** **0 Componentes nuevos**, **0 piezas propias de mundo nuevas**, **0 parámetros nuevos**.
- **Interruptor de ablación / equivalencia:** `DESEMPATAR_SALIDA = True` en `ida/s1/comun.py`. Con `False`, la conducta es idéntica a `main` (`EQUIVALENCIA: OK`).
- **Rasgo del arquetipo que modula este paso:** ninguno nuevo (`Huir` sigue modulado por `umbral_miedo` y `neuroticismo`).

## 3. Contador del defecto

`huir_salida_suboptima` (de solo lectura, en el instrumento de medición): número de latidos en los que `Huir` propone una salida $s$ tal que existe otra salida $s' \in \text{lugares}(ctx)$ con el **mismo peligro mínimo** (`peligro(s') == peligro(s)`) y estrictamente mayor `(orden_lugares(s'), novedad(s'))`. Con el arreglo encendido debe pasar a **0** en todos los mundos.

## 4. Puerta (fijada antes de medir)

1. **Contador del defecto a 0** (`huir_salida_suboptima = 0`) en todos los mundos medidos.
2. **Ajedrez** (**200 partidas por versión**, semillas de desarrollo `31–32`, 100 partidas/semilla, pareadas por semilla y partida, `RivalLocal(dificultad=2)`, `apertura=4`, plazo lógico 40, 0 cortados): puntos de la rama **no inferiores** a `main` con margen **−5 pp** (diferencia pareada por partida con su **IC 95 %**; no inferior si el límite inferior del IC 95 % es ≥ −5 pp).
   - *Predicción escrita:* mejora clara respecto a `main` (con su IC 95 % pareado), acercándose al techo 1 ply y con menos derrotas. *(Añadido del revisor y director antes de medir, 21/12/2026: ampliado de 60 a 200 partidas pareadas por versión.)*
3. **Regresión:**
   - **Identidad esperada** (donde `Huir` no actúa): pruebas de la fase 1 (extinción en cámara y MiniGrid, apetito específico, instinto, olvido, adquisición por elección), pruebas de la fase 2 (respuesta demorada y memoria episódica), y MiniGrid sin peligro (`Empty`, `FourRooms`, `DoorKey`, `Unlock`, `UnlockPickup`, `BlockedUnlockPickup`, `ObstructedMaze-1Dl`, `KeyCorridorS3R2`, `KeyCorridorS3R3`).
   - **No inferioridad** en el resto: Crafter (control de humo, semillas `31–33`, 20 000 pasos), pradera (30 vidas, semillas `31–33`, con manual), MiniGrid con peligro (`Dynamic-Obstacles-8x8`, `LavaGapS7`) y Snake simulado.
4. **Equivalencia:** si la equivalencia estándar cambia frente a `main`, demostrar `EQUIVALENCIA: OK` con `DESEMPATAR_SALIDA = False`.

## 5. Predicciones por mundo (escritas antes de medir)

| Mundo | Predicción | Mecanismo |
|---|---|---|
| **Ajedrez** | **Mejora clara** (hacia 67,5 % y menos derrotas) | En jaque o pieza atacada, `Huir` elige entre las jugadas con `peligro = 0` la de mayor `nutritivo` en vez de la primera de `legal_moves`. |
| **Crafter** | **Neutro o mejora leve** (no inferior) | Al huir de zombis/esqueletos entre casillas con `peligro = 0`, prefiere las que acercan a agua/comida o son nuevas en vez de sesgar siempre a `move_left`. |
| **La pradera** | **Neutro o mejora leve** (no inferior) | Al huir de lobos entre salidas con `peligro = 0`, prefiere gradiente nutritivo o novedad en vez de `move_left`. |
| **MiniGrid (`Dynamic-Obstacles`, `LavaGap`)** | **No inferior o mejora leve** | Entre salidas igual de seguras, desempata hacia la meta o lo nuevo. |
| **MiniGrid (sin peligro) y laboratorio (fases 1–2)** | **Idéntico** | `Huir` no se activa nunca. |
| **Snake (simulado)** | **No inferior o mejora leve** | Si `Huir` actúa cerca de pared/cola, entre dos giros igual de seguros prefiere el que acerca a la comida. |
