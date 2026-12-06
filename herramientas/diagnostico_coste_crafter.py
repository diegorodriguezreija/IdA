"""Diagnóstico del coste en Crafter de los pasos 4c y M6 frente a ``main`` (solo lee; no cambia la conducta).

Mide una versión del código (``--raiz``, por ejemplo un ``git worktree``) en Crafter con una semilla de desarrollo y guarda,
por vida y latido, la estrategia ganadora y el verbo de la Acción ejecutada, si la Acción iba a por madera o a la mesa
(su motivo nombra el árbol, la madera, ``place_table`` o el lote de la mesa), el tipo de paso de ``explorar`` (prueba de
lo no probado, destino de la frontera o vecino más nuevo) y el primer latido de cada logro.

    python herramientas/diagnostico_coste_crafter.py ejecutar --raiz <código> --version main --salida coste_main_31.json
    python herramientas/diagnostico_coste_crafter.py resumir coste_main_31.json coste_4c_31.json coste_m6_31.json

Tablas (``resumir``; la primera versión es la de referencia):

- **A1.** Latidos por estrategia ganadora y por verbo, en los latidos 1–500 de cada vida y en el resto (media por vida).
- **A2.** Primer latido medio de ``collect_wood``, ``place_table``, ``make_wood_pickaxe``, ``make_wood_sword`` y
  ``collect_sapling``, y fracción de vidas en que se consigue.
- **A3.** Vidas en que la referencia consigue ``make_wood_pickaxe`` y la otra versión no (la misma vida: el mundo de la
  vida ``g`` es el mismo en las dos, sin herencia): en los latidos en que la referencia iba a por madera o a la mesa
  (hasta su ``make_wood_pickaxe``), qué estrategias ganan en la otra versión en el mismo latido de la vida (las 5 primeras).
- **A4.** Latidos de ``explorar`` · MOVER por tipo (prueba, frontera, vecino) y por tramo de la vida.

**Mecanismo de la madera** (``mecanismo``, encargo del 6/12/2026, atribución de B1). Por fichero (versión y semilla), sobre
todos los episodios: cuartiles del latido de la primera madera (``collect_wood``), la primera mesa (``place_table``) y el
primer pico (``make_wood_pickaxe``), con los episodios que no lo consiguen contados como «nunca» (∞; un cuartil que cae
en ellos sale «—»), y la fracción que lo consigue; la estrategia ganadora en los latidos 1–100 (fracción de esos
latidos, sumados todos los episodios) y las muertes por causa (``causa_muerte`` de ``evaluar_crafter.py``). Solo
agregados.

    python herramientas/diagnostico_coste_crafter.py mecanismo diag_atrib_mec_ef9a_31.json diag_atrib_mec_p3_31.json ...
"""

import argparse
import json
import math
import os
import re
import sys
from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional, Sequence, cast

AQUI = os.path.dirname(os.path.abspath(__file__))
LOGROS = ("collect_wood", "place_table", "make_wood_pickaxe", "make_wood_sword", "collect_sapling")
MADERA = re.compile(r"arbol|wood|place_table|lote mesa")
TRAMOS = ((1, 100), (101, 500), (501, 2000), (2001, 10 ** 9))
LOGROS_MADERA = ("collect_wood", "place_table", "make_wood_pickaxe")
TEMPRANO = 100            # latidos 1–100 de cada vida: la conducta ganadora al principio


