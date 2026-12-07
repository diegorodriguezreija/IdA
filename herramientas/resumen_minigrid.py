"""Veredictos de MiniGrid según ``docs/PROTOCOLO_MINIGRID.md`` (apartados 5 y 6), a partir de los JSON de
``herramientas/evaluar_minigrid.py``. Quien mide no interpreta: la herramienta calcula las tasas, los intervalos y los
veredictos con los métodos que fija el protocolo.

Tres órdenes:

``sobreajuste`` (apartado 5, puerta del paso 2): JSON de desarrollo (semilla 31), de validación (41 y 42, que agrega)
y, opcional, de control (32). Por tarea y configuración: éxitos, n y tasa con su IC 95 % de Wilson. Con manual, además,
la caída (31 − validación) con su IC 95 % de Newcombe (1998a, método 10) y el veredicto: SOBREAJUSTE si la caída es de
10 puntos o más y el IC no incluye el 0. Al final, el veredicto global de la puerta.

``pareada`` (apartado 6): JSON de la referencia y de la versión nueva (cada una, sus JSON de validación). Empareja los
episodios por su semilla de episodio (``semilla`` de cada fila) dentro de cada tarea y configuración. Por tarea:
discordantes, prueba exacta de McNemar, diferencia (nueva − referencia) con su IC 95 % de Newcombe (1998b, método 10) y
el veredicto: MEJORA (más éxitos y p < 0,05 bilateral), NO INFERIOR (límite inferior > −5 puntos), INFERIOR (límite
superior < 0, o p < 0,05 con menos éxitos) o NO CONCLUYENTE (el IC cruza el margen sin ser INFERIOR; ampliación del
4/12/2026, apartado 6).
``--objetivo TAREA`` fija la tarea en la que se pide mejora; el resto debe ser no inferior. ``--m6`` añade el criterio
de M6 sobre los JSON de la versión nueva: el límite inferior de Wilson de la tasa sin manual por encima del límite
superior del azar, en la misma tarea y semillas.

``muestra`` (``docs/PUERTAS_CONDUCTA.md``, apartado 3, pasos de conducta): JSON de la fase 1 de las dos versiones (200
episodios por semilla de validación). Por tarea y configuración, el veredicto de ``pareada`` y la proporción de
discordantes d; para las NO CONCLUYENTE, los pares de la fase 2, n = (1,96 + 1,75)² · d / 0,05² (d mínimo 0,05),
redondeado hacia arriba a un múltiplo de 100 por semilla, con un máximo de 1000 por semilla. Se escribe antes de medir
la fase 2.

Todos los JSON deben tener la configuración fija del apartado 2 (plazo lógico 40, 20 latidos por paso, sin herencia);
si dos difieren o alguno no la declara, la herramienta se niega y lo dice.

Uso:
    python herramientas/resumen_minigrid.py sobreajuste --desarrollo D31_g1.json D31_g3.json \\
        --validacion V41_g1.json V41_g3.json V42_g1.json V42_g3.json --control C32_g1.json C32_g3.json --salida informe.md
    python herramientas/resumen_minigrid.py pareada --referencia R41.json R42.json --nueva N41.json N42.json \\
        --objetivo MiniGrid-KeyCorridorS3R2-v0 --m6
    python herramientas/resumen_minigrid.py muestra --referencia R43.json R44.json --nueva N43.json N44.json \\
        --salida muestra_fase2.md

Métodos: Wilson (1927), sin corrección de continuidad. Newcombe, R. G. (1998a). Interval estimation for the difference
between independent proportions: comparison of eleven methods. Statistics in Medicine, 17, 873–890 (método 10).
Newcombe, R. G. (1998b). Improved confidence intervals for the difference between binomial proportions based on paired
data. Statistics in Medicine, 17, 2635–2650 (método 10, con la φ corregida por continuidad del artículo). McNemar exacto:
binomial(b + c, 1/2) sobre los discordantes, p bilateral = min(1, 2 · P(X ≤ min(b, c))).
"""

import argparse
import math
import os
import sys
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.append(os.path.dirname(os.path.abspath(__file__)))   # datos_json (política de datos), junto a esta herramienta
from datos_json import leer_json  # noqa: E402

Z = 1.96   # IC 95 %, el mismo valor que usan Newcombe (1998a, 1998b) y evaluar_minigrid.py

# Configuración fija (PROTOCOLO_MINIGRID.md, apartado 2)
CONFIG_FIJA = {"plazo_logico": 40.0, "latidos_por_paso": 20, "herencia": False}
SEMILLAS_DESARROLLO = (31, 32)
SEMILLAS_VALIDACION = (41, 42, 43, 44, 51, 52,   # 51 y 52: tercer par (paso 4c, regla 3.2)
                       # bloques de PUERTAS_CONDUCTA.md, apartado 5: por paso de conducta y de fin de fase
                       45, 46, 47, 48, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 81, 82, 83, 84, 85, 86, 87, 88)
