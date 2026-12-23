"""Contrato de adaptadores (encargo 65): las reglas comunes de los mundos de rejilla y la opción ``contrato`` de MiniHack y
MiniGrid.

1. Regla 1 en todos los mundos de rejilla con posición (Crafter, mínimo, pradera, MiniGrid y MiniHack): 200 actos al azar
   con la semilla 31; ninguna cosa a más de una casilla llega a proximidad 0,9. Snake la incumple (escala 36: 0,9 o más
   hasta tres casillas) y no se arregla aquí, porque cambiaría su conducta: ``xfail(strict=True)``.
2. Reglas 2 a 6 en MiniHack y MiniGrid con ``contrato=2``.
3. Determinismo: misma semilla, misma vida, con los dos contratos.

MiniHack solo corre en Linux (WSL en Windows) y MiniGrid necesita su extra: sus tests se saltan sin ellos.
"""

import dataclasses
import random
from typing import Any, Callable, Dict, List, Optional, Tuple

import pytest

from ida.mundos import cargar
from ida.nucleo.mundo import Efecto, Observacion

SEMILLA = 31
ACTOS = 200
UMBRAL = 0.9
ROOM = "MiniHack-Room-Monster-15x15-v0"
KEYROOM = "MiniHack-KeyRoom-S5-v0"

Pos = Tuple[int, int]


def _celda(ubicacion: str) -> Pos:
    _, x, y = str(ubicacion).rsplit("_", 2)
    return int(x), int(y)


def _dist(a: Pos, b: Pos) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def _minihack(contrato: int, entorno: str = ROOM) -> Any:
    pytest.importorskip("minihack")
    pytest.importorskip("nle")
    from ida.mundos.minihack import MundoMiniHack
    return MundoMiniHack(entorno=entorno, contrato=contrato)


def _minigrid(contrato: int, entorno: str = "MiniGrid-DoorKey-8x8-v0") -> Any:
    pytest.importorskip("minigrid")
    from ida.mundos.minigrid import MundoMiniGrid
    return MundoMiniGrid(entorno=entorno, contrato=contrato)


# --- cómo se mide la distancia en cada mundo (la del propio mundo, no la de la observación) --------------------------

def _distancias(nombre: str, m: Any, obs: Observacion) -> List[Tuple[str, int, float]]:
    """(id, distancia en casillas, proximidad) de cada cosa percibida con posición."""
    salida = []
    for e in obs.entidades:
        if "proximidad" not in e.rasgos:
            continue
        if "rel" in e.datos:                                          # MiniGrid: (delante, derecha) del cuerpo
            d = abs(e.datos["rel"][0]) + abs(e.datos["rel"][1])
        elif nombre == "snake":
            if "pos" not in e.datos:
                continue                                              # direcciones: contiguas por construcción
            d = _dist(tuple(m.cabeza), tuple(e.datos["pos"]))
        elif nombre == "minimo" and "pos" not in e.datos:
            lobo = next((lo for lo in m.lobos if lo["id"] == e.id), None)
            if lobo is None:
                continue
            d = _dist(m.pos, lobo["pos"])
        elif "pos" in e.datos:
            d = _dist(_celda(obs.ubicacion), tuple(e.datos["pos"]))
        else:
            continue
        salida.append((e.id, d, float(e.rasgos["proximidad"])))
    return salida


def _acto_al_azar(m: Any, obs: Observacion, rng: random.Random) -> None:
    prims = m.primitivas()
    if prims:
        m.ejecutar_primitivas([rng.choice(sorted(prims))])
        return
    verbos = sorted(m.verbos(), key=lambda v: v.value)
    objetivos = [e.id for e in obs.entidades] or [""]
    m.ejecutar(rng.choice(verbos), rng.choice(objetivos), {})


