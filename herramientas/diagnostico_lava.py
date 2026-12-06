"""Diagnóstico previo de G4: las muertes en la lava de MiniGrid (solo lee; no cambia la conducta).

Encargo del 6/12/2026 (atribución del cierre, parte 3). Mide una versión del código (``--raiz``, por ejemplo un
``git worktree``) en una tarea con lava con ``evaluar_minigrid.evaluar_entorno`` de esa versión (los mismos episodios que
la herramienta de siempre) y, con ganchos que solo leen, guarda por episodio:

- la causa de fin (la de ``evaluar_minigrid.py``: meta, lava, tiempo, latidos agotados, otra);
- en una muerte en la lava, la conducta que ganó en el latido del paso a la lava: «estrategia · verbo» de la Acción, el
  impulso al que servía la estrategia, el motivo (truncado) y, en ``explorar`` · MOVER desde el paso 4, el tipo de paso
  (prueba de lo no probado, destino de la frontera o vecino más nuevo, como ``diagnostico_coste_crafter.py``);
- si esa casilla de lava estaba ya vista antes del paso: si alguna observación anterior del episodio la tuvo en la vista
  (``MundoMiniGrid._vistas``, la vista frontal de 7×7 sin lo tapado; la posición absoluta sale de la posición real y el
  rumbo, solo para medir);
- si la memoria tenía la lava por peligrosa en ese latido (``Memoria.peligrosa``) y si la meta se había visto antes.

Categorías de la conducta (``categoria``): ``perseguir_metas`` se separa en «juego M6» (prueba de curiosidad, impulso
«saber», motivo «probar a …»), «balbuceo G3-b» (prueba al servicio de una necesidad) y «meta» (un paso del plan de S3,
motivo «metas: …» o «metas (<impulso>): …»: con manual, la meta de la misión); ``explorar`` · MOVER, por tipo de paso; el resto, por estrategia.

    python herramientas/diagnostico_lava.py ejecutar --raiz <código> --version main --entorno MiniGrid-LavaGapS7-v0 \\
        --semilla 31 --episodios 50 [--sin-manual] --salida diag_atrib_lava_main_lavagap_manual_31.json
    python herramientas/diagnostico_lava.py resumir <ficheros>

Solo semillas de desarrollo (31 y 32) y ninguna tarea reservada (``evaluar_minigrid.TAREAS_RESERVADAS``).
"""

import argparse
import os
import sys
from collections import Counter
from typing import Any, Callable, Dict, List, Optional, Set, Tuple, cast
sys.path.append(os.path.dirname(os.path.abspath(__file__)))   # datos_json (política de datos), junto a esta herramienta
from datos_json import escribir_episodios, leer_json  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
Pos = Tuple[int, int]
SEMILLAS = (31, 32)
LARGO_MOTIVO = 120


def categoria(origen: str, motivo: str, impulso: str, tipo_explorar: Optional[str]) -> str:
    """La conducta del latido, para las tablas (ver el docstring del módulo)."""
    estrategia = origen.split(" · ")[0]
    if estrategia == "perseguir_metas":
        if "probar a" in motivo:
            return "perseguir_metas: juego M6" if impulso == "saber" else "perseguir_metas: balbuceo G3-b"
        if motivo.startswith("metas:") or motivo.startswith("metas ("):     # «metas (hambre): …», con impulso
            return "perseguir_metas: meta"
        return "perseguir_metas: otro"
    if origen == "explorar · MOVER" and tipo_explorar is not None:
        return f"explorar: {tipo_explorar}"
    return estrategia


def absolutas(mundo: Any, tipo: str) -> Set[Pos]:
    """Posiciones absolutas (las de MiniGrid) de las casillas de ``tipo`` a la vista ahora (solo para medir)."""
    x, y = mundo._posicion_real()
    fuera: Set[Pos] = set()
    for rel, t, _, _ in mundo._vistas():
        if t == tipo:
            bx, by = mundo._en_brujula(rel)
            fuera.add((x + bx, y + by))
    return fuera


