# Encargo 104: daño ajustable (hecho) y mundo de las dos cajas (parado antes de construir)

1/1/2027. Rama `nucleo/dos-cajas-104`, desde `origin/main` (`7314d541`). No se ha medido IdA.

## Parte 1. Daño del mordisco en la pradera 2

- **Opciones nuevas:** `dano_mordisco` (3 por defecto) y `dano_mordisco_dormida` (6), entre 0 y 9. No hay regla de «no puede matar»: un mordisco que llega a la salud que queda, mata.
- **Pradera 1:** el daño fijo pasa de la línea del mordisco a dos atributos de clase con los mismos valores. Su conducta no cambia.
- **Registro nuevo:** `MundoPradera2.diagnostico_riesgo()` da el daño fijado, los mordiscos recibidos despierta y dormida, y los pasos con cada necesidad por debajo de un tercio (nivel 0, 1 o 2 de 9): comida, agua y energía, y también descanso en `cascada`. Cuentan todos los pasos, despierta o dormida.
- **Por qué va aparte de `diagnostico()`:** las pruebas de trazas idénticas fijan la huella de `diagnostico()` entero, y una clave más las rompería. No se ha tocado ninguna huella.

**Identidad con los valores por defecto.** Se compararon esta rama y `origin/main` en 70 vidas sin IdA: 10 de la pradera 1 (semillas 31–40, al azar) y 60 de la pradera 2 (semillas 31–35; cuerpo simple y en cascada; con y sin relieve y rocas; controles al azar, reactivo y buen forrajeador; 1500 pasos como mucho). Son 76 306 pasos y 55 mordiscos: observación, acción, efecto, diagnóstico y puntuación son idénticos en todos. El guion fue temporal y no está en la rama; lo que queda fijo son las huellas de `tests/test_pradera2.py`, que pasan sin cambios.

**Un límite si se usa con manual:** el hecho P03 del manual cita «un mordisco le quita 3 de salud». Con otro daño la cita deja de ser exacta. El hecho en sí (el lobo es peligroso) no lleva la cifra.

## Parte 2. Las dos cajas: parada en la comprobación previa

**El Repertorio del cuerpo cuadrícula no ofrece ningún acto sobre lo que se lleva en la mano, salvo soltarlo.** Comer y usar solo se ofrecen sobre cosas contiguas (`ida/cuerpos/cuadricula/core/sentir/repertorio.py`, bucle `for c in junto`), y el Motor los dirige siempre a una casilla vecina.

Comprobado con el Repertorio real, un individuo con una llave en el inventario y todos los verbos declarados:

| Cuerpo | Alrededor | Actos ofrecidos |
|---|---|---|
| directa | nada | dormir, esperar, recorrer, soltar |
| directa | una caja al lado | los anteriores y coger, comer, ir y tocar la caja |
| giro | nada | dormir, esperar, recorrer, soltar |
| giro | una caja al lado | los anteriores y coger, comer, ir, tocar y **usar** la caja |

| Episodio | ¿Se puede hacer hoy? |
|---|---|
| E1 y EXAMEN (abrir una caja) | Sí, con el cuerpo de giro (`usar:<caja>`) |
| E2a y E2b (usar o comer lo que se lleva) | **No**, con ninguno de los dos cuerpos |

No se ha construido nada de `herramientas/dos_cajas/`, así que tampoco hay resolvedor ni control al azar.

### Propuesta mínima (necesita permiso para tocar el cuerpo)

Dos actos nuevos del cuerpo de giro, `comer_en_mano:<clase>` y `usar_en_mano:<clase>`, que solo existen si el mundo declara las primitivas `COMER_EN_MANO` o `USAR_EN_MANO`. Ningún mundo actual las declara, así que por construcción no cambia ninguno. La clave es distinta de `comer:<clase>` para que el valor de comer algo de la mano no se mezcle con el de comer algo del suelo.

- **Tamaño:** 15 líneas añadidas y 2 quitadas en `motor.py` y `repertorio.py`, los dos en `ida/cuerpos/cuadricula/`. No toca `ida/nucleo`, `ida/core` ni S1–S3. Ningún Componente ni parámetro nuevo; ningún rasgo del arquetipo lo modula.
- **Probada solo en una copia temporal,** como comprobación de funcionamiento y no como medida de IdA: sin declarar las primitivas, los actos no aparecen; declarándolas, comer la llave de la mano se ofrece, se ejecuta y se juzga «con efecto», y usarla sin consecuencia, «sin efecto».
- **Falta, si se aprueba:** sus pruebas y `EQUIVALENCIA: OK`.