def ejecutar(raiz: str, version: str, semilla: int, pasos: int, salida: str) -> None:
    raiz = os.path.abspath(raiz)
    sys.path[:0] = [raiz, os.path.join(raiz, "herramientas")]
    import evaluar_crafter as ec
    from evaluar_minigrid import _origen
    from ida.core.latido import Organismo
    from ida.cuerpos.cuadricula import Cuadricula

    sys.path.append(AQUI)
    estado: Dict[str, Any] = {"ultimo": None}
    original_frontera = getattr(Cuadricula, "ir_a_la_frontera", None)
    if original_frontera is not None:       # desde el paso 4 (B2); ef9a235 y 7e52808 no lo tienen
        from diagnostico_paso4c import _frontera_o_prueba

        original = original_frontera

        def ir_a_la_frontera(cuerpo: Any, ctx: Any) -> Optional[str]:
            lugar = original(cuerpo, ctx)
            copia = _frontera_o_prueba(ctx)
            estado["ultimo"] = (lugar, copia[2]) if (lugar is not None and copia is not None) else None
            return lugar

        Cuadricula.ir_a_la_frontera = ir_a_la_frontera   # type: ignore[method-assign]

    codigos: Dict[str, int] = {}
    vidas: List[Dict[str, Any]] = []
    vivir = Organismo.vivir

    def vivir_con_gancho(org: Any, n: int, al_latir: Any = None) -> int:
        vida: Dict[str, Any] = {"origen": [], "madera": [], "explorar": {}, "logros": {}}
        vidas.append(vida)

        def gancho(o: Any, onda: Any) -> None:
            if al_latir is not None:
                al_latir(o, onda)
            t = len(vida["origen"]) + 1
            a = onda.ef("Accion").get("Accion")
            origen = _origen(onda, a) if a is not None else "sin acción"
            vida["origen"].append(codigos.setdefault(origen, len(codigos)))
            if a is not None and MADERA.search(str(a.carga.get("motivo", ""))):
                vida["madera"].append(t)
            if origen == "explorar · MOVER":
                ult = estado["ultimo"]
                if ult is not None and a.carga.get("objetivo") == ult[0]:
                    tipo = "prueba" if ult[1] is not None else "frontera"
                else:
                    tipo = "vecino"
                vida["explorar"][t] = tipo
            estado["ultimo"] = None
            for logro in o.mundo.logros():
                vida["logros"].setdefault(logro, t)
        return cast(int, vivir(org, n, al_latir=gancho))

    Organismo.vivir = vivir_con_gancho   # type: ignore[method-assign]
    try:
        res = ec.evaluar(pasos, semilla, sin_herencia=True, manual="estricto", quiet=True, plazo_logico=40.0,
                         constantes=False)
    finally:                             # los ganchos no se quedan puestos (p. ej., en los tests)
        Organismo.vivir = vivir          # type: ignore[method-assign]
        if original_frontera is not None:
            Cuadricula.ir_a_la_frontera = original_frontera   # type: ignore[method-assign]
    episodios = res.get("por_episodio", [])
    if len(episodios) != len(vidas):
        raise RuntimeError(f"{len(vidas)} vidas con gancho y {len(episodios)} episodios en evaluar_crafter")
    for vida, ep in zip(vidas, episodios, strict=True):
        vida["causa_muerte"] = ep.get("causa_muerte") if ep.get("causa_muerte") is not None else (
            "cortado por presupuesto" if ep.get("vivo") else "desconocida")
    with open(salida, "w", encoding="utf-8") as f:
        json.dump({"herramienta": "diagnostico_coste_crafter.py", "version": version, "raiz": raiz, "semilla": semilla,
                   "pasos": pasos, "score": res.get("score"), "latidos_cortados": res.get("latidos_cortados"),
                   "commit": res.get("commit"), "arbol_limpio": res.get("arbol_limpio"),
                   "tasas_logros": res.get("tasas_logros"), "causas_muerte": res.get("causas_muerte"),
                   "codigos": {v: k for k, v in codigos.items()}, "vidas": vidas}, f, ensure_ascii=False)
    print(f"{version}: {len(vidas)} vidas, Score {res.get('score')}, guardado en {salida}")


def _cargar(ruta: str) -> Dict[str, Any]:
    with open(ruta, encoding="utf-8") as f:
        d = json.load(f)
    cod = {int(k): v for k, v in d["codigos"].items()}
    for v in d["vidas"]:
        v["origen"] = [cod[c] for c in v["origen"]]
        v["explorar"] = {int(k): t for k, t in v["explorar"].items()}
    return cast(Dict[str, Any], d)


def _tabla_a1(ds: List[Dict[str, Any]], clave: Any, titulo: str, n: int = 14) -> None:
    print(f"\n### A1 · {titulo}: latidos por vida (media), latidos 1–500 · resto\n")
    print("| " + titulo + " | " + " | ".join(d["version"] for d in ds) + " |")
    print("|---|" + "---|" * len(ds))
    cuentas = []
    for d in ds:
        pre, post = Counter(), Counter()
        for v in d["vidas"]:
            for t, o in enumerate(v["origen"], 1):
                (pre if t <= 500 else post)[clave(o)] += 1
        cuentas.append((pre, post, len(d["vidas"])))
    total = Counter()
    for pre, post, _ in cuentas:
        total.update(pre)
        total.update(post)
    for k, _ in total.most_common(n):
        print(f"| {k} | " + " | ".join(f"{pre[k] / nv:.1f} · {post[k] / nv:.1f}" for pre, post, nv in cuentas) + " |")
    print("| total | " + " | ".join(f"{sum(pre.values()) / nv:.1f} · {sum(post.values()) / nv:.1f}" for pre, post, nv in cuentas)
          + " |")


