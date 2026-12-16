"""Fase 2, paso 0d (P2a): el vacío de la elección, trazado dentro de la misma ejecución de ``laboratorio.py``. Solo lectura.

Ejecuta ``laboratorio.main`` del árbol ``RAIZ`` (la rama o un worktree de ``main``) con sus argumentos de siempre, y:
- envuelve ``laboratorio.mundo_extincion`` para saber la condición en curso;
- envuelve ``laboratorio.vida_ida`` para añadir un ``al_latir`` que, en cada latido con una ventana abierta y algún objeto
  de la elección a la vista, anota el ensayo, la fase y la confianza de NUTRITIVO de la clase del activo; y, al final de la
  vida, los ensayos del mundo;
- envuelve ``Alimentarse._sorteo`` (llama al original con los mismos argumentos) para anotar la decisión del hábito sobre la
  clase del activo en cada latido.
Nada de esto consume el azar ni escribe en el organismo o en el mundo.

Uso: traza_p2a.py RAIZ SALIDA_TRAZA.json.gz -- ARGUMENTOS DE laboratorio.py
"""

import gzip
import json
import os
import sys
from typing import Any, Dict, List, Optional


def main() -> None:
    raiz, salida = os.path.abspath(sys.argv[1]), sys.argv[2]
    argumentos = sys.argv[sys.argv.index("--") + 1:]
    sys.path[0:0] = [raiz, os.path.join(raiz, "herramientas")]
    import laboratorio as lab
    import ida
    from ida.nucleo.vocabulario import Relacion
    from ida.s1.reaccionar.estrategias.alimentarse import Alimentarse
    from ida.sistemas.piezas import objetos

    assert os.path.dirname(os.path.abspath(ida.__file__)).startswith(raiz), ida.__file__
    vidas: List[Dict[str, Any]] = []
    estado: Dict[str, Any] = {"cond": None, "vida": None, "activo": None}

    original_mundo = lab.mundo_extincion

    def mundo_extincion(espec: Any, cond: str, *a: Any, **kw: Any) -> Any:
        estado["cond"] = cond
        return original_mundo(espec, cond, *a, **kw)

    lab.mundo_extincion = mundo_extincion
    original_vida = lab.vida_ida

    def vida_ida(m: Any, azar_k: Any, espec: Any, *a: Any, al_latir: Optional[Any] = None, **kw: Any) -> Any:
        reg: Dict[str, Any] = {"cond": estado["cond"], "semilla": azar_k.semilla, "activo": None, "latidos": [],
                               "habito": {}}
        vidas.append(reg)
        estado["vida"], estado["activo"] = reg, None

        def anotar(o: Any, onda: Any) -> None:
            if al_latir is not None:
                al_latir(o, onda)
            base = getattr(m, "caja", None) or getattr(m, "_base", None)
            activo = getattr(base, "clase_activo", None) or getattr(base, "forma_activo", None)
            clases = set(getattr(base, "clases_eleccion", ()) or ())
            reg["activo"] = estado["activo"] = activo
            abierta = getattr(base, "_abierta", None)
            if abierta is None:
                return
            ctx = o._ctx
            if not any(x.clase in clases for x in objetos(ctx)):
                return
            p = ctx.memoria.proposicion(activo, Relacion.NUTRITIVO)
            reg["latidos"].append([int(ctx.latido), int(abierta["ensayo"]), str(abierta["fase"]),
                                   round(p.confianza_en(ctx.latido), 4) if p is not None else None])

        resultado = original_vida(m, azar_k, espec, *a, al_latir=anotar, **kw)
        reg["ensayos"] = [{"ensayo": e["ensayo"], "fase": e["fase"], "objeto": e.get("objeto"), "alimenta": e.get("alimenta")}
                          for e in m.diagnostico()["ensayos"]]
        return resultado

    lab.vida_ida = vida_ida
    original_sorteo = Alimentarse._sorteo

    def sorteo(self: Any, ctx: Any, clave: Any, p: float) -> bool:
        decision = original_sorteo(self, ctx, clave, p)
        reg = estado["vida"]
        if reg is not None and isinstance(clave, tuple) and clave[0] == "habito" and clave[-1] == estado["activo"]:
            reg["habito"][str(int(ctx.latido))] = bool(decision)
        return decision

    Alimentarse._sorteo = sorteo  # type: ignore[method-assign]
    codigo = lab.main(argumentos)
    with gzip.open(salida, "wt", encoding="utf-8") as f:
        json.dump({"raiz": raiz, "argumentos": argumentos, "codigo": codigo, "vidas": vidas}, f)


if __name__ == "__main__":
    main()
