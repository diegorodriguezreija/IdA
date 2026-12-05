"""Sensibilidad al arquetipo (constante de observación, sin umbrales; ``docs/HOJA_DE_RUTA.md``, «En paralelo»).

Mide cuánto cambia lo que hace el organismo cuando solo cambia su carácter (``Arquetipo``), con la misma semilla y el
mismo mundo. No decide nada: se vigila que no caiga hacia 0 de una versión a otra.

(a) **Siempre:** una vida por cada arquetipo predefinido (``PERFILES``: Equilibrado, Osado, Prudente y Reactivo), con la
    misma semilla, sin herencia. Por episodio, el latido de la primera divergencia de cada arquetipo frente al
    Equilibrado (la primera acción distinta, ``(verbo, objetivo)``); ``None`` si el episodio es idéntico en todo lo que
    vivieron los dos.
(b) **Contrafactual:** a lo largo de la vida del Equilibrado, antes de cada latido, una copia profunda del organismo
    (con su mundo, su memoria y el estado de su generador de azar) toma el arquetipo de cada uno de los otros, late una
    vez y se descarta; el mundo real sigue con la acción del Equilibrado. Por arquetipo, la fracción de latidos en que la
    elección de la copia difiere de la del Equilibrado. El arquetipo solo se lee en el latido (``ctx.arquetipo``), así
    que cambiarlo en la copia basta; la copia parte del mismo estado del generador que el original en ese latido.
    Comprobación: la vida del Equilibrado con las copias debe ser idéntica, latido a latido, a la de (a) (si no, las
    copias tendrían efectos secundarios y (b) no vale: se marca ``comprobacion_b`` falsa).

Los episodios se montan como en ``evaluar_crafter.py`` (sin herencia, manual estricto, vista oficial, presupuesto en
pasos del entorno) y ``evaluar_minigrid.py`` (una vida nueva por episodio, ``Azar(semilla).derivar(k)``). ``--raiz``
mide otra versión (un worktree): su ``ida/`` se importa en lugar del de este repositorio.

Uso:
    python herramientas/sensibilidad_arquetipo.py crafter --semilla 31 --pasos 20000 --plazo-logico 40 --salida X.json
    python herramientas/sensibilidad_arquetipo.py minigrid --entorno MiniGrid-FourRooms-v0 --semilla 31 --episodios 20 \\
        --plazo-logico 40 --salida X.json
    python herramientas/sensibilidad_arquetipo.py minigrid ... --raiz RUTA/DEL/WORKTREE
"""

import argparse
import copy
import json
import os
import statistics
import sys
import time
import types
from dataclasses import replace
from typing import Any, Callable, Dict, List, Optional, Tuple

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PERFILES = {   # los de evaluar_crafter.py (iguales en ef9a235 y en main)
    "Equilibrado": {"apertura": 0.50, "responsabilidad": 0.50, "neuroticismo": 0.50, "extraversion": 0.50, "umbral_miedo": 0.60},
    "Osado": {"apertura": 0.85, "responsabilidad": 0.50, "neuroticismo": 0.20, "extraversion": 0.80, "umbral_miedo": 0.40},
    "Prudente": {"apertura": 0.25, "responsabilidad": 0.70, "neuroticismo": 0.75, "extraversion": 0.30, "umbral_miedo": 0.75},
    "Reactivo": {"apertura": 0.50, "responsabilidad": 0.20, "neuroticismo": 0.80, "extraversion": 0.50, "umbral_miedo": 0.50},
}
REFERENCIA = "Equilibrado"
LATIDOS_POR_PASO = 20   # el tope de latidos de un episodio de MiniGrid, como en evaluar_minigrid.py

Firma = Tuple[str, str]


def preparar_ruta(raiz: Optional[str]) -> str:
    """Pone delante en ``sys.path`` la raíz cuyo ``ida/`` se mide (la de este repositorio si no se da otra)."""
    r = os.path.abspath(raiz) if raiz else RAIZ
    if r in sys.path:
        sys.path.remove(r)
    sys.path.insert(0, r)
    return r


