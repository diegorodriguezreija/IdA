"""Fase 2, paso 0d (F2-2): traza de la decisión del mundo de archivos que cambia en la invariancia. Solo lectura.

Ejecuta ``invariancia.vida("archivos", 2)`` como ``equivalencia.py`` (reloj congelado, mecanismos apagados, bioma en un
directorio temporal) con ``Alimentarse.TASA_POR_LATIDO`` encendido o apagado, y:
- envuelve ``Alimentarse._sorteo`` (llama al original con los mismos argumentos; no consume azar propio) y anota en los
  latidos ``DESDE``..``HASTA``: quién llama (``_habito``, ``_por_probar`` o ``_nueva``), la clave, p, el registro del
  encuentro antes y después, y la decisión;
- envuelve ``MundoArchivos._comer`` (llama al original) y anota el archivo, su clase, el mensaje y el efecto;
- envuelve ``Azar.probabilidad`` y ``Azar.eleccion`` (llaman al original) y anota, en esos latidos, cada extracción hecha
  con un ``ctx`` del organismo en la pila: el latido, el método, la función y el fichero que la piden.

Uso: traza_f2_2.py {encendido,apagado} SALIDA.json [DESDE HASTA]
"""

import json
import os
import sys
from typing import Any, Dict, List

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path[0:0] = [RAIZ, os.path.join(RAIZ, "herramientas")]

import invariancia as inv  # noqa: E402
from ida.mundos.archivos.adaptador import MundoArchivos, clase_de  # noqa: E402
from ida.nucleo.azar import Azar  # noqa: E402
from ida.s1.reaccionar.estrategias.alimentarse import Alimentarse  # noqa: E402


def main() -> None:
    modo, salida = sys.argv[1], sys.argv[2]
    desde, hasta = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (90, 130)
    Alimentarse.TASA_POR_LATIDO = modo == "encendido"
    sorteos: List[Dict[str, Any]] = []
    comidas: List[Dict[str, Any]] = []
    original = Alimentarse._sorteo

    def sorteo(self: Any, ctx: Any, clave: Any, p: float) -> bool:
        antes = self.__dict__.get("_encuentros", {}).get(clave)
        decision = original(self, ctx, clave, p)
        if desde <= ctx.latido <= hasta:
            despues = self.__dict__.get("_encuentros", {}).get(clave)
            sorteos.append({"latido": int(ctx.latido), "llamador": sys._getframe(1).f_code.co_name,
                            "estrategia": type(self).__name__, "clave": [str(x) for x in clave], "p": round(float(p), 6),
                            "antes": list(antes) if antes is not None else None,
                            "despues": list(despues) if despues is not None else None, "decision": bool(decision)})
        return decision

    Alimentarse._sorteo = sorteo  # type: ignore[method-assign]
    original_comer = MundoArchivos._comer

    def comer(self: Any, ruta: str, nombre: str) -> Any:
        with open(ruta, "r", encoding="utf-8", errors="replace") as f:
            bocado = f.read()[:256]
        ef = original_comer(self, ruta, nombre)
        comidas.append({"t": int(self.t), "archivo": os.path.relpath(ruta, self.raiz), "clase": clase_de(nombre),
                        "inicio_bocado": bocado[:32], "mensaje": ef.mensaje, "delta": dict(ef.delta)})
        return ef

    MundoArchivos._comer = comer  # type: ignore[method-assign]
    extracciones: List[Dict[str, Any]] = []

    def envolver(nombre: str) -> None:
        metodo = getattr(Azar, nombre)

        def envuelto(self: Any, *a: Any) -> Any:
            r = metodo(self, *a)
            marco = sys._getframe(1)
            llamador = marco
            while marco is not None and not hasattr(marco.f_locals.get("ctx"), "latido"):
                marco = marco.f_back
            if marco is not None:
                t = int(marco.f_locals["ctx"].latido)
                if desde <= t <= hasta:
                    extracciones.append({"latido": t, "metodo": nombre, "funcion": llamador.f_code.co_name,
                                         "fichero": os.path.relpath(llamador.f_code.co_filename, RAIZ),
                                         "linea": llamador.f_lineno, "resultado": str(r)[:60]})
            return r

        setattr(Azar, nombre, envuelto)

    envolver("probabilidad")
    envolver("eleccion")
    inv._congelar_reloj()
    inv._apagar_mecanismos(["archivos"])
    v = inv.vida("archivos", 2)
    with open(salida, "w", encoding="utf-8") as f:
        json.dump({"modo": modo, "latidos": [x for x in v["latidos"] if desde <= x[0] <= hasta], "sorteos": sorteos,
                   "comidas": comidas, "extracciones": extracciones, "puntuacion": v["puntuacion"]}, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