def resumir(rutas: List[str]) -> int:
    ds = [_cargar(r) for r in rutas]
    print(f"## Diagnóstico del coste en Crafter · semilla {ds[0]['semilla']}, {ds[0]['pasos']} pasos del entorno\n")
    print("| Versión | Vidas | Latidos | Latidos por vida | Score | Cortados |")
    print("|---|---|---|---|---|---|")
    for d in ds:
        lat = sum(len(v["origen"]) for v in d["vidas"])
        print(f"| {d['version']} | {len(d['vidas'])} | {lat} | {lat / len(d['vidas']):.0f} | {d['score']:.2f} | "
              f"{d['latidos_cortados']} |")
    _tabla_a1(ds, lambda o: o.split(" · ")[0], "Estrategia")
    _tabla_a1(ds, lambda o: o.split(" · ")[-1], "Verbo", n=10)

    print("\n### A2 · Primer latido de cada logro (media sobre las vidas que lo consiguen) y fracción de vidas\n")
    print("| Logro | " + " | ".join(d["version"] for d in ds) + " |")
    print("|---|" + "---|" * len(ds))
    for logro in LOGROS:
        celdas = []
        for d in ds:
            ts = [v["logros"][logro] for v in d["vidas"] if logro in v["logros"]]
            celdas.append(f"{sum(ts) / len(ts):.0f} · {100 * len(ts) / len(d['vidas']):.1f} %" if ts else "— · 0 %")
        print(f"| {logro} | " + " | ".join(celdas) + " |")

    ref = ds[0]
    for d in ds[1:]:
        n = min(len(ref["vidas"]), len(d["vidas"]))
        vidas = [g for g in range(n) if "make_wood_pickaxe" in ref["vidas"][g]["logros"]
                 and "make_wood_pickaxe" not in d["vidas"][g]["logros"]]
        gana: Counter = Counter()
        sin_latido = 0
        for g in vidas:
            fin = ref["vidas"][g]["logros"]["make_wood_pickaxe"]
            otra = d["vidas"][g]["origen"]
            for t in ref["vidas"][g]["madera"]:
                if t > fin:
                    break
                if t <= len(otra):
                    gana[otra[t - 1]] += 1
                else:
                    sin_latido += 1
        total = sum(gana.values())
        print(f"\n### A3 · {d['version']}: {len(vidas)} vidas (de {n} comunes) en que {ref['version']} hace make_wood_pickaxe y "
              f"{d['version']} no; {total} latidos en que {ref['version']} iba a por madera o a la mesa (y {sin_latido} "
              f"en que la vida de {d['version']} ya había acabado)\n")
        print(f"| Gana en {d['version']} | Latidos | % |")
        print("|---|---|---|")
        for k, c in gana.most_common(5):
            print(f"| {k} | {c} | {100 * c / max(1, total):.1f} |")

    print("\n### A4 · explorar · MOVER por tipo y tramo de la vida (latidos por vida, media)\n")
    print("| Versión | Tipo | " + " | ".join(f"{a}–{b if b < 10 ** 9 else '∞'}" for a, b in TRAMOS) + " | total |")
    print("|---|---|" + "---|" * (len(TRAMOS) + 1))
    for d in ds:
        por: Dict[str, Counter] = defaultdict(Counter)
        for v in d["vidas"]:
            for t, tipo in v["explorar"].items():
                k = next(i for i, (a, b) in enumerate(TRAMOS) if a <= t <= b)
                por[tipo][k] += 1
        nv = len(d["vidas"])
        for tipo in ("prueba", "frontera", "vecino"):
            c = por[tipo]
            print(f"| {d['version']} | {tipo} | " + " | ".join(f"{c[k] / nv:.1f}" for k in range(len(TRAMOS)))
                  + f" | {sum(c.values()) / nv:.1f} |")
    return 0


def cuartiles(valores: Sequence[float]) -> List[float]:
    """Cuartiles 1, 2 y 3 por rango (el menor valor con al menos q · n valores ≤ él; tipo 1 de Hyndman y Fan, 1996).
    Admite ``math.inf`` (episodios que no lo consiguen): un cuartil que cae en ellos es inf. Sin valores, [inf] × 3."""
    xs = sorted(valores)
    n = len(xs)
    if n == 0:
        return [float("inf")] * 3
    return [xs[min(n - 1, _rango(q, n) - 1)] for q in (0.25, 0.5, 0.75)]


def _rango(q: float, n: int) -> int:
    """Rango (base 1) del cuantil q en n valores: el menor k ≥ 1 con k ≥ q · n."""
    return max(1, math.ceil(q * n))