def firma_accion(onda: Any) -> Firma:
    """La acción elegida en el latido, como (verbo, objetivo); ("", "") si no hubo ninguna."""
    a = onda.reactiva.ef.get("Accion", {}).get("Accion")
    if a is None:
        return ("", "")
    verbo = a.carga.get("verbo")
    return (str(getattr(verbo, "value", verbo)), str(a.carga.get("objetivo", "")))


def primera_divergencia(ref: List[Firma], otra: List[Firma]) -> Optional[int]:
    """Latido (base 1) de la primera acción distinta; si una vida es más corta y coinciden hasta ahí, el latido siguiente
    al final de la más corta; ``None`` si son idénticas."""
    for i, (x, y) in enumerate(zip(ref, otra, strict=False)):
        if x != y:
            return i + 1
    return None if len(ref) == len(otra) else min(len(ref), len(otra)) + 1


def copiar(org: Any) -> Any:
    """Copia profunda del organismo con su mundo y su azar. Dos tipos no se pueden copiar con ``copy.deepcopy``: los
    módulos (el adaptador de MiniGrid guarda ``gym``), que no tienen estado de la vida y se comparten, y las vistas de
    solo lectura (``mappingproxy``, en la memoria a corto plazo), que se copian como una vista nueva sobre una copia
    profunda de su diccionario."""
    despacho = copy._deepcopy_dispatch  # type: ignore[attr-defined]
    propios = {types.ModuleType: lambda x, memo: x,
               types.MappingProxyType: lambda x, memo: types.MappingProxyType(copy.deepcopy(dict(x), memo))}
    previos = {t: despacho.get(t) for t in propios}
    despacho.update(propios)
    try:
        return copy.deepcopy(org)
    finally:
        for t, previo in previos.items():
            if previo is None:
                del despacho[t]
            else:
                despacho[t] = previo


class Copias:
    """(b): antes de cada latido del original, una copia por arquetipo late una vez y se descarta."""

    def __init__(self, arquetipos: Dict[str, Dict[str, float]]):
        self.arquetipos = arquetipos      # nombre -> rasgos; el resto del Arquetipo (linaje, generación) es el del original
        self.pendientes: Dict[str, Firma] = {}
        self.distintos = dict.fromkeys(arquetipos, 0)
        self.latidos = 0

    def envolver(self, org: Any) -> None:
        original = org.latir

        def latir() -> Any:
            self.pendientes = {}
            for nombre, rasgos in self.arquetipos.items():
                copia = copiar(org)
                copia.__dict__.pop("latir", None)     # la copia late con el método de la clase, sin volver a copiar
                copia.al_dormir = None
                copia.arquetipo = replace(org.arquetipo, **rasgos)
                self.pendientes[nombre] = firma_accion(copia.latir())
            onda = original()
            propia = firma_accion(onda)
            self.latidos += 1
            for nombre, f in self.pendientes.items():
                if f != propia:
                    self.distintos[nombre] += 1
            return onda

        org.latir = latir


def _crafter(semilla: int, pasos: int, arq_params: Dict[str, float], plazo: Optional[float],
             copias: Optional[Copias]) -> List[Dict[str, Any]]:
    """Una vida de Crafter por episodio hasta ``pasos`` pasos del entorno, como evaluar_crafter.py sin herencia."""
    from ida.core.latido import Organismo
    from ida.mundos import cargar
    from ida.nucleo.azar import Azar
    from ida.nucleo.linaje import Arquetipo
    from ida.nucleo.memoria import Memoria
    from ida.sistemas import crear_sistemas

    m = cargar("crafter")(vista="oficial", longitud=10000, manual="estricto")
    azar = Azar(semilla)
    episodios: List[Dict[str, Any]] = []
    hechos, g = 0, 0
    while hechos < pasos:
        azar_g = azar.derivar(g + 1)
        memoria = Memoria(m.perfil.memoria)
        memoria.aplicar_manual(m.manual())
        longitud = min(10000, pasos - hechos)
        m.reiniciar(azar_g.semilla, longitud=longitud)
        org = Organismo(m, crear_sistemas(), Arquetipo(linaje="Crafter", **arq_params), memoria, azar_g, con_experiencia=True)  # type: ignore[arg-type]
        org.ops_por_ms = plazo
        if copias is not None:
            copias.envolver(org)
        acciones: List[Firma] = []
        org.vivir(longitud, al_latir=lambda o, onda, a=acciones: a.append(firma_accion(onda)))
        pasos_ep = int(m.t)
        hechos += pasos_ep
        episodios.append({"episodio": g + 1, "semilla": azar_g.semilla, "pasos": pasos_ep, "logros": sorted(set(m.logros())),
                          "latidos": len(acciones), "latidos_cortados": int(org.contadores["guillotinas"]),
                          "acciones": acciones})
        g += 1
    return episodios


