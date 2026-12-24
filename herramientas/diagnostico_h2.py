"""Diagnóstico del hito 2 (encargo 72): el miedo diluido y los linajes hundidos.

Núcleo v2, ``contrato=2``, sin manual, plazo lógico 40, 0 latidos cortados, semilla 38, 24 linajes.
Room-Monster-15x15: 60 vidas, cuentan 41-60 (% de éxito). Pradera 1: 50 vidas, cuentan 31-50 (pasos).

**Parte A (el miedo).** Cuatro variantes, aplicadas en memoria desde este guion y retiradas al acabar (como
``con_constantes`` en ``herramientas/generalidad.py``; no se edita ``ida/``):

1. ``base``: sin cambiar nada.
2. ``encuentro``: el contacto con un agente cuenta por encuentro, no por paso (regla exacta en ``_paso_encuentro``).
3. ``azar``: los pasos al azar del ``Repertorio`` evitan también los agentes y sus casillas contiguas, si hay otra salida.
4. ``ambos``: 2 y 3 juntos.

En cada vida se anotan, sin cambiar la conducta: ``d`` y ``n`` de cada clase al final de la vida, si murió con un agente
a distancia 2 o menos (lo ``cerca`` del último paso, lo mismo con lo que aprende el miedo), y, en cada decisión, lo que
el miedo resta a cada acto sobre una clase temida frente a la novedad de ese acto (``ValorLlevado.novedad``).

**Parte B (azar o herencia).** Con los linajes de la pradera de ``base``: bloques de 10 vidas de hundidos (media de las
vidas 31-50 por debajo de 400 pasos) y sanos, y el trasplante: desde el legado de la vida 30 de 6 hundidos y 6 sanos,
20 vidas independientes con todo el legado y 20 sin legado, con las mismas semillas.

Solo informa: no toca ``ida/`` ni el estado del arnés.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any, Callable, Dict, Iterator, List, Optional, Sequence, Set, Tuple

from herramientas.arnes.estadistica import ic95_emparejado, ic95_t
from herramientas.arnes.medicion import (
    CONTRATO_ARNES,
    EQUILIBRADO,
    LATIDOS_POR_PASO,
    LatidoCortadoError,
    crear_mundo,
    preparar_perfil,
)
from ida.nucleo.azar import Azar

SEMILLA_ENCARGO = 38
PLAZO_LOGICO = 40.0
N_LINAJES = 24
UMBRAL_HUNDIDO = 400.0
VIDA_LEGADO = 30
TEMIDA = 0.01            # d desde el que una clase cuenta como temida en el resumen (como el diagnóstico del 70-C)
N_TRASPLANTE = 6          # hundidos y sanos de los que se toma el legado
HIJOS_TRASPLANTE = 20     # vidas independientes por legado, con y sin él
DESFASE_HIJOS = 1000      # semilla de cada hijo: derivar(10000 · linaje + 1000 + k), fuera de las de las vidas 1-50

# clave corta -> (tarea, vidas, (desde, hasta) que cuentan, métrica)
TAREAS: Dict[str, Tuple[str, int, Tuple[int, int], str]] = {
    "room_monster": ("MiniHack-Room-Monster-15x15-v0", 60, (41, 60), "exito"),
    "pradera": ("pradera", 50, (31, 50), "pasos"),
}
VARIANTES: Tuple[str, ...] = ("base", "encuentro", "azar", "ambos")


def procesos_maximos() -> int:
    """Como mucho la mitad de los procesadores menos uno (máquina compartida con el encargo 73), y al menos 1."""
    return max(1, (os.cpu_count() or 2) // 2 - 1)


# ---------------------------------------------------------------------------------------------------------------------
# Variante 2: contacto por encuentro
# ---------------------------------------------------------------------------------------------------------------------
def _abiertos(sec: Any) -> Dict[str, float]:
    """Los encuentros abiertos de esta vida: clase agente -> daño acumulado (fracción de la vitalidad)."""
    abiertos = getattr(sec, "_encuentros", None)
    if abiertos is None:
        abiertos = {}
        sec._encuentros = abiertos
    return abiertos


def _cerrar(sec: Any, clases: Sequence[str]) -> None:
    """Cierra los encuentros de ``clases``: un contacto (Rescorla y Wagner con ganancia 1/n, como hoy) por clase, con el
    daño de todo el encuentro. Cada clase se actualiza sola (sin repartir el error con otras)."""
    abiertos = _abiertos(sec)
    for c in sorted(clases):
        if c in abiertos:
            sec.contacto([c], abiertos.pop(c))


def _paso_encuentro(sec: Any, previo: Any, acto: Optional[str], bajo_ahora: str, dano: float) -> None:
    """Un paso despierto con la regla de encuentro (encargo 72, A2).

    - ``cerca`` (agentes a distancia de Chebyshev 2 o menos antes del paso) define los encuentros. Se cierran primero
      los de las clases que ya no están ``cerca``: un contacto con todo el daño acumulado.
    - Cada clase ``cerca`` abre un encuentro si no lo tenía, y el daño de este paso se suma al de cada encuentro abierto
      de una clase ``cerca``.
    - Las cosas que no son agentes (la de la casilla hacia la que dio el paso y la de debajo) aprenden por paso, como
      hoy, solo en los pasos sin ningún agente ``cerca``; con un agente ``cerca``, el daño es del encuentro y en ese paso
      no aprenden (ni ``d`` ni ``n``).
    """
    _, hacia, _, cerca = previo
    cerca_set = {str(c) for c in cerca}
    abiertos = _abiertos(sec)
    _cerrar(sec, [c for c in abiertos if c not in cerca_set])
    for c in cerca_set:
        abiertos[c] = abiertos.get(c, 0.0) + dano
    if cerca_set:
        return
    destino = hacia.get(acto) if acto else None
    cosas = ({str(destino[0])} if destino and not destino[1] else set()) | ({bajo_ahora} if bajo_ahora else set())
    sec.contacto(sorted(cosas), dano)


def _aprender_encuentro(self: Any, ctx: Any) -> None:
    """``ValorPresente.aprender`` con la regla de encuentro; lo demás, igual que hoy (dormido o agotado no se aprende)."""
    sec = self._peligro(ctx)
    rep = ctx.onda.ev("Repertorio").get("repertorio")
    vit = self._vitalidad(ctx)
    if sec is None or rep is None or vit is None:
        return
    if sec.previo is not None and not ctx.soma.dormido and not self._agotada(ctx):
        acto = self._acto(ctx.onda.ei("Accion").get("Accion"))
        _paso_encuentro(sec, sec.previo, acto, str(rep.carga.get("bajo") or ""), max(0.0, (sec.previo[0] - vit) / 100.0))
    hacia = {a["clave"]: a["hacia"] for a in rep.carga["actos"] if a.get("hacia")}
    sec.previo = (vit, hacia, str(rep.carga.get("bajo") or ""), list(rep.carga.get("cerca") or []))


def _aprender_ultimo_encuentro(self: Any, ctx: Any) -> None:
    """Fin de la vida con la regla de encuentro.

    - Muere a mitad de un encuentro (o con un agente ``cerca`` en el paso fatal): la vitalidad que quedaba se suma al
      daño de ese encuentro (se abre si no lo estaba), y se cierra.
    - Muere sin agentes ``cerca``: la vitalidad que quedaba va a las cosas, como hoy.
    - Si el propio cuerpo estaba agotado, el paso fatal no se aprende, pero los encuentros abiertos se cierran con lo
      acumulado. Si la vida acaba sin morir (meta, tiempo), los encuentros abiertos se cierran con lo acumulado.
    """
    sec = self._peligro(ctx)
    accion = ctx.onda.ef("Accion").get("Accion")
    if sec is None or sec.previo is None:
        return
    if ctx.soma.esta_vivo:
        _cerrar(sec, list(_abiertos(sec)))
        return
    if not self._agotada(ctx, (accion.carga.get("delta") or {}) if accion is not None else None):
        _paso_encuentro(sec, sec.previo, self._acto(accion), "", sec.previo[0] / 100.0)
    _cerrar(sec, list(_abiertos(sec)))
    sec.previo = None


# ---------------------------------------------------------------------------------------------------------------------
# Variante 3: pasos al azar con cuidado
# ---------------------------------------------------------------------------------------------------------------------
def _al_azar_cuidado(self: Any, ctx: Any, aqui: Tuple[int, int]) -> Tuple[int, int]:
    """``Repertorio._al_azar`` que evita también los agentes recordados y sus casillas contiguas (las 8), si hay otra
    salida. El primer sorteo es el de hoy; si cae mal, se sortea entre las vecinas seguras; si no hay ninguna, se vuelve a
    la regla de hoy (solo evita las ``malas``)."""
    from ida.cuerpos.cuadricula.core.sentir.repertorio import DIRECCIONES

    d = ctx.azar.eleccion(DIRECCIONES)
    p = (aqui[0] + d[0], aqui[1] + d[1])
    agentes = [q for q, (_, g) in self.cosas.items() if g]
    rodean = {(q[0] + i, q[1] + j) for q in agentes for i in (-1, 0, 1) for j in (-1, 0, 1)}
    evitar = set(self.malas) | rodean
    if p in evitar:
        vecinas = [(aqui[0] + e[0], aqui[1] + e[1]) for e in DIRECCIONES]
        seguras = [q for q in vecinas if q not in evitar]
        if seguras:
            return ctx.azar.eleccion(seguras)
        if p in self.malas:
            otras = [q for q in vecinas if q not in self.malas]
            if otras:
                return ctx.azar.eleccion(otras)
    return p


@contextlib.contextmanager
def con_variante(variante: str) -> Iterator[None]:
    """Aplica la variante en memoria y la retira al salir."""
    if variante not in VARIANTES:
        raise ValueError(f"Variante desconocida: {variante!r}")
    from ida.cuerpos.cuadricula.core.sentir.repertorio import Repertorio
    from ida.s1.reaccionar.valor_presente import ValorPresente

    cambios: List[Tuple[Any, str, Any]] = []
    if variante in ("encuentro", "ambos"):
        cambios += [(ValorPresente, "aprender", _aprender_encuentro),
                    (ValorPresente, "aprender_ultimo", _aprender_ultimo_encuentro)]
    if variante in ("azar", "ambos"):
        cambios.append((Repertorio, "_al_azar", _al_azar_cuidado))
    previos = [(cls, attr, cls.__dict__[attr]) for cls, attr, _ in cambios]
    try:
        for cls, attr, nuevo in cambios:
            setattr(cls, attr, nuevo)
        yield
    finally:
        for cls, attr, orig in reversed(previos):
            setattr(cls, attr, orig)


# ---------------------------------------------------------------------------------------------------------------------
# Instrumentación (solo lee: no cambia la conducta ni consume azar)
# ---------------------------------------------------------------------------------------------------------------------
class Registro:
    """Lo anotado en una vida."""

    def __init__(self) -> None:
        self.agentes: Set[str] = set()
        self.cerca_final: Optional[List[str]] = None
        # por clase temida: decisiones, suma de lo que resta el miedo, suma de la novedad, veces que el miedo pasa a la novedad
        self.miedo: Dict[str, List[float]] = {}
        # encargo 72-bis: con cada necesidad que aprieta («siento:»), cuántas veces se ofrece y se elige cada acto
        self.ofrecido: Dict[str, Dict[str, int]] = {}
        self.elegido: Dict[str, Dict[str, int]] = {}
        # por acto elegido: veces y suma de lo que sube cada constante de la Interocepcion en el latido siguiente
        self.hecho: Dict[str, int] = {}
        self.alivio: Dict[str, Dict[str, float]] = {}
        self._antes: Optional[Tuple[str, Dict[str, float]]] = None

    def latido(self, rasgos: Sequence[str], ofrecidos: Sequence[str], elegido: Optional[str],
               valores: Dict[str, float]) -> None:
        """Solo cuenta: no cambia nada del organismo."""
        if self._antes is not None:
            acto, previos = self._antes
            self.hecho[acto] = self.hecho.get(acto, 0) + 1
            for k, v in valores.items():
                sube = v - previos.get(k, v)
                if sube > 0:
                    fila = self.alivio.setdefault(acto, {})
                    fila[k] = fila.get(k, 0.0) + sube
        for r in rasgos:
            if r.startswith("siento:"):
                nec = r[len("siento:"):]
                of = self.ofrecido.setdefault(nec, {})
                for a in ofrecidos:
                    of[a] = of.get(a, 0) + 1
                if elegido:
                    el = self.elegido.setdefault(nec, {})
                    el[elegido] = el.get(elegido, 0) + 1
        self._antes = (elegido, dict(valores)) if elegido else None

    def a_dict(self) -> Dict[str, Any]:
        return {"agentes": sorted(self.agentes), "cerca_final": self.cerca_final,
                "miedo": {c: [round(x, 6) for x in v] for c, v in sorted(self.miedo.items())},
                "ofrecido": self.ofrecido, "elegido": self.elegido, "hecho": self.hecho,
                "alivio": {a: {k: round(x, 3) for k, x in v.items()} for a, v in self.alivio.items()}}


_REGISTRO: Optional[Registro] = None


@contextlib.contextmanager
def con_registro() -> Iterator[None]:
    """Envuelve ``ValorPresente.valorar`` y ``aprender_ultimo`` para anotar en ``_REGISTRO``; los restaura al salir."""
    from ida.s1.reaccionar.valor_presente import SECCION_PELIGRO, ValorPresente
    from ida.s2.reaccionar.valor_llevado import ValorLlevado

    valorar_orig = ValorPresente.__dict__["valorar"]
    ultimo_orig = ValorPresente.__dict__["aprender_ultimo"]

    def valorar(self: Any, ctx: Any, sec: Any, actos: List[Dict[str, Any]], rasgos: List[str],
                contexto: List[str]) -> Dict[str, float]:
        valores: Dict[str, float] = valorar_orig(self, ctx, sec, actos, rasgos, contexto)
        reg = _REGISTRO
        if reg is not None and ctx.memoria.tiene_seccion(SECCION_PELIGRO):
            dano = getattr(ctx.memoria.seccion(SECCION_PELIGRO), "dano", {}) or {}
            peso = 2.0 * float(ctx.arquetipo.neuroticismo)
            for a in actos:
                clase = a.get("clase", "")
                if a["clave"].startswith("alejarse:") or dano.get(clase, 0.0) <= 0.0:
                    continue
                miedo = peso * dano[clase]
                nov = ValorLlevado.novedad(ValorLlevado, ctx, sec, a["clave"], contexto)   # type: ignore[arg-type]
                fila = reg.miedo.setdefault(clase, [0.0, 0.0, 0.0, 0.0])
                fila[0] += 1.0
                fila[1] += miedo
                fila[2] += nov
                fila[3] += 1.0 if miedo > nov else 0.0
        return valores

    def aprender_ultimo(self: Any, ctx: Any) -> None:
        reg = _REGISTRO
        sec = self._peligro(ctx)
        if reg is not None and sec is not None and sec.previo is not None and not ctx.soma.esta_vivo:
            reg.cerca_final = sorted(str(c) for c in sec.previo[3])
        ultimo_orig(self, ctx)

    try:
        ValorPresente.valorar = valorar   # type: ignore[method-assign]
        ValorPresente.aprender_ultimo = aprender_ultimo   # type: ignore[method-assign]
        yield
    finally:
        ValorPresente.valorar = valorar_orig   # type: ignore[method-assign]
        ValorPresente.aprender_ultimo = ultimo_orig   # type: ignore[method-assign]


# ---------------------------------------------------------------------------------------------------------------------
# Una vida
# ---------------------------------------------------------------------------------------------------------------------
def vivir(mundo: Any, azar_vida: Azar, legado: Dict[str, Any], heredar: bool,
          plazo_logico: float = PLAZO_LOGICO) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Una vida como ``herramientas.arnes.medicion._ejecutar_vida_real`` (mismo organismo, arquetipo y tope de latidos),
    con lo anotado. Devuelve (fila, legado de la vida)."""
    global _REGISTRO
    from ida.core.latido import Organismo
    from ida.nucleo.linaje import Arquetipo
    from ida.nucleo.memoria import Memoria
    from ida.sistemas import crear_sistemas

    mundo.reiniciar(azar_vida.semilla)
    memoria = Memoria(mundo.perfil.memoria)
    if heredar and legado:
        memoria.heredar(legado, mundo.perfil.mecanismos.tasa_herencia)
    arquetipo = Arquetipo(linaje=mundo.nombre.capitalize(), apertura=EQUILIBRADO["apertura"],
                          responsabilidad=EQUILIBRADO["responsabilidad"], neuroticismo=EQUILIBRADO["neuroticismo"],
                          extraversion=EQUILIBRADO["extraversion"], umbral_miedo=EQUILIBRADO["umbral_miedo"])
    org = Organismo(mundo, crear_sistemas(mundo.perfil), arquetipo, memoria, azar_vida, con_experiencia=True)
    org.ops_por_ms = float(plazo_logico)
    reg = Registro()

    def al_latir(_o: Any, onda: Any) -> None:
        rep = onda.ev("Repertorio").get("repertorio")
        if rep is not None:
            reg.agentes.update(str(c) for c in rep.carga.get("cerca") or [])
            reg.agentes.update(str(a["hacia"][0]) for a in rep.carga.get("actos", []) if a.get("hacia") and a["hacia"][1])
            elegido = onda.notas.get("elegido")
            valores = {str(n): float(x.carga.get("valor", 0.0)) for n, x in onda.ev("Interocepcion").items()}
            reg.latido(list(rep.carga.get("rasgos") or []), [str(a["clave"]) for a in rep.carga.get("actos", [])],
                       str(elegido) if elegido else None, valores)

    diag0 = mundo.diagnostico()
    max_pasos = int(diag0.get("max_pasos") or getattr(mundo, "longitud", 3000) or 3000)
    _REGISTRO = reg
    try:
        with con_registro():
            latidos = int(org.vivir(LATIDOS_POR_PASO * max_pasos, al_latir=al_latir))
    finally:
        _REGISTRO = None
    diag = mundo.diagnostico()
    nuevo = memoria.legado(org.ciclo)
    if mundo.nombre == "pradera":
        causa = getattr(mundo.env, "causa_muerte", None)
        vivo = bool(org.soma.esta_vivo) and causa is None
        pasos = int(getattr(mundo.env, "paso", 0))
        fila: Dict[str, Any] = {"exito": vivo, "pasos": pasos, "muere": causa is not None, "causa": causa or "vivo",
                                "tragos": int(diag.get("tragos_bebidos", 0) or 0),
                                "tope": vivo and pasos >= int(mundo.env.longitud)}
    else:
        termino = bool(mundo.terminado())
        causa = str(diag.get("causa_fin") or "atasco") if termino else "atasco"
        fila = {"exito": bool(diag.get("exito")) and termino, "pasos": int(diag.get("pasos", 0)),
                "muere": causa == "muerte", "causa": causa}
    fila.update({
        "latidos": latidos,
        "latidos_cortados": int(org.contadores["guillotinas"]),
        "d": {k: round(float(v), 6) for k, v in sorted((nuevo.get("peligro") or {}).items())},
        "n": {k: float(v) for k, v in sorted((nuevo.get("peligro_n") or {}).items())},
        **reg.a_dict(),
    })
    fila["muere_con_agente"] = bool(fila["muere"] and fila["cerca_final"])
    return fila, nuevo


