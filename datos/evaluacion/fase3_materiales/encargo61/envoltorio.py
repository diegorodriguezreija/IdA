"""Encargo 61: ejecuta una medición con los interruptores de una rama encendidos o apagados, en el mismo proceso, con
registros de solo lectura. No cambia ningún valor que lea el organismo.

Uso (desde la raíz del árbol que se mide):
    python envoltorio.py <perfil> herramienta herramientas/<script>.py [args]
    python envoltorio.py <perfil> script <ruta.py> [args]
    python envoltorio.py <perfil> pradera <semilla> <vidas> <salida.json.gz> [--hogar]
    python envoltorio.py <perfil> ajedrez <semilla> <partidas> <salida.json.gz>
    python envoltorio.py <perfil> snake <salida.json.gz>

Perfiles:
- ``main``: el árbol tal cual (sin interruptores).
- ``a_on`` / ``a_off``: ``ida.sistemas.exploracion.MODOS_EXPLORACION`` = True / False (subpaso 3.1).
- ``b1_on`` / ``b1_off``: ``ida.s1.comun.SIN_INERCIA_TENDENCIA``, ``TENDENCIA_RAPIDA_SUBIDA``, ``ANTICIPAR_COBIJO`` y
  ``PerseguirMetas.PRIORIZAR_PETICIONES``, ``RESERVAR_PEDIDO`` = True / False (materiales a tiempo, v2).
- ``b2_on`` / ``b2_off``: ``ida.s1.comun.MANTENER_HORIZONTE_DENTRO``, ``Proteger.SALIR_SEGURO``,
  ``SalirDelRecinto.SALIR_SEGURO`` y ``Proteger.PROTEGER_PERMANENCIA`` = True / False (salir seguro, v2).
En los perfiles ``b*``, ``DiagnosticosCrafter.REGISTRAR_RECINTO = True`` (registro de solo lectura de la rama).

Registros de solo lectura:
- MiniGrid (``evaluar_minigrid.py``): por episodio, la trayectoria tras la primera puerta abierta (``puerta_abierta``) y
  tras la puerta con llave (``con_llave_abierta``): pasos, casillas nuevas (no pisadas antes en el episodio) y pasos
  repetidos (pasos que caen en una casilla ya pisada) = pasos − nuevas.
- Pradera (``pradera``): por vida, los pasos despierta con acción ``noop`` y necesidad (comida o agua <= 6 de 9, déficit
  >= 0,30 = ``UMBRAL_NECESIDAD``, ``ida/sistemas/motivacion.py:14``), los pasos despierta con necesidad y si come de una
  segunda mancha (``paso_primer_bocado_otra_mancha``, registro de la pradera 2).
"""
import gzip
import json
import os
import runpy
import statistics
import sys
from typing import Any, Dict, List

RAIZ = os.getcwd()
sys.path.insert(0, RAIZ)
sys.path.insert(1, os.path.join(RAIZ, "herramientas"))

PERFIL = sys.argv[1]
UMBRAL_NECESIDAD_PASOS = 6   # comida o agua <= 6 de 9  <=>  déficit = 1 - x/9 >= 0,333 >= UMBRAL_NECESIDAD (0,30)