def _violaciones(nombre: str, crear: Callable[[], Any]) -> List[Tuple[int, str, int, float]]:
    """200 actos al azar con la semilla 31 (una vida nueva, con semilla derivada, si el episodio termina): cada cosa a
    más de una casilla con proximidad 0,9 o más."""
    m = crear()
    rng = random.Random(SEMILLA)
    malas: List[Tuple[int, str, int, float]] = []
    vida = 0
    try:
        m.reiniciar(SEMILLA)
        for paso in range(ACTOS):
            if m.terminado():
                vida += 1
                m.reiniciar(SEMILLA + vida)
            obs = m.observar()
            malas += [(paso, i, d, p) for i, d, p in _distancias(nombre, m, obs) if d > 1 and p >= UMBRAL]
            _acto_al_azar(m, obs, rng)
    finally:
        m.cerrar()
    return malas


MUNDOS_REJILLA: Dict[str, Callable[[], Any]] = {
    "crafter": lambda: cargar("crafter")(),
    "minimo": lambda: cargar("minimo")(),
    "pradera": lambda: cargar("pradera")(),
    "minigrid_contrato_1": lambda: _minigrid(1),
    "minigrid_contrato_2": lambda: _minigrid(2),
    "minihack_contrato_2": lambda: _minihack(2),
}


@pytest.mark.parametrize("caso", sorted(MUNDOS_REJILLA))
def test_regla_1_proximidad_alta_solo_al_lado(caso):
    nombre = caso.split("_contrato")[0]
    if nombre == "crafter":
        pytest.importorskip("crafter")
    malas = _violaciones(nombre, MUNDOS_REJILLA[caso])
    assert malas == [], f"{caso}: cosas a más de una casilla con proximidad >= 0,9 (paso, id, d, p): {malas[:5]}"


@pytest.mark.xfail(strict=True, reason="Snake incumple la regla 1 (escala 36: proximidad 0,9 o más hasta tres casillas). "
                                       "No se arregla en el encargo 65: cambiaría su conducta y no entra en este plan.")
def test_regla_1_snake_la_incumple():
    malas = _violaciones("snake", lambda: cargar("snake")(simulado=True))
    assert malas == []


# --- MiniHack, contrato 2 -------------------------------------------------------------------------------------------

def _hasta(m: Any, destino: Pos, limite: int = 60) -> bool:
    """Camina en línea recta hacia ``destino`` (primero en x, luego en y) con los movimientos del cuerpo. True si llega
    a pisarlo o el episodio termina allí."""
    for _ in range(limite):
        if m.terminado():
            return True
        aqui = _celda(m.observar().ubicacion)
        if aqui == destino:
            return True
        dx, dy = destino[0] - aqui[0], destino[1] - aqui[1]
        prim = ("move_right" if dx > 0 else "move_left") if dx else ("move_down" if dy > 0 else "move_up")
        m.ejecutar_primitivas([prim])
    return False


def _cosa(obs: Observacion, clase: str) -> Optional[Any]:
    return next((e for e in obs.entidades if e.clase == clase), None)


def test_minihack_regla_2_la_meta_sacia():
    m = _minihack(2)
    try:
        m.reiniciar(SEMILLA)
        max_pasos = int(m.diagnostico()["max_pasos"])
        v = m.observar().vitales
        assert v["comida"] == v["alimentacion"] == 50.0
        m.ejecutar_primitivas(["move_up"])
        v = m.observar().vitales
        assert v["comida"] == v["alimentacion"] == round(50.0 * (1 - m.t / max_pasos), 2)
        # Llegar a cero no quita vitalidad: la vitalidad sigue siendo la de HP.
        m.t = max_pasos
        v = m.observar().vitales
        assert v["comida"] == 0.0 and v["vitalidad"] == round(100.0 * m._bl("NLE_BL_HP") / max(1, m._bl("NLE_BL_HPMAX")), 2)
        # Al llegar a la meta (la escalera de bajada), 100.
        metas = 0
        for k in range(12):
            m.reiniciar(SEMILLA + k)
            escalera = _cosa(m.observar(), "escalera")
            if escalera is None:
                continue
            antes = m.observar().vitales["comida"]
            if not _hasta(m, tuple(escalera.datos["pos"])) or m.causa_fin != "meta":
                continue
            metas += 1
            v = m.observar().vitales
            assert v["comida"] == v["alimentacion"] == 100.0 and antes < 100.0
        assert metas > 0, "ninguna de las 12 semillas llegó a la meta caminando en línea recta"
    finally:
        m.cerrar()