def mecanismo_de(d: Dict[str, Any]) -> Dict[str, Any]:
    """Agregados del mecanismo de la madera de un fichero de ``ejecutar`` (ver el docstring del módulo)."""
    vidas = d["vidas"]
    n = len(vidas)
    res: Dict[str, Any] = {"version": d["version"], "semilla": d["semilla"], "episodios": n, "score": d.get("score"),
                           "latidos_cortados": d.get("latidos_cortados"), "logros": {}}
    for logro in LOGROS_MADERA:
        ts = [float(v["logros"][logro]) if logro in v["logros"] else float("inf") for v in vidas]
        res["logros"][logro] = {"cuartiles": cuartiles(ts), "consiguen": sum(1 for t in ts if t != float("inf"))}
    temprano: Counter = Counter()
    for v in vidas:
        for o in v["origen"][:TEMPRANO]:
            temprano[_conducta(o)] += 1
    res["temprano"] = dict(temprano)
    res["causas"] = dict(Counter(str(v.get("causa_muerte", "desconocida")) for v in vidas))
    return res


def _conducta(origen: str) -> str:
    """La estrategia de «estrategia · verbo» (o «sin candidatos», «sin acción»)."""
    return origen.split(" · ")[0]


def _q(x: float) -> str:
    return "—" if x == float("inf") else f"{x:.0f}"


def mecanismo(rutas: List[str], n_conductas: int = 10) -> int:
    ms = [mecanismo_de(_cargar(r)) for r in rutas]
    print("## Mecanismo de la madera: primer latido (cuartiles 1 · 2 · 3 sobre todos los episodios; «—», cuartil en "
          "los que no lo consiguen) y fracción que lo consigue\n")
    print("| Versión | Semilla | Episodios | Score | Cortados | " + " | ".join(LOGROS_MADERA) + " |")
    print("|---|---|---|---|---|" + "---|" * len(LOGROS_MADERA))
    for m in ms:
        celdas = []
        for logro in LOGROS_MADERA:
            c = m["logros"][logro]
            celdas.append(" · ".join(_q(x) for x in c["cuartiles"]) + f" ({100 * c['consiguen'] / max(1, m['episodios']):.1f} %)")
        print(f"| {m['version']} | {m['semilla']} | {m['episodios']} | {m['score']} | {m['latidos_cortados']} | "
              + " | ".join(celdas) + " |")
    total: Counter = Counter()
    for m in ms:
        total.update(m["temprano"])
    orden = [k for k, _ in total.most_common(n_conductas)]
    print(f"\n## Conducta ganadora en los latidos 1–{TEMPRANO} (% de esos latidos, todos los episodios)\n")
    print("| Versión | Semilla | Latidos | " + " | ".join(orden) + " | resto |")
    print("|---|---|---|" + "---|" * (len(orden) + 1))
    for m in ms:
        tot = sum(m["temprano"].values())
        resto = tot - sum(m["temprano"].get(k, 0) for k in orden)
        print(f"| {m['version']} | {m['semilla']} | {tot} | " + " | ".join(
            f"{100 * m['temprano'].get(k, 0) / max(1, tot):.1f}" for k in orden) + f" | {100 * resto / max(1, tot):.1f} |")
    causas: Counter = Counter()
    for m in ms:
        causas.update(m["causas"])
    corden = [k for k, _ in causas.most_common()]
    print("\n## Muertes por causa (episodios; % del total)\n")
    print("| Versión | Semilla | " + " | ".join(corden) + " |")
    print("|---|---|" + "---|" * len(corden))
    for m in ms:
        print(f"| {m['version']} | {m['semilla']} | " + " | ".join(
            f"{m['causas'].get(k, 0)} ({100 * m['causas'].get(k, 0) / max(1, m['episodios']):.1f})" for k in corden) + " |")
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    sub = p.add_subparsers(dest="orden", required=True)
    e = sub.add_parser("ejecutar")
    e.add_argument("--raiz", required=True)
    e.add_argument("--version", required=True)
    e.add_argument("--semilla", type=int, default=31)
    e.add_argument("--pasos", type=int, default=100000)
    e.add_argument("--salida", required=True)
    r = sub.add_parser("resumir")
    r.add_argument("rutas", nargs="+")
    mec = sub.add_parser("mecanismo")
    mec.add_argument("rutas", nargs="+")
    args = p.parse_args(argv)
    if args.orden == "ejecutar":
        if args.semilla not in (31, 32):
            p.error("el diagnóstico solo usa las semillas de desarrollo 31 y 32")
        ejecutar(args.raiz, args.version, args.semilla, args.pasos, args.salida)
        return 0
    if args.orden == "mecanismo":
        return mecanismo(args.rutas)
    return resumir(args.rutas)


if __name__ == "__main__":
    raise SystemExit(main())