# ---------------------------------------------------------------------------------------------------------------------
# Trabajos: un linaje de A, o un legado del trasplante de B
# ---------------------------------------------------------------------------------------------------------------------
def _mundo(tarea: str) -> Any:
    mundo = crear_mundo(tarea, contrato=CONTRATO_ARNES)
    mundo.perfil = preparar_perfil(mundo.perfil, nucleo="v2")
    return mundo


def _comprobar_cortados(fila: Dict[str, Any], donde: str) -> None:
    if int(fila.get("latidos_cortados", 0)) > 0:
        raise LatidoCortadoError(f"Latido cortado en {donde}: PARAR (encargo 72)")


def ejecutar_linaje(clave: str, variante: str, idx: int, semilla: int = SEMILLA_ENCARGO,
                    dir_legados: Optional[str] = None, n_vidas: Optional[int] = None) -> Dict[str, Any]:
    """Un linaje de la parte A con herencia; guarda el legado de la vida ``VIDA_LEGADO`` si se da ``dir_legados``."""
    tarea, vidas, _, _ = TAREAS[clave]
    vidas = int(n_vidas or vidas)
    base = Azar(semilla)
    legado: Dict[str, Any] = {}
    filas: List[Dict[str, Any]] = []
    t0 = time.perf_counter()
    mundo = _mundo(tarea)
    try:
        with con_variante(variante):
            for g in range(1, vidas + 1):
                fila, legado = vivir(mundo, base.derivar(10000 * idx + g), legado, True)
                fila["vida"] = g
                filas.append(fila)
                _comprobar_cortados(fila, f"{clave}/{variante}/L{idx}/vida {g}")
                if dir_legados is not None and g == VIDA_LEGADO:
                    ruta = Path(dir_legados) / f"{clave}_{variante}_L{idx:02d}_v{g}.json"
                    ruta.parent.mkdir(parents=True, exist_ok=True)
                    ruta.write_text(json.dumps(legado, ensure_ascii=False, sort_keys=True), encoding="utf-8")
    finally:
        mundo.cerrar()
    return {"parte": "A", "tarea": clave, "variante": variante, "linaje": idx, "semilla": semilla,
            "segundos": round(time.perf_counter() - t0, 1), "vidas": filas}


