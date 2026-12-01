# Protocolo de evaluación M7 (Crafter)

> **Estado:** Aprobado por el autor (1/12/2026).

## 1. Objeto

Evaluación publicable de IdA sobre Crafter (**1 000 000 de pasos del entorno**), ejecutada sobre el commit de `main` resultante de fusionar la rama `medicion/m7-protocolo`, que llevará la etiqueta `crafter-m7` (la etiqueta se pone en el encargo de M7, no antes).

## 2. Entorno

- **Paquete:** `crafter` versión `1.8.3` (recompensa estándar de Crafter, sin modificar).
- **Vista:** oficial (`--vista oficial`).
- **Límite por episodio:** hasta 10 000 pasos del entorno (`--longitud 10000`).

## 3. Agente y entrada declarada

- **Entrenamiento:** sin entrenamiento (pesos ni parámetros ajustados por aprendizaje previo fuera de cada vida).
- **Herencia:** desactivada (`--sin-herencia`); cada episodio comienza con un individuo recién nacido sin legado.
- **Parámetros y aprendizaje:** Los parámetros de IdA se fijaron durante el desarrollo con las semillas 31 y 32 y se validaron con las 41 y 42. IdA aprende dentro de cada vida (memoria, valoración, atribución), pero nada pasa de una vida a otra: no hay entrenamiento ni herencia.
- **Manual:** estricto (`--manual estricto`), con citas verificadas.
- **Perfil:** Equilibrado (`--perfil Equilibrado`).
- **Plazo lógico:** 40 operaciones/ms (`--plazo-logico 40`).
- **Resto de opciones:** valores por defecto de `herramientas/evaluar_crafter.py`.
- **Entrada declarada (External Knowledge):**
  - Escena simbólica (no píxeles).
  - El organismo no recibe la posición absoluta del jugador: el cuerpo integra su trayectoria (G2) a partir de la orientación y de si cada movimiento tuvo éxito.
  - Manual declarativo estricto con citas verificadas.
  - 2 piezas propias de Crafter (`Recinto` y `SalirDelRecinto`).

## 4. Presupuesto y semillas

- **Presupuesto total:** 1 000 000 de pasos del entorno (`--pasos 100000 --contar entorno` por semilla).
- **Semillas base:** 10 semillas nuevas, `1000` a `1009` (no usadas nunca antes en desarrollo ni validación).

## 5. Mediciones

1. **Principal (configuración completa):** con todas las piezas montadas (núcleo + opcionales generales + 2 piezas propias de Crafter). Salida en `datos/evaluacion/m7_<semilla>.json`.
2. **Secundaria (`--sin-piezas-de-mundo`):** misma configuración añadiendo `--sin-piezas-de-mundo` (retira `Recinto` y `SalirDelRecinto` y conserva los opcionales generales), para declarar con exactitud lo que aporta lo escrito para Crafter. Salida en `datos/evaluacion/m7_<semilla>_sin_mundo.json`.

## 6. Métricas

Calculadas por `herramientas/resumen_m7.py` sobre los 10 ficheros JSON de cada medición:

- **Crafter Score global:** calculada con **todos los episodios juntos** (tasa de éxito de cada uno de los 22 logros oficiales sobre el total de episodios; media geométrica $\exp(\frac{1}{22}\sum \ln(1 + \text{tasa}_i)) - 1$).
- **Dispersión e intervalo de confianza de la Score:** `±` desviación típica de las 10 Scores por semilla (formato del ranking) e IC 95 % por bootstrap estratificado por semilla (2000 réplicas).
- **Reward:** media por episodio sobre todos los episodios, `±` desviación típica de las 10 medias por semilla (la recompensa acumulada por episodio proviene de `env.step` vía canal de diagnóstico, sin entrar en el organismo).
- **Desglose adicional:** tasa de éxito de los 22 logros, total de episodios, longitud media por episodio (en pasos del entorno y latidos), causas de muerte (diagnóstico del mundo), total de latidos cortados y media por episodio de las constantes de O22 (informativas).

## 7. Reglas de ejecución

1. **Verificación previa:** antes de medir, ejecutar `--verificar-determinismo` en una semilla de desarrollo (por ejemplo, semilla `31`).
2. **Ejecución única:** una única ejecución por semilla y medición; mientras se mide, no corre ningún otro proceso de IdA en la máquina.
3. **Inmutabilidad post-resultados:** nada del código, manual o configuración cambia después de ver resultados.
4. **Fallos técnicos:** si una ejecución falla por un error técnico (no de conducta), se repite esa semilla entera y se documenta el incidente.
5. **Latidos cortados:** se informan en el resumen y no son motivo de repetición.

## 8. Reproducción

### Imagen Docker del repositorio (proporcionada; no probada en esta evaluación; la ejecución oficial es la local)

Construcción desde la raíz del repositorio (`Dockerfile`):

```bash
docker build -t ida .
```

Ejecución dentro del contenedor montando `herramientas/` y `datos/`:

```bash
docker run --rm --entrypoint python -v "${PWD}/herramientas:/app/herramientas:ro" -v "${PWD}/datos:/app/datos" ida herramientas/evaluar_crafter.py --pasos 100000 --semilla 1000 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --salida datos/evaluacion/m7_1000.json
```

### Comandos exactos (en local con `.venv\Scripts\python.exe`)

**Comprobación previa de determinismo (semilla de desarrollo 31):**