SEMILLAS_RESERVADAS = range(3000, 3010)
EPISODIOS_PROTOCOLO = {31: 50, 32: 200, 41: 200, 42: 200, 43: 200, 44: 200, 51: 200, 52: 200}
UMBRAL_CAIDA = 0.10          # apartado 5: caída de 10 puntos o más
MARGEN_NO_INFERIORIDAD = -0.05   # apartado 6: límite inferior > −5 puntos
ALFA = 0.05
CONFIGURACIONES = ("manual", "sin_manual", "azar")
# Fase 2 de los pasos de conducta (PUERTAS_CONDUCTA.md, apartado 3)
Z_POTENCIA = 1.75            # 96 % de potencia por tarea
MARGEN_MUESTRA = 0.05        # margen de 5 pp
D_MINIMO_MUESTRA = 0.05      # proporción de discordantes mínima
MULTIPLO_POR_SEMILLA = 100
MAXIMO_POR_SEMILLA = 1000
MAXIMO_PARES = 2000          # tope total de pares (apartado 3: «1000 por semilla (2000 pares)», con dos semillas)


class ErrorProtocolo(Exception):
    """Los JSON no cumplen lo que exige el protocolo: la herramienta se niega."""


# ---------------------------------------------------------------- métodos


def wilson(exitos: int, n: int, z: float = Z) -> Tuple[float, float]:
    """IC de Wilson (sin corrección de continuidad) de una proporción, en [0, 1]."""
    if n <= 0:
        raise ValueError("n debe ser positivo")
    p = exitos / n
    den = 1 + z * z / n
    centro = (p + z * z / (2 * n)) / den
    margen = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0.0, centro - margen), min(1.0, centro + margen)


def newcombe_independientes(x1: int, n1: int, x2: int, n2: int, z: float = Z) -> Tuple[float, float, float]:
    """Diferencia p1 − p2 de dos proporciones independientes y su IC (Newcombe 1998a, método 10)."""
    p1, p2 = x1 / n1, x2 / n2
    l1, u1 = wilson(x1, n1, z)
    l2, u2 = wilson(x2, n2, z)
    d = p1 - p2
    return d, d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2), d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)


def phi_corregida(a: int, b: int, c: int, d: int) -> float:
    """φ de la tabla 2×2 pareada con la corrección de continuidad de Newcombe (1998b): si AD > BC, el numerador es
    max(AD − BC − n/2, 0); si no, AD − BC. Vale 0 si algún margen es 0."""
    n = a + b + c + d
    den = (a + b) * (c + d) * (a + c) * (b + d)
    if den == 0:
        return 0.0
    num = float(a * d - b * c)
    if num > 0:
        num = max(num - n / 2, 0.0)
    return num / math.sqrt(den)


def newcombe_pareadas(a: int, b: int, c: int, d: int, z: float = Z) -> Tuple[float, float, float]:
    """Diferencia pareada p1 − p2 y su IC (Newcombe 1998b, método 10).

    a: éxito en las dos; b: éxito solo en la 1; c: éxito solo en la 2; d: fracaso en las dos.
    p1 = (a + b)/n y p2 = (a + c)/n; la diferencia es (b − c)/n."""
    n = a + b + c + d
    if n <= 0:
        raise ValueError("sin pares")
    p1, p2 = (a + b) / n, (a + c) / n
    l1, u1 = wilson(a + b, n, z)
    l2, u2 = wilson(a + c, n, z)
    phi = phi_corregida(a, b, c, d)
    dif = p1 - p2
    abajo = (p1 - l1) ** 2 - 2 * phi * (p1 - l1) * (u2 - p2) + (u2 - p2) ** 2
    arriba = (u1 - p1) ** 2 - 2 * phi * (u1 - p1) * (p2 - l2) + (p2 - l2) ** 2
    return dif, max(-1.0, dif - math.sqrt(max(0.0, abajo))), min(1.0, dif + math.sqrt(max(0.0, arriba)))


def mcnemar_exacto(b: int, c: int) -> float:
    """p bilateral de la prueba exacta de McNemar (binomial(b + c, 1/2) sobre los discordantes)."""
    m = b + c
    if m == 0:
        return 1.0
    k = min(b, c)
    cola = sum(math.comb(m, i) for i in range(k + 1)) / 2 ** m
    return min(1.0, 2 * cola)


# ---------------------------------------------------------------- lectura


def leer(rutas: Iterable[str]) -> List[Dict[str, Any]]:
    datos = []
    for ruta in rutas:
        d = leer_json(ruta)
        d["_ruta"] = ruta
        datos.append(d)
    return datos


