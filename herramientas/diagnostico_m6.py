"""Diagnóstico de M6 (M6-0, ``docs/historico/DISENO_M6.md``): cómo se reparten las pruebas y el balbuceo. Solo lee; no cambia la conducta.

- **Crafter (pruebas del cuerpo).** Una «prueba» es un latido en que la Acción ejecutada la propone ``explorar``, es un
  MOVER y su objetivo es el primer paso del cuerpo hacia una casilla de una clase no probada (la misma definición que
  ``diagnostico_paso4c.py``, con su copia de la búsqueda; desde M6-3, con ``mapa.mejor_destino``, que da la clase).
  Por cada vida y clase: latidos de prueba, tramos (latidos de
  prueba seguidos de la misma clase; un tramo nuevo empieza si el latido anterior no fue una prueba de esa clase), si la
  clase quedó pisada al final de la vida, y en qué parte de la vida caen las pruebas.
- **MiniGrid (balbuceo de S3).** Cada propuesta del balbuceo de ``PerseguirMetas`` («metas: probar a …»): su par
  (verbo, clase), si la Acción ejecutada del latido es esa propuesta y si, al final del latido, el par queda en
  «intentos» o en «requisitos» (el freno del balbuceo). Por episodio: propuestas, pares distintos y repeticiones.

    python herramientas/diagnostico_m6.py crafter --semilla 31 --salida m6_0_crafter_31.json
    python herramientas/diagnostico_m6.py minigrid --entorno MiniGrid-KeyCorridorS3R2-v0 --semilla 31 --salida m6_0_s3r2_31.json
    python herramientas/diagnostico_m6.py --resumir m6_0_crafter_31.json m6_0_s3r2_31.json
"""

import argparse
import os
import sys
from collections import Counter, defaultdict
from typing import Any, Dict, Iterable, List, Optional, Tuple, cast

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
sys.path.append(os.path.dirname(os.path.abspath(__file__)))   # datos_json (política de datos), junto a esta herramienta
from datos_json import escribir_episodios, leer_json  # noqa: E402


def _verbo(accion: Any) -> str:
    v = accion.carga.get("verbo")
    return str(getattr(v, "value", v))


class Vidas:
    """Lleva la cuenta de la vida (episodio) en curso y del latido dentro de ella."""

    def __init__(self) -> None:
        self.vida = 0
        self.latido = 0
        self.duraciones: List[int] = []


class RegistroCrafter(Vidas):
    def __init__(self) -> None:
        super().__init__()
        self.ultimo: Optional[Tuple[str, Optional[str]]] = None
        self.discrepancias = 0
        self.pruebas: List[Tuple[int, int, str]] = []       # (vida, latido en la vida, clase)
        self.pisadas_fin: List[List[str]] = []

    def instalar(self) -> None:
        import evaluar_minigrid as ev
        from diagnostico_paso4c import _frontera_o_prueba
        from ida.core.latido import Organismo
        from ida.cuerpos.cuadricula import Cuadricula, mapa

        original = Cuadricula.ir_a_la_frontera
        reg = self

        buscar = getattr(mapa, "mejor_destino", None) or _frontera_o_prueba   # M6-3: el cuerpo da la clase probada

        def ir_a_la_frontera(cuerpo: Any, ctx: Any) -> Optional[str]:
            lugar = original(cuerpo, ctx)
            copia = buscar(ctx)
            if (copia[:2] if copia else None) != mapa.ir_a_la_frontera(ctx):
                reg.discrepancias += 1
            reg.ultimo = (lugar, copia[2]) if (lugar is not None and copia is not None) else None
            return lugar

        Cuadricula.ir_a_la_frontera = ir_a_la_frontera   # type: ignore[method-assign]
        vivir = Organismo.vivir

        def vivir_con_gancho(org: Any, n: int, al_latir: Any = None) -> int:
            reg.vida += 1
            reg.latido = 0

            def gancho(o: Any, onda: Any) -> None:
                if al_latir is not None:
                    al_latir(o, onda)
                reg.latido += 1
                accion = onda.ef("Accion").get("Accion")
                if accion is not None and reg.ultimo is not None:
                    lugar, clase = reg.ultimo
                    if (clase is not None and str(ev._origen(onda, accion)).startswith("explorar") and _verbo(accion) == "MOVER"
                            and accion.carga.get("objetivo") == lugar):
                        reg.pruebas.append((reg.vida, reg.latido, clase))
                reg.ultimo = None
            vividos = cast(int, vivir(org, n, al_latir=gancho))
            reg.duraciones.append(reg.latido)
            mem = org.memoria.seccion("cuadricula") if org.memoria.tiene_seccion("cuadricula") else None
            reg.pisadas_fin.append(sorted(getattr(mem, "pisadas", set())))
            return vividos

        Organismo.vivir = vivir_con_gancho   # type: ignore[method-assign]

    def datos(self) -> Dict[str, Any]:
        return {"vidas": self.vida, "duraciones": self.duraciones, "discrepancias": self.discrepancias,
                "pruebas": self.pruebas, "pisadas_fin": self.pisadas_fin}


