"""Encargo 79: explorar por lo que falta por ver. Solo diagnóstico desde guion: no cambia ``ida/`` ni ``herramientas/arnes/``.

**Parte A** (``parte-a``): rehace, latido a latido, las vidas 1–10 de 5 linajes del examen del 25/12 (MazeWalk-9x9 y
Corridor-R3; IdA nueva y anterior) con el mismo código que las midió (``examen.medir._ejecutar_vida_ida``), comprueba que
cada vida sale idéntica a los datos del examen y mide:

1. el largo de cada tramo de exploración (nueva: actos «recorrer» seguidos; anterior: decisiones seguidas de la estrategia
   Explorar), en actos y en pasos, y las casillas nuevas vistas por cada 10 pasos;
2. los pasos hasta ver la escalera de salida (clase ``escalera``) y, en las vidas con éxito, desde que la ve hasta que llega;
3. en la nueva, cuando deja de recorrer sin haber llegado a la frontera (la casilla a la que llega el último paso de
   «recorrer» no era de la frontera de antes del paso) y aún queda frontera: a qué acto cambia y con qué diferencia de valor
   (suma de S1, S2 y S3 del acto elegido menos la de «recorrer», en el mismo latido).

La frontera es la del Repertorio: casillas libres no pisadas, sin agente, que lindan con alguna casilla nunca vista,
alcanzables por lo libre. Se calcula sin gastar azar.

**Parte B** (``parte-b``): variantes aplicadas en memoria, que se retiran al acabar (``variante``):

- **R**: la IdA congelada, sin cambios.
- **I** (curiosidad por información): la novedad de «recorrer» vale ``CURIOSIDAD × apertura`` si hay una frontera alcanzable
  (el destino de recorrer linda con algo nunca visto) y 0 si no; no se cuenta por veces, no se reduce con el cansancio ni se
  hereda. Los demás actos, igual que hoy (el descuento por cansancio, ``CANSANCIO × cuenta``, sigue para todos).
- **C** (compromiso): cuando el Tribunal elige «recorrer», se fija la frontera más cercana de ese latido y, en los
  latidos siguientes, el acto «recorrer» va hacia ella por el camino más corto, sin pasos al azar, y el Tribunal lo elige
  sin sortear, hasta llegar. Se interrumpe si la meta deja de lindar con algo no visto, si no hay camino, si aparece a la
  vista una clase que no estaba en el latido anterior, si baja la vitalidad o si empieza a apretar una necesidad que no
  apretaba. El valor se aprende paso a paso, como hoy (``ValorActos`` no cambia: aprende de cada paso con todos los actos
  ofrecidos, y W corta la traza si «recorrer» no era el de mayor Q).
- **IC**: las dos.
- **V**: la IdA anterior (``nucleo="actual"``, ``contrato=2``, sin manual, con herencia).

Las vidas se corren con el código del arnés (``herramientas.arnes.medicion._ejecutar_vida_real``): azar de vida
``Azar(semilla).derivar(10000 · linaje + vida)``, linajes 1..n, plazo lógico 40, herencia salvo en las ablaciones.

**Análisis** (``analizar``): por tarea y variante, media por linaje de las vidas que cuentan; diferencias con R
emparejadas por linaje con IC 95 % t (``herramientas.arnes.estadistica.ic95_emparejado``).

Rasgo del arquetipo que lo modula: la apertura (la novedad de I es ``CURIOSIDAD × apertura``); el compromiso, ninguno.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import math
import os
import sys
import time
from collections import Counter, deque
from pathlib import Path
from typing import Any, Deque, Dict, Iterator, List, Optional, Sequence, Set, Tuple

RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

Pos = Tuple[int, int]
DIRECCIONES: Tuple[Pos, ...] = ((0, -1), (0, 1), (-1, 0), (1, 0))
VARIANTES = ("R", "I", "C", "IC", "V")
CLAVE_FRONTERA = "e79_frontera"          # en la carga del Repertorio: si hay frontera alcanzable (I)
CLAVE_COMPROMISO = "e79_comprometido"    # en la carga del Repertorio: si «recorrer» sigue un compromiso (C)
SALIDA_MINIHACK = "escalera"             # la escalera de bajada: la salida en MiniHack
TEMPERATURA = 0.03                       # la del Tribunal v2 (para la probabilidad de recorrer en la parte A)

# Contadores de la variante C en la vida en curso (un proceso mide un linaje cada vez).
CONTADOR: Dict[str, int] = {"forzados": 0, "compromisos": 0}


# --- la frontera, sin gastar azar ------------------------------------------------------------------------------------
def _par(v: Any) -> Optional[Pos]:
    return (int(v[0]), int(v[1])) if isinstance(v, (list, tuple)) and len(v) == 2 else None


def _aqui(ctx: Any) -> Optional[Pos]:
    from ida.cuerpos.cuadricula.geometria import pos_de

    yo = ctx.onda.ev("Propiocepcion").get("yo")
    return pos_de(yo.carga.get("ubicacion")) if yo is not None else None


def frontera(rep: Any, aqui: Pos) -> Tuple[Set[Pos], Set[Pos], Set[Pos]]:
    """(frontera, libres, agentes) con lo que el Repertorio recuerda: la frontera son las casillas libres no pisadas, sin
    agente ni peligro conocido, que lindan con alguna nunca vista (``Repertorio.por_recorrer`` sin su alternativa)."""
    libres = rep._libres(aqui) - rep.malas
    agentes = {p for p, (_, g) in rep.cosas.items() if g}
    nuevas = {p for p in libres if p not in rep.pisado and p not in agentes}
    borde = {p for p in nuevas if any((p[0] + d[0], p[1] + d[1]) not in rep.mapa for d in DIRECCIONES)}
    return borde, libres, agentes


def camino(aqui: Pos, metas: Set[Pos], libres: Set[Pos], bloqueo: Set[Pos]) -> Optional[Tuple[Pos, Pos]]:
    """(meta, primer paso) del camino más corto por lo libre hasta la meta más cercana, en orden fijo; None si no hay."""
    previa: Dict[Pos, Optional[Pos]] = {aqui: None}
    cola: Deque[Pos] = deque([aqui])
    while cola:
        p = cola.popleft()
        if p in metas and p != aqui:
            meta = p
            while previa[p] != aqui:
                p = previa[p]   # type: ignore[assignment]
            return meta, p
        for d in DIRECCIONES:
            n = (p[0] + d[0], p[1] + d[1])
            if n in previa or (n not in metas and (n not in libres or n in bloqueo)):
                continue
            previa[n] = p
            cola.append(n)
    return None


def _rodean(rep: Any, ctx: Any) -> Set[Pos]:
    dano = rep._danos(ctx)
    return {(p[0] + i, p[1] + j) for p, (k, g) in rep.cosas.items() if g and dano.get(k, 0.0) > 0.0
            for i in (-1, 0, 1) for j in (-1, 0, 1)}


def _hacia(aqui: Pos, metas: Set[Pos], libres: Set[Pos], agentes: Set[Pos], rodean: Set[Pos]) -> Optional[Tuple[Pos, Pos]]:
    """Como ``Repertorio._camino``: primero evitando lo contiguo a un agente que ha hecho daño, si no, solo a los agentes."""
    r = camino(aqui, metas, libres, agentes | rodean) if rodean else None
    return r or camino(aqui, metas, libres, agentes)


def distancia(aqui: Pos, metas: Set[Pos], libres: Set[Pos], bloqueo: Set[Pos]) -> Optional[int]:
    """Pasos del camino más corto por lo libre hasta la meta más cercana; None si no hay."""
    vistos = {aqui}
    cola: Deque[Tuple[Pos, int]] = deque([(aqui, 0)])
    while cola:
        p, d = cola.popleft()
        if p in metas and p != aqui:
            return d
        for e in DIRECCIONES:
            n = (p[0] + e[0], p[1] + e[1])
            if n in vistos or (n not in metas and (n not in libres or n in bloqueo)):
                continue
            vistos.add(n)
            cola.append((n, d + 1))
    return None


class Retornos:
    """Añadido al encargo 79: los actos «ir:<clase>» hacia algo que ya alcanzó en esta vida (estuvo contiguo o encima en
    un latido anterior) y que no le sirvió de nada (en ninguno de los latidos en que lo tuvo contiguo o encima bajó el
    impulso ni cambió lo que lleva), y cuánto avance deshacen: las casillas que se mueve con ellos y cuánto crece la
    distancia por lo libre a la frontera más cercana (de antes a después del acto). Solo el núcleo v2 tiene actos «ir:».
    No gasta azar."""

    def __init__(self) -> None:
        self.alcanzadas: Set[str] = set()
        self.servidas: Set[str] = set()
        self.previo: Optional[Dict[str, Any]] = None
        self.actos = 0
        self.ir = 0
        self.inutiles = 0
        self.casillas = 0
        self.lejos_frontera = 0

    def latido(self, o: Any, onda: Any, aqui: Optional[Pos]) -> None:
        from ida.core.memoria.valor_actos import impulso

        pieza = onda.ev("Repertorio").get("repertorio")
        acto = onda.notas.get("elegido")
        if pieza is None or aqui is None:
            self.previo = None
            return
        rasgos = list(pieza.carga.get("rasgos") or [])
        cerca = {r.split(":", 1)[1] for r in rasgos if r.startswith(("junto:", "bajo:"))}
        llevo = tuple(sorted(r for r in rasgos if r.startswith("llevo:")))
        valores = {n: float(p.carga.get("valor", 0.0)) for n, p in onda.ev("Interocepcion").items()}
        imp = impulso(o.perfil, valores)
        rep = next((c for c in o.componentes_cuerpo if type(c).__name__ == "Repertorio"), None)
        prev = self.previo
        if prev is not None:
            if prev["imp"] - imp > 1e-9 or prev["llevo"] != llevo:
                self.servidas |= prev["cerca"]
            if prev["inutil"]:
                self.casillas += abs(aqui[0] - prev["aqui"][0]) + abs(aqui[1] - prev["aqui"][1])
                d = self._dfrontera(rep, aqui)
                if d is not None and prev["d"] is not None and d > prev["d"]:
                    self.lejos_frontera += d - prev["d"]
        inutil = False
        if acto:
            self.actos += 1
            if str(acto).startswith("ir:"):
                self.ir += 1
                clase = str(acto).split(":", 1)[1]
                inutil = clase in self.alcanzadas and clase not in self.servidas
                self.inutiles += int(inutil)
        self.previo = {"imp": imp, "llevo": llevo, "cerca": cerca, "inutil": inutil, "aqui": aqui,
                       "d": self._dfrontera(rep, aqui) if inutil else None}
        self.alcanzadas |= cerca

    @staticmethod
    def _dfrontera(rep: Any, aqui: Pos) -> Optional[int]:
        if rep is None:
            return None
        borde, libres, agentes = frontera(rep, aqui)
        return distancia(aqui, borde, libres, agentes) if borde else None

    def resumen(self) -> Dict[str, int]:
        return {"r_actos": self.actos, "r_ir": self.ir, "r_inutiles": self.inutiles, "r_casillas": self.casillas,
                "r_lejos_frontera": self.lejos_frontera}


# --- las variantes, en memoria ----------------------------------------------------------------------------------------
def _pieza_repertorio(ctx: Any) -> Any:
    return ctx.onda.ev("Repertorio").get("repertorio")


def _vitalidad(ctx: Any) -> Optional[float]:
    p = ctx.onda.ev("Interocepcion").get("vitalidad")
    return float(p.carga.get("valor", 0.0)) if p is not None else None


def _clases_a_la_vista(ctx: Any) -> Set[str]:
    return {str(e.clase) for e in ctx.onda.ev("Exterocepcion").values()
            if e.clase and e.rasgo("lugar") < 0.5 and _par((e.carga.get("datos") or {}).get("pos")) is not None}


def _repertorio_variante(orig: Any, con_i: bool, con_c: bool) -> Any:
    from ida.cuerpos.cuadricula.core.sentir.repertorio import Repertorio

    def reactiva(self: Any, ctx: Any) -> None:
        orig(self, ctx)
        pieza = _pieza_repertorio(ctx)
        aqui = _aqui(ctx)
        if pieza is None or aqui is None:
            return
        borde, libres, agentes = frontera(self, aqui)
        rodean = _rodean(self, ctx)
        cercana = _hacia(aqui, borde, libres, agentes, rodean) if borde else None
        if con_i:
            pieza.carga[CLAVE_FRONTERA] = cercana is not None
        if not con_c:
            return
        # Estado del latido: lo que se ve, la vitalidad y lo que aprieta (para las interrupciones)
        ahora = {"clases": _clases_a_la_vista(ctx), "vitalidad": _vitalidad(ctx), "aprietan": set(Repertorio._aprietan(ctx))}
        previo = getattr(self, "_e79_previo", None)
        acc = ctx.onda.ei("Accion").get("Accion")
        acto_previo = (acc.carga.get("origen") or {}).get("acto") if acc is not None else None
        meta: Optional[Pos] = getattr(self, "_e79_meta", None)
        if meta is None and acto_previo == "recorrer" and getattr(self, "_e79_ofrecida", None) is not None:
            meta = self._e79_ofrecida          # el Tribunal eligió recorrer: se fija la frontera de ese latido
            CONTADOR["compromisos"] += 1
        paso: Optional[Pos] = None
        if meta is not None:
            motivo = ("otro_acto" if acto_previo != "recorrer" else "llega" if aqui == meta
                      else "sin_frontera" if meta not in borde else "inicio" if previo is None
                      else "clase" if ahora["clases"] - previo["clases"]
                      else "dano" if (ahora["vitalidad"] is not None and previo["vitalidad"] is not None
                                      and ahora["vitalidad"] < previo["vitalidad"] - 1e-9)
                      else "aprieta" if ahora["aprietan"] - previo["aprietan"] else "")
            if not motivo:
                r = _hacia(aqui, {meta}, libres, agentes, rodean)
                paso = r[1] if r is not None else None
                motivo = "" if paso is not None else "sin_camino"
            if motivo:
                CONTADOR[f"fin_{motivo}"] = CONTADOR.get(f"fin_{motivo}", 0) + 1
                meta = None
        self._e79_meta = meta
        self._e79_previo = ahora
        self._e79_ofrecida = meta if meta is not None else (cercana[0] if cercana is not None else None)
        pieza.carga[CLAVE_COMPROMISO] = meta is not None
        if meta is not None and paso is not None:
            for a in pieza.carga["actos"]:
                if a["clave"] == "recorrer":
                    a["objetivo"] = f"celda_{paso[0]}_{paso[1]}"
                    cosa = self.cosas.get(paso)
                    a["hacia"] = [cosa[0], cosa[1]] if cosa is not None else None
    return reactiva


def _novedad_i(orig: Any) -> Any:
    def novedad(self: Any, ctx: Any, sec: Any, acto: str, contexto: List[str]) -> float:
        if acto != "recorrer":
            return float(orig(self, ctx, sec, acto, contexto))
        pieza = _pieza_repertorio(ctx)
        hay = bool(pieza.carga.get(CLAVE_FRONTERA)) if pieza is not None else False
        return self.CURIOSIDAD * float(ctx.arquetipo.apertura) if hay else 0.0
    return novedad


def _tribunal_c(orig: Any) -> Any:
    from ida.core.actuar.tribunal_v2 import SISTEMAS

    def reactiva(self: Any, ctx: Any) -> None:
        rep = _pieza_repertorio(ctx)
        if rep is None or ctx.soma.dormido or not rep.carga.get(CLAVE_COMPROMISO):
            orig(self, ctx)
            return
        a = next((x for x in rep.carga["actos"] if x["clave"] == "recorrer"), None)
        if a is None:
            orig(self, ctx)
            return
        piezas = ctx.onda.ev("ValorActo")
        valoraciones = {x["clave"]: [float(((piezas.get(f"valor_acto:{s}").carga.get("valores") or {}).get(x["clave"], 0.0))
                                           if piezas.get(f"valor_acto:{s}") is not None else 0.0) for s in SISTEMAS]
                        for x in rep.carga["actos"]}
        ctx.onda.notas["valoraciones"] = {k: [round(v, 4) for v in fila] for k, fila in valoraciones.items()}
        ctx.onda.notas["elegido"] = a["clave"]
        CONTADOR["forzados"] += 1
        self._decidir(ctx, a["verbo"], a["objetivo"], a.get("clase", ""), a["clave"], dict(a.get("datos") or {}),
                      {"acto": a["clave"]}, sum(valoraciones[a["clave"]]))
    return reactiva


@contextlib.contextmanager
def variante(nombre: str) -> Iterator[None]:
    """Aplica la variante en memoria (clases del Repertorio, de S2 y del Tribunal v2) y la retira al salir."""
    if nombre not in VARIANTES:
        raise ValueError(f"Variante desconocida: {nombre!r} (valen {VARIANTES})")
    from ida.core.actuar.tribunal_v2 import TribunalV2
    from ida.cuerpos.cuadricula.core.sentir.repertorio import Repertorio
    from ida.s2.reaccionar.valor_llevado import ValorLlevado

    con_i, con_c = "I" in nombre, "C" in nombre
    originales = (Repertorio.reactiva, ValorLlevado.novedad, TribunalV2.reactiva)
    try:
        if con_i or con_c:
            Repertorio.reactiva = _repertorio_variante(originales[0], con_i, con_c)   # type: ignore[method-assign]
        if con_i:
            ValorLlevado.novedad = _novedad_i(originales[1])   # type: ignore[method-assign]
        if con_c:
            TribunalV2.reactiva = _tribunal_c(originales[2])   # type: ignore[method-assign]
        yield
    finally:
        Repertorio.reactiva, ValorLlevado.novedad, TribunalV2.reactiva = originales   # type: ignore[method-assign]


# --- E/S --------------------------------------------------------------------------------------------------------------
def escribir_json(ruta: Path, datos: Any) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    tmp = ruta.with_name(f"{ruta.name}.tmp.{os.getpid()}")
    tmp.write_text(json.dumps(datos, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    os.replace(tmp, ruta)


def leer_json(ruta: Path) -> Any:
    return json.loads(ruta.read_text(encoding="utf-8"))


def seguro(texto: str) -> str:
    return "".join(ch if ch.isalnum() or ch in "-_." else "_" for ch in texto)


# --- parte B: medir ---------------------------------------------------------------------------------------------------
def medir_linaje(tarea: str, var: str, base: int, linaje: int, vidas: int, plazo: float = 40.0) -> Dict[str, Any]:
    """Un linaje del arnés con la variante aplicada: por vida, éxito, pasos, causa, latidos cortados (y en C, cuántas
    decisiones siguieron un compromiso)."""
    from herramientas.arnes.medicion import CONTRATO_ARNES, _ejecutar_vida_real, crear_mundo, preparar_perfil
    from ida.nucleo.azar import Azar

    nucleo = "actual" if var == "V" else "v2"
    azar_base = Azar(base)
    legado: Dict[str, Any] = {}
    filas: List[Dict[str, Any]] = []
    t0 = time.perf_counter()
    mundo = crear_mundo(tarea, contrato=CONTRATO_ARNES)
    try:
        mundo.perfil = preparar_perfil(mundo.perfil, nucleo=nucleo, ablaciones=())
        with variante(var):
            for g in range(1, vidas + 1):
                CONTADOR.clear()
                CONTADOR.update(forzados=0, compromisos=0)
                ret = Retornos()
                with _trazar(None, mundo, nucleo == "v2", ret):
                    res, legado = _ejecutar_vida_real(mundo, azar_base.derivar(10000 * linaje + g), legado, True, plazo)
                fila = {"vida": g, "exito": bool(res["exito"]), "pasos": int(res["pasos"]), "causa_fin": str(res["causa_fin"]),
                        "latidos_cortados": int(res["latidos_cortados"])}
                if nucleo == "v2":
                    fila.update(ret.resumen())
                if "C" in var:
                    fila.update(dict(CONTADOR))
                filas.append(fila)
    finally:
        mundo.cerrar()
    return {"tarea": tarea, "variante": var, "base": base, "linaje": linaje, "n_vidas": vidas, "plazo_logico": plazo,
            "latidos_cortados": sum(f["latidos_cortados"] for f in filas), "segundos": round(time.perf_counter() - t0, 1),
            "vidas": filas}


def parte_b(tareas: Sequence[str], variantes: Sequence[str], base: int, linajes: Sequence[int], vidas_por: Dict[str, int],
            salida: Path) -> int:
    """Mide todas las combinaciones, en orden; salta los linajes ya completos (reanudable)."""
    cortados = 0
    for tarea in tareas:
        n_vidas = vidas_por.get(tarea, vidas_por.get("*", 100))
        for var in variantes:
            for li in linajes:
                ruta = salida / f"s{base}" / seguro(tarea) / var / f"linaje_{li:02d}.json"
                if ruta.exists() and int(leer_json(ruta).get("n_vidas", -1)) == n_vidas:
                    continue
                r = medir_linaje(tarea, var, base, li, n_vidas)
                escribir_json(ruta, r)
                cortados += int(r["latidos_cortados"])
                exito = sum(1 for f in r["vidas"] if f["exito"])
                print(f"{time.strftime('%H:%M:%S')} {tarea} {var} s{base} l{li:02d} exito={exito}/{n_vidas} "
                      f"cortados={r['latidos_cortados']} {r['segundos']}s", flush=True)
    print(f"FIN parte B: latidos cortados en el lote = {cortados}", flush=True)
    return 0 if cortados == 0 else 1


# --- análisis de la parte B -------------------------------------------------------------------------------------------
def _media(xs: Sequence[float]) -> float:
    return float(sum(xs) / len(xs)) if xs else float("nan")


def resumen_linaje(datos: Dict[str, Any], ventanas: Sequence[Tuple[int, int]], pradera: bool) -> Dict[str, float]:
    """Por linaje: éxito (%) y pasos medios en las vidas que cuentan (todas las ventanas juntas) y en cada ventana."""
    vidas = {int(f["vida"]): f for f in datos["vidas"]}

    def sel(a: int, b: int) -> List[Dict[str, Any]]:
        return [vidas[g] for g in range(a, b + 1) if g in vidas]

    salida: Dict[str, float] = {}
    todas = [f for a, b in ventanas for f in sel(a, b)]
    salida["exito"] = _media([100.0 if f["exito"] else 0.0 for f in todas])
    salida["pasos"] = _media([float(f["pasos"]) for f in todas])
    for a, b in ventanas:
        fs = sel(a, b)
        salida[f"exito_{a}-{b}"] = _media([100.0 if f["exito"] else 0.0 for f in fs])
        salida[f"pasos_{a}-{b}"] = _media([float(f["pasos"]) for f in fs])
    if pradera:
        salida["exito"] = salida["pasos"]   # en la pradera la métrica son los pasos vividos
    if todas and "r_actos" in todas[0]:   # añadido: retornos inútiles (solo núcleo v2)
        actos = sum(int(f["r_actos"]) for f in todas)
        salida["retorno_pct"] = 100.0 * sum(int(f["r_inutiles"]) for f in todas) / actos if actos else 0.0
        salida["retorno_casillas"] = _media([float(f["r_casillas"]) for f in todas])
        salida["retorno_lejos"] = _media([float(f["r_lejos_frontera"]) for f in todas])
    return salida


def analizar(salida: Path, base: int, desarrollo: Sequence[str], guardas: Sequence[str]) -> Dict[str, Any]:
    from herramientas.arnes.estadistica import ic95_emparejado, ic95_t

    raiz = salida / f"s{base}"
    informe: Dict[str, Any] = {"base": base, "tareas": {}}
    for tarea in list(desarrollo) + list(guardas):
        pradera = tarea == "pradera"
        ventanas = [(31, 50)] if pradera else [(1, 20), (81, 100)]
        dir_t = raiz / seguro(tarea)
        if not dir_t.exists():
            continue
        por_var: Dict[str, Dict[int, Dict[str, float]]] = {}
        cortados = 0
        for var in VARIANTES:
            d = dir_t / var
            if not d.exists():
                continue
            por_var[var] = {}
            for f in sorted(d.glob("linaje_*.json")):
                datos = leer_json(f)
                cortados += int(datos["latidos_cortados"])
                por_var[var][int(datos["linaje"])] = resumen_linaje(datos, ventanas, pradera)
        bloque: Dict[str, Any] = {"latidos_cortados": cortados, "variantes": {}}
        ref = por_var.get("R", {})
        refv = por_var.get("V", {})
        for var, lin in por_var.items():
            claves = sorted(next(iter(lin.values())).keys()) if lin else []
            fila: Dict[str, Any] = {"n_linajes": len(lin)}
            for k in claves:
                vals = [lin[i][k] for i in sorted(lin)]
                m, li_, ls_ = ic95_t(vals)
                fila[k] = [round(m, 3), round(li_, 3), round(ls_, 3)]
                comunes = sorted(set(lin) & set(ref))
                if var != "R" and comunes:
                    d_, li2, ls2 = ic95_emparejado([lin[i][k] for i in comunes], [ref[i][k] for i in comunes])
                    fila[f"dif_{k}"] = [round(d_, 3), round(li2, 3), round(ls2, 3), len(comunes)]
                comunes_v = sorted(set(lin) & set(refv))
                if var not in ("R", "V") and k == "exito" and comunes_v:
                    d_, li2, ls2 = ic95_emparejado([lin[i][k] for i in comunes_v], [refv[i][k] for i in comunes_v])
                    fila["difV_exito"] = [round(d_, 3), round(li2, 3), round(ls2, 3), len(comunes_v)]
            bloque["variantes"][var] = fila
        informe["tareas"][tarea] = bloque
    informe["lectura"] = lectura(informe, desarrollo, guardas)
    return informe


def lectura(informe: Dict[str, Any], desarrollo: Sequence[str], guardas: Sequence[str]) -> Dict[str, Any]:
    """Aplica la regla fijada antes de medir (ver PREDICCIONES.md)."""
    salida: Dict[str, Any] = {}
    t = informe["tareas"]
    for var in ("I", "C", "IC"):
        mejoras: List[str] = []
        caidas: List[str] = []
        for tarea in desarrollo:
            vs = t.get(tarea, {}).get("variantes", {})
            if var not in vs or "R" not in vs:
                continue
            if vs["R"]["exito"][0] > 90.0:   # R ya pasa del 90 %: se mira en pasos (menos es mejor)
                if vs[var]["dif_pasos"][2] < 0.0:
                    mejoras.append(tarea)
            elif vs[var]["dif_exito"][1] > 0.0:
                mejoras.append(tarea)
        for tarea in guardas:
            vs = t.get(tarea, {}).get("variantes", {})
            if var not in vs or "R" not in vs:
                continue
            limite = -100.0 if tarea == "pradera" else -5.0
            if vs[var]["dif_exito"][0] < limite:
                caidas.append(tarea)
        paciencia = [x for x in ("MiniGrid-UnlockPickup-v0", "MiniGrid-KeyCorridorS4R3-v0")
                     if var in t.get(x, {}).get("variantes", {}) and t[x]["variantes"][var]["dif_exito"][0] < -5.0]
        # Añadido: no más de 5 puntos por debajo de V en ninguna de desarrollo (límite inferior del IC)
        bajo_v = [x for x in desarrollo if "difV_exito" in t.get(x, {}).get("variantes", {}).get(var, {})
                  and t[x]["variantes"][var]["difV_exito"][1] < -5.0]
        # Añadido: ¿reduce los retornos inútiles a la mitad de los de R? (media de los linajes)
        retorno = {x: [t[x]["variantes"]["R"]["retorno_pct"][0], t[x]["variantes"][var]["retorno_pct"][0]]
                   for x in list(desarrollo) + list(guardas)
                   if var in t.get(x, {}).get("variantes", {}) and "retorno_pct" in t[x]["variantes"][var]
                   and "R" in t[x]["variantes"]}
        salida[var] = {"mejora_en": mejoras, "baja_en": caidas, "paciencia_falla_en": paciencia,
                       "por_debajo_de_V_en": bajo_v,
                       "retorno_R_y_variante": retorno,
                       "retorno_a_la_mitad_en": [x for x, (r_, v_) in retorno.items() if v_ <= 0.5 * r_],
                       "vale": len(mejoras) >= 2 and not caidas and not paciencia,
                       "vale_con_V": len(mejoras) >= 2 and not caidas and not paciencia and not bajo_v}
    return salida


def informe_md(inf: Dict[str, Any]) -> str:
    lineas = [f"# Parte B, semilla {inf['base']}", ""]
    for tarea, b in inf["tareas"].items():
        lineas.append(f"## {tarea} (latidos cortados: {b['latidos_cortados']})")
        lineas.append("")
        lineas.append("| Variante | n | Métrica (cuentan) | Pasos | Δ métrica vs R [IC 95 %] | Δ pasos vs R [IC 95 %] | ventanas |")
        lineas.append("| --- | ---: | ---: | ---: | --- | --- | --- |")
        for var, f in b["variantes"].items():
            dm = f.get("dif_exito")
            dp = f.get("dif_pasos")
            vent = "; ".join(f"{k}={v[0]:.1f}" for k, v in f.items() if k.startswith("exito_"))
            if "retorno_pct" in f:
                vent += f"; retorno inútil {f['retorno_pct'][0]:.2f} % de los actos, {f['retorno_casillas'][0]:.1f} casillas/vida"
            if "difV_exito" in f:
                dv = f["difV_exito"]
                vent += f"; Δ vs V {dv[0]:+.2f} [{dv[1]:+.2f}; {dv[2]:+.2f}]"
            lineas.append(
                f"| {var} | {f['n_linajes']} | {f['exito'][0]:.2f} | {f['pasos'][0]:.1f} | "
                + (f"{dm[0]:+.2f} [{dm[1]:+.2f}; {dm[2]:+.2f}]" if dm else "—") + " | "
                + (f"{dp[0]:+.1f} [{dp[1]:+.1f}; {dp[2]:+.1f}]" if dp else "—") + f" | {vent} |")
        lineas.append("")
    lineas.append("## Lectura (regla fijada antes de medir)")
    lineas.append("")
    for var, r in inf["lectura"].items():
        lineas.append(f"- **{var}**: mejora en {r['mejora_en'] or 'ninguna'}; baja más de lo permitido en "
                      f"{r['baja_en'] or 'ninguna'}; paciencia falla en {r['paciencia_falla_en'] or 'ninguna'}; "
                      f"más de 5 puntos por debajo de V (LI) en {r['por_debajo_de_V_en'] or 'ninguna'}; "
                      f"retornos inútiles a la mitad de R en {r['retorno_a_la_mitad_en'] or 'ninguna'}; "
                      f"**{'vale' if r['vale_con_V'] else 'no vale'}**")
    return "\n".join(lineas) + "\n"


# --- parte A ----------------------------------------------------------------------------------------------------------
@contextlib.contextmanager
def _trazar(registro: Optional[List[Dict[str, Any]]], mundo: Any, v2: bool,
            retornos: Optional[Retornos] = None) -> Iterator[None]:
    """Envuelve ``Organismo.vivir`` para anotar cada latido sin gastar azar ni cambiar nada de la vida."""
    from ida.core import latido
    from ida.cuerpos.cuadricula.geometria import pos_de

    orig = latido.Organismo.vivir
    vistas: Set[Pos] = set()

    def anotar(o: Any, onda: Any) -> None:
        acc = onda.ef("Accion").get("Accion")
        yo = onda.ev("Propiocepcion").get("yo")
        aqui = pos_de(yo.carga.get("ubicacion")) if yo is not None else None
        if retornos is not None and v2:
            retornos.latido(o, onda, aqui)
        if registro is None:
            return
        casillas = ((yo.carga.get("cuerpo") or {}).get("casillas") or {}) if yo is not None else {}
        for k in casillas:
            p = _par(k)
            if p is not None:
                vistas.add(p)
        salida_vista = (any(str(v) == SALIDA_MINIHACK for v in casillas.values())
                        or any(e.clase == SALIDA_MINIHACK for e in onda.ev("Exterocepcion").values()))
        fila: Dict[str, Any] = {"pasos": int(mundo.diagnostico().get("pasos", 0)), "aqui": aqui, "vistas": len(vistas),
                                "salida": salida_vista}
        if v2:
            fila["acto"] = onda.notas.get("elegido")
            fila["val"] = onda.notas.get("valoraciones")
            rep = next((c for c in o.componentes_cuerpo if type(c).__name__ == "Repertorio"), None)
            if rep is not None and aqui is not None:
                borde, libres, agentes = frontera(rep, aqui)
                fila["frontera"] = sorted(borde)
                fila["alcanzable"] = bool(borde) and camino(aqui, borde, libres, agentes) is not None
        else:
            origen = (acc.carga.get("origen") or {}) if acc is not None else {}
            est = str(origen.get("estrategia", ""))
            fila["acto"] = "explorar" if ":explorar:" in est else (est or (str(acc.carga.get("motivo", "")) if acc else None))
        registro.append(fila)

    def vivir(self: Any, n: int, al_latir: Any = None) -> int:
        def ambos(o: Any, onda: Any) -> None:
            anotar(o, onda)
            if al_latir:
                al_latir(o, onda)
        return orig(self, n, al_latir=ambos)

    latido.Organismo.vivir = vivir   # type: ignore[method-assign]
    try:
        yield
    finally:
        latido.Organismo.vivir = orig   # type: ignore[method-assign]


def tramos(actos: Sequence[Optional[str]], pasos_antes: Sequence[int], pasos_despues: Sequence[int],
           explorar: str) -> List[Tuple[int, int]]:
    """Tramos de actos ``explorar`` seguidos: (actos, pasos del mundo) de cada uno."""
    salida: List[Tuple[int, int]] = []
    i = 0
    while i < len(actos):
        if actos[i] == explorar:
            j = i
            while j + 1 < len(actos) and actos[j + 1] == explorar:
                j += 1
            salida.append((j - i + 1, pasos_despues[j] - pasos_antes[i]))
            i = j + 1
        else:
            i += 1
    return salida


def softmax_p(valores: Dict[str, Sequence[float]], clave: str, temperatura: float = TEMPERATURA) -> float:
    sumas = {k: sum(v) for k, v in valores.items()}
    tope = max(sumas.values())
    pesos = {k: math.exp((s - tope) / temperatura) for k, s in sumas.items()}
    return pesos.get(clave, 0.0) / sum(pesos.values())


def analizar_vida(reg: List[Dict[str, Any]], fila: Dict[str, Any], v2: bool) -> Dict[str, Any]:
    """Las tres medidas de la parte A en una vida."""
    explorar = "recorrer" if v2 else "explorar"
    actos = [r["acto"] for r in reg]
    despues = [r["pasos"] for r in reg]
    antes = [0] + despues[:-1]
    tr = tramos(actos, antes, despues, explorar)
    pasos = int(fila["pasos"])
    vistas_ini = reg[0]["vistas"] if reg else 0
    vistas_fin = reg[-1]["vistas"] if reg else 0
    ver = next((antes[i] for i, r in enumerate(reg) if r["salida"]), None)
    salida: Dict[str, Any] = {
        "exito": bool(fila["exito"]), "pasos": pasos, "actos": len(reg),
        "actos_explorar": sum(1 for a in actos if a == explorar),
        "cambios_de_acto": sum(1 for i in range(1, len(actos)) if actos[i] != actos[i - 1]),
        "tramos": [list(t) for t in tr],
        "casillas_nuevas": vistas_fin - vistas_ini,
        "nuevas_por_10_pasos": round(10.0 * (vistas_fin - vistas_ini) / pasos, 4) if pasos else 0.0,
        "pasos_hasta_ver_salida": ver,
        "pasos_desde_ver_hasta_llegar": (pasos - ver) if (ver is not None and fila["exito"]) else None,
        "actos_por_tipo": dict(Counter(str(a) for a in actos)),
    }
    if v2:
        cortes: List[Dict[str, Any]] = []
        llegadas = 0
        for t in range(len(reg) - 1):
            if actos[t] != "recorrer" or actos[t + 1] == "recorrer" or actos[t + 1] is None:
                continue
            previa = {tuple(p) for p in reg[t].get("frontera") or []}
            llego = reg[t + 1]["aqui"] is not None and tuple(reg[t + 1]["aqui"]) in previa
            if llego:
                llegadas += 1
                continue
            if not reg[t + 1].get("frontera"):
                continue
            val = reg[t + 1].get("val") or {}
            elegido = str(actos[t + 1])
            if "recorrer" not in val or elegido not in val:
                continue
            ve, vr = val[elegido], val["recorrer"]
            cortes.append({"a": elegido, "dif": round(sum(ve) - sum(vr), 4), "dif_s1": round(ve[0] - vr[0], 4),
                           "dif_s2": round(ve[1] - vr[1], 4), "p_recorrer": round(softmax_p(val, "recorrer"), 4),
                           "alcanzable": bool(reg[t + 1].get("alcanzable"))})
        salida["cortes_sin_llegar"] = cortes
        salida["cortes_llegando"] = llegadas
    return salida


def parte_a(tareas: Sequence[str], condiciones: Sequence[str], semillas: Sequence[int], vidas: int, referencia: Path,
            salida: Path, plazo: float = 40.0) -> Dict[str, Any]:
    from examen.comun import POR_CLAVE
    from examen.medir import _ejecutar_vida_ida, _preparar_perfil
    from ida.mundos.minihack import MundoMiniHack
    from ida.nucleo.azar import Azar

    resultado: Dict[str, Any] = {"vidas": [], "identicas": 0, "distintas": []}
    for tarea in tareas:
        for cond in condiciones:
            cfg = POR_CLAVE[cond]
            v2 = cfg.nucleo == "v2"
            for s in semillas:
                ref = leer_json(referencia / seguro(tarea) / cond / f"semilla_{s}.json")["vidas"]
                azar_base = Azar(s)
                mundo = MundoMiniHack(entorno=tarea, manual=cfg.manual, contrato=2)
                legado: Dict[str, Any] = {}
                try:
                    mundo.perfil = _preparar_perfil(mundo.perfil, cfg)
                    for g in range(1, vidas + 1):
                        reg: List[Dict[str, Any]] = []
                        ret = Retornos()
                        with _trazar(reg, mundo, v2, ret):
                            fila, nuevo = _ejecutar_vida_ida(mundo, cfg, azar_base.derivar(g), legado, plazo)
                        legado = nuevo if cfg.con_herencia else {}
                        fila["vida"] = g
                        esperada = ref[g - 1]
                        if fila == esperada:
                            resultado["identicas"] += 1
                        else:
                            resultado["distintas"].append({"tarea": tarea, "cond": cond, "semilla": s, "vida": g,
                                                           "medida": fila, "examen": esperada})
                        vida = analizar_vida(reg, fila, v2)
                        if v2:
                            vida.update(ret.resumen())
                        vida.update(tarea=tarea, cond=cond, semilla=s, vida=g)
                        resultado["vidas"].append(vida)
                        print(f"{time.strftime('%H:%M:%S')} A {tarea} {cond} s{s} v{g} exito={fila['exito']} "
                              f"pasos={fila['pasos']} igual={fila == esperada}", flush=True)
                finally:
                    mundo.cerrar()
    escribir_json(salida / "parte_a_vidas.json", resultado)
    return resultado


def resumir_a(res: Dict[str, Any]) -> str:
    """La tabla de la parte A."""
    def pct(xs: Sequence[float], q: float) -> float:
        ys = sorted(xs)
        return ys[min(len(ys) - 1, int(q * len(ys)))] if ys else float("nan")

    lineas = [f"Vidas idénticas al examen: {res['identicas']} de {res['identicas'] + len(res['distintas'])}", ""]
    grupos: Dict[Tuple[str, str], List[Dict[str, Any]]] = {}
    for v in res["vidas"]:
        grupos.setdefault((v["tarea"], v["cond"]), []).append(v)
    lineas.append("| Tarea | Versión | Éxitos | Tramos | Largo medio (actos) | Largo medio (pasos) | Mediana (actos) | "
                  "% actos explorar | Cambia de acto (% latidos) | Casillas nuevas / 10 pasos | Ve la salida | "
                  "Pasos hasta verla (mediana) | Pasos de verla a llegar (mediana, éxitos) |")
    lineas.append("| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for (tarea, cond), vs in grupos.items():
        tr = [t for v in vs for t in v["tramos"]]
        ver = [v["pasos_hasta_ver_salida"] for v in vs if v["pasos_hasta_ver_salida"] is not None]
        lleg = [v["pasos_desde_ver_hasta_llegar"] for v in vs if v["pasos_desde_ver_hasta_llegar"] is not None]
        actos = sum(v["actos"] for v in vs)
        lineas.append(
            f"| {tarea.replace('MiniHack-', '').replace('-v0', '')} | {'nueva' if cond == 'ida_sin_manual' else 'anterior'} | "
            f"{sum(v['exito'] for v in vs)}/{len(vs)} | {len(tr)} | {_media([t[0] for t in tr]):.2f} | "
            f"{_media([t[1] for t in tr]):.2f} | {pct([t[0] for t in tr], 0.5):.0f} | "
            f"{100.0 * sum(v['actos_explorar'] for v in vs) / max(1, actos):.1f} | "
            f"{100.0 * sum(v['cambios_de_acto'] for v in vs) / max(1, actos - len(vs)):.1f} | "
            f"{_media([10.0 * v['casillas_nuevas'] / max(1, v['pasos']) for v in vs]):.2f} | {len(ver)}/{len(vs)} | "
            f"{pct(ver, 0.5) if ver else '—'} | {pct(lleg, 0.5) if lleg else '—'} |")
    lineas.append("")
    for (tarea, cond), vs in grupos.items():
        if cond != "ida_sin_manual":
            continue
        r_actos = sum(v.get("r_actos", 0) for v in vs)
        lineas.append(f"**{tarea}, nueva, retornos inútiles** (añadido): «ir:» hacia algo ya alcanzado que no sirvió, "
                      f"{sum(v.get('r_inutiles', 0) for v in vs)} de {r_actos} actos "
                      f"({100.0 * sum(v.get('r_inutiles', 0) for v in vs) / max(1, r_actos):.2f} %; todos los «ir:», "
                      f"{100.0 * sum(v.get('r_ir', 0) for v in vs) / max(1, r_actos):.2f} %); casillas movidas con ellos "
                      f"{sum(v.get('r_casillas', 0) for v in vs)} ({_media([v.get('r_casillas', 0) for v in vs]):.1f} por vida); "
                      f"distancia a la frontera ganada con ellos {sum(v.get('r_lejos_frontera', 0) for v in vs)} pasos.")
        lineas.append("")
        cortes = [c for v in vs for c in v.get("cortes_sin_llegar", [])]
        llegando = sum(v.get("cortes_llegando", 0) for v in vs)
        lineas.append(f"**{tarea}, nueva.** Tramos de «recorrer» que acaban al llegar a la frontera: {llegando}; "
                      f"que acaban sin llegar y con frontera por ver: {len(cortes)}.")
        if cortes:
            por = Counter(c["a"].split(":")[0] if not c["a"].startswith("ir:") else c["a"] for c in cortes)
            lineas.append("")
            lineas.append("| Cambia a | Veces | Dif. de valor media (elegido − recorrer) | Mediana | S1 | S2 | P(recorrer) media |")
            lineas.append("| --- | ---: | ---: | ---: | ---: | ---: | ---: |")
            for a, n in por.most_common(8):
                cs = [c for c in cortes if (c["a"] if c["a"].startswith("ir:") else c["a"].split(":")[0]) == a]
                lineas.append(f"| {a} | {n} | {_media([c['dif'] for c in cs]):+.4f} | {pct([c['dif'] for c in cs], 0.5):+.4f} | "
                              f"{_media([c['dif_s1'] for c in cs]):+.4f} | {_media([c['dif_s2'] for c in cs]):+.4f} | "
                              f"{_media([c['p_recorrer'] for c in cs]):.3f} |")
            lineas.append("")
            lineas.append(f"Todas: dif. media {_media([c['dif'] for c in cortes]):+.4f}, P(recorrer) media "
                          f"{_media([c['p_recorrer'] for c in cortes]):.3f}; con frontera alcanzable: "
                          f"{sum(c['alcanzable'] for c in cortes)} de {len(cortes)}.")
        lineas.append("")
    return "\n".join(lineas) + "\n"


# --- CLI --------------------------------------------------------------------------------------------------------------
def _enteros(spec: Sequence[str]) -> List[int]:
    salida: List[int] = []
    for item in spec:
        if "-" in item:
            a, b = item.split("-", 1)
            salida.extend(range(int(a), int(b) + 1))
        else:
            salida.append(int(item))
    return salida


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="orden", required=True)
    a = sub.add_parser("parte-a")
    a.add_argument("--tareas", nargs="+", required=True)
    a.add_argument("--condiciones", nargs="+", default=["ida_sin_manual", "anterior_con_herencia"])
    a.add_argument("--semillas", nargs="+", required=True)
    a.add_argument("--vidas", type=int, default=10)
    a.add_argument("--referencia", type=Path, required=True, help="Carpeta datos/ del examen.")
    a.add_argument("--salida", type=Path, required=True)
    b = sub.add_parser("parte-b")
    b.add_argument("--tareas", nargs="+", required=True)
    b.add_argument("--variantes", nargs="+", default=["R", "I", "C", "IC", "V"], choices=VARIANTES)
    b.add_argument("--semilla", type=int, required=True)
    b.add_argument("--linajes", nargs="+", default=["1-20"])
    b.add_argument("--vidas", type=int, default=100)
    b.add_argument("--vidas-pradera", type=int, default=50)
    b.add_argument("--salida", type=Path, required=True)
    c = sub.add_parser("analizar")
    c.add_argument("--salida", type=Path, required=True)
    c.add_argument("--semilla", type=int, required=True)
    c.add_argument("--desarrollo", nargs="+", required=True)
    c.add_argument("--guardas", nargs="*", default=[])
    args = p.parse_args(argv)
    if args.orden == "parte-a":
        res = parte_a(args.tareas, args.condiciones, _enteros(args.semillas), args.vidas, args.referencia, args.salida)
        texto = resumir_a(res)
        (args.salida / "parte_a.md").write_text(texto, encoding="utf-8", newline="\n")
        print(texto)
        return 0 if not res["distintas"] else 2
    if args.orden == "parte-b":
        vidas_por = {"*": args.vidas, "pradera": args.vidas_pradera}
        return parte_b(args.tareas, args.variantes, args.semilla, _enteros(args.linajes), vidas_por, args.salida)
    inf = analizar(args.salida, args.semilla, args.desarrollo, args.guardas)
    escribir_json(args.salida / f"analisis_s{args.semilla}.json", inf)
    texto = informe_md(inf)
    (args.salida / f"analisis_s{args.semilla}.md").write_text(texto, encoding="utf-8", newline="\n")
    print(texto)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
