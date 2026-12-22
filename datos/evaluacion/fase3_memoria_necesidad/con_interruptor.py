"""Encargo 54, parte C: ejecuta una medición con ``MemoriaEpisodica.MEMORIA_POR_NECESIDAD`` encendido («rama») o apagado
(«main»), en el mismo proceso, con los contadores del DISENO (§3 y §4) como envolturas de solo lectura.

Uso (desde la raíz del árbol):
    python datos/evaluacion/fase3_memoria_necesidad/con_interruptor.py <rama|main> herramientas/<script>.py [args]
    python .../con_interruptor.py <rama|main> pradera <semilla> <vidas> <salida.json.gz> [--hogar]
    python .../con_interruptor.py <rama|main> ajedrez <semilla> <partidas> <salida.json.gz>
    python .../con_interruptor.py <rama|main> snake <salida.json.gz>

Contadores (no existían en el código de la rama; se definen aquí, sin cambiar la conducta: las envolturas llaman a la
función original y devuelven su resultado; el plazo lógico cuenta llamadas a ``control_vital``, que no hacen):
- ``rc_desbloqueadas_otra_necesidad``: latidos en que ``RecordarComida._plan`` o ``_candidatos_plan`` dan un candidato por
  la ruta por necesidad (``_por_necesidad``) mientras hay a la vista un objeto con ``nutritivo`` ≥ 0,3, que en ``main``
  la habría bloqueado.
- ``valoracion_recordadas_multinecesidad``: latidos en que ``Valoracion.recordadas`` con ``necesidad`` (ruta nueva)
  devuelve al menos una pieza recordada con v > DESEABLE.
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

from ida.core.memoria.memoria_episodica import MemoriaEpisodica  # noqa: E402
from ida.s1.sentir.valoracion import DESEABLE, Valoracion  # noqa: E402
from ida.s2.reaccionar.estrategias.recordar_comida import RecordarComida  # noqa: E402
from ida.sistemas.piezas import objetos  # noqa: E402

CONT: Dict[str, Set[int]] = {"rc_desbloqueadas_otra_necesidad": set(), "valoracion_recordadas_multinecesidad": set()}
TOTAL: Dict[str, int] = {k: 0 for k in CONT}


def _instalar() -> None:
    plan_orig = RecordarComida.__dict__["_plan"].__func__
    cand_orig = RecordarComida.__dict__["_candidatos_plan"].__func__
    rec_orig = Valoracion.__dict__["recordadas"].__func__

    def _marca_rc(ctx: Any, impulso: str, res: Any) -> None:
        if res and RecordarComida._por_necesidad(ctx, impulso) and any(o.rasgo("nutritivo") >= 0.3 for o in objetos(ctx)):
            CONT["rc_desbloqueadas_otra_necesidad"].add(int(ctx.latido))

    def _plan(ctx: Any, impulso: str = "") -> Any:
        res = plan_orig(ctx, impulso)
        _marca_rc(ctx, impulso, res)
        return res

    def _candidatos_plan(ctx: Any, impulso: str = "") -> Any:
        res = cand_orig(ctx, impulso)
        _marca_rc(ctx, impulso, res)
        return res

    def recordadas(cls: Any, ctx: Any, vistas: Any, necesidad: Any = None) -> Any:
        res = rec_orig(cls, ctx, vistas, necesidad=necesidad)
        if necesidad is not None and MemoriaEpisodica.MEMORIA_POR_NECESIDAD and any(r[3] > DESEABLE for r in res):
            CONT["valoracion_recordadas_multinecesidad"].add(int(ctx.latido))
        return res

    RecordarComida._plan = staticmethod(_plan)  # type: ignore[method-assign]
    RecordarComida._candidatos_plan = staticmethod(_candidatos_plan)  # type: ignore[method-assign]
    Valoracion.recordadas = classmethod(recordadas)  # type: ignore[method-assign,assignment]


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
    MemoriaEpisodica.MEMORIA_POR_NECESIDAD = VERSION == "rama"
    _instalar()
    print("MEMORIA_POR_NECESIDAD:", MemoriaEpisodica.MEMORIA_POR_NECESIDAD, flush=True)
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
        runpy.run_path(args[0], run_name="__main__")