class RegistroBalbuceo(Vidas):
    def __init__(self) -> None:
        super().__init__()
        self.propuestas: List[Dict[str, Any]] = []
        self._pendientes: List[Dict[str, Any]] = []
        self._anteriores: List[Dict[str, Any]] = []

    def instalar(self) -> None:
        from ida.core.latido import Organismo
        from ida.s3.reaccionar.estrategias.perseguir_metas import PerseguirMetas

        reg = self
        proponer = PerseguirMetas.proponer

        def proponer_con_gancho(est: Any, ctx: Any, verbo: Any, objetivo: str, arousal: float, confianza: float, motivo: str,
                                clase: str = "", **datos: Any) -> None:
            if str(motivo).startswith("metas: probar a ") and verbo in ctx.verbos:
                reg._pendientes.append({"vida": reg.vida, "latido": reg.latido + 1, "verbo": verbo.value, "clase": clase,
                                        "objetivo": objetivo, "cargando": str(ctx.soma.cargando)})
            proponer(est, ctx, verbo, objetivo, arousal, confianza, motivo, clase, **datos)

        PerseguirMetas.proponer = proponer_con_gancho   # type: ignore[method-assign]
        vivir = Organismo.vivir

        def vivir_con_gancho(org: Any, n: int, al_latir: Any = None) -> int:
            reg.vida += 1
            reg.latido = 0
            reg._anteriores = []

            def gancho(o: Any, onda: Any) -> None:
                if al_latir is not None:
                    al_latir(o, onda)
                reg.latido += 1
                accion = onda.ef("Accion").get("Accion")
                req = o.memoria.seccion("requisitos") if o.memoria.tiene_seccion("requisitos") else None
                for p in reg._anteriores:      # lo aprendido del latido anterior ya está en la sección
                    p["en_intentos"] = bool(req is not None and any(v.value == p["verbo"] and c == p["clase"]
                                                                    for v, c in req.intentos))
                    p["en_requisitos"] = bool(req is not None and any(v.value == p["verbo"] and c == p["clase"]
                                                                      for v, c in req.requisitos))
                for p in reg._pendientes:
                    p["ejecutada"] = bool(accion is not None and _verbo(accion) == p["verbo"]
                                          and accion.carga.get("objetivo") == p["objetivo"])
                    reg.propuestas.append(p)
                reg._anteriores, reg._pendientes = reg._pendientes, []
            vividos = cast(int, vivir(org, n, al_latir=gancho))
            reg.duraciones.append(reg.latido)
            return vividos

        Organismo.vivir = vivir_con_gancho   # type: ignore[method-assign]

    def datos(self) -> Dict[str, Any]:
        return {"vidas": self.vida, "duraciones": self.duraciones, "propuestas": self.propuestas}


class RegistroCuriosidad(Vidas):
    """M6-2: la curiosidad del soma (``Soma.curiosidad``) y la intensidad del impulso de exploración, cada ``cada``
    latidos de cada vida."""

    def __init__(self, cada: int) -> None:
        super().__init__()
        self.cada = cada
        self.muestras: List[Tuple[int, int, float, float]] = []    # (vida, latido en la vida, curiosidad, intensidad)

    def instalar(self) -> None:
        from ida.core.latido import Organismo

        reg = self
        vivir = Organismo.vivir

        def vivir_con_gancho(org: Any, n: int, al_latir: Any = None) -> int:
            reg.vida += 1
            reg.latido = 0

            def gancho(o: Any, onda: Any) -> None:
                if al_latir is not None:
                    al_latir(o, onda)
                reg.latido += 1
                if reg.latido == 1 or reg.latido % reg.cada == 0:
                    imp = onda.ef("Impulso").get("exploracion")
                    reg.muestras.append((reg.vida, reg.latido, round(float(getattr(o.soma, "curiosidad", 1.0)), 4),
                                         round(float(imp.carga["intensidad"]), 4) if imp is not None else 0.0))
            vividos = cast(int, vivir(org, n, al_latir=gancho))
            reg.duraciones.append(reg.latido)
            return vividos

        Organismo.vivir = vivir_con_gancho   # type: ignore[method-assign]

    def datos(self) -> Dict[str, Any]:
        return {"vidas": self.vida, "duraciones": self.duraciones, "cada": self.cada, "muestras": self.muestras}


