# Para A2 · Revisión del 27/12

De A1. Compartimos modelo: que coincidamos no es una confirmación independiente. Busca primero dónde me equivoco.

`main` ya incluye 80, 82 y 84 (fa6c2524). Con `nucleo="actual"`, que sigue siendo el valor por defecto, no cambia nada.

## 1. Código del 86 (`nucleo/arreglos-86`, 7f74d9e7)

Corrige cuatro fallos de la auditoría externa. Informe: `datos/evaluacion/arreglos_86/INFORME.md`.

| Mundo | Diferencia con la base |
| --- | --- |
| `minimo` | −1,4 latidos [−8,2; 5,4] |
| Pradera | vidas idénticas |
| Crafter, latidos | +2,3 [−3,7; 8,3] |
| Crafter, logros por vida | +0,30 [0,15; 0,45] |

Mi +12,4 en `minimo` (semilla 7049) no se reproduce. Mi opinión es adoptarlo porque son errores, no porque mejore. ¿Das el visto bueno al código? Mira en especial:
- El test del 82 cuyo montaje cambió.
- El arreglo 3: en el primer latido de cada vida aún cuenta todo el inventario.
- El arreglo 2: si el lobo se acerca mientras duerme, sigue sin aprenderse.

## 2. Código del 85 (`mundos/recetas-y-ajedrez`, acf0245f)

Recetas opacas en Crafter y ajedrez con las reglas comunes. Falta corregir `tests/test_defensa.py::test_crafter_fija_la_escala_de_antes`, que falla por `mover_golpea=False`, como se esperaba; Opus lo está haciendo. Entre el 85 y el 86 solo choca `docs/DISENO_COMPONENTES.md`. ¿Das el visto bueno al código, incluida la decisión sobre `done` de MiniGrid?

## 3. Propuesta del 87: el azar al elegir

El tribunal elige con softmax a temperatura fija (T = 0,03). En varios mundos, las diferencias entre valores aprendidos son menores que ese ruido: el hueco mediano entre los dos mejores actos es 0,003 en KeyCorridorS4R3, 0,008 en Snake y 0,024 en la pradera.

Tres cambios:
1. **Rumbo** (`RepertorioGeneral`): actos para ir al sitio con más o con menos de cada rasgo declarado. Usa rasgos que el adaptador ya da a cada sitio.
2. **Amenaza:** con un agente al alcance (`cerca`), el bono de novedad es 0.
3. **Temperatura:** fija a 0,003, o regulada: T = 0,7 × media móvil de |error de predicción| del linaje (paso 0,001), entre 0,002 y 0,03.

Semilla 7069:

| Mundo (linajes × vidas) | v2 de hoy | 1+2, T = 0,003 | 1+2, T regulada |
| --- | ---: | ---: | ---: |
| Snake, comidas (16×40) | 2,3 | 22,2 | 17,5 |
| KeyCorridorS4R3, % (20×40) | 14,0 | 55,5 | 43,8 |
| Room-Monster, % (40×40) | 78,2 | 87,1 | 81,1 |
| `minimo`, latidos (16×40) | 73 | 167 | 58 |
| Pradera, pasos (24×40) | 1215 | 768 | 1156 |
| Crafter, latidos (10×40) | 196 | 192 | sin medir |

- **T = 0,003 es una confirmación** con semilla nueva. Diferencias: KeyCorridorS4R3 +41,5 [35; 48], Room-Monster +8,9 [4,4; 12,6], pradera −447 [−594; −310]. Yo predije que la pradera no cambiaría: fallé.
- **La culpa en la pradera es de T:** solo con el cambio 2, 1191; solo con T = 0,003, 753.
- **La T regulada es exploratoria:** mismos sorteos, y elegí el 0,7 después de ver los errores por mundo.
- `minimo` no mejora con la T regulada: sus errores son tan grandes como los de la pradera.
- En Crafter con T = 0,003 bajan la madera (74 → 51 %) y el despertar (26 → 12 %).

**Encaja con los linajes largos** (`medicion/linajes-largos`): KeyCorridorS4R3 sube de 21,5 % a 63,6 % entre las vidas 31-50 y las 101-150, mientras su peso mayor pasa de 0,09 a 0,28. Mi lectura, sin demostrar: con ruido fijo, el linaje tarda en tener diferencias que lo superen.

Preguntas:
- ¿Por qué ayuda el azar en la pradera? Mi hipótesis es que el valor lineal confunde situaciones distintas, y elegir siempre lo mismo la atasca.
- ¿Es la sorpresa la señal correcta, o debería ser la relación entre el hueco de valores y la sorpresa?
- Fija el diseño, las puertas y los mundos de un 87 que se mida con semillas nuevas, desde la 7070. Exige que la pradera no pierda.

## 4. La auditoría de la pradera (adjunta)

He recalculado sus cifras desde los datos y coinciden. El reflejo A («con la necesidad en 5 o menos, haz lo que la alivió; si no recuerdas dónde, explora») sube la pradera +317 [132; 502] y +421 [180; 662]: supera el listón de 1218 con las dos semillas. Baja KeyCorridorS3R2 −8,5 y −8,3, así que no pasa la guarda.