def test_minihack_regla_2_contrato_1_no_cambia():
    m = _minihack(1)
    try:
        m.reiniciar(SEMILLA)
        assert m.observar().vitales["comida"] == 100.0
    finally:
        m.cerrar()


def test_minihack_regla_3_lo_de_debajo_se_percibe():
    m = _minihack(2, KEYROOM)
    try:
        pisadas = 0
        for k in range(12):
            m.reiniciar(SEMILLA + k)
            llave = _cosa(m.observar(), "llave")
            if llave is None:
                continue
            destino = tuple(llave.datos["pos"])
            if not _hasta(m, destino) or m.terminado():
                continue
            obs = m.observar()
            assert _celda(obs.ubicacion) == destino
            bajo = [e for e in obs.entidades if e.datos.get("bajo")]
            assert len(bajo) == 1
            e = bajo[0]
            assert e.clase == "llave" and e.rasgos["proximidad"] == 1.0 and tuple(e.datos["pos"]) == destino
            pisadas += 1
        assert pisadas > 0, "ninguna de las 12 semillas llegó a pisar la llave caminando en línea recta"
    finally:
        m.cerrar()


def test_minihack_regla_3_contrato_1_no_la_percibe():
    m = _minihack(1, KEYROOM)
    try:
        for k in range(12):
            m.reiniciar(SEMILLA + k)
            llave = _cosa(m.observar(), "llave")
            if llave is not None and _hasta(m, tuple(llave.datos["pos"])) and not m.terminado():
                assert not any(e.datos.get("bajo") for e in m.observar().entidades)
                return
        pytest.fail("ninguna de las 12 semillas llegó a pisar la llave")
    finally:
        m.cerrar()


def test_minihack_regla_4_noop_busca_o_espera_si_puede(monkeypatch):
    m = _minihack(2)
    try:
        m.reiniciar(SEMILLA)
        # Room-Monster no tiene buscar ni esperar: noop no toca el juego.
        assert not m._puede(ord("s")) and not m._puede(ord("."))
        t = m.t
        m.ejecutar_primitivas(["noop"])
        assert m.t == t
        # Con buscar en la tarea, noop la ejecuta y gasta un paso.
        letras: List[int] = []
        monkeypatch.setitem(m._acciones, ord("s"), 0)
        monkeypatch.setattr(m, "_letra", lambda letra: letras.append(letra))
        m.ejecutar_primitivas(["noop"])
        assert letras == [ord("s")]
    finally:
        m.cerrar()


def test_minihack_regla_4_contrato_1_noop_no_toca_el_juego(monkeypatch):
    m = _minihack(1)
    try:
        m.reiniciar(SEMILLA)
        letras: List[int] = []
        monkeypatch.setitem(m._acciones, ord("s"), 0)
        monkeypatch.setattr(m, "_letra", lambda letra: letras.append(letra))
        m.ejecutar_primitivas(["noop"])
        assert letras == []
    finally:
        m.cerrar()


# --- regla 7 (encargo 68, pieza 0): abrir, golpear y esperar, si la tarea trae su acción ---------------------------

SALA_CON_PUERTA = """
MAZE: "mylevel", ' '
FLAGS:premapped
INIT_MAP: solidfill,' '
GEOMETRY:center,center
MAP
-------
|.....|
|.....+
|.....|
-------
ENDMAP
REGION:(0,0,6,4),lit,"ordinary"
DOOR:closed,(6,2)
BRANCH:(5,2,5,2),(4,1,4,1)
"""   # el formato de ``minihack.LevelGenerator`` (el nivel se llama «mylevel»): el cuerpo empieza junto a la puerta
# Movimientos (k, l, j, h), abrir (o), golpear (^D) y buscar (s): las letras de NetHack.
ACCIONES_SALA = (ord("k"), ord("l"), ord("j"), ord("h"), ord("o"), 4, ord("s"))