```bash
.venv\Scripts\python.exe herramientas/evaluar_crafter.py --verificar-determinismo 2000 --semilla 31 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40
```

**Medición 1 · Principal (semillas 1000–1009):**

```bash
.venv\Scripts\python.exe herramientas/evaluar_crafter.py --pasos 100000 --semilla 1000 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --salida datos/evaluacion/m7_1000.json
.venv\Scripts\python.exe herramientas/evaluar_crafter.py --pasos 100000 --semilla 1001 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --salida datos/evaluacion/m7_1001.json
.venv\Scripts\python.exe herramientas/evaluar_crafter.py --pasos 100000 --semilla 1002 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --salida datos/evaluacion/m7_1002.json
.venv\Scripts\python.exe herramientas/evaluar_crafter.py --pasos 100000 --semilla 1003 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --salida datos/evaluacion/m7_1003.json
.venv\Scripts\python.exe herramientas/evaluar_crafter.py --pasos 100000 --semilla 1004 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --salida datos/evaluacion/m7_1004.json
.venv\Scripts\python.exe herramientas/evaluar_crafter.py --pasos 100000 --semilla 1005 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --salida datos/evaluacion/m7_1005.json
.venv\Scripts\python.exe herramientas/evaluar_crafter.py --pasos 100000 --semilla 1006 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --salida datos/evaluacion/m7_1006.json
.venv\Scripts\python.exe herramientas/evaluar_crafter.py --pasos 100000 --semilla 1007 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --salida datos/evaluacion/m7_1007.json
.venv\Scripts\python.exe herramientas/evaluar_crafter.py --pasos 100000 --semilla 1008 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --salida datos/evaluacion/m7_1008.json
.venv\Scripts\python.exe herramientas/evaluar_crafter.py --pasos 100000 --semilla 1009 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --salida datos/evaluacion/m7_1009.json
```

**Medición 2 · Secundaria sin piezas de mundo (semillas 1000–1009):**

```bash
.venv\Scripts\python.exe herramientas/evaluar_crafter.py --pasos 100000 --semilla 1000 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --sin-piezas-de-mundo --salida datos/evaluacion/m7_1000_sin_mundo.json
.venv\Scripts\python.exe herramientas/evaluar_crafter.py --pasos 100000 --semilla 1001 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --sin-piezas-de-mundo --salida datos/evaluacion/m7_1001_sin_mundo.json
.venv\Scripts\python.exe herramientas/evaluar_crafter.py --pasos 100000 --semilla 1002 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --sin-piezas-de-mundo --salida datos/evaluacion/m7_1002_sin_mundo.json
.venv\Scripts\python.exe herramientas/evaluar_crafter.py --pasos 100000 --semilla 1003 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --sin-piezas-de-mundo --salida datos/evaluacion/m7_1003_sin_mundo.json
.venv\Scripts\python.exe herramientas/evaluar_crafter.py --pasos 100000 --semilla 1004 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --sin-piezas-de-mundo --salida datos/evaluacion/m7_1004_sin_mundo.json
.venv\Scripts\python.exe herramientas/evaluar_crafter.py --pasos 100000 --semilla 1005 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --sin-piezas-de-mundo --salida datos/evaluacion/m7_1005_sin_mundo.json
.venv\Scripts\python.exe herramientas/evaluar_crafter.py --pasos 100000 --semilla 1006 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --sin-piezas-de-mundo --salida datos/evaluacion/m7_1006_sin_mundo.json
.venv\Scripts\python.exe herramientas/evaluar_crafter.py --pasos 100000 --semilla 1007 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --sin-piezas-de-mundo --salida datos/evaluacion/m7_1007_sin_mundo.json
.venv\Scripts\python.exe herramientas/evaluar_crafter.py --pasos 100000 --semilla 1008 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --sin-piezas-de-mundo --salida datos/evaluacion/m7_1008_sin_mundo.json
.venv\Scripts\python.exe herramientas/evaluar_crafter.py --pasos 100000 --semilla 1009 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --sin-piezas-de-mundo --salida datos/evaluacion/m7_1009_sin_mundo.json
```

**Resumen agregado de cada medición:**

```bash
.venv\Scripts\python.exe herramientas/resumen_m7.py datos/evaluacion/m7_100?.json
.venv\Scripts\python.exe herramientas/resumen_m7.py datos/evaluacion/m7_100?_sin_mundo.json
```

## 9. Tiempo estimado

A partir de los tiempos reales de la línea base `f1c` en esta misma máquina (100 000 pasos del entorno con constantes O22 activas):

- `f1c_31.json`: **1 598,06 s** (~26,6 min, 15,98 ms/paso).
- `f1c_32.json`: **1 538,95 s** (~25,6 min, 15,39 ms/paso).
- **Media por semilla:** ~1 568,5 s (~26,1 min).
- **Medición principal (10 semillas):** ~4,4 horas.
- **Medición secundaria (`--sin-piezas-de-mundo`, 10 semillas):** ~4,4 horas (o algo menos al no ejecutar las 2 piezas de mundo).
- **Total estimado (ambas mediciones secuenciales):** ~8,5–9 horas.

## 10. Registro de ejecución

Se rellena en `docs/M7_RESULTADOS.md` tras la ejecución:

- **Commit y etiqueta:** commit de `main` y etiqueta `crafter-m7`.
- **Sistema operativo:** sistema operativo de la máquina de ejecución.
- **CPU:** modelo de procesador.
- **Versiones:** versiones exactas de Python, `numpy` y `crafter`.