def comprobar_configuracion(jsons: Sequence[Dict[str, Any]]) -> None:
    """Todos con la misma configuración fija, y esa es la del apartado 2. Si no, ErrorProtocolo.

    El plazo lógico no se exige al azar: no hay organismo y no cambia nada (los JSON de azar de la semilla 31 se
    midieron sin él)."""
    for clave, valor in CONFIG_FIJA.items():
        vistos: Dict[Any, List[str]] = {}
        for d in jsons:
            if clave == "plazo_logico" and d.get("configuracion") == "azar":
                continue
            if clave not in d:
                raise ErrorProtocolo(f"{d['_ruta']} no declara «{clave}» (configuración fija del apartado 2)")
            v = d[clave]
            v = float(v) if clave == "plazo_logico" and v is not None else v
            vistos.setdefault(v, []).append(os.path.basename(d["_ruta"]))
        if len(vistos) > 1:
            detalle = "; ".join(f"{k!r}: {', '.join(v)}" for k, v in vistos.items())
            raise ErrorProtocolo(f"los JSON no tienen la misma configuración fija: «{clave}» difiere ({detalle})")
        if not vistos:
            continue
        unico = next(iter(vistos))
        if unico != valor:
            raise ErrorProtocolo(f"«{clave}» = {unico!r} en todos los JSON, pero el apartado 2 fija {valor!r}")


def comprobar_semillas(jsons: Sequence[Dict[str, Any]], permitidas: Sequence[int], papel: str) -> None:
    for d in jsons:
        s = d.get("semilla")
        if s in SEMILLAS_RESERVADAS:
            raise ErrorProtocolo(f"{d['_ruta']}: la semilla {s} es reservada (G5)")
        if s not in permitidas:
            raise ErrorProtocolo(f"{d['_ruta']}: la semilla {s} no es de {papel} ({', '.join(map(str, permitidas))})")


Clave = Tuple[str, str]   # (configuración, entorno)


def agrupar(jsons: Sequence[Dict[str, Any]]) -> Dict[Clave, Dict[int, List[Dict[str, Any]]]]:
    """{(configuración, entorno): {semilla base: filas por episodio}}. Una tarea repetida para la misma configuración
    y semilla es un error."""
    grupos: Dict[Clave, Dict[int, List[Dict[str, Any]]]] = {}
    for d in jsons:
        conf = d.get("configuracion")
        if conf not in CONFIGURACIONES:
            raise ErrorProtocolo(f"{d['_ruta']}: configuración desconocida {conf!r}")
        for e in d["entornos"]:
            por_semilla = grupos.setdefault((conf, e["entorno"]), {})
            if d["semilla"] in por_semilla:
                raise ErrorProtocolo(f"{e['entorno']} ({conf}, semilla {d['semilla']}) aparece en más de un JSON")
            por_semilla[d["semilla"]] = list(e["por_episodio"])
    return grupos


def _exitos(filas: Sequence[Dict[str, Any]]) -> Tuple[int, int]:
    return sum(1 for f in filas if f["exito"]), len(filas)