def _sala(contrato: int = 2) -> Any:
    pytest.importorskip("minihack")
    pytest.importorskip("nle")
    from ida.mundos.minihack import MundoMiniHack
    return MundoMiniHack(entorno="MiniHack-Navigation-Custom-v0", manual=False, contrato=contrato,
                         des_file=SALA_CON_PUERTA, acciones=ACCIONES_SALA)


def _puerta(obs: Observacion, clase: str = "puerta") -> Optional[Pos]:
    e = _cosa(obs, clase)
    return (int(e.datos["pos"][0]), int(e.datos["pos"][1])) if e is not None else None


def test_minihack_regla_7_actos_si_la_tarea_los_trae():
    from ida.nucleo.vocabulario import Verbo
    m = _sala(2)
    try:
        m.reiniciar(SEMILLA)
        prims = m.primitivas()
        for acto in ("open", "kick"):
            assert {f"{acto}_{d}" for d in ("up", "down", "left", "right")} <= set(prims)
        assert "apply" not in prims
        assert {Verbo.USAR, Verbo.ESPERAR} <= m.verbos()
        assert type(m.registro().cuerpo).__name__ == "CuerpoMiniHack"
    finally:
        m.cerrar()
    m = _sala(1)
    try:
        m.reiniciar(SEMILLA)
        assert not any(p.startswith(("open_", "kick_")) for p in m.primitivas())
        assert Verbo.USAR not in m.verbos() and Verbo.ESPERAR not in m.verbos()
    finally:
        m.cerrar()
    # En una tarea sin esas acciones (Room-Monster), nada cambia con el contrato 2.
    m = _minihack(2)
    try:
        m.reiniciar(SEMILLA)
        assert not any(p.startswith(("open_", "kick_")) for p in m.primitivas())
        assert Verbo.ESPERAR not in m.verbos()
    finally:
        m.cerrar()


def test_minihack_regla_7_abrir_la_puerta_contestando_la_direccion():
    m = _sala(2)
    try:
        m.reiniciar(SEMILLA)
        obs = m.observar()
        aqui, puerta = _celda(obs.ubicacion), _puerta(obs)
        assert puerta is not None and _dist(aqui, puerta) == 1, "la sala pone el cuerpo junto a la puerta cerrada"
        direccion = {(0, -1): "up", (0, 1): "down", (-1, 0): "left", (1, 0): "right"}[(puerta[0] - aqui[0], puerta[1] - aqui[1])]
        for _ in range(20):            # en NetHack una puerta puede atascarse: se reintenta
            t = m.t
            m.ejecutar_primitivas([f"open_{direccion}"])
            assert m.t == t + 2, "abrir y contestar la dirección: dos pasos de la tarea"
            if _puerta(m.observar(), "puerta_abierta") == puerta:
                break
        else:
            pytest.fail("la puerta no se abrió en 20 intentos")
        assert m.orientacion == (puerta[0] - aqui[0], puerta[1] - aqui[1])
        assert _celda(m.observar().ubicacion) == aqui, "abrir no mueve el cuerpo"
    finally:
        m.cerrar()


def test_minihack_regla_7_golpear_y_esperar_gastan_pasos():
    m = _sala(2)
    try:
        m.reiniciar(SEMILLA)
        t = m.t
        m.ejecutar_primitivas(["kick_up"])
        assert m.t == t + 2 and m.orientacion == (0, -1)
        t = m.t
        m.ejecutar_primitivas(["noop"])
        assert m.t == t + 1, "con buscar en la tarea, noop gasta un paso"
    finally:
        m.cerrar()


