"""Fase 2, paso 4, B.0 y B.1: qué entra en el almacén episódico y cuándo hay calma, en vidas reales de IdA. Solo lee: no
cambia código de ``ida/``, no consume azar y no escribe en la memoria.

Por cada vida guarda, además de la fila normal de ``laboratorio_rd.py``:
- ``sucesos_mem``: cada suceso que entra en el almacén (latido, verbo, clase, resultado, id de la pieza, ensayo, fase);
- ``latidos``: por latido, [latido, ensayo, fase, afecto al empezar, fracción de potencia libre cuando corre
  ``Recuerdo`` (S2, donde está la condición de E6), la misma al acabar el latido, operandos a la vista, afecto al acabar,
  piezas ``Recuerdo`` ya presentes].

Uso (desde la raíz): python datos/evaluacion/fase2_paso4/observa.py <valiosos> <vacíos> <semilla> <vidas> <salida>
"""
import os
import sys

RAIZ = os.environ.get("IDA_RAIZ") or os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "herramientas")]
import laboratorio as lab  # noqa: E402
import laboratorio_rd as lrd  # noqa: E402
from datos_json import escribir_episodios  # noqa: E402
from ida.core.memoria.memoria_episodica import MemoriaEpisodica  # noqa: E402
from ida.s2.sentir.recuerdo import Recuerdo  # noqa: E402

reg = {"nuevos": [], "s2": None}
_aprender, _activa, _vida = MemoriaEpisodica.aprender, Recuerdo.activa, lab.vida_ida


def aprender(self, ctx):
    s = ctx.memoria.seccion("episodios")
    antes = s.sucesos[-1] if s.sucesos else None
    _aprender(self, ctx)
    if s.sucesos and s.sucesos[-1] is not antes:
        reg["nuevos"].append(s.sucesos[-1])


def activa(self, ctx):
    o = ctx.onda
    reg["s2"] = (ctx.soma.afecto.name, round(o.potencia_restante() / o.potencia_max, 3) if o.potencia_max else 0.0,
                 len(o.ev("Recuerdo")))
    _activa(self, ctx)


def vida_ida(m, azar_k, espec, *a, **kw):
    previo, latidos, sucesos = kw.get("al_latir"), [], []
    clases = {str(espec["mundo"]["clase_w"]), str(espec["mundo"]["clase_x"])}
    reg["nuevos"], reg["s2"] = [], None

    def al_latir(o, onda):
        p = lrd.protocolo_de(m, "minigrid")
        ens, fase = (p.fila["ensayo"], p.fase) if p.fila is not None else (None, p.fase)
        for e in reg["nuevos"]:
            sucesos.append([e.latido, getattr(e.verbo, "name", str(e.verbo)), e.clase, e.resultado, e.id, ens, fase])
        reg["nuevos"] = []
        s2 = reg["s2"] or (None, None, None)
        reg["s2"] = None
        vistas = sum(x.carga.get("clase") in clases for x in onda.ev("Exterocepcion").values())
        latidos.append([int(onda.ciclo), ens, fase, s2[0], s2[1], round(onda.potencia_restante() / onda.potencia_max, 3),
                        vistas, o.soma.afecto.name, s2[2]])
        if previo is not None:
            previo(o, onda)

    kw["al_latir"] = al_latir
    fila, org, memoria = _vida(m, azar_k, espec, *a, **kw)
    fila["sucesos_mem"], fila["latidos_obs"] = sucesos, latidos
    return fila, org, memoria


MemoriaEpisodica.aprender, Recuerdo.activa, lab.vida_ida = aprender, activa, vida_ida

if __name__ == "__main__":
    e = lrd.leer_espec("minigrid", lrd.PRUEBA_SUCESOS)
    e["mundo"]["config"]["sucesos"] = [int(sys.argv[1]), int(sys.argv[2])]
    escribir_episodios(sys.argv[5], {"sucesos": e["mundo"]["config"]["sucesos"], "semilla": int(sys.argv[3]), "plazo_logico": 40,
                                     "vidas_filas": lrd.ejecutar(e, "minigrid", "ida", int(sys.argv[3]), int(sys.argv[4]), 40.0, quiet=True)},
                       ensure_ascii=False, indent=None, default=str)