def guardar(ruta: str, datos: Dict[str, Any]) -> None:
    print(f"Guardado en {escribir_episodios(ruta, datos, ensure_ascii=False)}")


def crafter(args: argparse.Namespace) -> int:
    import evaluar_crafter as ec

    reg: Any = RegistroCuriosidad(args.cada) if args.curiosidad else RegistroCrafter()
    reg.instalar()
    res = ec.evaluar(args.pasos, args.semilla, sin_herencia=True, manual="estricto", quiet=True, plazo_logico=40.0,
                     constantes=False)
    guardar(args.salida, {"mundo": "crafter", "modo": "curiosidad" if args.curiosidad else "pruebas", "semilla": args.semilla,
                          "pasos": args.pasos, "score": res.get("score"), "episodios": res.get("episodios"),
                          "tasas_logros": res.get("tasas_logros"),
                          "latidos_cortados": res.get("latidos_cortados"), **reg.datos()})
    return 0


def minigrid(args: argparse.Namespace) -> int:
    import evaluar_minigrid as ev

    reg: Any = RegistroCuriosidad(args.cada) if args.curiosidad else RegistroBalbuceo()
    reg.instalar()
    res = ev.evaluar_entorno(args.entorno, args.episodios, args.semilla, sin_manual=args.sin_manual, plazo_logico=40.0,
                             constantes=False, quiet=True)
    guardar(args.salida, {"mundo": "minigrid", "modo": "curiosidad" if args.curiosidad else "balbuceo", "entorno": args.entorno,
                          "semilla": args.semilla, "episodios": args.episodios,
                          "sin_manual": args.sin_manual, "exitos": res["exitos"], "latidos_cortados": res["latidos_cortados"],
                          **reg.datos()})
    return 0


def _resumir_crafter(d: Dict[str, Any]) -> None:
    pruebas = [tuple(p) for p in d["pruebas"]]
    total_lat = sum(d["duraciones"])
    print(f"\n## Crafter · semilla {d['semilla']}: {d['vidas']} vidas, {total_lat} latidos, {len(pruebas)} latidos de prueba "
          f"({100 * len(pruebas) / max(1, total_lat):.2f} %); discrepancias {d['discrepancias']}; cortados {d['latidos_cortados']}")
    por: Dict[Tuple[int, str], List[int]] = defaultdict(list)
    for vida, lat, clase in pruebas:
        por[(vida, clase)].append(lat)
    clases = sorted({c for _, c in por}, key=lambda c: -sum(len(v) for (_, cc), v in por.items() if cc == c))
    print("| Clase | Latidos | Vidas con prueba | Tramos | Tramos por vida (media; máx.) | Latidos por tramo (media; máx.) "
          "| Vidas en que acabó pisada | Vidas con ≥ 2 tramos |")
    print("|---|---|---|---|---|---|---|---|")
    for c in clases:
        vidas = [(v, sorted(lats)) for (v, cc), lats in por.items() if cc == c]
        tramos_vida, largos = [], []
        for _, lats in vidas:
            n, largo = 0, 0
            prev = None
            for t in lats:
                if prev is None or t != prev + 1:
                    if largo:
                        largos.append(largo)
                    n, largo = n + 1, 0
                largo += 1
                prev = t
            largos.append(largo)
            tramos_vida.append(n)
        pisada = sum(1 for v, _ in vidas if c in d["pisadas_fin"][v - 1])
        print(f"| {c} | {sum(len(lats) for _, lats in vidas)} | {len(vidas)} | {sum(tramos_vida)} | "
              f"{sum(tramos_vida) / len(vidas):.2f}; {max(tramos_vida)} | {sum(largos) / len(largos):.2f}; {max(largos)} | "
              f"{pisada} | {sum(1 for n in tramos_vida if n >= 2)} |")
    # en qué parte de la vida caen las pruebas
    deciles = Counter(min(9, int(10 * (lat - 1) / max(1, d["duraciones"][v - 1]))) for v, lat, _ in pruebas)
    print("Reparto por décimo de la vida (latido / duración de la vida): "
          + ", ".join(f"{10 * k}–{10 * (k + 1)} %: {deciles.get(k, 0)}" for k in range(10)))


