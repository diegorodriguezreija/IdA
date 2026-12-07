"""Diagnóstico del paso 4c (A2): latidos que gana una prueba de C1 (paso 4b, probar lo no probado) y de qué clases.

Una «prueba» es un latido en que la Acción ejecutada la propone ``explorar``, es un MOVER y su objetivo es el lugar que
el cuerpo dio como primer paso hacia una casilla de una clase no probada (``Cuadricula.ir_a_la_frontera``, rama de C1).
Para saber si el destino era una prueba y de qué clase, la herramienta repite la búsqueda del cuerpo
(``_frontera_o_prueba``, la misma que ``ida/cuerpos/cuadricula/mapa.py``, que además devuelve el destino) y comprueba que
da el mismo primer paso. No cambia la conducta: solo lee.

Reparte las clases probadas en dos grupos: las que el manual del mundo describe (cualquier hecho del manual en el que la
clase aparece como valor) y las que no.

    python herramientas/diagnostico_paso4c.py crafter --semilla 31 --pasos 100000 --salida a2_crafter_31.json
    python herramientas/diagnostico_paso4c.py minigrid --entorno MiniGrid-KeyCorridorS3R2-v0 --semilla 31 --episodios 50 --salida a2_s3r2_31.json
    python herramientas/diagnostico_paso4c.py --resumir a2_crafter_31.json a2_s3r2_31.json a2_s3r2_32.json
"""

import argparse
import os
import sys
from collections import Counter
from typing import Any, Dict, Iterable, List, Optional, Set, Tuple, cast

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
sys.path.append(os.path.dirname(os.path.abspath(__file__)))   # datos_json (política de datos), junto a esta herramienta
from datos_json import escribir_episodios, leer_json  # noqa: E402

Pos = Tuple[int, int]


def valores_del_manual(manual: Dict[str, Any]) -> Set[str]:
    """Todas las cadenas que aparecen como valor en algún hecho del manual."""
    salida: Set[str] = set()

    def recorrer(x: Any) -> None:
        if isinstance(x, str):
            salida.add(x)
        elif isinstance(x, dict):
            for v in x.values():
                recorrer(v)
        elif isinstance(x, (list, tuple)):
            for v in x:
                recorrer(v)

    recorrer(manual.get("hechos", []))
    return salida


def _frontera_o_prueba(ctx: Any) -> Optional[Tuple[Pos, int, Optional[str]]]:
    """Copia de ``mapa.ir_a_la_frontera`` que devuelve también la clase probada (None si el destino es la frontera)."""
    from ida.cuerpos.cuadricula.mapa import MAX_RUTA_MAPA, VECINAS, _pos_propia
    from ida.cuerpos.cuadricula.memoria import MapaCuadricula

    if not ctx.memoria.tiene_seccion("cuadricula"):
        return None
    mem = cast(MapaCuadricula, ctx.memoria.seccion("cuadricula"))
    aqui = _pos_propia(ctx)
    if aqui is None or not ctx.con_experiencia or not mem.casillas:
        return None

    def frontera(p: Pos) -> bool:
        return any((p[0] + dx, p[1] + dy) not in mem.casillas for dx, dy in VECINAS)

    def probar(p: Pos) -> bool:
        clase = mem.casillas.get(p)
        return mem.no_probada(clase) and not ctx.memoria.peligrosa(str(clase))

    al_lado = next(((aqui[0] + dx, aqui[1] + dy) for dx, dy in VECINAS if probar((aqui[0] + dx, aqui[1] + dy))), None)
    if al_lado is not None:
        return al_lado, 1, mem.casillas.get(al_lado)
    if frontera(aqui):
        return None
    previo: Dict[Pos, Pos] = {}
    cola, d, llegada, clase = [aqui], 0, None, None
    while cola and llegada is None and d < MAX_RUTA_MAPA:
        d += 1
        siguiente = []
        for x, y in cola:
            for dx, dy in VECINAS:
                v = (x + dx, y + dy)
                if v in previo or v == aqui:
                    continue
                if probar(v):
                    previo[v], llegada, clase = (x, y), v, mem.casillas.get(v)
                    break
                if mem.transitable(mem.casillas.get(v)) is not True:
                    continue
                previo[v] = (x, y)
                if frontera(v):
                    llegada = v
                    break
                siguiente.append(v)
            if llegada is not None:
                break
        cola = siguiente
    if llegada is None:
        return None
    primero = llegada
    while previo[primero] != aqui:
        primero = previo[primero]
    return primero, d, clase