def _minigrid(entorno: str, semilla: int, n: int, sin_manual: bool, arq_params: Dict[str, float], plazo: Optional[float],
              copias: Optional[Copias]) -> List[Dict[str, Any]]:
    """``n`` episodios de MiniGrid, una vida nueva por episodio, como evaluar_minigrid.py."""
    from ida.core.latido import Organismo
    from ida.mundos.minigrid import MundoMiniGrid
    from ida.nucleo.azar import Azar
    from ida.nucleo.linaje import Arquetipo
    from ida.nucleo.memoria import Memoria
    from ida.sistemas import crear_sistemas

    m = MundoMiniGrid(entorno=entorno)
    base = Azar(semilla)
    episodios: List[Dict[str, Any]] = []
    try:
        for k in range(n):
            azar_k = base.derivar(k + 1)
            m.reiniciar(azar_k.semilla)
            memoria = Memoria(m.perfil.memoria)
            if not sin_manual:
                memoria.aplicar_manual(m.manual())
            org = Organismo(m, crear_sistemas(), Arquetipo(linaje="MiniGrid", **arq_params), memoria, azar_k, con_experiencia=True)  # type: ignore[arg-type]
            org.ops_por_ms = plazo
            if copias is not None:
                copias.envolver(org)
            acciones: List[Firma] = []
            org.vivir(LATIDOS_POR_PASO * int(m.diagnostico()["max_pasos"]), al_latir=lambda o, onda, a=acciones: a.append(firma_accion(onda)))
            diag = m.diagnostico()
            episodios.append({"episodio": k + 1, "semilla": azar_k.semilla, "exito": bool(diag["exito"]),
                              "pasos": diag["pasos"], "latidos": len(acciones),
                              "latidos_cortados": int(org.contadores["guillotinas"]), "acciones": acciones})
    finally:
        m.cerrar()
    return episodios