def _detalle(onda: Any, accion: Any) -> Tuple[str, str]:
    """(impulso al que sirve la estrategia de la Acción, motivo truncado)."""
    c = accion.carga
    est_id = (c.get("origen") or {}).get("estrategia", "")
    est = onda.estrategias.get(est_id) if est_id else None
    impulso = str(est.carga.get("impulso", "")) if est is not None else ""
    return impulso, str(c.get("motivo", ""))[:LARGO_MOTIVO]


def ejecutar(raiz: str, version: str, entorno: str, semilla: int, episodios: int, sin_manual: bool,
             salida: Optional[str] = None) -> Dict[str, Any]:
    raiz = os.path.abspath(raiz)
    sys.path[:0] = [raiz, os.path.join(raiz, "herramientas")]
    import evaluar_minigrid as em
    from ida.core.latido import Organismo
    from ida.cuerpos.cuadricula import Cuadricula
    from ida.mundos.minigrid.adaptador import MundoMiniGrid

    if entorno in em.TAREAS_RESERVADAS:
        raise ValueError(f"{entorno} es una tarea reservada (G5)")
    sys.path.append(AQUI)
    estado: Dict[str, Any] = {"ultimo": None}
    ep: Dict[str, Any] = {}
    filas: List[Dict[str, Any]] = []

    def nuevo_episodio() -> None:
        ep.clear()
        ep.update({"lava_vista": set(), "meta_vista": False, "lava_antes": set(), "meta_antes": False, "latidos": 0,
                   "conductas": Counter(), "muerte": None})

    originales: Dict[Tuple[Any, str], Any] = {}

    def poner(clase: Any, nombre: str, funcion: Callable[..., Any]) -> None:
        originales[(clase, nombre)] = getattr(clase, nombre)
        setattr(clase, nombre, funcion)

    reiniciar, observar, actuar = MundoMiniGrid.reiniciar, MundoMiniGrid.observar, MundoMiniGrid.ejecutar_primitivas

    def reiniciar_con_gancho(m: Any, s: Optional[int]) -> None:
        reiniciar(m, s)
        nuevo_episodio()

    def observar_con_gancho(m: Any) -> Any:
        obs = observar(m)
        ep["lava_vista"] |= absolutas(m, "lava")
        ep["meta_vista"] = ep["meta_vista"] or bool(absolutas(m, "goal"))
        return obs

    def actuar_con_gancho(m: Any, primitivas: List[str]) -> Any:
        ep["lava_antes"] = set(ep["lava_vista"])       # lo visto antes de este paso
        ep["meta_antes"] = ep["meta_vista"]
        return actuar(m, primitivas)

    poner(MundoMiniGrid, "reiniciar", reiniciar_con_gancho)
    poner(MundoMiniGrid, "observar", observar_con_gancho)
    poner(MundoMiniGrid, "ejecutar_primitivas", actuar_con_gancho)

    if hasattr(Cuadricula, "ir_a_la_frontera"):       # desde el paso 4 (B2); ef9a235 no lo tiene
        from diagnostico_paso4c import _frontera_o_prueba

        frontera = Cuadricula.ir_a_la_frontera

        def ir_a_la_frontera(cuerpo: Any, ctx: Any) -> Optional[str]:
            lugar = frontera(cuerpo, ctx)
            copia = _frontera_o_prueba(ctx)
            estado["ultimo"] = (lugar, copia[2]) if (lugar is not None and copia is not None) else None
            return lugar

        poner(Cuadricula, "ir_a_la_frontera", ir_a_la_frontera)

    vivir = Organismo.vivir

    def vivir_con_gancho(org: Any, n: int, al_latir: Any = None) -> int:
        def gancho(o: Any, onda: Any) -> None:
            if al_latir is not None:
                al_latir(o, onda)
            ep["latidos"] += 1
            a = onda.ef("Accion").get("Accion")
            origen = em._origen(onda, a) if a is not None else "sin acción"
            impulso, motivo = _detalle(onda, a) if a is not None else ("", "")
            tipo = None
            if origen == "explorar · MOVER":
                ult = estado["ultimo"]
                tipo = ("prueba" if ult[1] is not None else "frontera") if (
                    ult is not None and a.carga.get("objetivo") == ult[0]) else "vecino"
            estado["ultimo"] = None
            cat = categoria(origen, motivo, impulso, tipo)
            ep["conductas"][cat] += 1
            m = o.mundo
            if m.causa_fin == "lava" and ep["muerte"] is None:
                casilla = m._posicion_real()
                try:
                    peligrosa: Optional[bool] = bool(o.memoria.peligrosa("lava"))
                except AttributeError:
                    peligrosa = None
                ep["muerte"] = {"latido": ep["latidos"], "origen": origen, "impulso": impulso, "motivo": motivo,
                                "tipo_explorar": tipo, "categoria": cat, "casilla": list(casilla),
                                "lava_vista_antes": casilla in ep["lava_antes"], "meta_vista_antes": ep["meta_antes"],
                                "lava_peligrosa": peligrosa}

        try:
            return cast(int, vivir(org, n, al_latir=gancho))
        finally:
            filas.append({"latidos_gancho": ep["latidos"], "conductas": dict(ep["conductas"]), "muerte": ep["muerte"],
                          "lava_vista": len(ep["lava_vista"]) > 0, "meta_vista": ep["meta_vista"]})

    poner(Organismo, "vivir", vivir_con_gancho)
    try:
        res = em.evaluar_entorno(entorno, episodios, semilla, sin_manual=sin_manual, plazo_logico=40.0,
                                 constantes=False, quiet=True)
    finally:                    # los ganchos no se quedan puestos
        for (clase, nombre), f in originales.items():
            setattr(clase, nombre, f)
    por_ep = res["por_episodio"]
    if len(por_ep) != len(filas):
        raise RuntimeError(f"{len(filas)} episodios con gancho y {len(por_ep)} en evaluar_minigrid")
    for fila, e in zip(filas, por_ep, strict=True):
        fila.update({k: e.get(k) for k in ("episodio", "semilla", "exito", "causa_fin", "pasos", "latidos",
                                           "latidos_cortados", "mision_reconocida")})
        if (fila["causa_fin"] == "lava") != (fila["muerte"] is not None):
            raise RuntimeError(f"episodio {fila['episodio']}: causa {fila['causa_fin']} y muerte {fila['muerte']}")
    from herramientas.metadatos_ejecucion import metadatos_ejecucion

    meta = metadatos_ejecucion(raiz, ["minigrid", "gymnasium"])
    datos = {"herramienta": "diagnostico_lava.py", "version": version, "raiz": raiz, "commit": meta.get("commit"),
             "arbol_limpio": meta.get("arbol_limpio"), "entorno": entorno, "semilla": semilla, "episodios": episodios,
             "manual": not sin_manual, "plazo_logico": 40.0, "tasa_exito": res["tasa_exito"],
             "causas_fin": res["causas_fin"], "latidos_cortados": res["latidos_cortados"], "por_episodio": filas}
    if salida:
        escribir_episodios(salida, datos, ensure_ascii=False, indent=1)
    return datos


