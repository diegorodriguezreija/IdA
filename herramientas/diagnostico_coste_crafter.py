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

**Reparación del 4c, A** (``reparacion``, encargo del 6/12/2026). ``ejecutar`` guarda también, por latido, lo que el
organismo percibía al decidir (lo de delante, retoños y madera del inventario, lo útil al alcance con el criterio de
``Explorar._util``), el motivo de la Acción y, de los candidatos del Tribunal (``onda.notas["evaluados"]``), si había
uno a coger hierba (el intento de recoger un retoño), a poner la mesa o a «coger lo útil» de ``explorar``, y si era el
mejor puntuado. ``reparacion`` da, por versión y semilla: intentos de recoger sobre hierba, retoños y plantas; la
conducta ganadora cuando hay algo útil al alcance o un candidato a coger hierba; el tiempo en la frontera frente al
tiempo cerca de lo útil; lo mismo para la mesa; y, emparejando cada versión con la primera de su semilla, qué gana en
los latidos en que la referencia recoge un retoño y la primera divergencia de cada vida.

    python herramientas/diagnostico_coste_crafter.py reparacion r4c_diag_p3_31.json r4c_diag_4c_31.json ...
"""

import argparse
import math
import os
import random
import re
import sys
from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional, Sequence, Tuple, cast
sys.path.append(os.path.dirname(os.path.abspath(__file__)))   # datos_json (política de datos), junto a esta herramienta
from datos_json import escribir_episodios, leer_json  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
LOGROS = ("collect_wood", "place_table", "make_wood_pickaxe", "make_wood_sword", "collect_sapling")
MADERA = re.compile(r"arbol|wood|place_table|lote mesa")
TRAMOS = ((1, 100), (101, 500), (501, 2000), (2001, 10 ** 9))
LOGROS_MADERA = ("collect_wood", "place_table", "make_wood_pickaxe")
SEMILLAS_DESARROLLO = (31, 32, 33)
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
        vida: Dict[str, Any] = {"origen": [], "madera": [], "explorar": {}, "logros": {}, "motivo": [], "delante": [],
                                "retono": [], "madera_inv": [], "tribunal": [], "util": []}
        vidas.append(vida)

        def gancho(o: Any, onda: Any) -> None:
            if al_latir is not None:
                al_latir(o, onda)
            t = len(vida["origen"]) + 1
            a = onda.ef("Accion").get("Accion")
            origen = _origen(onda, a) if a is not None else "sin acción"
            vida["origen"].append(codigos.setdefault(origen, len(codigos)))
            # Reparación del 4c (A): lo que el organismo percibía al decidir (la Propiocepción «yo» de este latido),
            # el motivo de la Acción, lo útil al alcance y qué candidatos tuvo el Tribunal.
            p = percepcion(onda)
            motivo = _sin_cifras(str(a.carga.get("motivo", ""))) if a is not None else ""
            vida["motivo"].append(codigos.setdefault(motivo, len(codigos)))
            vida["delante"].append(codigos.setdefault(p["delante"], len(codigos)))
            vida["retono"].append(p["retono"])
            vida["madera_inv"].append(p["madera"])
            vida["util"].append(codigos.setdefault(p["util"], len(codigos)))
            vida["tribunal"].append(tribunal(onda.notas.get("evaluados") or []))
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
    real = escribir_episodios(salida, {
        "herramienta": "diagnostico_coste_crafter.py", "version": version, "raiz": raiz, "semilla": semilla,
        "pasos": pasos, "score": res.get("score"), "latidos_cortados": res.get("latidos_cortados"),
        "commit": res.get("commit"), "arbol_limpio": res.get("arbol_limpio"),
        "tasas_logros": res.get("tasas_logros"), "causas_muerte": res.get("causas_muerte"),
        "codigos": {v: k for k, v in codigos.items()}, "vidas": vidas}, ensure_ascii=False)
    print(f"{version}: {len(vidas)} vidas, Score {res.get('score')}, guardado en {real}")


CIFRAS = re.compile(r"-?\d+(?:[.,]\d+)?")
CLASES_TRIBUNAL = ("hierba", "mesa", "util")   # candidatos que se siguen en el Tribunal (reparación del 4c, A)
MESA = re.compile(r"place_table|mesa")


def _sin_cifras(texto: str) -> str:
    """El motivo sin cifras (ids con posición, pasos de ruta), para agruparlo."""
    return CIFRAS.sub("#", texto)[:120]


def percepcion(onda: Any) -> Dict[str, Any]:
    """Lo que el organismo percibía al decidir en este latido: lo de delante, retoños y madera del inventario (la
    Propiocepción «yo», con las claves del juego: ``sapling`` y ``wood``) y lo útil al alcance con el mismo criterio
    que ``Explorar._util`` (un Objeto al alcance con recurso ≥ 0,4 y peligro < 0,3; el de más recurso + novedad), o «»
    si no hay."""
    yo = onda.ev("Propiocepcion").get("yo")
    carga = dict(yo.carga) if yo is not None else {}
    inv = carga.get("inventario") or {}
    delante = (carga.get("cuerpo") or {}).get("delante")
    util = [o for o in onda.ev("Objeto").values()
            if o.rasgo("proximidad") >= 0.9 and o.rasgo("recurso") >= 0.4 and o.rasgo("peligro") < 0.3]
    mejor = max(util, key=lambda o: o.rasgo("recurso") + o.rasgo("novedad")) if util else None
    return {"delante": str(delante.get("clase")) if isinstance(delante, dict) and delante.get("clase") else "",
            "retono": int(float(inv.get("sapling", inv.get("retoño", 0)) or 0)),
            "madera": int(float(inv.get("wood", inv.get("madera", 0)) or 0)),
            "util": mejor.clase if mejor is not None else ""}


def clase_candidato(e: Dict[str, Any]) -> Optional[str]:
    """La clase de un candidato del Tribunal (``onda.notas["evaluados"]``) que sigue el diagnóstico, o None:
    «hierba» (COGER sobre hierba: el intento de recoger un retoño), «mesa» (USAR para poner la mesa) y «util» (la
    propuesta «coger lo útil al alcance» de ``explorar``)."""
    verbo, objetivo, motivo = str(e.get("verbo", "")), str(e.get("objetivo", "")), str(e.get("motivo", ""))
    if verbo == "COGER" and objetivo.startswith("hierba"):
        return "hierba"
    if verbo == "USAR" and MESA.search(objetivo + " " + motivo):
        return "mesa"
    if motivo.startswith("curiosidad: coger"):
        return "util"
    return None


def tribunal(evaluados: Sequence[Dict[str, Any]]) -> int:
    """Codifica, para cada clase de ``CLASES_TRIBUNAL``, si había un candidato de esa clase (1) y si era el mejor
    puntuado (2), o 0, en base 3 (``estado(codigo, clase)`` lo lee). El mejor puntuado es ``evaluados[0]`` (el Tribunal
    los ordena por puntuación; un casi empate lo decide el azar y el acecho puede aplazarlo: no se distingue)."""
    estados = [0] * len(CLASES_TRIBUNAL)
    for i, e in enumerate(evaluados):
        c = clase_candidato(e)
        if c is None:
            continue
        k = CLASES_TRIBUNAL.index(c)
        estados[k] = max(estados[k], 2 if i == 0 else 1)
    return sum(s * 3 ** k for k, s in enumerate(estados))


def estado(codigo: int, clase: str) -> int:
    """0: sin candidato de ``clase``; 1: lo había y no era el mejor; 2: era el mejor (ver ``tribunal``)."""
    return (codigo // 3 ** CLASES_TRIBUNAL.index(clase)) % 3


def _cargar(ruta: str) -> Dict[str, Any]:
    d = leer_json(ruta)
    cod = {int(k): v for k, v in d["codigos"].items()}
    for v in d["vidas"]:
        v["origen"] = [cod[c] for c in v["origen"]]
        for campo in ("motivo", "delante", "util"):
            if campo in v:
                v[campo] = [cod[c] for c in v[campo]]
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


MADERA_MESA = 1   # madera para la mesa; ``ejecutar`` no la usa. Se lee de crafter (``_madera_mesa``) al resumir.


def _madera_mesa() -> int:
    try:
        import crafter
        return int(crafter.constants.place["table"]["uses"]["wood"])
    except Exception:          # sin crafter instalado (tests): el valor por defecto
        return MADERA_MESA


def _tipo_explorar(v: Dict[str, Any], t: int) -> str:
    return str(v["explorar"].get(t, ""))


def cantidades(d: Dict[str, Any], madera_mesa: int) -> Dict[str, Any]:
    """Cantidades del diagnóstico de la reparación del 4c (A) para un fichero de ``ejecutar`` (versión y semilla).
    Latidos ``t`` = 1…n de cada vida; lo percibido es el del latido (antes de actuar). Un retoño recogido en ``t`` es
    una subida del inventario de ``t`` a ``t + 1``; una planta puesta, una bajada con la acción USAR."""
    r: Dict[str, Any] = {"version": d["version"], "semilla": d["semilla"], "episodios": len(d["vidas"]),
                         "score": d.get("score"), "latidos_cortados": d.get("latidos_cortados")}
    lat = 0
    c: Counter = Counter()
    gana_hierba_pierde: Counter = Counter()   # quién gana cuando había candidato a coger hierba y no fue el mejor
    gana_util: Counter = Counter()            # quién gana cuando hay algo útil al alcance (percepción)
    gana_mesa_pierde: Counter = Counter()
    gana_mesa_posible: Counter = Counter()
    for v in d["vidas"]:
        n = len(v["origen"])
        lat += n
        mesa_hecha = v["logros"].get("place_table", 10 ** 9)
        for i in range(n):
            t = i + 1
            o = v["origen"][i]
            verbo = o.split(" · ")[-1]
            est = _conducta(o)
            delante = v["delante"][i]
            if verbo == "COGER" and delante == "hierba":
                c["intentos_hierba"] += 1
                c[f"intentos_hierba · {est}"] += 1
            if i + 1 < n:
                if v["retono"][i + 1] > v["retono"][i]:
                    c["retonos"] += 1
                elif v["retono"][i + 1] < v["retono"][i] and verbo == "USAR":
                    c["plantas"] += 1
            tr = v["tribunal"][i]
            h = estado(tr, "hierba")
            if h:
                c["cand_hierba"] += 1
                if h == 2:
                    c["cand_hierba_mejor"] += 1
                else:
                    gana_hierba_pierde[o] += 1
                    tipo_e = _tipo_explorar(v, t) if o == "explorar · MOVER" else ""
                    c[f"pierde_hierba · {est}" + (f": {tipo_e}" if tipo_e else "")] += 1
            if v["util"][i]:
                c["util"] += 1
                gana_util[est] += 1
            tipo = _tipo_explorar(v, t)
            if tipo:
                c[f"explorar_{tipo}"] += 1
            if t <= mesa_hecha and v["madera_inv"][i] >= madera_mesa:   # el latido en que la pone, incluido
                c["mesa_posible"] += 1
                gana_mesa_posible[est] += 1
                m = estado(tr, "mesa")
                if m:
                    c["cand_mesa"] += 1
                    if m == 2:
                        c["cand_mesa_mejor"] += 1
                    else:
                        gana_mesa_pierde[o] += 1
    r.update({"latidos": lat, "c": dict(c), "gana_hierba_pierde": dict(gana_hierba_pierde),
              "gana_util": dict(gana_util), "gana_mesa_pierde": dict(gana_mesa_pierde),
              "gana_mesa_posible": dict(gana_mesa_posible)})
    n = max(1, len(d["vidas"]))
    r["frac_logro"] = {lg: 100 * sum(1 for v in d["vidas"] if lg in v["logros"]) / n
                       for lg in ("collect_sapling", "place_plant", "place_table", "collect_wood")}
    return r


def emparejados(ref: Dict[str, Any], nueva: Dict[str, Any]) -> Dict[str, Any]:
    """Hipótesis de A: en los latidos en que ``ref`` recoge un retoño, qué gana en ``nueva`` en el mismo latido de la
    misma vida (el mundo de la vida ``g`` es el mismo en las dos: sin herencia), y la primera divergencia de cada vida
    (primer latido con otra estrategia, verbo o motivo): qué ganaba en cada versión."""
    gana: Counter = Counter()
    sin_latido = 0
    diverg: Counter = Counter()
    diverg_nueva: Counter = Counter()
    lat_div: List[int] = []
    for vr, vn in zip(ref["vidas"], nueva["vidas"], strict=False):   # vidas comunes
        for i in range(len(vr["origen"]) - 1):
            if vr["retono"][i + 1] > vr["retono"][i]:
                if i < len(vn["origen"]):
                    gana[vn["origen"][i]] += 1
                else:
                    sin_latido += 1
        m = min(len(vr["origen"]), len(vn["origen"]))
        k = next((i for i in range(m) if (vr["origen"][i], vr["motivo"][i]) != (vn["origen"][i], vn["motivo"][i])), None)
        if k is not None:
            lat_div.append(k + 1)
            diverg[(vr["origen"][k], vn["origen"][k])] += 1
            diverg_nueva[_conducta(vn["origen"][k])] += 1
    return {"gana": dict(gana), "sin_latido": sin_latido, "divergencias": diverg, "diverg_nueva": diverg_nueva,
            "lat_div": sorted(lat_div), "vidas": min(len(ref["vidas"]), len(nueva["vidas"]))}


def _pct(a: float, b: float) -> str:
    return f"{100 * a / b:.1f}" if b else "—"


def _por_mil(a: float, b: float) -> str:
    return f"{1000 * a / b:.2f}" if b else "—"


def _top(cnt: Dict[Any, int], k: int = 4) -> str:
    tot = sum(cnt.values())
    return "; ".join(f"{key} {_pct(n, tot)} %" for key, n in Counter(cnt).most_common(k)) if tot else "—"


def _tasa_vidas(vidas: List[Dict[str, Any]], clave: str, base: str, mm: int) -> float:
    """``clave`` por mil latidos (``base`` = «latidos») o el % de vidas con el logro ``clave`` (``base`` = «vidas»)."""
    if base == "vidas":
        return 100 * sum(1 for v in vidas if clave in v["logros"]) / max(1, len(vidas))
    q = cantidades({"version": "", "semilla": 0, "vidas": vidas}, mm)
    return 1000 * q["c"].get(clave, 0) / max(1, q["latidos"])


def diferencia_bootstrap(ref: Dict[str, Any], nueva: Dict[str, Any], clave: str, base: str, mm: int,
                         replicas: int = 1000) -> Tuple[float, float, float]:
    """Diferencia (nueva − ref) de ``_tasa_vidas`` y su IC 95 % por percentiles, remuestreando vidas en cada versión."""
    rng = random.Random(0)
    dif = _tasa_vidas(nueva["vidas"], clave, base, mm) - _tasa_vidas(ref["vidas"], clave, base, mm)
    ds = sorted(_tasa_vidas([rng.choice(nueva["vidas"]) for _ in nueva["vidas"]], clave, base, mm)
                - _tasa_vidas([rng.choice(ref["vidas"]) for _ in ref["vidas"]], clave, base, mm) for _ in range(replicas))
    return dif, ds[int(0.025 * replicas)], ds[min(replicas - 1, int(0.975 * replicas))]


def reparacion(rutas: List[str]) -> int:
    """Tablas del diagnóstico de la reparación del 4c (A). ``rutas``: ficheros de ``ejecutar``; se emparejan por semilla
    la primera versión (referencia) con cada una de las demás."""
    mm = _madera_mesa()
    ds = [_cargar(r) for r in rutas]
    qs = [cantidades(d, mm) for d in ds]
    print(f"## Reparación del 4c · A: cantidades por versión y semilla (latidos de todas las vidas; madera para la mesa: {mm})\n")
    print("| Versión | Semilla | Vidas | Latidos | Score | Cortados | collect_sapling (% vidas) | place_plant (% vidas) | "
          "place_table (% vidas) | Intentos de recoger sobre hierba (‰ latidos) | Retoños recogidos (‰) | Plantas puestas (‰) |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for q in qs:
        c, lat = q["c"], q["latidos"]
        f = q["frac_logro"]
        print(f"| {q['version']} | {q['semilla']} | {q['episodios']} | {lat} | {q['score']} | {q['latidos_cortados']} | "
              f"{f['collect_sapling']:.1f} | {f['place_plant']:.1f} | {f['place_table']:.1f} | "
              f"{_por_mil(c.get('intentos_hierba', 0), lat)} | {_por_mil(c.get('retonos', 0), lat)} | "
              f"{_por_mil(c.get('plantas', 0), lat)} |")
    print("\n### Intentos de recoger sobre hierba por estrategia (‰ latidos)\n")
    ests = sorted({k.split(" · ", 1)[1] for q in qs for k in q["c"] if k.startswith("intentos_hierba · ")})
    print("| Versión | Semilla | " + " | ".join(ests) + " |")
    print("|---|---|" + "---|" * len(ests))
    for q in qs:
        print(f"| {q['version']} | {q['semilla']} | " + " | ".join(
            _por_mil(q["c"].get(f"intentos_hierba · {e}", 0), q["latidos"]) for e in ests) + " |")
    print("\n### Tribunal: candidato a coger hierba (lo útil al alcance para el retoño)\n")
    print("| Versión | Semilla | Latidos con candidato (% latidos) | Es el mejor puntuado (% de esos) | "
          "Cuando no lo es, gana (% de esos latidos) |")
    print("|---|---|---|---|---|")
    for q in qs:
        c, lat = q["c"], q["latidos"]
        print(f"| {q['version']} | {q['semilla']} | {_pct(c.get('cand_hierba', 0), lat)} | "
              f"{_pct(c.get('cand_hierba_mejor', 0), c.get('cand_hierba', 0))} | {_top(q['gana_hierba_pierde'])} |")
    print("\n### Conducta ganadora cuando hay algo útil al alcance (Objeto al alcance con recurso ≥ 0,4 y peligro < 0,3)\n")
    print("| Versión | Semilla | Latidos con algo útil al alcance (% latidos) | Gana (% de esos latidos) |")
    print("|---|---|---|---|")
    for q in qs:
        print(f"| {q['version']} | {q['semilla']} | {_pct(q['c'].get('util', 0), q['latidos'])} | {_top(q['gana_util'], 5)} |")
    print("\n### Tiempo en la frontera frente a tiempo cerca de lo útil (% latidos)\n")
    print("| Versión | Semilla | explorar · MOVER: frontera | prueba | vecino | Algo útil al alcance | "
          "Candidato a coger hierba |")
    print("|---|---|---|---|---|---|---|")
    for q in qs:
        c, lat = q["c"], q["latidos"]
        print(f"| {q['version']} | {q['semilla']} | {_pct(c.get('explorar_frontera', 0), lat)} | "
              f"{_pct(c.get('explorar_prueba', 0), lat)} | {_pct(c.get('explorar_vecino', 0), lat)} | "
              f"{_pct(c.get('util', 0), lat)} | {_pct(c.get('cand_hierba', 0), lat)} |")
    print(f"\n### La mesa: latidos con madera ≥ {mm} y aún sin mesa en la vida\n")
    print("| Versión | Semilla | Latidos así (por vida) | Con candidato a poner la mesa (% de esos) | Es el mejor (% con "
          "candidato) | Gana en esos latidos (%) | Cuando el candidato no es el mejor, gana (%) |")
    print("|---|---|---|---|---|---|---|")
    for q in qs:
        c = q["c"]
        print(f"| {q['version']} | {q['semilla']} | {c.get('mesa_posible', 0) / max(1, q['episodios']):.1f} | "
              f"{_pct(c.get('cand_mesa', 0), c.get('mesa_posible', 0))} | "
              f"{_pct(c.get('cand_mesa_mejor', 0), c.get('cand_mesa', 0))} | {_top(q['gana_mesa_posible'])} | "
              f"{_top(q['gana_mesa_pierde'])} |")
    ref_por_semilla: Dict[Any, Dict[str, Any]] = {}
    for d in ds:
        ref_por_semilla.setdefault(d["semilla"], d)
    print("\n### Hipótesis: en los latidos en que la referencia recoge un retoño, qué gana en la otra versión (mismo "
          "latido de la misma vida)\n")
    print("| Semilla | Referencia → versión | Latidos | Gana en la versión (%) | Vida ya acabada |")
    print("|---|---|---|---|---|")
    pares = [(ref_por_semilla[d["semilla"]], d) for d in ds if d is not ref_por_semilla[d["semilla"]]]
    emp = [(r, d, emparejados(r, d)) for r, d in pares]
    for r, d, e in emp:
        print(f"| {d['semilla']} | {r['version']} → {d['version']} | {sum(e['gana'].values())} | {_top(e['gana'], 5)} | "
              f"{e['sin_latido']} |")
    print("\n### Primera divergencia de cada vida (primer latido con otra estrategia, verbo o motivo)\n")
    print("| Semilla | Referencia → versión | Vidas que divergen / comunes | Latido (cuartiles) | Gana en la versión (%) | "
          "Pares más frecuentes (referencia → versión) |")
    print("|---|---|---|---|---|---|")
    for r, d, e in emp:
        qd = " · ".join(_q(x) for x in cuartiles([float(x) for x in e["lat_div"]]))
        pares_txt = "; ".join(f"{a} → {b} ({n})" for (a, b), n in e["divergencias"].most_common(3))
        print(f"| {d['semilla']} | {r['version']} → {d['version']} | {len(e['lat_div'])} / {e['vidas']} | {qd} | "
              f"{_top(e['diverg_nueva'], 4)} | {pares_txt} |")
    print("\n### Quién gana al candidato de coger hierba (‰ de todos los latidos; explorar · MOVER por tipo)\n")
    claves = sorted({k for q in qs for k in q["c"] if k.startswith("pierde_hierba · ")},
                    key=lambda k: -sum(q["c"].get(k, 0) for q in qs))
    print("| Versión | Semilla | " + " | ".join(k.split(" · ", 1)[1] for k in claves) + " | total |")
    print("|---|---|" + "---|" * (len(claves) + 1))
    for q in qs:
        tot = sum(q["c"].get(k, 0) for k in claves)
        print(f"| {q['version']} | {q['semilla']} | " + " | ".join(_por_mil(q["c"].get(k, 0), q["latidos"]) for k in claves)
              + f" | {_por_mil(tot, q['latidos'])} |")
    print("\n### Diferencia por semilla (versión − referencia) con IC 95 % bootstrap por vidas (1000 réplicas, semilla 0)\n")
    print("| Semilla | Referencia → versión | Intentos sobre hierba (‰ latidos) | Candidato a coger hierba es el mejor "
          "(‰ latidos) | Retoños recogidos (‰ latidos) | collect_sapling (% vidas) |")
    print("|---|---|---|---|---|---|")
    for r, d, _ in emp:
        celdas = []
        for clave, base in (("intentos_hierba", "latidos"), ("cand_hierba_mejor", "latidos"), ("retonos", "latidos"),
                            ("collect_sapling", "vidas")):
            dif, lo, hi = diferencia_bootstrap(r, d, clave, base, mm)
            celdas.append(f"{dif:+.2f} [{lo:+.2f}; {hi:+.2f}]")
        print(f"| {d['semilla']} | {r['version']} → {d['version']} | " + " | ".join(celdas) + " |")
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
    rep = sub.add_parser("reparacion")
    rep.add_argument("rutas", nargs="+")
    args = p.parse_args(argv)
    if args.orden == "ejecutar":
        if args.semilla not in SEMILLAS_DESARROLLO:
            p.error("el diagnóstico solo usa las semillas de desarrollo 31, 32 y 33")
        ejecutar(args.raiz, args.version, args.semilla, args.pasos, args.salida)
        return 0
    if args.orden == "mecanismo":
        return mecanismo(args.rutas)
    if args.orden == "reparacion":
        return reparacion(args.rutas)
    return resumir(args.rutas)


if __name__ == "__main__":
    raise SystemExit(main())