def interruptores() -> Dict[str, Any]:
    if PERFIL == "main":
        return {}
    on = PERFIL.endswith("_on")
    if not (PERFIL.endswith("_on") or PERFIL.endswith("_off")):
        raise SystemExit(f"perfil desconocido: {PERFIL}")
    estado: Dict[str, Any] = {}
    if PERFIL.startswith("a_"):
        from ida.sistemas import exploracion
        exploracion.MODOS_EXPLORACION = on
        estado["MODOS_EXPLORACION"] = exploracion.MODOS_EXPLORACION
    elif PERFIL.startswith("b1_"):
        from ida.s1 import comun
        from ida.s3.reaccionar.estrategias.perseguir_metas import PerseguirMetas
        for k in ("SIN_INERCIA_TENDENCIA", "TENDENCIA_RAPIDA_SUBIDA", "ANTICIPAR_COBIJO"):
            if not hasattr(comun, k):
                raise SystemExit(f"falta el interruptor comun.{k}")
            setattr(comun, k, on)
            estado[k] = getattr(comun, k)
        for k in ("PRIORIZAR_PETICIONES", "RESERVAR_PEDIDO"):
            if not hasattr(PerseguirMetas, k):
                raise SystemExit(f"falta el interruptor PerseguirMetas.{k}")
            setattr(PerseguirMetas, k, on)
            estado[k] = getattr(PerseguirMetas, k)
    elif PERFIL.startswith("b2_"):
        from ida.mundos.crafter.s1.reaccionar.estrategias.salir_del_recinto import SalirDelRecinto
        from ida.s1 import comun
        from ida.s1.reaccionar.estrategias.proteger import Proteger
        comun.MANTENER_HORIZONTE_DENTRO = on
        Proteger.SALIR_SEGURO = on
        Proteger.PROTEGER_PERMANENCIA = on
        SalirDelRecinto.SALIR_SEGURO = on
        estado = {"MANTENER_HORIZONTE_DENTRO": comun.MANTENER_HORIZONTE_DENTRO, "Proteger.SALIR_SEGURO": Proteger.SALIR_SEGURO,
                  "Proteger.PROTEGER_PERMANENCIA": Proteger.PROTEGER_PERMANENCIA,
                  "SalirDelRecinto.SALIR_SEGURO": SalirDelRecinto.SALIR_SEGURO}
    else:
        raise SystemExit(f"perfil desconocido: {PERFIL}")
    return estado


# --- MiniGrid: trayectoria tras abrir la puerta ---------------------------------------------------------------------
CLAVES_PUERTA = ("tras_puerta_pasos", "tras_puerta_nuevas", "tras_puerta_repetidos",
                 "tras_llave_pasos", "tras_llave_nuevas", "tras_llave_repetidos")


def _tras(tray: List[Any], desde: Any) -> Dict[str, Any]:
    if desde is None:
        return {"pasos": None, "nuevas": None, "repetidos": None}
    antes = {p for t, p in tray if t <= desde}
    despues = [p for t, p in tray if t > desde]
    vistas = set(antes)
    nuevas = 0
    for p in despues:
        if p not in vistas:
            nuevas += 1
            vistas.add(p)
    return {"pasos": len(despues), "nuevas": nuevas, "repetidos": len(despues) - nuevas}


def instalar_minigrid() -> None:
    from ida.mundos.minigrid.adaptador import MundoMiniGrid
    import evaluar_minigrid
    orig_anotar = MundoMiniGrid._anotar_hitos
    orig_diag = MundoMiniGrid.diagnostico

    def anotar(self: Any, primitiva: str, delante: Any, clase_delante: Any, pos: Any) -> None:
        orig_anotar(self, primitiva, delante, clase_delante, pos)
        tray = self.hitos.setdefault("_tray", [(0, self._nacimiento)])
        tray.append((int(self.t), tuple(pos)))

    def diagnostico(self: Any) -> Dict[str, Any]:
        d = orig_diag(self)
        tray = self.hitos.get("_tray", [])
        for pref, clave in (("tras_puerta", "puerta_abierta"), ("tras_llave", "con_llave_abierta")):
            for k, v in _tras(tray, self.hitos.get(clave)).items():
                d[f"{pref}_{k}"] = v
        return d

    MundoMiniGrid._anotar_hitos = anotar  # type: ignore[method-assign]
    MundoMiniGrid.diagnostico = diagnostico  # type: ignore[method-assign]
    evaluar_minigrid.HITOS = tuple(evaluar_minigrid.HITOS) + ("con_llave_abierta", "puertas_abiertas") + CLAVES_PUERTA