def test_minihack_regla_7_el_motor_traduce_usar_con_acto():
    from types import SimpleNamespace

    from ida.mundos.minihack.cuerpo import MotorMiniHack
    from ida.nucleo.pieza import Pieza
    from ida.nucleo.vocabulario import Verbo

    yo = Pieza(id="yo", tipo="Propiocepcion", carga={"ubicacion": "celda_5_5", "cuerpo": {"orientacion": (0, 1)}})
    piezas = {"Propiocepcion": {"yo": yo}, "Exterocepcion": {}}
    ctx = SimpleNamespace(onda=SimpleNamespace(ev=lambda canal: piezas.get(canal, {})))
    disponibles = ["move_up", "move_down", "move_left", "move_right", "do", "noop", "open_right", "kick_right"]
    motor = MotorMiniHack(2)

    def usar(acto: Optional[str]) -> List[str]:
        datos = {"acto": acto} if acto is not None else {}
        d = Pieza(id="decision", tipo="Decision", carga={"verbo": Verbo.USAR, "objetivo": "puerta_6_5", "datos": datos})
        return motor.primitivas(d, ctx, disponibles)  # type: ignore[arg-type]

    assert usar("abrir") == ["open_right"]
    assert usar("golpear") == ["kick_right"]
    assert usar("otro") == []
    assert usar(None) == [], "sin acto es apply, que esta tarea no trae"


def _contra_la_pared(m: Any) -> Pos:
    """Sube hasta tener la pared encima (según ``cuerpo["casillas"]``) y empuja contra ella: queda de cara a la pared."""
    for _ in range(40):
        obs = m.observar()
        x, y = _celda(obs.ubicacion)
        m.ejecutar_primitivas(["move_up"])
        if obs.cuerpo["casillas"].get((x, y - 1)) == "pared":
            return x, y - 1
    pytest.fail("no llegó a la pared de arriba")


@pytest.mark.parametrize("contrato", [1, 2])
def test_minihack_regla_5_pared_y_suelo_son_terreno(contrato):
    m = _minihack(contrato, KEYROOM)   # Room-Monster no dibuja paredes
    try:
        m.reiniciar(SEMILLA)
        pared = _contra_la_pared(m)
        obs = m.observar()
        assert obs.cuerpo["casillas"].get(pared) == "pared"
        assert not any(e.clase in ("pared", "suelo") and not e.rasgos.get("lugar") for e in obs.entidades)
        delante = obs.cuerpo["delante"]
        if contrato == 2:
            assert delante is None
            m.ejecutar_primitivas(["move_down"])          # de cara al suelo
            obs = m.observar()
            x, y = _celda(obs.ubicacion)
            if obs.cuerpo["casillas"].get((x, y + 1)) == "suelo":
                assert obs.cuerpo["delante"] is None
        else:
            assert delante is not None and delante["clase"] == "pared"
    finally:
        m.cerrar()


def _sin_recompensa(obs: Observacion, ef: Efecto) -> None:
    nombres = {f.name for f in dataclasses.fields(Observacion)} | {f.name for f in dataclasses.fields(Efecto)}
    assert not any("recompensa" in n or "reward" in n for n in nombres)
    for d in (obs.cuerpo or {}, ef.medidas or {}, obs.vitales or {}):
        assert not any("recompensa" in str(k) or "reward" in str(k) for k in d)


def test_minihack_regla_6_sin_recompensa():
    m = _minihack(2)
    try:
        m.reiniciar(SEMILLA)
        ef = m.ejecutar_primitivas(["move_up"])
        _sin_recompensa(m.observar(), ef)
    finally:
        m.cerrar()


# --- MiniGrid, contrato 2 -------------------------------------------------------------------------------------------

def test_minigrid_regla_2_la_meta_sacia():
    m = _minigrid(2, "MiniGrid-Empty-5x5-v0")
    try:
        m.reiniciar(SEMILLA)
        assert m.observar().vitales["alimentacion"] == 50.0
        m.ejecutar_primitivas(["right"])
        assert m.observar().vitales["alimentacion"] == pytest.approx(50.0 * (1 - 1 / m._base.max_steps))
        m.ejecutar_primitivas(["left", "forward", "forward", "right", "forward", "forward"])  # Empty-5x5: meta en (3, 3)
        assert m.causa_fin == "meta"
        assert m.observar().vitales["alimentacion"] == 100.0
    finally:
        m.cerrar()


def test_minigrid_regla_2_contrato_1_no_cambia():
    m = _minigrid(1, "MiniGrid-Empty-5x5-v0")
    try:
        m.reiniciar(SEMILLA)
        assert m.observar().vitales["alimentacion"] == 100.0
    finally:
        m.cerrar()