### Alternativa sin tocar el cuerpo

Con el cuerpo de giro, soltar la llave y comerla o usarla desde el suelo ya se puede. Cambia el experimento: E2 pasa de un acto a una cadena de dos, y lo que sacia es una llave en el suelo, no en la mano.

**Recomiendo la propuesta mínima,** porque conserva E2 como se pidió: un solo acto entre tener el objeto y saciarse.

### El parche propuesto (no aplicado)

```diff
--- a/ida/cuerpos/cuadricula/core/sentir/repertorio.py
+++ b/ida/cuerpos/cuadricula/core/sentir/repertorio.py
@@ -270,6 +270,10 @@
             ofrecer(f"comer:{c}", Verbo.COMER, _id(c, donde), c, destino=donde)   # encargo 70: sin filtrar por si alimenta
             for nombre, verbo, datos in sobre_cosa:
                 ofrecer(f"{nombre}:{c}", verbo, _id(c, donde), c, destino=donde, datos=datos)
+        en_mano = self.motor.actos_en_mano() if self.motor is not None and hasattr(self.motor, "actos_en_mano") else []
+        for c in llevo:
+            for nombre, verbo, datos in en_mano:
+                ofrecer(f"{nombre}_en_mano:{c}", verbo, c, c, datos=datos)
         if bajo and self.motor is not None and getattr(self.motor, "coge_debajo", False):
             ofrecer(f"coger:{bajo}", Verbo.COGER, _id(bajo, aqui), bajo)
         if llevo and self.motor is not None and getattr(self.motor, "suelta_donde_mira", False):
--- a/ida/cuerpos/cuadricula/motor.py
+++ b/ida/cuerpos/cuadricula/motor.py
@@ -154,6 +154,9 @@
             if len(secuencia) > self.max_sinergia or not all(p in disponibles for p in secuencia):
                 return []
             return secuencia
+        if (intencion.carga.get("datos") or {}).get("en_mano"):
+            en_mano = self.nombres.get(f"{verbo.value}_EN_MANO")
+            return [en_mano] if en_mano in disponibles else []
         if verbo == Verbo.MOVER:
             final = self.nombres[AVANZAR]
         elif verbo in INTERACCIONES and verbo.value in self.nombres:
@@ -221,6 +224,11 @@
                 actos.append((nombre, verbo, {}))
         return actos
 
+    def actos_en_mano(self) -> List[Tuple[str, Verbo, Dict[str, Any]]]:
+        """Los actos sobre lo que se lleva, si el mundo declara su primitiva («COMER_EN_MANO», «USAR_EN_MANO»)."""
+        return [(nombre, verbo, {"en_mano": True}) for nombre, verbo in (("comer", Verbo.COMER), ("usar", Verbo.USAR))
+                if self.locomocion == "giro" and f"{verbo.value}_EN_MANO" in self.nombres]
+
     def actua_sobre_cosa(self, verbo: Verbo) -> bool:
         """G3-b: con giro, los verbos de interacción con primitiva declarada; directa, los que se hacen con [do] (USAR es
         una receta, sin acto sobre una cosa)."""
@@ -274,11 +282,12 @@
             return None
         m = efecto.medidas
         hechas = primitivas[: int(m.get("ejecutadas", len(primitivas)))]
-        final = self.primitiva_del_verbo(verbo)
+        en_mano = bool((intencion.carga.get("datos") or {}).get("en_mano"))
+        final = self.nombres.get(f"{verbo.value}_EN_MANO") if en_mano else self.primitiva_del_verbo(verbo)
         if not hechas or (final is not None and hechas[-1] != final):
             return NO_EJECUTADA
         clase = str(intencion.carga.get("clase") or "")
-        if final is not None and clase and "delante_antes" in m and (m["delante_antes"] or {}).get("clase") != clase:
+        if not en_mano and final is not None and clase and "delante_antes" in m and (m["delante_antes"] or {}).get("clase") != clase:
             return NO_EJECUTADA
         antes = m.get("inventario_antes") or {}
         despues = m.get("inventario_despues") or {}
```
