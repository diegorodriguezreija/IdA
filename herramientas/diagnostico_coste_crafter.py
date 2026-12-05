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

M6c (A2), atribución por mecanismo (``divergencia``; la primera versión es la referencia, ``main``)::

    python herramientas/diagnostico_coste_crafter.py divergencia coste_main_31.json coste_m6c_31.json

Por vida (la vida ``g`` es el mismo mundo en las dos versiones, sin herencia), el primer latido en que la Acción ejecutada
(verbo y objetivo) difiere y quién la propuso en la otra versión (estrategia, impulso, verbo; tipo de paso de ``explorar``;
balbuceo, motivo «metas: probar a …»), clasificado por pieza: el balbuceo de curiosidad o la Estrategia ``estudiar`` al
servicio de la intención «saber» (M6b; las piezas M6-1, M6-1b, M6-2 y M6-2b solo actúan a través de ella en Crafter), la
exploración espacial del 4c (frontera o prueba) u otra. Se anota también qué cambió antes que la Acción: la intensidad de
«saber», el conjunto de estrategias activas o el estado del azar del organismo. Tabla por pieza: vidas cuya primera
divergencia gana, y Score y logros vigilados de esas vidas en las dos versiones.
"""

import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional, cast

AQUI = os.path.dirname(os.path.abspath(__file__))
LOGROS = ("collect_wood", "place_table", "make_wood_pickaxe", "make_wood_sword", "collect_sapling")
MADERA = re.compile(r"arbol|wood|place_table|lote mesa")
TRAMOS = ((1, 100), (101, 500), (501, 2000), (2001, 10 ** 9))
VIGILADOS = ("collect_sapling", "place_plant", "make_wood_pickaxe", "make_wood_sword")


def ejecutar(raiz: str, version: str, semilla: int, pasos: int, salida: str) -> None:
    raiz = os.path.abspath(raiz)
    sys.path[:0] = [raiz, os.path.join(raiz, "herramientas")]
    import evaluar_crafter as ec
    from evaluar_minigrid import _origen
    from ida.core.latido import Organismo
    from ida.cuerpos.cuadricula import Cuadricula

    sys.path.append(AQUI)
    estado: Dict[str, Any] = {"ultimo": None}
    if hasattr(Cuadricula, "ir_a_la_frontera"):       # desde el paso 4 (B2); main no lo tiene
        from diagnostico_paso4c import _frontera_o_prueba

        original = Cuadricula.ir_a_la_frontera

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
        vida: Dict[str, Any] = {"origen": [], "madera": [], "explorar": {}, "logros": {},
                                "acc": [], "gana": [], "est": [], "saber": [], "azar": []}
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
            # M6c (A2): canales para la divergencia frente a la referencia
            if a is not None:
                c = a.carga
                verbo = getattr(c.get("verbo"), "value", c.get("verbo"))
                vida["acc"].append(codigos.setdefault(f"acc:{verbo} {c.get('objetivo')}", len(codigos)))
                est_id = (c.get("origen") or {}).get("estrategia", "")
                est = onda.estrategias.get(est_id) if est_id else None
                quien = (f"{est.carga.get('nombre')}:{est.carga.get('impulso')}" if est is not None
                         else (str(est_id).split(":")[0] if est_id else str(c.get("motivo", "?"))[:30]))
                if str(c.get("motivo", "")).startswith("metas: probar a "):
                    quien += " (probar)"
                vida["gana"].append(codigos.setdefault(f"gana:{quien} · {verbo}", len(codigos)))
            else:
                vida["acc"].append(codigos.setdefault("acc:—", len(codigos)))
                vida["gana"].append(codigos.setdefault("gana:sin acción", len(codigos)))
            activas = sorted(f"{p.sistema}:{p.carga.get('impulso')}:{p.carga.get('nombre')}" for p in onda.estrategias.values())
            vida["est"].append(codigos.setdefault("est:" + "|".join(activas), len(codigos)))
            sab = onda.ef("Intencion").get("saber")
            vida["saber"].append(round(float(sab.carga["intensidad"]), 4) if sab is not None else -1.0)
            vida["azar"].append(hash(o.azar._rng.getstate()) % (2 ** 31))
            for logro in o.mundo.logros():
                vida["logros"].setdefault(logro, t)
        return cast(int, vivir(org, n, al_latir=gancho))

    Organismo.vivir = vivir_con_gancho   # type: ignore[method-assign]
    res = ec.evaluar(pasos, semilla, sin_herencia=True, manual="estricto", quiet=True, plazo_logico=40.0, constantes=False)
    with open(salida, "w", encoding="utf-8") as f:
        json.dump({"herramienta": "diagnostico_coste_crafter.py", "version": version, "raiz": raiz, "semilla": semilla,
                   "pasos": pasos, "score": res.get("score"), "latidos_cortados": res.get("latidos_cortados"),
                   "tasas_logros": res.get("tasas_logros"), "codigos": {v: k for k, v in codigos.items()},
                   "vidas": vidas}, f, ensure_ascii=False)
    print(f"{version}: {len(vidas)} vidas, Score {res.get('score')}, guardado en {salida}")


def _cargar(ruta: str) -> Dict[str, Any]:
    with open(ruta, encoding="utf-8") as f:
        d = json.load(f)
    cod = {int(k): v for k, v in d["codigos"].items()}
    for v in d["vidas"]:
        v["origen"] = [cod[c] for c in v["origen"]]
        for canal in ("acc", "gana", "est"):
            if canal in v:
                v[canal] = [cod[c] for c in v[canal]]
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


def _primera(a: List[Any], b: List[Any]) -> Optional[int]:
    """Índice (desde 0) del primer elemento distinto, o el final de la más corta si una acaba antes; None si son iguales."""
    for i, (x, y) in enumerate(zip(a, b, strict=False)):
        if x != y:
            return i
    return None if len(a) == len(b) else min(len(a), len(b))


def _pieza(gana: str, tipo: Optional[str]) -> str:
    """La pieza a la que se atribuye la Acción que gana en la otra versión en el latido de la divergencia."""
    gana = gana.removeprefix("gana:")
    if ":saber" in gana and "perseguir_metas" in gana:
        return "«saber»: balbuceo de curiosidad (M6b)"
    if ":saber" in gana:
        return "«saber»: " + gana.split(":")[0]
    if gana.startswith("explorar") and tipo in ("frontera", "prueba"):
        return f"exploración espacial del 4c ({tipo})"
    if "(probar)" in gana:
        return "balbuceo de G3-b"
    return "otra"


def _score_vidas(vidas: List[Dict[str, Any]], logros: List[str]) -> float:
    from resumen_evaluacion import _score

    return _score([100.0 * sum(1 for v in vidas if lg in v["logros"]) / len(vidas) for lg in logros]) if vidas else 0.0


def divergencia(rutas: List[str]) -> int:
    sys.path.append(AQUI)
    ref, otra = _cargar(rutas[0]), _cargar(rutas[1])
    logros = sorted(set(ref.get("tasas_logros") or {}) | set(otra.get("tasas_logros") or {}))
    n = min(len(ref["vidas"]), len(otra["vidas"]))
    print(f"## M6c (A2) · primera divergencia por vida · {otra['version']} frente a {ref['version']}, semilla {ref['semilla']}, "
          f"{n} vidas comunes\n")
    grupos: Dict[str, List[int]] = defaultdict(list)
    antes: Counter = Counter()
    latidos: Dict[str, List[int]] = defaultdict(list)
    for g in range(n):
        a, b = ref["vidas"][g], otra["vidas"][g]
        t = _primera(a["acc"], b["acc"])
        if t is None:
            grupos["sin divergencia"].append(g)
            continue
        if t >= len(b["gana"]):
            pieza = "la vida acaba antes en " + otra["version"]
        else:
            pieza = _pieza(b["gana"][t], b["explorar"].get(t + 1))
            if pieza == "otra":
                pieza = "otra: " + b["gana"][t].removeprefix("gana:").replace("explorar:exploracion", "explorar (vecino)")
        grupos[pieza].append(g)
        latidos[pieza].append(t + 1)
        previos = [nombre for nombre, canal in (("«saber»", "saber"), ("estrategias", "est"), ("azar", "azar"))
                   if (u := _primera(a[canal], b[canal])) is not None and u < t]
        antes[" + ".join(previos) or "nada"] += 1
    print(f"| Pieza que gana el primer latido distinto en {otra['version']} | Vidas | Latido (mediana) | "
          f"Score {ref['version']} | Score {otra['version']} | " + " | ".join(VIGILADOS) + " |")
    print("|---|---|---|---|---|" + "---|" * len(VIGILADOS))
    for pieza, gs in sorted(grupos.items(), key=lambda kv: -len(kv[1])):
        va, vb = [ref["vidas"][g] for g in gs], [otra["vidas"][g] for g in gs]
        ts = sorted(latidos[pieza])
        med = str(ts[len(ts) // 2]) if ts else "—"
        celdas = [f"{100 * sum(lg in v['logros'] for v in va) / len(va):.0f} → {100 * sum(lg in v['logros'] for v in vb) / len(vb):.0f}"
                  for lg in VIGILADOS]
        print(f"| {pieza} | {len(gs)} | {med} | {_score_vidas(va, logros):.2f} | {_score_vidas(vb, logros):.2f} | "
              + " | ".join(celdas) + " |")
    print(f"\nScore de las {n} vidas comunes: {ref['version']} {_score_vidas(ref['vidas'][:n], logros):.2f}, "
          f"{otra['version']} {_score_vidas(otra['vidas'][:n], logros):.2f} (logros: % de vidas, {ref['version']} → "
          f"{otra['version']})\n")
    print("| Qué cambió antes que la Acción (vidas con divergencia) | Vidas |\n|---|---|")
    for k, c in antes.most_common():
        print(f"| {k} | {c} |")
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
    dv = sub.add_parser("divergencia")
    dv.add_argument("rutas", nargs=2)
    args = p.parse_args(argv)
    if args.orden == "ejecutar":
        if args.semilla not in (31, 32):
            p.error("el diagnóstico solo usa las semillas de desarrollo 31 y 32")
        ejecutar(args.raiz, args.version, args.semilla, args.pasos, args.salida)
        return 0
    if args.orden == "divergencia":
        return divergencia(args.rutas)
    return resumir(args.rutas)


if __name__ == "__main__":
    raise SystemExit(main())