@pytest.mark.parametrize("contrato", [1, 2])
def test_minigrid_regla_5_las_paredes_son_terreno(contrato):
    m = _minigrid(contrato)
    try:
        m.reiniciar(SEMILLA)
        obs = m.observar()
        assert "pared" in obs.cuerpo["casillas"].values()
        paredes = [e for e in obs.entidades if e.clase == "pared"]
        assert (paredes == []) == (contrato == 2)
    finally:
        m.cerrar()


@pytest.mark.parametrize("contrato", [1, 2])
def test_minigrid_regla_5_delante_es_none_ante_pared_o_vacio(contrato):
    """Empty-5x5: nace en (1, 1) mirando al este, con la casilla vacía delante; tras dos avances, la pared."""
    m = _minigrid(contrato, "MiniGrid-Empty-5x5-v0")
    try:
        m.reiniciar(SEMILLA)
        vistos = []
        for _ in range(3):
            obs = m.observar()
            x, y = _celda(obs.ubicacion)
            dx, dy = obs.cuerpo["orientacion"]
            vistos.append((obs.cuerpo["casillas"].get((x + dx, y + dy)), obs.cuerpo["delante"]))
            m.ejecutar_primitivas(["forward"])
        assert [c for c, _ in vistos] == ["vacio", "vacio", "pared"]
        for clase, delante in vistos:
            if contrato == 2:
                assert delante is None
            else:
                assert delante is not None and delante["clase"] == clase
    finally:
        m.cerrar()


def test_minigrid_regla_4_un_latido_sin_accion_gasta_un_paso():
    m = _minigrid(2)
    try:
        m.reiniciar(SEMILLA)
        m.observar()
        antes = m._base.step_count
        m.observar()
        assert m._base.step_count == antes + 1
    finally:
        m.cerrar()


def test_minigrid_regla_6_sin_recompensa():
    m = _minigrid(2)
    try:
        m.reiniciar(SEMILLA)
        ef = m.ejecutar_primitivas(["forward"])
        _sin_recompensa(m.observar(), ef)
    finally:
        m.cerrar()


@pytest.mark.parametrize("crear", [_minihack, _minigrid], ids=["minihack", "minigrid"])
def test_contrato_desconocido(crear):
    with pytest.raises(ValueError):
        crear(3)


# --- determinismo: misma semilla, misma vida, con los dos contratos --------------------------------------------------

def _vida(m: Any, semilla: int, latidos: int = 120) -> List[Any]:
    from ida.core.latido import Organismo
    from ida.nucleo.azar import Azar
    from ida.nucleo.linaje import Arquetipo
    from ida.nucleo.memoria import Memoria
    from ida.sistemas import crear_sistemas

    azar = Azar(semilla)
    m.reiniciar(azar.semilla)
    memoria = Memoria(m.perfil.memoria)
    memoria.aplicar_manual(m.manual())
    org = Organismo(m, crear_sistemas(), Arquetipo(linaje="contrato", apertura=0.5, responsabilidad=0.5,
                                                    neuroticismo=0.5, extraversion=0.5, umbral_miedo=0.6),
                    memoria, azar, con_experiencia=True)
    org.ops_por_ms = 40.0
    traza: List[Any] = []

    def anotar(o: Any, onda: Any) -> None:
        accion = onda.ef("Accion").get("Accion")
        if accion is not None:
            verbo = accion.carga.get("verbo")
            traza.append((o.ciclo, getattr(verbo, "value", verbo), str(accion.carga.get("objetivo")), m.t))

    org.vivir(latidos, al_latir=anotar)
    traza.append(("fin", m.diagnostico().get("causa_fin"), m.t))
    return traza


@pytest.mark.parametrize("contrato", [1, 2])
@pytest.mark.parametrize("crear", [_minihack, _minigrid], ids=["minihack", "minigrid"])
def test_determinismo(crear, contrato):
    m = crear(contrato)
    try:
        a = _vida(m, SEMILLA)
        b = _vida(m, SEMILLA)
    finally:
        m.cerrar()
    assert len(a) > 1 and a == b