def medir(vida: Callable[[Dict[str, float], Optional[Copias]], List[Dict[str, Any]]], contrafactual: bool = True) -> Dict[str, Any]:
    """(a) y, si ``contrafactual``, (b) con una función ``vida(arquetipo, copias)`` que devuelve los episodios."""
    t0 = time.perf_counter()
    vidas = {nombre: vida(params, None) for nombre, params in PERFILES.items()}
    ref = vidas[REFERENCIA]
    siempre: Dict[str, Any] = {}
    for nombre, eps in vidas.items():
        if nombre == REFERENCIA:
            continue
        n = min(len(ref), len(eps))
        primeras = [primera_divergencia(ref[i]["acciones"], eps[i]["acciones"]) for i in range(n)]
        divergen = [p for p in primeras if p is not None]
        siempre[nombre] = {
            "episodios_comparados": n,
            "episodios_identicos": n - len(divergen),
            "primera_divergencia_por_episodio": primeras,
            "primera_divergencia_global": next(((i + 1, p) for i, p in enumerate(primeras) if p is not None), None),
            "mediana_primera_divergencia": statistics.median(divergen) if divergen else None,
            "latidos_por_episodio": [e["latidos"] for e in eps[:n]],
        }
    res: Dict[str, Any] = {
        "referencia": REFERENCIA,
        "arquetipos": PERFILES,
        "siempre": siempre,
        "episodios_referencia": [{k: v for k, v in e.items() if k != "acciones"} for e in ref],
        "latidos_cortados": {nombre: sum(e["latidos_cortados"] for e in eps) for nombre, eps in vidas.items()},
    }
    if contrafactual:
        copias = Copias({n: p for n, p in PERFILES.items() if n != REFERENCIA})
        con_copias = vida(PERFILES[REFERENCIA], copias)
        identica = [e["acciones"] for e in con_copias] == [e["acciones"] for e in ref]
        res["contrafactual"] = {
            "latidos": copias.latidos,
            "comprobacion_b": identica,
            "por_arquetipo": {n: {"distintos": d, "fraccion": round(d / copias.latidos, 4) if copias.latidos else None}
                              for n, d in copias.distintos.items()},
        }
        res["latidos_cortados"]["Equilibrado con copias"] = sum(e["latidos_cortados"] for e in con_copias)
    res["t_segundos"] = round(time.perf_counter() - t0, 1)
    return res


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Sensibilidad al arquetipo: (a) primera divergencia y (b) contrafactual")
    parser.add_argument("mundo", choices=("crafter", "minigrid"))
    parser.add_argument("--semilla", type=int, required=True)
    parser.add_argument("--pasos", type=int, default=20000, help="Crafter: pasos del entorno por arquetipo")
    parser.add_argument("--entorno", default="MiniGrid-FourRooms-v0", help="MiniGrid: tarea")
    parser.add_argument("--episodios", type=int, default=20, help="MiniGrid: episodios por arquetipo")
    parser.add_argument("--sin-manual", action="store_true", help="MiniGrid: sin el manual del mundo")
    parser.add_argument("--plazo-logico", type=float, default=None, metavar="OPS")
    parser.add_argument("--sin-contrafactual", action="store_true", help="Solo (a)")
    parser.add_argument("--raiz", default=None, help="Raíz de otra versión (worktree) cuyo ida/ se mide")
    parser.add_argument("--salida", default=None)
    args = parser.parse_args(argv)
    raiz = preparar_ruta(args.raiz)
    sys.path.insert(1, RAIZ)
    from herramientas.metadatos_ejecucion import metadatos_ejecucion

    vida: Callable[[Dict[str, float], Optional[Copias]], List[Dict[str, Any]]]
    if args.mundo == "crafter":
        def vida(p: Dict[str, float], c: Optional[Copias]) -> List[Dict[str, Any]]:
            return _crafter(args.semilla, args.pasos, p, args.plazo_logico, c)
    else:
        def vida(p: Dict[str, float], c: Optional[Copias]) -> List[Dict[str, Any]]:
            return _minigrid(args.entorno, args.semilla, args.episodios, args.sin_manual, p, args.plazo_logico, c)
    res = {"mundo": args.mundo, "semilla": args.semilla, "plazo_logico": args.plazo_logico,
           **({"pasos": args.pasos} if args.mundo == "crafter" else
              {"entorno": args.entorno, "episodios": args.episodios, "sin_manual": args.sin_manual}),
           **metadatos_ejecucion(raiz, ("crafter", "minigrid", "gymnasium", "numpy")),
           **medir(vida, contrafactual=not args.sin_contrafactual)}
    for nombre, s in res["siempre"].items():
        print(f"(a) {nombre}: {s['episodios_comparados'] - s['episodios_identicos']} de {s['episodios_comparados']} episodios "
              f"divergen; primera divergencia global {s['primera_divergencia_global']}; mediana {s['mediana_primera_divergencia']}")
    if "contrafactual" in res:
        c = res["contrafactual"]
        for nombre, v in c["por_arquetipo"].items():
            print(f"(b) {nombre}: {v['distintos']} de {c['latidos']} latidos distintos ({v['fraccion']})")
        print(f"(b) comprobación (vida del Equilibrado idéntica con y sin copias): {c['comprobacion_b']}")
    print(f"latidos cortados: {res['latidos_cortados']}; {res['t_segundos']} s")
    if args.salida:
        os.makedirs(os.path.dirname(os.path.abspath(args.salida)), exist_ok=True)
        with open(args.salida, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