def ejecutar_trasplante(idx: int, grupo: str, legado: Dict[str, Any], semilla: int = SEMILLA_ENCARGO,
                        hijos: int = HIJOS_TRASPLANTE) -> Dict[str, Any]:
    """B2: ``hijos`` vidas independientes desde ``legado`` (con) y otras tantas sin legado, con las mismas semillas."""
    base = Azar(semilla)
    t0 = time.perf_counter()
    salida: Dict[str, List[Dict[str, Any]]] = {"con": [], "sin": []}
    mundo = _mundo("pradera")
    try:
        with con_variante("base"):
            for k in range(1, hijos + 1):
                for modo in ("con", "sin"):
                    fila, _ = vivir(mundo, base.derivar(10000 * idx + DESFASE_HIJOS + k), legado, modo == "con")
                    fila["hijo"] = k
                    salida[modo].append(fila)
                    _comprobar_cortados(fila, f"trasplante/L{idx}/{modo}/hijo {k}")
    finally:
        mundo.cerrar()
    return {"parte": "B2", "tarea": "pradera", "linaje": idx, "grupo": grupo, "semilla": semilla,
            "segundos": round(time.perf_counter() - t0, 1), **salida}


FAMILIAS: Tuple[str, ...] = ("comer", "ir", "tocar", "dormir", "recorrer", "alejarse")
SECCION_PESOS = "valor_actos"
SECCIONES_PELIGRO = ("peligro", "peligro_n")