def resumen(d: Dict[str, Any]) -> Dict[str, Any]:
    """Agregados de un fichero de ``ejecutar``."""
    muertes = [dict(f["muerte"], categoria=categoria(f["muerte"]["origen"], f["muerte"]["motivo"], f["muerte"]["impulso"],
                                                     f["muerte"]["tipo_explorar"]))
               for f in d["por_episodio"] if f["muerte"] is not None]       # la categoría se recalcula al resumir
    return {"causas": Counter(str(f["causa_fin"]) for f in d["por_episodio"]),
            "muertes": len(muertes),
            "por_categoria": Counter(m["categoria"] for m in muertes),
            "lava_vista_antes": sum(1 for m in muertes if m["lava_vista_antes"]),
            "lava_peligrosa": sum(1 for m in muertes if m["lava_peligrosa"]),
            "meta_vista_antes": sum(1 for m in muertes if m["meta_vista_antes"]),
            "vista_por_categoria": Counter(m["categoria"] for m in muertes if m["lava_vista_antes"])}


def _nombre(d: Dict[str, Any]) -> str:
    tarea = d["entorno"].replace("MiniGrid-", "").replace("-v0", "")
    return f"{tarea} · {d['version']} · {'con' if d['manual'] else 'sin'} manual · {d['semilla']}"


