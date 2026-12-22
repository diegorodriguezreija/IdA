"""Encargo 54, cola F: ejecuta una medición con los tres interruptores de ``ida/s1/comun.py`` (``SIN_INERCIA_TENDENCIA``,
``TENDENCIA_RAPIDA_SUBIDA`` y ``ANTICIPAR_COBIJO``) encendidos («rama») o apagados («main»), en el mismo proceso, con
``DiagnosticosCrafter.REGISTRAR_RECINTO = True`` (registro de solo lectura).

Uso (desde la raíz del árbol): como ``fase3_salir_seguro/con_salir.py`` (herramientas, ``pradera``, ``ajedrez``, ``snake``).
"""
import atexit
import gzip
import json
import os
import runpy
import statistics
import sys
from typing import Any, Dict, List, Set, Tuple

RAIZ = os.getcwd()
sys.path.insert(0, RAIZ)

from ida.s1 import comun  # noqa: E402

CONT: Dict[str, Set[int]] = {}
TOTAL: Dict[str, int] = {k: 0 for k in CONT}


def _instalar() -> None:
    """Sin contadores propios: la puerta de F se lee en el registro del recinto."""


def _vaciar() -> Dict[str, int]:
    """Cierra una vida: devuelve sus contadores (latidos distintos) y los suma al total."""
    res = {k: len(v) for k, v in CONT.items()}
    for k, v in CONT.items():
        TOTAL[k] += len(v)
        v.clear()
    return res


def pradera(semilla: int, vidas: int, salida: str, hogar: bool) -> None:
    """Pradera 1 como ``fase3_huir/medir_huir.medir_pradera`` (lobos 3, reposición 60, 3000 pasos, con manual)."""
    from ida.core.latido import Organismo
    from ida.mundos.pradera import MundoPradera
    from ida.nucleo.azar import Azar
    from ida.nucleo.linaje import Arquetipo
    from ida.nucleo.memoria import Memoria
    from ida.sistemas import crear_sistemas

    filas: List[Dict[str, Any]] = []
    for k in range(vidas):
        sv = semilla * 1000 + k
        m = MundoPradera(lobos=3, reposicion=60, longitud=3000, manual=True, hogar=hogar)
        m.reiniciar(sv)
        mem = Memoria(m.perfil.memoria)
        mem.aplicar_manual(m.manual())
        org = Organismo(m, crear_sistemas(), Arquetipo(), mem, Azar(sv))
        org.ops_por_ms = 40.0
        _vaciar()
        while not m.terminado():
            org.latir()
        d = m.diagnostico()
        ll = d["llegadas_arbusto_con_bayas"]
        filas.append({
            "sem_vida": sv, "pasos": int(m.t), "causa": m.env.causa_muerte or "viva",
            "cortados": int(org.contadores["guillotinas"]), "latidos": int(org.ciclo),
            "llegadas": len(ll), "vueltas": int(d["vueltas_a_lo_recordado"]),
            "descubrimientos": int(d["descubrimientos"]), "a_la_vista": int(d["llegadas_a_la_vista"]),
            "bayas": int(d["bayas_comidas"]), "tragos": int(d["tragos_bebidos"]),
            "muerte_necesidad": d.get("muerte_necesidad"),
            "n_excursiones": len(d.get("excursiones", []) or []),
            "contadores": _vaciar(),
            "extra": {k2: d[k2] for k2 in d if k2 not in ("llegadas_arbusto_con_bayas", "tiempos_siguiente_comida")
                      and isinstance(d[k2], (int, float, str, type(None)))},
        })
    pasos = [f["pasos"] for f in filas]
    res = {"version": VERSION, "semilla": semilla, "hogar": hogar, "vidas": filas,
           "vida_mediana": statistics.median(pasos), "cortados": sum(f["cortados"] for f in filas), "contadores": dict(TOTAL)}
    with gzip.open(salida, "wt", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False)
    print({k: v for k, v in res.items() if k != "vidas"})


def _escribir_contadores(ruta: str) -> None:
    _vaciar()
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump({"version": VERSION, "contadores": TOTAL}, f)


if __name__ == "__main__":
    VERSION = sys.argv[1]
    if VERSION not in ("rama", "main"):
        raise SystemExit(f"versión desconocida: {VERSION}")
    for k in ("SIN_INERCIA_TENDENCIA", "TENDENCIA_RAPIDA_SUBIDA", "ANTICIPAR_COBIJO"):
        setattr(comun, k, VERSION == "rama")
    sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
    import evaluar_crafter  # noqa: E402
    evaluar_crafter.DiagnosticosCrafter.REGISTRAR_RECINTO = True
    # El registro de la rama lee ``onda.ev("Recinto")``, pero ``Recinto`` registra su pieza en ``ef`` (``comun.recinto``):
    # sin esto no ve nunca el recinto. Se corrige aquí, en lectura, sin tocar el código de la rama.
    _rec_orig = evaluar_crafter.DiagnosticosCrafter._recinto

    class _VistaOnda:
        def __init__(self, onda: Any) -> None:
            self._o = onda

        def ev(self, tipo: str) -> Any:
            return self._o.ef(tipo) if tipo == "Recinto" else self._o.ev(tipo)

    evaluar_crafter.DiagnosticosCrafter._recinto = lambda self, onda: _rec_orig(self, _VistaOnda(onda))  # type: ignore[method-assign]
    _instalar()
    print("interruptores:", {k: getattr(comun, k) for k in ("SIN_INERCIA_TENDENCIA", "TENDENCIA_RAPIDA_SUBIDA", "ANTICIPAR_COBIJO")}, flush=True)
    modo = sys.argv[2]
    if modo == "pradera":
        pradera(int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], "--hogar" in sys.argv[6:])
    elif modo in ("ajedrez", "snake"):
        sys.path.insert(0, os.path.join(RAIZ, "datos", "evaluacion", "fase3_huir"))
        from medir_huir import medir_ajedrez, medir_snake
        if modo == "ajedrez":
            res: Dict[str, Any] = medir_ajedrez([int(sys.argv[3])], int(sys.argv[4]), desempatar=True)
            sal = sys.argv[5]
        else:
            res = medir_snake([1, 2, 3, 31, 32], desempatar=True)
            sal = sys.argv[3]
        res["contadores"] = dict(TOTAL)
        with gzip.open(sal, "wt", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False)
        print({k: v for k, v in res.items() if k not in ("partidas_detalle", "partidas")})
    else:
        args = sys.argv[2:]
        if "--salida" in args:
            atexit.register(_escribir_contadores, args[args.index("--salida") + 1] + ".contadores.json")
        sys.argv = args
        sys.path.insert(0, os.path.dirname(os.path.abspath(args[0])))
        if os.path.basename(args[0]) == "evaluar_crafter.py":   # el módulo ya importado, con el registro encendido
            raise SystemExit(evaluar_crafter.main(args[1:]))
        runpy.run_path(args[0], run_name="__main__")