def familia(clave_peso: str) -> str:
    """La familia de un peso «acto|rasgo»: el verbo del acto si es una de ``FAMILIAS``; si no, «resto»."""
    verbo = clave_peso.split("|", 1)[0].split(":", 1)[0]
    return verbo if verbo in FAMILIAS else "resto"


def legado_condicion(legado: Dict[str, Any], condicion: str) -> Dict[str, Any]:
    """El legado de una condición del trasplante por secciones (encargo 72-bis).

    ``todo``: entero. ``sin``: nada. ``pesos``: solo los pesos de los actos (``valor_actos``). ``peligro``: solo
    ``peligro`` y ``peligro_n``. ``sin_<familia>``: entero menos los pesos de esa familia de actos (``FAMILIAS`` o
    ``resto``)."""
    if condicion == "todo":
        return dict(legado)
    if condicion == "sin":
        return {}
    if condicion == "pesos":
        return {SECCION_PESOS: dict(legado.get(SECCION_PESOS) or {})}
    if condicion == "peligro":
        return {k: dict(legado[k]) for k in SECCIONES_PELIGRO if k in legado}
    if condicion.startswith("sin_"):
        fam = condicion[len("sin_"):]
        if fam not in FAMILIAS + ("resto",):
            raise ValueError(f"Familia desconocida: {fam!r}")
        nuevo = dict(legado)
        nuevo[SECCION_PESOS] = {k: v for k, v in (legado.get(SECCION_PESOS) or {}).items() if familia(k) != fam}
        return nuevo
    raise ValueError(f"Condición desconocida: {condicion!r}")