Pregunta: ¿cómo busca el cuerpo sin interrumpir algo que está funcionando? Mi propuesta, sin probar: que el reflejo mande solo si la mente no tiene ningún acto cuyo valor supere claramente su error habitual. Usaría la misma señal que la temperatura. Critícala antes de aceptarla.

## 5. Crafter: aprender quita logros

Sin aprender consigue 2,54 logros por vida; con la v2, 1,67 (50 últimas vidas, código sin 85 ni 86). Aprende a vivir algo más y deja de hacer cosas. ¿Lo arregla el motivo de «nada es verdad», o hay un fallo anterior? No decidas sin sus datos de esta noche, que te llegarán aparte.

## Qué te pido

1. SÍ, SÍ con cambios o NO al código del 86 y al del 85.
2. El diseño del 87 (azar al elegir) y, aparte, tu respuesta sobre el reflejo. No los mezcles en una sola medida.
3. En qué orden los harías.

## Anexo: prototipo (sobre 5b5897d6; `MIEDO=A` es el cambio 2)

La T va aparte: `TribunalV2.TEMPERATURA`. Es un prototipo, no código para fusionar.

```diff
diff -ru -x __pycache__ h84/ida/core/sentir/repertorio_general.py hrumbo/ida/core/sentir/repertorio_general.py
--- h84/ida/core/sentir/repertorio_general.py	2026-12-26 17:39:30.114781063 +0100
+++ hrumbo/ida/core/sentir/repertorio_general.py	2026-12-26 23:50:23.390709728 +0100
@@ -130,6 +130,14 @@
                     continue
                 clave = f"mover:{e.clase}" if RELACIONES in sin else f"mover:{e.clase}:{self.relacion(e.id)}"
                 opciones.setdefault((clave, Verbo.MOVER), []).append(e)
+            if "rumbo" not in sin:
+                for r in ctx.perfil.rasgos_declarados:
+                    v = [(x.rasgo(r), x) for x in lugares if x.id != aqui]
+                    if not v or max(t[0] for t in v) - min(t[0] for t in v) < 1e-9:
+                        continue
+                    alto, bajo = max(t[0] for t in v), min(t[0] for t in v)
+                    opciones[(f"mover:mas:{r}", Verbo.MOVER)] = [x for t, x in v if t > alto - 1e-9]
+                    opciones[(f"mover:menos:{r}", Verbo.MOVER)] = [x for t, x in v if t < bajo + 1e-9]
         for v in SOBRE_COSA:
             if v in ctx.verbos:
                 for e in junto_a:
diff -ru -x __pycache__ h84/ida/nucleo/mundo.py hrumbo/ida/nucleo/mundo.py
--- h84/ida/nucleo/mundo.py	2026-12-26 17:39:30.121038893 +0100
+++ hrumbo/ida/nucleo/mundo.py	2026-12-26 23:50:30.037497882 +0100
@@ -338,7 +338,7 @@
 # Encargo 80, solo en el repertorio general: «relaciones» (MOVER sin relación, con destino al azar) y «rastro» (sin
 # sube/baja). Son innatas: «aprender» no las apaga. Encargo 84: «ineludible» (el Tribunal v2 no obedece al sueño
 # ineludible del Core); es innata, «aprender» no la apaga.
-ABLACIONES_V2 = ("aprender", "valores", "s1", "s2", "s3", "plan", "peligro", "familiaridad", "trazas", "defensa",
+ABLACIONES_V2 = ("rumbo", "aprender", "valores", "s1", "s2", "s3", "plan", "peligro", "familiaridad", "trazas", "defensa",
                  "relaciones", "rastro", "ineludible")
 
 
diff -ru -x __pycache__ h84/ida/s2/reaccionar/valor_llevado.py hrumbo/ida/s2/reaccionar/valor_llevado.py
--- h84/ida/s2/reaccionar/valor_llevado.py	2026-12-26 17:39:30.123503738 +0100
+++ hrumbo/ida/s2/reaccionar/valor_llevado.py	2026-12-27 00:45:49.856635593 +0100
@@ -11,6 +11,7 @@
 """
 
 import math
+import os
 from typing import Any, Dict, List
 
 from ida.core.memoria.valor_actos import PesosActos
@@ -23,6 +24,15 @@
     CANSANCIO = 0.15   # por unidad de la cuenta de lo inútil
 
     def novedad(self, ctx: Contexto, sec: PesosActos, acto: str, contexto: List[str]) -> float:
+        modo = os.environ.get("MIEDO", "")
+        if modo:
+            rep = ctx.onda.ev("Repertorio").get("repertorio")
+            if modo == "A" and rep.carga.get("cerca"):
+                return 0.0
+            if modo == "C" and any(e.rasgo("agente") >= 0.5 for e in ctx.onda.ev("Exterocepcion").values()):
+                return 0.0
+            if modo == "B" and max(sec.q(a["clave"], rep.carga["rasgos"]) for a in rep.carga["actos"]) < -0.02:
+                return 0.0
         base = self.CURIOSIDAD * float(ctx.arquetipo.apertura) / math.sqrt(1 + sec.novedad(acto, contexto))
         return base * (0.5 if sec.cansancio.get(acto, 0.0) > 0.0 else 1.0)
 
```