def _todas(por_semilla: Dict[int, List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
    return [f for s in sorted(por_semilla) for f in por_semilla[s]]


def emparejar(ref: Sequence[Dict[str, Any]], nueva: Sequence[Dict[str, Any]]) -> Tuple[int, int, int, int]:
    """Tabla pareada por semilla de episodio: (a, b, c, d) con 1 = nueva y 2 = referencia.

    a: éxito en las dos; b: solo la nueva; c: solo la referencia; d: ninguna. Exige los mismos episodios."""
    r = {f["semilla"]: bool(f["exito"]) for f in ref}
    n = {f["semilla"]: bool(f["exito"]) for f in nueva}
    if len(r) != len(ref) or len(n) != len(nueva):
        raise ErrorProtocolo("semillas de episodio repetidas dentro de una tarea")
    if set(r) != set(n):
        solo_r, solo_n = sorted(set(r) - set(n))[:5], sorted(set(n) - set(r))[:5]
        raise ErrorProtocolo(f"los episodios no casan (solo en la referencia: {solo_r}; solo en la nueva: {solo_n})")
    a = sum(1 for s in r if n[s] and r[s])
    b = sum(1 for s in r if n[s] and not r[s])
    c = sum(1 for s in r if not n[s] and r[s])
    return a, b, c, len(r) - a - b - c


# ---------------------------------------------------------------- formato


def pct(x: float) -> str:
    return f"{100 * x:.1f}".replace(".", ",")


def ic(par: Tuple[float, float]) -> str:
    return f"[{pct(par[0])}; {pct(par[1])}]"


def celda_tasa(x: int, n: int) -> str:
    return f"{x}/{n} · {pct(x / n)} % {ic(wilson(x, n))}"


def tareas_desarrollo() -> List[str]:
    from herramientas.evaluar_minigrid import NIVELES
    return [t for nivel in sorted(NIVELES) for t in NIVELES[nivel]]


def _pos(tarea: str) -> Tuple[int, str]:
    base = tareas_desarrollo()
    return (base.index(tarea) if tarea in base else len(base), tarea)


def _orden(tareas: Iterable[str]) -> List[str]:
    return sorted(set(tareas), key=_pos)


def _avisos_episodios(jsons: Sequence[Dict[str, Any]]) -> List[str]:
    avisos = []
    for d in jsons:
        esperado = EPISODIOS_PROTOCOLO.get(d["semilla"])
        if esperado is not None and d.get("episodios") != esperado:
            avisos.append(f"{os.path.basename(d['_ruta'])}: {d.get('episodios')} episodios por tarea; "
                          f"el apartado 2 fija {esperado} para la semilla {d['semilla']}")
    return avisos


# ---------------------------------------------------------------- órdenes


def sobreajuste(desarrollo: Sequence[Dict[str, Any]], validacion: Sequence[Dict[str, Any]],
                control: Sequence[Dict[str, Any]] = ()) -> Tuple[str, Dict[str, Any]]:
    """Apartado 5. Devuelve (Markdown, resultado)."""
    todos = [*desarrollo, *validacion, *control]
    comprobar_configuracion(todos)
    comprobar_semillas(desarrollo, (31,), "desarrollo (apartado 5)")
    comprobar_semillas(validacion, SEMILLAS_VALIDACION, "validación")
    comprobar_semillas(control, (32,), "control (apartado 5)")
    g_dev, g_val, g_ctl = agrupar(desarrollo), agrupar(validacion), agrupar(control)

    lineas = ["# Sobreajuste de MiniGrid (PROTOCOLO_MINIGRID.md, apartado 5)", ""]
    sem_val = sorted({d["semilla"] for d in validacion})
    lineas.append(f"Desarrollo: semilla 31. Validación: semillas {', '.join(map(str, sem_val))} (agregadas)."
                  + (" Control: semilla 32 (no decide)." if control else ""))
    lineas.append(f"Configuración fija: plazo lógico {CONFIG_FIJA['plazo_logico']:g}, "
                  f"{CONFIG_FIJA['latidos_por_paso']} latidos por paso, sin herencia. IC 95 % de Wilson (z = {str(Z).replace('.', ',')}).")
    lineas.append("")
    tareas_marcadas: List[str] = []
    filas_res: List[Dict[str, Any]] = []
    for conf in CONFIGURACIONES:
        tareas = _orden(t for (c, t) in [*g_dev, *g_val, *g_ctl] if c == conf)
        if not tareas:
            continue
        lineas.append(f"## Configuración: {conf}")
        lineas.append("")
        cab = "| Tarea | Desarrollo (31) | Validación | " + ("Control (32) | " if control else "")
        sep = "|---|---|---|" + ("---|" if control else "")
        if conf == "manual":
            cab += "Caída 31 − validación (pp) | IC 95 % Newcombe 1998a | Veredicto |"
            sep += "---|---|---|"
        lineas += [cab.rstrip(), sep]
        for t in tareas:
            dev = g_dev.get((conf, t))
            val = g_val.get((conf, t))
            ctl = g_ctl.get((conf, t))
            xd = _exitos(_todas(dev)) if dev else None
            xv = _exitos(_todas(val)) if val else None
            xc = _exitos(_todas(ctl)) if ctl else None
            fila = f"| {t} | {celda_tasa(*xd) if xd else '—'} | {celda_tasa(*xv) if xv else '—'} | "
            if control:
                fila += f"{celda_tasa(*xc) if xc else '—'} | "
            res: Dict[str, Any] = {"configuracion": conf, "entorno": t, "desarrollo": xd, "validacion": xv,
                                   "control": xc}
            if conf == "manual":
                if xd and xv:
                    caida, lo, hi = newcombe_independientes(xd[0], xd[1], xv[0], xv[1])
                    marca = caida >= UMBRAL_CAIDA - 1e-12 and lo > 0
                    veredicto = "SOBREAJUSTE" if marca else "NO"
                    if marca:
                        tareas_marcadas.append(t)
                    fila += f"{pct(caida)} | {ic((lo, hi))} | {veredicto} |"
                    res.update(caida=caida, ic=(lo, hi), veredicto=veredicto)
                else:
                    fila += "— | — | SIN DATOS |"
                    res.update(veredicto="SIN DATOS")
            lineas.append(fila.rstrip())
            filas_res.append(res)
        lineas.append("")

    faltan = [t for t in tareas_desarrollo() if ("manual", t) not in g_dev or ("manual", t) not in g_val]
    lineas.append("## Veredicto de la puerta")
    lineas.append("")
    if faltan:
        global_ = "INCOMPLETA"
        lineas.append(f"**INCOMPLETA:** faltan con manual en desarrollo o validación: {', '.join(faltan)}.")
    elif tareas_marcadas:
        global_ = "SOBREAJUSTE"
        lineas.append(f"**SOBREAJUSTE en {len(tareas_marcadas)} tarea(s):** {', '.join(tareas_marcadas)}. Se diagnostica "
                      "con las semillas 31 y 32; la puerta se cumple con el diagnóstico escrito (apartado 5).")
    else:
        global_ = "SIN SOBREAJUSTE"
        lineas.append("**SIN SOBREAJUSTE** en ninguna tarea: la puerta se cumple y las cifras oficiales de MiniGrid "
                      "pasan a ser las de validación (apartado 5).")
    avisos = _avisos_episodios(todos)
    if avisos:
        lineas += ["", "Avisos:"] + [f"- {a}" for a in avisos]
    lineas.append("")
    lineas.append("Ficheros: " + ", ".join(os.path.basename(d["_ruta"]) for d in todos))
    return "\n".join(lineas) + "\n", {"tareas": filas_res, "marcadas": tareas_marcadas, "veredicto": global_,
                                      "faltan": faltan}


def veredicto_pareado(mejora: bool, no_inferior: bool, b: int, c: int, p: float, hi: float) -> str:
    """Apartado 6 (con la ampliación del 4/12/2026). MEJORA y NO INFERIOR como antes. Si no es ninguna de las dos:
    INFERIOR si el límite superior del IC es < 0 o si McNemar da p < 0,05 con menos éxitos en la nueva (c > b); si no,
    NO CONCLUYENTE (el IC cruza el margen de −5 puntos sin ser inferior), que da derecho a la ampliación única."""
    if mejora:
        return "MEJORA"
    if no_inferior:
        return "NO INFERIOR"
    if hi < 0 or (p < ALFA and c > b):
        return "INFERIOR"
    return "NO CONCLUYENTE"


def veredicto_ampliacion(filas: Sequence[Dict[str, Any]], mejora_previa: Sequence[str]) -> Tuple[str, Dict[str, Any]]:
    """Apartado 6, ampliación y coste tolerado (4/12/2026), sobre las tareas ampliadas (800 pareados). Cada una: NO
    INFERIOR (o MEJORA) pasa; INFERIOR bloquea siempre; NO CONCLUYENTE con McNemar p ≥ 0,05 es COSTE TOLERADO si el paso
    da MEJORA en al menos otra tarea (``mejora_previa``: las tareas con MEJORA en la comparación de 400 pareados, como
    «configuración/tarea» o solo la tarea); si no, bloquea. D17 en Crafter se juzga aparte."""
    lineas = ["## Veredicto de la ampliación (apartado 6: ampliación y coste tolerado)", ""]
    por_tarea: Dict[str, str] = {}
    tolerados: List[str] = []
    bloquean: List[str] = []
    for r in filas:
        clave = f"{r['configuracion']}/{r['entorno']}"
        otras = [m for m in mejora_previa if m not in (clave, r["entorno"])]
        if r["veredicto"] in ("MEJORA", "NO INFERIOR"):
            final = r["veredicto"]
        elif r["veredicto"] == "NO CONCLUYENTE" and r["p"] >= ALFA and otras:
            final = "COSTE TOLERADO"
            tolerados.append(clave)
        else:
            final = f"{r['veredicto']} (bloquea)"
            bloquean.append(clave)
        por_tarea[clave] = final
        lineas.append(f"- {clave}: {final}")
    global_ = "NO CUMPLE" if bloquean else "CUMPLE"
    lineas += ["", f"Mejora en otra tarea (400 pareados): {', '.join(mejora_previa) if mejora_previa else 'ninguna'}. "
               + (f"Costes tolerados, a anotar en HOJA_DE_RUTA.md: {', '.join(tolerados)}. " if tolerados else "")
               + (f"Bloquean: {', '.join(bloquean)}. " if bloquean else "") + f"**{global_}** (D17 en Crafter, aparte)."]
    return "\n".join(lineas), {"tareas": por_tarea, "tolerados": tolerados, "bloquean": bloquean, "veredicto": global_}


def pareada(referencia: Sequence[Dict[str, Any]], nueva: Sequence[Dict[str, Any]], objetivo: Optional[str] = None,
            m6: bool = False, ampliacion: bool = False,
            mejora_previa: Optional[Sequence[str]] = None) -> Tuple[str, Dict[str, Any]]:
    """Apartado 6. Devuelve (Markdown, resultado)."""
    comprobar_configuracion([*referencia, *nueva])
    comprobar_semillas(referencia, SEMILLAS_VALIDACION, "validación")
    comprobar_semillas(nueva, SEMILLAS_VALIDACION, "validación")
    g_ref, g_nue = agrupar(referencia), agrupar(nueva)
    if {d["semilla"] for d in referencia} != {d["semilla"] for d in nueva}:
        raise ErrorProtocolo("la referencia y la nueva no usan las mismas semillas de validación")

    lineas = ["# Comparación pareada de MiniGrid (PROTOCOLO_MINIGRID.md, apartado 6)", ""]
    lineas.append(f"Semillas: {', '.join(map(str, sorted({d['semilla'] for d in nueva})))}. Episodios emparejados por "
                  "su semilla de episodio. Diferencia = nueva − referencia.")
    lineas.append(f"MEJORA: más éxitos y McNemar exacto p < {str(ALFA).replace('.', ',')} bilateral. "
                  f"NO INFERIOR: límite inferior del IC 95 % de Newcombe (1998b) > {pct(MARGEN_NO_INFERIORIDAD)} pp. "
                  "INFERIOR: límite superior del IC < 0, o McNemar p < 0,05 con menos éxitos. NO CONCLUYENTE: el IC "
                  "cruza el margen sin ser INFERIOR (se amplía una sola vez, apartado 6).")
    lineas.append("")
    comunes = sorted(set(g_ref) & set(g_nue), key=lambda k: (CONFIGURACIONES.index(k[0]), _pos(k[1])))
    solo = sorted((set(g_ref) ^ set(g_nue)))
    if objetivo is not None and ("manual", objetivo) not in g_nue:
        raise ErrorProtocolo(f"la tarea objetivo {objetivo} no está, con manual, en los JSON de la nueva")
    filas_res: List[Dict[str, Any]] = []
    conf_actual = None
    for conf, t in comunes:
        if conf != conf_actual:
            if conf_actual is not None:
                lineas.append("")
            lineas += [f"## Configuración: {conf}", "",
                       "| Tarea | Referencia | Nueva | b (solo nueva) | c (solo ref.) | McNemar p | "
                       "Diferencia (pp) | IC 95 % Newcombe 1998b | Veredicto |",
                       "|---|---|---|---|---|---|---|---|---|"]
            conf_actual = conf
        if set(g_ref[(conf, t)]) != set(g_nue[(conf, t)]):
            raise ErrorProtocolo(f"{t} ({conf}): semillas base distintas en referencia y nueva")
        a = b = c = d = 0
        for s in g_ref[(conf, t)]:   # se empareja dentro de cada semilla base y se suman las tablas
            ta, tb, tc, td = emparejar(g_ref[(conf, t)][s], g_nue[(conf, t)][s])
            a, b, c, d = a + ta, b + tb, c + tc, d + td
        n = a + b + c + d
        p = mcnemar_exacto(b, c)
        dif, lo, hi = newcombe_pareadas(a, b, c, d)
        mejora = (a + b) > (a + c) and p < ALFA
        no_inferior = lo > MARGEN_NO_INFERIORIDAD
        veredicto = veredicto_pareado(mejora, no_inferior, b, c, p, hi)
        lineas.append(f"| {t} | {celda_tasa(a + c, n)} | {celda_tasa(a + b, n)} | {b} | {c} | {f"{p:.4f}".replace(".", ",")} | {pct(dif)} | "
                      f"{ic((lo, hi))} | {veredicto} |")
        filas_res.append({"configuracion": conf, "entorno": t, "tabla": (a, b, c, d), "p": p, "dif": dif,
                          "ic": (lo, hi), "mejora": mejora, "no_inferior": no_inferior, "veredicto": veredicto})
    lineas.append("")

    manual = {r["entorno"]: r for r in filas_res if r["configuracion"] == "manual"}
    faltan = [t for t in tareas_desarrollo() if t not in manual]
    lineas += ["## Veredicto de la puerta (con manual)", ""]
    if faltan:
        global_ = "INCOMPLETA"
        lineas.append(f"**INCOMPLETA:** faltan con manual en las dos versiones: {', '.join(faltan)}.")
    else:
        inferiores = [t for t, r in manual.items() if t != objetivo and not r["no_inferior"]]
        resto = ("no inferior en todas" if not inferiores else
                 "; ".join(f"{manual[t]['veredicto'].lower()} en {t}" for t in inferiores))
        if objetivo is None:
            global_ = "CUMPLE" if not inferiores else "NO CUMPLE"
            lineas.append(f"Sin tarea objetivo: no inferioridad en todas las tareas. **{global_}**"
                          + (f" ({resto})." if inferiores else "."))
        else:
            ok_obj = manual[objetivo]["mejora"]
            global_ = "CUMPLE" if ok_obj and not inferiores else "NO CUMPLE"
            lineas.append(f"Tarea objetivo {objetivo}: {'MEJORA' if ok_obj else 'sin mejora significativa'}. "
                          f"Resto: {resto}. **{global_}**")
    if solo:
        lineas += ["", "Tareas solo en una de las dos versiones (no se comparan): "
                   + ", ".join(f"{t} ({c})" for c, t in solo)]

    res: Dict[str, Any] = {"tareas": filas_res, "veredicto": global_, "faltan": faltan}
    if ampliacion:
        texto_amp, res["ampliacion"] = veredicto_ampliacion(filas_res, mejora_previa or [])
        lineas += ["", texto_amp]
    if m6:
        lineas += ["", "## Criterio de M6 (versión nueva): sin manual por encima del azar", "",
                   "| Tarea | Sin manual | Azar | Lím. inf. sin manual > lím. sup. azar |", "|---|---|---|---|"]
        m6_res: Dict[str, bool] = {}
        for t in _orden(t for (c, t) in g_nue if c == "sin_manual"):
            sm, az = g_nue[("sin_manual", t)], g_nue.get(("azar", t))
            if az is None:
                lineas.append(f"| {t} | {celda_tasa(*_exitos(_todas(sm)))} | — | SIN AZAR |")
                continue
            if set(sm) != set(az):
                raise ErrorProtocolo(f"M6, {t}: sin manual y azar no usan las mismas semillas")
            xs, xa = _exitos(_todas(sm)), _exitos(_todas(az))
            ok = wilson(*xs)[0] > wilson(*xa)[1]
            m6_res[t] = ok
            lineas.append(f"| {t} | {celda_tasa(*xs)} | {celda_tasa(*xa)} | {'SÍ' if ok else 'NO'} |")
        res["m6"] = m6_res
    avisos = _avisos_episodios([*referencia, *nueva])
    if avisos:
        lineas += ["", "Avisos:"] + [f"- {a}" for a in avisos]
    return "\n".join(lineas) + "\n", res


def pares_fase2(d: float, semillas: int) -> Tuple[int, int]:
    """PUERTAS_CONDUCTA.md, apartado 3. Pares que dan un 96 % de potencia para el margen de 5 pp con la proporción de
    discordantes ``d`` (mínimo 0,05): n = (1,96 + 1,75)² · d / 0,05², hacia arriba. Devuelve (n, episodios por
    semilla): n repartido entre las ``semillas``, redondeado hacia arriba a un múltiplo de 100, con un máximo de 1000 por
    semilla y de 2000 pares en total (con cuatro semillas, 500 por semilla; cierre de la fase, 5/12/2026)."""
    d = max(d, D_MINIMO_MUESTRA)
    n = math.ceil((Z + Z_POTENCIA) ** 2 * d / MARGEN_MUESTRA ** 2 - 1e-9)
    por_semilla = math.ceil(n / semillas / MULTIPLO_POR_SEMILLA - 1e-9) * MULTIPLO_POR_SEMILLA
    tope = min(MAXIMO_POR_SEMILLA, MAXIMO_PARES // semillas // MULTIPLO_POR_SEMILLA * MULTIPLO_POR_SEMILLA)
    return n, min(tope, por_semilla)


def muestra(referencia: Sequence[Dict[str, Any]], nueva: Sequence[Dict[str, Any]]) -> Tuple[str, Dict[str, Any]]:
    """PUERTAS_CONDUCTA.md, apartado 3: con los JSON de la fase 1 de las dos versiones, los veredictos por tarea (los
    de ``pareada``) y, para las NO CONCLUYENTE, los pares de la fase 2 (``pares_fase2`` con la proporción de
    discordantes observada). Devuelve (Markdown, resultado)."""
    _, res_p = pareada(referencia, nueva)
    semillas = sorted({d["semilla"] for d in nueva})
    lineas = ["# Muestra de la fase 2 de MiniGrid (PUERTAS_CONDUCTA.md, apartado 3)", ""]
    lineas.append(f"Semillas: {', '.join(map(str, semillas))}. Fase 2 solo para las tareas NO CONCLUYENTE de la fase 1: "
                  f"n = (1,96 + 1,75)² · d / 0,05², con d la proporción de discordantes (mínimo "
                  f"{pct(D_MINIMO_MUESTRA)} %), repartido entre las {len(semillas)} semillas y redondeado hacia arriba a "
                  f"un múltiplo de {MULTIPLO_POR_SEMILLA} por semilla, con un máximo de {MAXIMO_POR_SEMILLA} por semilla y de "
                  f"{MAXIMO_PARES} pares en total.")
    lineas += ["", "| Configuración | Tarea | Pares (fase 1) | b + c | d | Veredicto (fase 1) | n (fórmula) | "
               "Episodios por semilla (fase 2) | Pares (fase 2) |", "|---|---|---|---|---|---|---|---|---|"]
    filas: List[Dict[str, Any]] = []
    for r in res_p["tareas"]:
        a, b, c, d_ = r["tabla"]
        n1 = a + b + c + d_
        prop = (b + c) / n1
        fila: Dict[str, Any] = {"configuracion": r["configuracion"], "entorno": r["entorno"], "pares_fase1": n1,
                                "discordantes": b + c, "d": prop, "veredicto": r["veredicto"]}
        if r["veredicto"] == "NO CONCLUYENTE":
            n, por_semilla = pares_fase2(prop, len(semillas))
            fila.update(n=n, por_semilla=por_semilla, pares_fase2=por_semilla * len(semillas))
            lineas.append(f"| {r['configuracion']} | {r['entorno']} | {n1} | {b + c} | {pct(prop)} % | "
                          f"**{r['veredicto']}** | {n} | **{por_semilla}** | {por_semilla * len(semillas)} |")
        else:
            lineas.append(f"| {r['configuracion']} | {r['entorno']} | {n1} | {b + c} | {pct(prop)} % | "
                          f"{r['veredicto']} | — | — | — |")
        filas.append(fila)
    ampliar = [f for f in filas if "por_semilla" in f]
    lineas.append("")
    if ampliar:
        lineas.append(f"**Fase 2:** {len(ampliar)} tarea(s), en las dos versiones y con las mismas semillas: "
                      + "; ".join(f"{f['entorno']} ({f['configuracion']}), {f['por_semilla']} episodios por semilla"
                                  for f in ampliar) + ". Los veredictos se dan con los pares finales.")
    else:
        lineas.append("**Sin fase 2:** ninguna tarea sale NO CONCLUYENTE en la fase 1.")
    return "\n".join(lineas) + "\n", {"tareas": filas, "ampliar": ampliar, "semillas": semillas}


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Veredictos de MiniGrid (PROTOCOLO_MINIGRID.md, apartados 5 y 6)")
    sub = parser.add_subparsers(dest="orden", required=True)
    p_s = sub.add_parser("sobreajuste", help="Apartado 5: 31 frente a validación (y 32 como control)")
    p_s.add_argument("--desarrollo", nargs="+", required=True, help="JSON de la semilla 31")
    p_s.add_argument("--validacion", nargs="+", required=True, help="JSON de validación (41 y 42), se agregan")
    p_s.add_argument("--control", nargs="+", default=[], help="JSON de la semilla 32 (opcional, no decide)")
    p_s.add_argument("--salida", default=None, help="Fichero Markdown de salida")
    p_p = sub.add_parser("pareada", help="Apartado 6: nueva frente a referencia, por episodio")
    p_p.add_argument("--referencia", nargs="+", required=True, help="JSON de validación de la referencia")
    p_p.add_argument("--nueva", nargs="+", required=True, help="JSON de validación de la versión nueva")
    p_p.add_argument("--objetivo", default=None, help="Tarea en la que se pide mejora (las demás, no inferioridad)")
    p_p.add_argument("--m6", action="store_true", help="Criterio de M6: sin manual por encima del azar (versión nueva)")
    p_p.add_argument("--salida", default=None, help="Fichero Markdown de salida")
    p_p.add_argument("--ampliacion", action="store_true",
                     help="Los JSON son la ampliación (400 por semilla): veredicto con la regla de coste tolerado")
    p_p.add_argument("--mejora-previa", nargs="*", default=[],
                     help="Con --ampliacion: tareas con MEJORA en la comparación de 400 pareados (configuración/tarea)")
    p_m = sub.add_parser("muestra", help="PUERTAS_CONDUCTA.md, apartado 3: pares de la fase 2 de las tareas NO "
                                         "CONCLUYENTE de la fase 1")
    p_m.add_argument("--referencia", nargs="+", required=True, help="JSON de la fase 1 de la referencia")
    p_m.add_argument("--nueva", nargs="+", required=True, help="JSON de la fase 1 de la versión nueva")
    p_m.add_argument("--salida", default=None, help="Fichero Markdown de salida (se escribe antes de medir la fase 2)")
    args = parser.parse_args(argv)
    try:
        if args.orden == "sobreajuste":
            texto, _ = sobreajuste(leer(args.desarrollo), leer(args.validacion), leer(args.control))
        elif args.orden == "muestra":
            texto, _ = muestra(leer(args.referencia), leer(args.nueva))
        else:
            texto, _ = pareada(leer(args.referencia), leer(args.nueva), args.objetivo, args.m6, args.ampliacion,
                               args.mejora_previa)
    except ErrorProtocolo as e:
        print(f"ERROR (protocolo): {e}", file=sys.stderr)
        return 2
    print(texto, end="")
    if args.salida:
        os.makedirs(os.path.dirname(os.path.abspath(args.salida)), exist_ok=True)
        with open(args.salida, "w", encoding="utf-8") as f:
            f.write(texto)
        print(f"Guardado en {args.salida}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
