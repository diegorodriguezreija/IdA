"""Fase 2, paso 0c (0d del diseño): ¿entra la vida en el modo de mapa cambiante? Solo lectura.

Ejecuta una herramienta oficial (``evaluar_minigrid.py``, ``laboratorio.py`` o ``evaluar_crafter.py``) del árbol
``--raiz`` tal cual, con sus argumentos, y envuelve sin cambiar su resultado:

- ``Organismo.__init__``: cuenta las vidas y anota el mundo de cada una (``entorno`` del mundo, o su clase);
- ``MapaLocal.aprender``: anota el latido en que ``MapaCuadricula.dinamico`` pasa de falso a verdadero;
- ``MotorCuadricula._por_giro``: cuenta las Actuaciones MOVER que se quedan en solo girar porque el mapa es cambiante
  (locomoción por giro, mapa cambiante, giros pendientes y sin la primitiva de avanzar).

Los envoltorios no consumen el azar ni escriben en la Onda ni en la memoria. Uso:

    sonda_cambiante.py --raiz ARBOL --salida SONDA.json -- herramientas/evaluar_minigrid.py --nivel 1 ...
"""

import json
import os
import runpy
import sys
import weakref
from typing import Any, Dict, List


def main() -> int:
    argv = sys.argv[1:]
    corte = argv.index("--")
    propios, herramienta = argv[:corte], argv[corte + 1:]
    raiz = os.path.abspath(propios[propios.index("--raiz") + 1])
    salida = propios[propios.index("--salida") + 1]
    sys.path.insert(0, raiz)
    sys.path.insert(0, os.path.join(raiz, "herramientas"))

    from ida.core.latido import Organismo
    from ida.cuerpos.cuadricula.motor import AVANZAR, MotorCuadricula
    from ida.cuerpos.cuadricula.s1.interpretar.mapa_local import MapaLocal
    from ida.nucleo.vocabulario import Verbo

    vidas: List[Dict[str, Any]] = []
    latidos: Dict[int, int] = {}
    mapas: "weakref.WeakKeyDictionary[Any, int]" = weakref.WeakKeyDictionary()

    init0 = Organismo.__init__

    def init(self: Any, mundo: Any, *a: Any, **k: Any) -> None:
        init0(self, mundo, *a, **k)
        nombre = getattr(mundo, "entorno", None) or type(mundo).__name__
        vidas.append({"mundo": str(nombre), "cambiante_en_latido": None, "solo_giro": 0, "mover_giro": 0})

    aprender0 = MapaLocal.aprender

    def aprender(self: Any, ctx: Any) -> None:
        mapa = ctx.memoria.seccion("cuadricula") if ctx.memoria.tiene_seccion("cuadricula") else None
        antes = bool(getattr(mapa, "dinamico", False))
        aprender0(self, ctx)
        if mapa is not None and vidas:
            v = len(vidas) - 1
            mapas.setdefault(mapa, v)
            latidos[v] = latidos.get(v, 0) + 1
            if not antes and bool(getattr(mapa, "dinamico", False)) and vidas[v]["cambiante_en_latido"] is None:
                vidas[v]["cambiante_en_latido"] = latidos[v]

    por_giro0 = MotorCuadricula._por_giro

    def por_giro(self: Any, intencion: Any, ctx: Any, disponibles: List[str]) -> List[str]:
        r = por_giro0(self, intencion, ctx, disponibles)
        if vidas and intencion.carga.get("verbo") == Verbo.MOVER and r:
            vidas[-1]["mover_giro"] += 1
            if self.observar_al_girar and self.nombres[AVANZAR] not in r:
                vidas[-1]["solo_giro"] += 1
        return r

    Organismo.__init__ = init  # type: ignore[method-assign]
    MapaLocal.aprender = aprender  # type: ignore[method-assign]
    MotorCuadricula._por_giro = por_giro  # type: ignore[method-assign]

    ruta = herramienta[0] if os.path.isabs(herramienta[0]) else os.path.join(raiz, herramienta[0])
    sys.argv = [ruta] + herramienta[1:]
    codigo = 0
    try:
        runpy.run_path(ruta, run_name="__main__")
    except SystemExit as e:
        codigo = int(e.code or 0)
    finally:
        resumen: Dict[str, Dict[str, int]] = {}
        for v in vidas:
            r = resumen.setdefault(v["mundo"], {"vidas": 0, "vidas_cambiante": 0, "vidas_solo_giro": 0,
                                                "solo_giro": 0, "mover_giro": 0})
            r["vidas"] += 1
            r["vidas_cambiante"] += v["cambiante_en_latido"] is not None
            r["vidas_solo_giro"] += v["solo_giro"] > 0
            r["solo_giro"] += v["solo_giro"]
            r["mover_giro"] += v["mover_giro"]
        with open(salida, "w", encoding="utf-8") as f:
            json.dump({"raiz": raiz, "herramienta": herramienta, "codigo": codigo, "resumen": resumen,
                       "vidas": vidas}, f, ensure_ascii=False, indent=1)
    return codigo


if __name__ == "__main__":
    sys.exit(main())