class Registro:
    """Instala los ganchos: el destino del cuerpo en cada latido y la Acción ejecutada."""

    def __init__(self) -> None:
        self.ultimo: Optional[Tuple[str, Optional[str]]] = None     # (id del lugar del primer paso, clase probada)
        self.pruebas: Counter = Counter()        # clase -> latidos que gana una prueba
        self.latidos = 0
        self.discrepancias = 0

    def instalar(self) -> None:
        import evaluar_minigrid as ev
        from ida.core.latido import Organismo
        from ida.cuerpos.cuadricula import Cuadricula, mapa

        original = Cuadricula.ir_a_la_frontera
        registro = self

        def ir_a_la_frontera(cuerpo: Any, ctx: Any) -> Optional[str]:
            lugar = original(cuerpo, ctx)
            copia = _frontera_o_prueba(ctx)
            real = mapa.ir_a_la_frontera(ctx)
            if (copia[:2] if copia else None) != real:
                registro.discrepancias += 1
            registro.ultimo = (lugar, copia[2]) if (lugar is not None and copia is not None) else None
            return lugar

        Cuadricula.ir_a_la_frontera = ir_a_la_frontera   # type: ignore[method-assign]
        vivir = Organismo.vivir

        def vivir_con_gancho(org: Any, n: int, al_latir: Any = None) -> int:
            def gancho(o: Any, onda: Any) -> None:
                if al_latir is not None:
                    al_latir(o, onda)
                registro.latidos += 1
                accion = onda.ef("Accion").get("Accion")
                if accion is not None and registro.ultimo is not None:
                    lugar, clase = registro.ultimo
                    verbo = getattr(accion.carga.get("verbo"), "value", accion.carga.get("verbo"))
                    if (clase is not None and str(ev._origen(onda, accion)).startswith("explorar") and verbo == "MOVER"
                            and accion.carga.get("objetivo") == lugar):
                        registro.pruebas[clase] += 1
                registro.ultimo = None
            return cast(int, vivir(org, n, al_latir=gancho))

        Organismo.vivir = vivir_con_gancho   # type: ignore[method-assign]


def guardar(ruta: str, datos: Dict[str, Any]) -> None:
    print(f"Guardado en {escribir_episodios(ruta, datos, ensure_ascii=False, indent=1)}")


def crafter(args: argparse.Namespace) -> int:
    import evaluar_crafter as ec
    from ida.mundos import cargar

    manual = valores_del_manual(cargar("crafter")(vista="oficial", manual="estricto").manual())
    reg = Registro()
    reg.instalar()
    res = ec.evaluar(args.pasos, args.semilla, sin_herencia=True, manual="estricto", quiet=True, plazo_logico=40.0,
                     constantes=False)
    guardar(args.salida, {"mundo": "crafter", "semilla": args.semilla, "pasos": args.pasos, "latidos": reg.latidos,
                          "latidos_cortados": res.get("latidos_cortados"), "discrepancias": reg.discrepancias,
                          "pruebas": dict(reg.pruebas), "descritas": sorted(c for c in reg.pruebas if c in manual)})
    return 0


def minigrid(args: argparse.Namespace) -> int:
    import evaluar_minigrid as ev
    from ida.mundos.minigrid import MundoMiniGrid

    m = MundoMiniGrid(entorno=args.entorno)
    m.reiniciar(args.semilla)
    manual = valores_del_manual(m.manual())     # el manual estricto con las metas de un episodio de la tarea
    m.cerrar()
    reg = Registro()
    reg.instalar()
    res = ev.evaluar_entorno(args.entorno, args.episodios, args.semilla, plazo_logico=40.0, constantes=False, quiet=True)
    guardar(args.salida, {"mundo": "minigrid", "entorno": args.entorno, "semilla": args.semilla, "episodios": args.episodios,
                          "exitos": res["exitos"], "latidos": reg.latidos, "latidos_cortados": res["latidos_cortados"],
                          "discrepancias": reg.discrepancias, "pruebas": dict(reg.pruebas),
                          "descritas": sorted(c for c in reg.pruebas if c in manual)})
    return 0


def resumir(rutas: Iterable[str]) -> int:
    for ruta in rutas:
        d = leer_json(ruta)
        pruebas: Dict[str, int] = d["pruebas"]
        descritas = set(d["descritas"])
        total = sum(pruebas.values())
        en_manual = sum(n for c, n in pruebas.items() if c in descritas)
        donde = d.get("entorno", d["mundo"])
        print(f"\n## {donde} · semilla {d['semilla']}: {d['latidos']} latidos, {total} de prueba "
              f"({100 * total / max(1, d['latidos']):.2f} %); discrepancias {d['discrepancias']}; cortados {d['latidos_cortados']}")
        print(f"- clases que el manual describe: {en_manual} latidos ({100 * en_manual / max(1, total):.1f} %): "
              + ", ".join(f"{c} {n}" for c, n in sorted(pruebas.items(), key=lambda kv: -kv[1]) if c in descritas))
        print(f"- clases que no describe: {total - en_manual} latidos: "
              + ", ".join(f"{c} {n}" for c, n in sorted(pruebas.items(), key=lambda kv: -kv[1]) if c not in descritas))
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("mundo", nargs="?", choices=("crafter", "minigrid"))
    p.add_argument("--semilla", type=int, default=31)
    p.add_argument("--pasos", type=int, default=100000)
    p.add_argument("--entorno", default="MiniGrid-KeyCorridorS3R2-v0")
    p.add_argument("--episodios", type=int, default=50)
    p.add_argument("--salida", default=None)
    p.add_argument("--resumir", nargs="+", default=None)
    args = p.parse_args(argv)
    if args.resumir:
        return resumir(args.resumir)
    if args.semilla not in (31, 32):
        p.error("el diagnóstico del paso 4c solo usa las semillas de desarrollo 31 y 32")
    if not args.salida or not args.mundo:
        p.error("faltan el mundo y --salida")
    return crafter(args) if args.mundo == "crafter" else minigrid(args)


if __name__ == "__main__":
    raise SystemExit(main())