# --- Pradera ---------------------------------------------------------------------------------------------------------
def pradera(semilla: int, vidas: int, salida: str, hogar: bool, estado: Dict[str, Any]) -> None:
    """Como ``fase3_salir_seguro/con_salir.py`` (lobos 3, reposición 60, 3000 pasos, con manual), más los contadores."""
    from ida.core.latido import Organismo
    from ida.mundos.pradera import MundoPradera
    from ida.mundos.pradera import entorno as ent
    from ida.nucleo.azar import Azar
    from ida.nucleo.linaje import Arquetipo
    from ida.nucleo.memoria import Memoria
    from ida.sistemas import crear_sistemas

    cont = {"noop_con_necesidad": 0, "despierta_con_necesidad": 0, "noop_despierta": 0, "despierta": 0}
    orig_step = ent.EntornoPradera.step

    def step(self: Any, accion: str) -> Any:
        if not self.terminado and not self.dormido:
            nec = min(self.comida, self.agua) <= UMBRAL_NECESIDAD_PASOS
            cont["despierta"] += 1
            cont["noop_despierta"] += accion == "noop"
            cont["despierta_con_necesidad"] += nec
            cont["noop_con_necesidad"] += nec and accion == "noop"
        return orig_step(self, accion)

    ent.EntornoPradera.step = step  # type: ignore[method-assign]
    filas: List[Dict[str, Any]] = []
    for k in range(vidas):
        sv = semilla * 1000 + k
        for c in cont:
            cont[c] = 0
        kw = {"hogar": True} if hogar else {}
        m = MundoPradera(lobos=3, reposicion=60, longitud=3000, manual=True, **kw)
        m.reiniciar(sv)
        mem = Memoria(m.perfil.memoria)
        mem.aplicar_manual(m.manual())
        org = Organismo(m, crear_sistemas(), Arquetipo(), mem, Azar(sv))
        org.ops_por_ms = 40.0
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
            "paso_primer_bocado_otra_mancha": d.get("paso_primer_bocado_otra_mancha"),
            "come_segunda_mancha": d.get("paso_primer_bocado_otra_mancha") is not None,
            "contadores": dict(cont),
            "extra": {k2: d[k2] for k2 in d if k2 not in ("llegadas_arbusto_con_bayas", "tiempos_siguiente_comida")
                      and isinstance(d[k2], (int, float, str, type(None)))},
        })
    pasos = [f["pasos"] for f in filas]
    res = {"perfil": PERFIL, "interruptores": estado, "semilla": semilla, "hogar": hogar, "vidas": filas,
           "vida_mediana": statistics.median(pasos), "cortados": sum(f["cortados"] for f in filas)}
    with gzip.open(salida, "wt", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False)
    print({k: v for k, v in res.items() if k != "vidas"})


def main() -> None:
    estado = interruptores()
    print("perfil:", PERFIL, "interruptores:", estado, flush=True)
    modo = sys.argv[2]
    if modo == "pradera":
        pradera(int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], "--hogar" in sys.argv[6:], estado)
        return
    if modo in ("ajedrez", "snake"):
        sys.path.insert(0, os.path.join(RAIZ, "datos", "evaluacion", "fase3_huir"))
        from medir_huir import medir_ajedrez, medir_snake
        if modo == "ajedrez":
            res: Dict[str, Any] = medir_ajedrez([int(sys.argv[3])], int(sys.argv[4]), desempatar=True)
            sal = sys.argv[5]
        else:
            res = medir_snake([1, 2, 3, 31, 32], desempatar=True)
            sal = sys.argv[3]
        res["perfil"], res["interruptores"] = PERFIL, estado
        with gzip.open(sal, "wt", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False)
        print({k: v for k, v in res.items() if k not in ("partidas_detalle", "partidas")})
        return
    if modo not in ("herramienta", "script"):
        raise SystemExit(f"modo desconocido: {modo}")
    args = sys.argv[3:]
    nombre = os.path.basename(args[0])
    sys.argv = args
    sys.path.insert(0, os.path.dirname(os.path.abspath(args[0])))
    if nombre == "evaluar_minigrid.py":
        instalar_minigrid()
        import evaluar_minigrid
        raise SystemExit(evaluar_minigrid.main(args[1:]) if _acepta_args(evaluar_minigrid.main) else _correr_main(evaluar_minigrid))
    if nombre == "evaluar_crafter.py":
        import evaluar_crafter
        if PERFIL.startswith("b"):
            evaluar_crafter.DiagnosticosCrafter.REGISTRAR_RECINTO = True
        raise SystemExit(evaluar_crafter.main(args[1:]))
    runpy.run_path(args[0], run_name="__main__")


def _acepta_args(f: Any) -> bool:
    import inspect
    return len(inspect.signature(f).parameters) > 0


def _correr_main(mod: Any) -> Any:
    return mod.main()


if __name__ == "__main__":
    main()