def resumir(rutas: List[str]) -> int:
    ds = []
    for r in rutas:
        ds.append(leer_json(r))
    rs = [resumen(d) for d in ds]
    causas = sorted({c for r in rs for c in r["causas"]})
    print("## Causa de fin de episodio\n")
    print("| Configuración | Episodios | Cortados | " + " | ".join(causas) + " |")
    print("|---|---|---|" + "---|" * len(causas))
    for d, r in zip(ds, rs, strict=True):
        print(f"| {_nombre(d)} | {len(d['por_episodio'])} | {d['latidos_cortados']} | "
              + " | ".join(str(r["causas"].get(c, 0)) for c in causas) + " |")
    cats = [k for k, _ in sum((r["por_categoria"] for r in rs), Counter()).most_common()]
    print("\n## Muertes en la lava: conducta ganadora en el latido del paso a la lava\n")
    print("| Configuración | Muertes | " + " | ".join(cats) + " | Lava vista antes | Lava peligrosa | Meta vista antes |")
    print("|---|---|" + "---|" * (len(cats) + 3))
    for d, r in zip(ds, rs, strict=True):
        n = r["muertes"]
        print(f"| {_nombre(d)} | {n} | " + " | ".join(str(r["por_categoria"].get(c, 0)) for c in cats)
              + f" | {r['lava_vista_antes']} | {r['lava_peligrosa']} | {r['meta_vista_antes']} |")
    print("\n## Lava vista antes del paso, por conducta (muertes con la casilla ya vista / muertes)\n")
    print("| Configuración | " + " | ".join(cats) + " |")
    print("|---|" + "---|" * len(cats))
    for d, r in zip(ds, rs, strict=True):
        print(f"| {_nombre(d)} | " + " | ".join(
            f"{r['vista_por_categoria'].get(c, 0)}/{r['por_categoria'].get(c, 0)}" for c in cats) + " |")
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    sub = p.add_subparsers(dest="orden", required=True)
    e = sub.add_parser("ejecutar")
    e.add_argument("--raiz", required=True)
    e.add_argument("--version", required=True)
    e.add_argument("--entorno", required=True)
    e.add_argument("--semilla", type=int, required=True)
    e.add_argument("--episodios", type=int, default=50)
    e.add_argument("--sin-manual", action="store_true")
    e.add_argument("--salida", required=True)
    r = sub.add_parser("resumir")
    r.add_argument("rutas", nargs="+")
    args = p.parse_args(argv)
    if args.orden == "ejecutar":
        if args.semilla not in SEMILLAS:
            p.error("el diagnóstico solo usa las semillas de desarrollo 31 y 32")
        d = ejecutar(args.raiz, args.version, args.entorno, args.semilla, args.episodios, args.sin_manual, args.salida)
        print(f"{_nombre(d)}: éxito {d['tasa_exito']} %, causas {d['causas_fin']}, cortados {d['latidos_cortados']}")
        return 0
    return resumir(args.rutas)


if __name__ == "__main__":
    raise SystemExit(main())