def ejecutar_condiciones(idx: int, grupo: str, legado: Dict[str, Any], condiciones: Sequence[str],
                         semilla: int = SEMILLA_ENCARGO, hijos: int = HIJOS_TRASPLANTE) -> Dict[str, Any]:
    """Encargo 72-bis: ``hijos`` vidas independientes por condición, con las semillas de B2 (las mismas en todas)."""
    base = Azar(semilla)
    t0 = time.perf_counter()
    salida: Dict[str, List[Dict[str, Any]]] = {c: [] for c in condiciones}
    legados = {c: legado_condicion(legado, c) for c in condiciones}
    mundo = _mundo("pradera")
    try:
        with con_variante("base"):
            for k in range(1, hijos + 1):
                for c in condiciones:
                    fila, _ = vivir(mundo, base.derivar(10000 * idx + DESFASE_HIJOS + k), legados[c], bool(legados[c]))
                    fila["hijo"] = k
                    salida[c].append(fila)
                    _comprobar_cortados(fila, f"secciones/L{idx}/{c}/hijo {k}")
    finally:
        mundo.cerrar()
    return {"parte": "S", "tarea": "pradera", "linaje": idx, "grupo": grupo, "semilla": semilla,
            "segundos": round(time.perf_counter() - t0, 1), "condiciones": salida}


def _trabajo(args: Tuple[Any, ...]) -> Dict[str, Any]:
    if args[0] == "A":
        return ejecutar_linaje(*args[1:])
    if args[0] == "S":
        return ejecutar_condiciones(*args[1:])
    return ejecutar_trasplante(*args[1:])


# ---------------------------------------------------------------------------------------------------------------------
# Persistencia
# ---------------------------------------------------------------------------------------------------------------------
def leer_jsonl(ruta: Path) -> List[Dict[str, Any]]:
    if not ruta.exists():
        return []
    return [json.loads(x) for x in ruta.read_text(encoding="utf-8").splitlines() if x.strip()]


def _clave_hecha(r: Dict[str, Any]) -> Tuple[Any, ...]:
    if r["parte"] == "A":
        return ("A", r["tarea"], r["variante"], r["linaje"])
    return (r["parte"], r["linaje"])


def _correr(trabajos: List[Tuple[Any, ...]], salida: Path, procesos: int, registrar: Callable[[str], None]) -> None:
    if procesos < 1 or procesos > procesos_maximos():
        raise ValueError(f"--procesos debe estar entre 1 y {procesos_maximos()} (máquina compartida)")
    hechos = {_clave_hecha(r) for r in leer_jsonl(salida)}
    pendientes = [t for t in trabajos if (t[0], *((t[1], t[2], t[3]) if t[0] == "A" else (t[1],))) not in hechos]
    registrar(f"{len(trabajos) - len(pendientes)} hechos, {len(pendientes)} pendientes")
    salida.parent.mkdir(parents=True, exist_ok=True)

    def guardar(r: Dict[str, Any]) -> None:
        with salida.open("a", encoding="utf-8") as f:
            f.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")
        vidas = r.get("vidas") or r.get("con", []) + r.get("sin", []) or [v for c in r.get("condiciones", {}).values() for v in c]
        cort = sum(int(v.get("latidos_cortados", 0)) for v in vidas)
        registrar(f"hecho {_clave_hecha(r)} en {r['segundos']} s, latidos cortados {cort}")

    if procesos == 1:
        for t in pendientes:
            guardar(_trabajo(t))
    else:
        with ProcessPoolExecutor(max_workers=procesos) as pool:
            for r in pool.map(_trabajo, pendientes):
                guardar(r)


# ---------------------------------------------------------------------------------------------------------------------
# Resumen
# ---------------------------------------------------------------------------------------------------------------------
def _ventana(vidas: List[Dict[str, Any]], desde: int, hasta: int) -> List[Dict[str, Any]]:
    return [v for v in vidas if desde <= int(v["vida"]) <= hasta]


def media_linaje(vidas: List[Dict[str, Any]], clave: str) -> float:
    _, _, (a, b), metrica = TAREAS[clave]
    tramo = _ventana(vidas, a, b)
    if metrica == "pasos":
        return sum(float(v["pasos"]) for v in tramo) / len(tramo)
    return 100.0 * sum(1 for v in tramo if v["exito"]) / len(tramo)


def _fmt(x: float, dec: int = 1) -> str:
    return f"{x:,.{dec}f}".replace(",", " ").replace(".", ",")


def _ic(m: float, li: float, ls: float, dec: int = 1) -> str:
    return f"{_fmt(m, dec)} [{_fmt(li, dec)}; {_fmt(ls, dec)}]"


def linajes_por_variante(filas: List[Dict[str, Any]], clave: str) -> Dict[str, Dict[int, List[Dict[str, Any]]]]:
    out: Dict[str, Dict[int, List[Dict[str, Any]]]] = {}
    for r in filas:
        if r["parte"] == "A" and r["tarea"] == clave:
            out.setdefault(r["variante"], {})[int(r["linaje"])] = r["vidas"]
    return out