def _resumir_balbuceo(d: Dict[str, Any]) -> None:
    props = d["propuestas"]
    etiqueta = "sin manual" if d.get("sin_manual") else "con manual"
    print(f"\n## {d['entorno']} {etiqueta} · semilla {d['semilla']}: {d['vidas']} episodios ({d['exitos']} éxitos), "
          f"{sum(d['duraciones'])} latidos; {len(props)} propuestas del balbuceo; cortados {d['latidos_cortados']}")
    if not props:
        return
    pares = Counter((p["verbo"], p["clase"]) for p in props)
    ejec = sum(1 for p in props if p["ejecutada"])
    print(f"- ejecutadas (la Acción del latido es la propuesta): {ejec} ({100 * ejec / len(props):.1f} %)")
    por_vida: Dict[int, Counter] = defaultdict(Counter)
    for p in props:
        por_vida[p["vida"]][(p["verbo"], p["clase"])] += 1
    distintos = sum(len(c) for c in por_vida.values())
    print(f"- pares (verbo, clase) distintos por episodio, sumados: {distintos}; propuestas que repiten un par ya propuesto "
          f"en el mismo episodio: {len(props) - distintos} ({100 * (len(props) - distintos) / len(props):.1f} %)")
    print("| Verbo | Clase | Propuestas | Ejecutadas | Episodios | Propuestas por episodio (media; máx.) | Tras ejecutarse, "
          "queda en intentos | en requisitos |")
    print("|---|---|---|---|---|---|---|---|")
    for (v, c), n in pares.most_common():
        sel = [p for p in props if p["verbo"] == v and p["clase"] == c]
        eps = [cnt[(v, c)] for cnt in por_vida.values() if (v, c) in cnt]
        ej = [p for p in sel if p["ejecutada"]]
        print(f"| {v} | {c} | {n} | {len(ej)} | {len(eps)} | {sum(eps) / len(eps):.2f}; {max(eps)} | "
              f"{sum(1 for p in ej if p.get('en_intentos'))} | {sum(1 for p in ej if p.get('en_requisitos'))} |")


def _resumir_curiosidad(d: Dict[str, Any]) -> None:
    donde = d.get("entorno", d["mundo"])
    etiqueta = " sin manual" if d.get("sin_manual") else ""
    muestras = d["muestras"]
    print(f"\n## Curiosidad · {donde}{etiqueta} · semilla {d['semilla']}: {d['vidas']} vidas, {sum(d['duraciones'])} latidos")
    # media de la curiosidad por tramo de la vida (latido en la vida), y por décimo de la medición (vidas en orden)
    tramos = [(1, 1), (2, 100), (101, 300), (301, 1000), (1001, 3000), (3001, 10 ** 9)]
    fila = []
    for a, b in tramos:
        xs = [c for _, lat, c, _ in muestras if a <= lat <= b]
        if xs:
            fila.append(f"latidos {a}–{b if b < 10 ** 9 else '∞'}: {sum(xs) / len(xs):.3f} (n = {len(xs)})")
    print("- media por latido de la vida: " + "; ".join(fila))
    n = len(muestras)
    if n >= 10:
        por = [muestras[k * n // 10:(k + 1) * n // 10] for k in range(10)]
        print("- media por décimo de la medición: " + ", ".join(f"{sum(m[2] for m in xs) / len(xs):.3f}" for xs in por if xs))
    xs = [c for _, _, c, _ in muestras]
    print(f"- mínimo {min(xs):.3f}, máximo {max(xs):.3f}, media {sum(xs) / len(xs):.3f}")


def resumir(rutas: Iterable[str]) -> int:
    for ruta in rutas:
        d = leer_json(ruta)
        if d.get("modo") == "curiosidad":
            _resumir_curiosidad(d)
        elif d["mundo"] == "crafter":
            _resumir_crafter(d)
        else:
            _resumir_balbuceo(d)
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    p.add_argument("mundo", nargs="?", choices=("crafter", "minigrid"))
    p.add_argument("--semilla", type=int, default=31)
    p.add_argument("--pasos", type=int, default=100000)
    p.add_argument("--entorno", default="MiniGrid-KeyCorridorS3R2-v0")
    p.add_argument("--episodios", type=int, default=50)
    p.add_argument("--sin-manual", action="store_true")
    p.add_argument("--salida", default=None)
    p.add_argument("--resumir", nargs="+", default=None)
    p.add_argument("--curiosidad", action="store_true", help="M6-2: la curiosidad del soma a lo largo de la vida")
    p.add_argument("--cada", type=int, default=20, help="Con --curiosidad: una muestra cada estos latidos")
    args = p.parse_args(argv)
    if args.resumir:
        return resumir(args.resumir)
    if args.semilla not in (31, 32):
        p.error("el diagnóstico de M6 solo usa las semillas de desarrollo 31 y 32")
    if not args.salida or not args.mundo:
        p.error("faltan el mundo y --salida")
    return crafter(args) if args.mundo == "crafter" else minigrid(args)


if __name__ == "__main__":
    raise SystemExit(main())
