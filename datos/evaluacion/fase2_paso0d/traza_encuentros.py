"""Fase 2, paso 0d (diseño, D6): inventario de los encuentros continuos de cada sorteo de ``Alimentarse``. Solo lectura.

Envuelve ``Alimentarse._sorteo`` (``ida/s1/reaccionar/estrategias/alimentarse.py:92-106``): llama al original con los mismos
argumentos y devuelve su resultado, así que no cambia ni el número ni el orden de las extracciones de ``ctx.azar``. Antes de
llamarlo anota si va a extraer (0 < p < 1 y la clave no estaba en el latido anterior, la regla de la línea 101), y después,
la decisión y el origen de la ``Accion`` ejecutada en el latido anterior (``ctx.onda.ei("Accion")``, solo lectura). Luego
ejecuta, en el mismo proceso, la herramienta de medición con sus argumentos de siempre.

Un encuentro continuo empieza en cada extracción y dura hasta la última consulta seguida de la misma clave (latidos
consecutivos, con 0 < p < 1). D = último − primero + 1.

Uso: traza_encuentros.py {laboratorio,minigrid,crafter} SALIDA.json.gz -- ARGUMENTOS DE LA HERRAMIENTA
"""

import gzip
import itertools
import json
import os
import sys
import weakref
from typing import Any, Dict, List, Tuple

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))

from ida.s1.reaccionar.estrategias.alimentarse import Alimentarse  # noqa: E402

Registro = Tuple[int, str, int, bool, bool, str]


def instalar(registros: List[Registro]) -> None:
    original = Alimentarse._sorteo
    vidas: "weakref.WeakKeyDictionary[Any, int]" = weakref.WeakKeyDictionary()
    contador = itertools.count(1)

    def envuelto(self: Any, ctx: Any, clave: Any, p: float) -> bool:
        if self not in vidas:
            vidas[self] = next(contador)
        previo = self.__dict__.get("_encuentros", {}).get(clave)
        extrae = 0.0 < p < 1.0 and not (previo is not None and ctx.latido - previo[0] <= 1)
        decision = original(self, ctx, clave, p)
        if 0.0 < p < 1.0:
            previa = ctx.onda.ei("Accion").get("Accion")
            origen = str(previa.carga.get("origen", {}).get("estrategia", "")) if previa is not None else ""
            registros.append((vidas[self], "|".join(map(str, clave if isinstance(clave, tuple) else (clave,))),
                              int(ctx.latido), extrae, bool(decision), origen))
        return decision

    Alimentarse._sorteo = envuelto  # type: ignore[method-assign]


def main() -> None:
    herramienta, salida = sys.argv[1], sys.argv[2]
    argumentos = sys.argv[sys.argv.index("--") + 1:]
    registros: List[Registro] = []
    instalar(registros)
    if herramienta == "laboratorio":
        import laboratorio as mod
    elif herramienta == "minigrid":
        import evaluar_minigrid as mod  # type: ignore[no-redef]
    elif herramienta == "crafter":
        import evaluar_crafter as mod  # type: ignore[no-redef]
    else:
        raise SystemExit(f"herramienta desconocida: {herramienta}")
    codigo = mod.main(argumentos)
    with gzip.open(salida, "wt", encoding="utf-8") as f:
        json.dump({"herramienta": herramienta, "argumentos": argumentos, "codigo": codigo, "registros": registros}, f)
    resumen: Dict[str, int] = {}
    for r in registros:
        resumen[r[1].split("|")[0]] = resumen.get(r[1].split("|")[0], 0) + 1
    print("consultas con 0 < p < 1 por sorteo:", resumen, flush=True)


if __name__ == "__main__":
    main()