def resumen_a(filas: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Tablas de la parte A y veredicto (puerta del encargo 72)."""
    res: Dict[str, Any] = {}
    for clave in TAREAS:
        por_var = linajes_por_variante(filas, clave)
        if "base" not in por_var:
            continue
        _, _, (a, b), _ = TAREAS[clave]
        base = por_var["base"]
        tabla: Dict[str, Any] = {}
        for var, lins in por_var.items():
            comunes = sorted(set(lins) & set(base))
            vals = [media_linaje(lins[i], clave) for i in comunes]
            refs = [media_linaje(base[i], clave) for i in comunes]
            m, li, ls = ic95_t(vals)
            fila: Dict[str, Any] = {"n_linajes": len(comunes), "media": m, "ic95": [li, ls]}
            if var != "base":
                d, dli, dls = ic95_emparejado(vals, refs)
                fila["dif"] = [d, dli, dls]
            tramo = [v for i in comunes for v in _ventana(lins[i], a, b)]
            ultimas = [lins[i][-1] for i in comunes]
            agentes = sorted({c for i in comunes for v in lins[i] for c in v["agentes"]})
            fila["agentes"] = agentes
            fila["d_final"] = {c: _media([v["d"].get(c, 0.0) for v in ultimas]) for c in agentes}
            fila["n_final"] = {c: _media([v["n"].get(c, 0.0) for v in ultimas]) for c in agentes}
            fila["d_ventana"] = {c: _media([v["d"].get(c, 0.0) for v in tramo]) for c in agentes}
            clases = sorted({c for v in ultimas for c in v["d"]})
            fila["temidas_final"] = {c: {"linajes": sum(1 for v in ultimas if v["d"].get(c, 0.0) > TEMIDA),
                                         "d_media": _media([v["d"].get(c, 0.0) for v in ultimas]),
                                         "d_max": max(v["d"].get(c, 0.0) for v in ultimas)} for c in clases}
            fila["n_ganado_ventana"] = {c: _media([_n_ganado(lins[i], v, c) for i in comunes for v in _ventana(lins[i], a, b)])
                                        for c in agentes}
            muertes = [v for v in tramo if v["muere"]]
            fila["muertes"] = len(muertes)
            fila["muertes_con_agente"] = sum(1 for v in muertes if v["muere_con_agente"])
            fila["vidas_ventana"] = len(tramo)
            causas: Dict[str, int] = {}
            for v in tramo:
                causas[str(v["causa"])] = causas.get(str(v["causa"]), 0) + 1
            fila["causas"] = dict(sorted(causas.items()))
            miedo: Dict[str, List[float]] = {}
            for v in tramo:
                for c, x in v["miedo"].items():
                    acc = miedo.setdefault(c, [0.0, 0.0, 0.0, 0.0])
                    for j in range(4):
                        acc[j] += float(x[j])
            fila["miedo_vs_novedad"] = {c: {"actos": x[0], "miedo_medio": x[1] / x[0], "novedad_media": x[2] / x[0],
                                            "frac_miedo_mayor": x[3] / x[0]} for c, x in sorted(miedo.items()) if x[0] > 0}
            fila["latidos_cortados"] = sum(int(v["latidos_cortados"]) for i in comunes for v in lins[i])
            tabla[var] = fila
        res[clave] = tabla
    rm, pr = res.get("room_monster", {}), res.get("pradera", {})
    veredicto = "incompleto"
    if all(v in rm for v in VARIANTES) and all(v in pr for v in VARIANTES):
        sube = [v for v in VARIANTES[1:] if rm[v]["dif"][1] > 0 and pr[v]["dif"][0] >= -100.0]
        if sube:
            veredicto = "se confirma (" + ", ".join(sube) + ")"
        elif all(rm[v]["dif"][0] <= 3.0 for v in VARIANTES[1:]):
            veredicto = "se descarta"
        else:
            veredicto = "no concluye"
    res["veredicto"] = veredicto
    return res


def _media(xs: Sequence[float]) -> float:
    return float(sum(xs) / len(xs)) if xs else 0.0


def _n_ganado(vidas: List[Dict[str, Any]], v: Dict[str, Any], c: str) -> float:
    """Contactos (o encuentros) con ``c`` ganados en la vida ``v``: su ``n`` final menos el de la vida anterior."""
    g = int(v["vida"])
    antes = vidas[g - 2]["n"].get(c, 0.0) if g > 1 else 0.0
    return float(v["n"].get(c, 0.0)) - float(antes)


def clasificar_pradera(filas: List[Dict[str, Any]]) -> Dict[int, float]:
    """Media de las vidas 31-50 de cada linaje de la pradera de ``base``."""
    lins = linajes_por_variante(filas, "pradera").get("base", {})
    return {i: media_linaje(v, "pradera") for i, v in sorted(lins.items())}


def elegir_trasplante(medias: Dict[int, float]) -> Tuple[List[int], List[int]]:
    """Regla fijada antes de medir: los ``N_TRASPLANTE`` hundidos y sanos de índice más bajo (no los extremos)."""
    hundidos = [i for i, m in sorted(medias.items()) if m < UMBRAL_HUNDIDO][:N_TRASPLANTE]
    sanos = [i for i, m in sorted(medias.items()) if m >= UMBRAL_HUNDIDO][:N_TRASPLANTE]
    return hundidos, sanos


def resumen_b(filas: List[Dict[str, Any]]) -> Dict[str, Any]:
    medias = clasificar_pradera(filas)
    lins = linajes_por_variante(filas, "pradera").get("base", {})
    grupos = {"hundidos": [i for i, m in medias.items() if m < UMBRAL_HUNDIDO],
              "sanos": [i for i, m in medias.items() if m >= UMBRAL_HUNDIDO]}
    b1: Dict[str, Any] = {}
    for g, ids in grupos.items():
        bloques = []
        for a in range(1, 51, 10):
            vs = [v for i in ids for v in _ventana(lins[i], a, a + 9)]
            por_lin = [_media([float(v["pasos"]) for v in _ventana(lins[i], a, a + 9)]) for i in ids]
            m, li, ls = ic95_t(por_lin) if len(por_lin) > 1 else (_media(por_lin), float("nan"), float("nan"))
            bloques.append({"vidas": f"{a}-{a + 9}", "media": m, "ic95": [li, ls],
                            "beben": _media([1.0 if v["tragos"] > 0 else 0.0 for v in vs]),
                            "tope": _media([1.0 if v["tope"] else 0.0 for v in vs])})
        b1[g] = {"linajes": ids, "bloques": bloques}
    b2: Dict[str, Any] = {}
    for r in filas:
        if r["parte"] != "B2":
            continue
        con = _media([float(v["pasos"]) for v in r["con"]])
        sin = _media([float(v["pasos"]) for v in r["sin"]])
        b2[str(r["linaje"])] = {"grupo": r["grupo"], "media_31_50": medias.get(int(r["linaje"])), "con": con, "sin": sin,
                                "beben_con": _media([1.0 if v["tragos"] > 0 else 0.0 for v in r["con"]]),
                                "beben_sin": _media([1.0 if v["tragos"] > 0 else 0.0 for v in r["sin"]])}
    por_grupo: Dict[str, Any] = {}
    for g in ("hundidos", "sanos"):
        xs = [v for v in b2.values() if v["grupo"] == g]
        if len(xs) > 1:
            vcon = [float(v["con"]) for v in xs]
            vsin = [float(v["sin"]) for v in xs]
            por_grupo[g] = {"n": len(xs), "con": ic95_t(vcon), "sin": ic95_t(vsin),
                            "sin_menos_con": ic95_emparejado(vsin, vcon)}
    return {"medias_31_50": medias, "grupos": grupos, "b1": b1, "b2": b2, "b2_por_grupo": por_grupo}


def _suma(dicts: Sequence[Dict[str, Any]], *claves: str) -> float:
    total = 0.0
    for d in dicts:
        x: Any = d
        for c in claves:
            x = (x or {}).get(c, 0) if isinstance(x, dict) else 0
        total += float(x or 0)
    return total


def remedios(vidas: Sequence[Dict[str, Any]], necesidades: Dict[str, str]) -> Dict[str, str]:
    """Necesidad -> el acto con más subida total de su constante en el latido siguiente (``necesidades``: nombre ->
    constante)."""
    total: Dict[str, Dict[str, float]] = {}
    for v in vidas:
        for acto, sube in v.get("alivio", {}).items():
            for k, x in sube.items():
                total.setdefault(k, {})
                total[k][acto] = total[k].get(acto, 0.0) + float(x)
    return {n: max(total[k].items(), key=lambda kv: kv[1])[0] for n, k in necesidades.items() if total.get(k)}


def resumen_secciones(filas: List[Dict[str, Any]], dir_legados: Path, necesidades: Dict[str, str],
                      b2: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
    """Encargo 72, segundo paso: medias por condición y grupo, remedios y recuentos con cada necesidad que aprieta."""
    res: Dict[str, Any] = {"condiciones": {}, "recuentos": {}}
    por_grupo: Dict[str, List[Dict[str, Any]]] = {}
    for r in filas:
        if r["parte"] == "S":
            por_grupo.setdefault(r["grupo"], []).append(r)
    todas = [v for r in filas if r["parte"] == "S" for c in ("todo", "sin") for v in r["condiciones"].get(c, [])]
    rem = remedios(todas, necesidades)
    res["remedios"] = rem
    for g, rs in sorted(por_grupo.items()):
        rs.sort(key=lambda r: int(r["linaje"]))
        conds = list(rs[0]["condiciones"])
        tabla: Dict[str, Any] = {}
        for c in conds:
            n = len(rs[0]["condiciones"][c])
            ref = [_media([float(v["pasos"]) for v in r["condiciones"]["todo"][:n]]) for r in rs] if "todo" in conds else []
            vals = [_media([float(v["pasos"]) for v in r["condiciones"][c]]) for r in rs]
            fila: Dict[str, Any] = {"hijos": n, "media": ic95_t(vals), "por_linaje": dict(zip([r["linaje"] for r in rs], vals, strict=True))}
            if ref and c != "todo":
                fila["menos_todo"] = ic95_emparejado(vals, ref)
            if "sin" in conds and c != "sin" and n == len(rs[0]["condiciones"]["sin"]):
                fila["menos_sin"] = ic95_emparejado(vals, [_media([float(v["pasos"]) for v in r["condiciones"]["sin"]]) for r in rs])
            fila["beben"] = _media([1.0 if v.get("tragos", 0) > 0 else 0.0 for r in rs for v in r["condiciones"][c]])
            tabla[c] = fila
        res["condiciones"][g] = tabla
        rec: Dict[str, Any] = {}
        for nec, acto in rem.items():
            clase = acto.split(":", 1)[1] if ":" in acto else ""
            ir = f"ir:{clase}" if clase else ""
            por_lin = []
            for r in rs:
                leg = json.loads((dir_legados / f"pradera_base_L{int(r['linaje']):02d}_v{VIDA_LEGADO}.json").read_text(encoding="utf-8"))
                w = leg.get(SECCION_PESOS) or {}
                rasgos = ["sesgo", f"siento:{nec}"] + ([f"junto:{clase}"] if clase else [])
                peso = sum(float(w.get(f"{acto}|{x}", 0.0)) for x in rasgos)
                fila = {"linaje": r["linaje"], "peso": peso, "miedo": float((leg.get("peligro") or {}).get(clase, 0.0))}
                for c in ("todo", "sin"):
                    vs = r["condiciones"].get(c, [])
                    fila[f"{c}_prueba"] = [_suma(vs, "elegido", nec, acto), _suma(vs, "ofrecido", nec, acto)]
                    fila[f"{c}_va"] = [_suma(vs, "elegido", nec, ir), _suma(vs, "ofrecido", nec, ir)] if ir else [0.0, 0.0]
                por_lin.append(fila)
            agg: Dict[str, Any] = {"acto": acto, "peso_medio": _media([f["peso"] for f in por_lin]),
                                   "peso_le_0": sum(1 for f in por_lin if f["peso"] <= 0.0),
                                   "miedo_gt_0": sum(1 for f in por_lin if f["miedo"] > 0.0), "linajes": por_lin}
            for k in ("todo_prueba", "todo_va", "sin_prueba", "sin_va"):
                el, of = sum(f[k][0] for f in por_lin), sum(f[k][1] for f in por_lin)
                agg[k] = [el, of, el / of if of else float("nan")]
            rec[nec] = agg
        res["recuentos"][g] = rec
    if b2:
        iguales, total = 0, 0
        idx = {(r["grupo"], int(r["linaje"])): r for r in filas if r["parte"] == "S"}
        for r in b2:
            s_ = idx.get((r["grupo"], int(r["linaje"])))
            if s_ is None:
                continue
            for c, cb in (("todo", "con"), ("sin", "sin")):
                a = [v["pasos"] for v in s_["condiciones"].get(c, [])]
                b = [v["pasos"] for v in r[cb]]
                total += 1
                iguales += int(a == b)
        res["repite_b2"] = f"{iguales} de {total}"
    return res


# ---------------------------------------------------------------------------------------------------------------------
# Línea de órdenes
# ---------------------------------------------------------------------------------------------------------------------
def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("orden", choices=("a", "b2", "secciones", "resumen", "resumen_s"))
    p.add_argument("--b2", default="", help="resumen_s: trasplante.jsonl de B2, para comprobar que se repite")
    p.add_argument("--lista", default="", help="secciones: linajes, p. ej. 1,3,4")
    p.add_argument("--grupo", default="", help="secciones: etiqueta del grupo")
    p.add_argument("--condiciones", default="todo,sin,pesos,peligro")
    p.add_argument("--hijos", type=int, default=HIJOS_TRASPLANTE)
    p.add_argument("--legados", default="", help="secciones: carpeta con los legados de la vida 30")
    p.add_argument("--salida", required=True, help="carpeta de datos (fuera del repositorio mientras se mide)")
    p.add_argument("--procesos", type=int, default=1)
    p.add_argument("--semilla", type=int, default=SEMILLA_ENCARGO)
    p.add_argument("--linajes", type=int, default=N_LINAJES)
    p.add_argument("--tareas", default=",".join(TAREAS))
    p.add_argument("--variantes", default=",".join(VARIANTES))
    p.add_argument("--entrada", action="append", default=[], help="resumen: otros resultados.jsonl que se juntan")
    p.add_argument("--vidas", type=int, default=0, help="solo para pilotos: menos vidas por linaje")
    a = p.parse_args(argv)
    salida = Path(a.salida)
    salida.mkdir(parents=True, exist_ok=True)
    datos = salida / "resultados.jsonl"
    bitacora = salida / "bitacora.log"

    def registrar(msg: str) -> None:
        linea = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}"
        print(linea, flush=True)
        with bitacora.open("a", encoding="utf-8") as f:
            f.write(linea + "\n")

    if a.orden == "a":
        tareas = [t for t in a.tareas.split(",") if t]
        variantes = [v for v in a.variantes.split(",") if v]
        trabajos: List[Tuple[Any, ...]] = [
            ("A", clave, var, idx, a.semilla, str(salida / "legados") if (clave, var) == ("pradera", "base") else None,
             a.vidas or None)
            for clave in tareas for var in variantes for idx in range(1, a.linajes + 1)]
        registrar(f"parte A: {tareas} × {variantes} × {a.linajes} linajes, semilla {a.semilla}, procesos {a.procesos}")
        _correr(trabajos, datos, a.procesos, registrar)
    elif a.orden == "b2":
        medias = clasificar_pradera(leer_jsonl(datos))
        if len(medias) < a.linajes:
            registrar(f"faltan linajes de la pradera base ({len(medias)} de {a.linajes})")
            return 2
        hundidos, sanos = elegir_trasplante(medias)
        registrar(f"trasplante: hundidos {hundidos}, sanos {sanos}")
        trabajos = []
        for grupo, ids in (("hundidos", hundidos), ("sanos", sanos)):
            for idx in ids:
                ruta = salida / "legados" / f"pradera_base_L{idx:02d}_v{VIDA_LEGADO}.json"
                trabajos.append(("B2", idx, grupo, json.loads(ruta.read_text(encoding="utf-8")), a.semilla))
        _correr(trabajos, datos, a.procesos, registrar)
    elif a.orden == "secciones":
        conds = [c for c in a.condiciones.split(",") if c]
        ids = [int(x) for x in a.lista.split(",") if x]
        registrar(f"secciones: grupo {a.grupo}, linajes {ids}, condiciones {conds}, {a.hijos} hijos, semilla {a.semilla}")
        trabajos = []
        for idx in ids:
            ruta = Path(a.legados) / f"pradera_base_L{idx:02d}_v{VIDA_LEGADO}.json"
            trabajos.append(("S", idx, a.grupo, json.loads(ruta.read_text(encoding="utf-8")), conds, a.semilla, a.hijos))
        _correr(trabajos, datos, a.procesos, registrar)
    elif a.orden == "resumen_s":
        from ida.mundos.pradera import MundoPradera   # solo para leer los nombres de las necesidades y sus constantes

        necesidades = {n.nombre: n.constantes[0] for n in MundoPradera(manual=False).perfil.necesidades if n.constantes}
        filas = leer_jsonl(datos) + [r for extra in a.entrada for r in leer_jsonl(Path(extra))]
        res = resumen_secciones(filas, Path(a.legados), necesidades, leer_jsonl(Path(a.b2)) if a.b2 else None)
        (salida / "resumen_secciones.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str),
                                                      encoding="utf-8")
    else:
        filas = leer_jsonl(datos) + [r for extra in a.entrada for r in leer_jsonl(Path(extra))]
        res = {"A": resumen_a(filas), "B": resumen_b(filas) if linajes_por_variante(filas, "pradera").get("base") else {}}
        (salida / "resumen.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
        print(json.dumps(res, ensure_ascii=False, indent=1, default=str)[:20000])
    return 0


if __name__ == "__main__":
    sys.exit(main())
