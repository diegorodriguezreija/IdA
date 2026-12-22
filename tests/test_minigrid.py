"""Mundo MiniGrid (G1, ``docs/DISENO_MINIGRID.md``): adaptador, manual estricto, motivación, locomoción por giro y andamio.

- La percepción coincide con la rejilla real: cada pieza en su casilla, con su clase, y los lugares son transitables.
- El manual solo tiene hechos con cita literal de la documentación (el docstring de cada entorno en minigrid 3.3.0).
- La alimentación baja con cada paso y llega a cero con ``max_steps``; la meta la sacia; la lava mata.
- El Motor con locomoción por giro: giros más avance, sinergias y juicio del avance.
- El diagnóstico y la recompensa no entran en el organismo.
- Sin andamio (G2): la posición propia y la de lo visto están en el marco propio del cuerpo (origen donde nació), con
  error de posición 0; la posición real solo está en el diagnóstico.
"""

import pathlib
import re
import unicodedata
from types import SimpleNamespace
from typing import Any, Dict, Iterator, List

import pytest

pytest.importorskip("minigrid")

from ida.cuerpos.cuadricula import Cuadricula  # noqa: E402
from ida.cuerpos.cuadricula.motor import MotorCuadricula  # noqa: E402
from ida.mundos.minigrid import MundoMiniGrid  # noqa: E402
from ida.mundos.minigrid import adaptador  # noqa: E402
from ida.nucleo.mundo import Efecto  # noqa: E402
from ida.nucleo.vocabulario import Verbo  # noqa: E402

RAIZ = pathlib.Path(__file__).resolve().parent.parent
GIRO = dict(adaptador.PRIMITIVAS_CUERPO)


def _normalizar(texto: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", texto)).strip()


def _paseo(m: MundoMiniGrid, n: int, semilla: int) -> Iterator[Any]:
    """La observación de cada paso de un paseo con acciones de locomoción al azar (repetible), antes del paso siguiente."""
    import random

    rng = random.Random(semilla)
    yield m.observar()
    for _ in range(n):
        if m.terminado():
            return
        m.ejecutar_primitivas([rng.choice(["left", "right", "forward", "forward"])])
        if not m.terminado():
            yield m.observar()


@pytest.mark.parametrize("entorno", ["MiniGrid-Empty-8x8-v0", "MiniGrid-FourRooms-v0"])
def test_la_percepcion_coincide_con_la_rejilla(entorno: str) -> None:
    m = MundoMiniGrid(entorno=entorno)
    m.reiniciar(31)
    base = m.env.unwrapped
    nx, ny = (int(v) for v in base.agent_pos)       # el marco propio tiene el origen donde nació

    def clase_real(x: int, y: int) -> str:
        x, y = x + nx, y + ny
        """La de la rejilla; fuera de ella, pared: así rellena MiniGrid la vista más allá del borde (``Grid.slice``),
        y es lo que ve cualquier agente."""
        if not (0 <= x < base.width and 0 <= y < base.height):
            return "pared"
        celda = base.grid.get(x, y)
        return adaptador.CLASES[celda.type] if celda is not None else adaptador.VACIO

    vistos = 0
    for o in _paseo(m, 60, 31):
        assert o.ubicacion == f"celda_{base.agent_pos[0] - nx}_{base.agent_pos[1] - ny}"
        assert m.error_posicion() == 0
        assert tuple(o.cuerpo["orientacion"]) == tuple(int(v) for v in base.dir_vec)
        for e in o.entidades:
            x, y = e.datos["pos"]
            if e.datos.get("por_ver"):     # percepción activa (G3): vecina que el cuerpo nunca ha visto
                assert (x, y) not in o.cuerpo["casillas"], e.id      # fuera de la vista ahora
                assert abs(x + nx - base.agent_pos[0]) + abs(y + ny - base.agent_pos[1]) == 1
            elif e.rasgos.get("lugar"):
                celda = base.grid.get(x + nx, y + ny)
                assert celda is None or celda.can_overlap(), e.id
                assert abs(x + nx - base.agent_pos[0]) + abs(y + ny - base.agent_pos[1]) == 1
            else:
                assert clase_real(x, y) == e.clase, e.id
                vistos += 1
        for (x, y), clase in o.cuerpo["casillas"].items():
            assert clase_real(x, y) == clase
        assert m.observar().ubicacion == o.ubicacion   # observar no cambia el mundo
    assert vistos > 100
    m.cerrar()


def test_no_ve_detras_ni_a_traves_de_las_paredes() -> None:
    """La casilla de detrás nunca es algo visto (solo puede ser un lugar «por ver», G3) y lo que MiniGrid marca «unseen» no
    llega."""
    m = MundoMiniGrid(entorno="MiniGrid-FourRooms-v0")
    m.reiniciar(32)
    for o in _paseo(m, 40, 32):
        rels = {tuple(e.datos["rel"]) for e in o.entidades if not e.datos.get("por_ver")}
        assert all(adelante >= 0 for adelante, _ in rels)
        assert (-1, 0) not in rels
    assert all(t != "unseen" for _, t, _, _ in m._vistas())
    m.cerrar()


def test_sin_andamio_g1() -> None:
    """G2: el andamio de G1 (la posición real como ubicación) ya no está. El organismo nace en el origen de su marco
    aunque el agente esté en otra casilla, y la posición real solo se lee en el diagnóstico y en la propiocepción del
    avance."""
    import inspect

    assert not hasattr(adaptador, "ANDAMIO_G1")
    m = MundoMiniGrid(entorno="MiniGrid-Empty-5x5-v0")
    m.reiniciar(31)
    assert tuple(m.env.unwrapped.agent_pos) == (1, 1)
    assert m.observar().ubicacion == "celda_0_0"
    m.ejecutar_primitivas(["forward", "right", "forward"])
    assert m.observar().ubicacion == "celda_1_1" and m.error_posicion() == 0
    fuente = inspect.getsource(adaptador.MundoMiniGrid)
    assert fuente.count("self._base.agent_pos") == 1                   # solo en _posicion_real
    lectores = {n for n, f in vars(adaptador.MundoMiniGrid).items() if callable(f) and "_posicion_real()" in inspect.getsource(f)}
    assert lectores == {"reiniciar", "ejecutar_primitivas", "error_posicion", "diagnostico"}
    for nombre in ("observar", "_vistas", "_en_brujula"):
        assert "_posicion_real" not in inspect.getsource(getattr(adaptador.MundoMiniGrid, nombre))
    m.cerrar()


def test_manual_con_citas_literales() -> None:
    """Cada cita del manual está, letra por letra (salvo espacios), en el docstring del entorno que dice su lugar."""
    import minigrid

    carpeta = pathlib.Path(minigrid.__file__).parent
    manual = adaptador.cargar_manual()
    sujetos = {(h.get("sujeto"), h.get("relacion")) for h in manual["hechos"] if h["tipo"] == "proposicion"}
    assert {("meta", "NUTRITIVO"), ("lava", "PELIGROSO")} <= sujetos
    assert any(h["tipo"] == "requisito" and h["objetivo"] == "puerta_con_llave" and "llave" in h["requiere_inventario"] for h in manual["hechos"])
    for h in manual["hechos"]:
        if h["tipo"] == "nota":
            continue
        assert not h.get("pasos") or h.get("cita_pasos"), f"{h['id']}: pasos sin cita"
        for cita, lugar in ((h["cita"], h["lugar"]), (h.get("cita_necesidad"), h.get("lugar_necesidad")),
                            (h.get("cita_pasos"), h.get("lugar_pasos")),
                            (h.get("cita_con_llave"), h.get("lugar_con_llave"))):
            if not cita:
                continue
            fichero = re.search(r"minigrid/(envs/\w+\.py)", lugar)
            assert fichero, h["id"]
            texto = _normalizar((carpeta / fichero.group(1)).read_text(encoding="utf-8"))
            assert _normalizar(cita) in texto, f"{h['id']}: «{cita}» no está en {fichero.group(1)}"


def test_alimentacion_baja_con_los_pasos_y_la_meta_sacia() -> None:
    m = MundoMiniGrid(entorno="MiniGrid-Empty-5x5-v0")
    m.reiniciar(31)
    tope = m.env.unwrapped.max_steps
    assert m.observar().vitales["alimentacion"] == 100.0
    ef = m.ejecutar_primitivas(["forward"])          # (1,1) -> (2,1), mirando al este
    assert m.observar().vitales["alimentacion"] == pytest.approx(100.0 * (1 - 1 / tope))
    assert ef.delta["alimentacion"] < 0 and ef.medidas["avance"] is True
    ef = m.ejecutar_primitivas(["forward", "right", "forward", "forward"])   # a la meta (3,3)
    assert m.terminado() and m.diagnostico()["causa_fin"] == "meta"
    assert ef.delta["alimentacion"] > 0 and not ef.muerte
    assert m.observar().vitales["alimentacion"] == 100.0
    assert "recompensa" not in vars(ef) and "recompensa" not in str(m.observar().cuerpo)
    m.cerrar()


def test_el_tiempo_agota_la_alimentacion() -> None:
    m = MundoMiniGrid(entorno="MiniGrid-Empty-5x5-v0")
    m.reiniciar(31)
    while not m.terminado():
        m.ejecutar_primitivas(["left"])
    assert m.diagnostico()["causa_fin"] == "tiempo"
    assert m.observar().vitales["alimentacion"] == 0.0


def test_la_lava_mata() -> None:
    from minigrid.core.world_object import Lava

    m = MundoMiniGrid(entorno="MiniGrid-Empty-5x5-v0")
    m.reiniciar(31)
    base = m.env.unwrapped
    base.grid.set(*base.front_pos, Lava())
    ef = m.ejecutar_primitivas(["forward", "forward"])
    assert ef.muerte and ef.delta["vitalidad"] < 0 and m.terminado()
    assert m.diagnostico()["causa_fin"] == "lava" and m.t == 1     # tras el fin no se ejecuta nada más


def test_avanzar_contra_una_pared_no_avanza() -> None:
    m = MundoMiniGrid(entorno="MiniGrid-Empty-5x5-v0")
    m.reiniciar(31)
    ef = m.ejecutar_primitivas(["left", "forward"])        # mira al norte, contra la pared
    assert ef.medidas["avance"] is False and m.observar().cuerpo["avance"] is False


# --- Motor con locomoción por giro ---------------------------------------------------------------------------------

class _Onda:
    def __init__(self, ev: Dict[str, Dict[str, Any]]) -> None:
        self._ev = ev

    def ev(self, tipo: str) -> Dict[str, Any]:
        return self._ev.get(tipo, {})


def _ctx(aqui: Any, cara: Any) -> Any:
    yo = SimpleNamespace(carga={"ubicacion": f"celda_{aqui[0]}_{aqui[1]}", "cuerpo": {"orientacion": cara}})
    return SimpleNamespace(onda=_Onda({"Propiocepcion": {"yo": yo}}))


def _intencion(verbo: Verbo, objetivo: str) -> Any:
    return SimpleNamespace(carga={"verbo": verbo, "objetivo": objetivo})


TODAS = list(adaptador.ACCIONES)


@pytest.mark.parametrize("destino,esperado", [
    ((3, 2), ["forward"]),                       # delante (mira al este)
    ((2, 3), ["right", "forward"]),              # a la derecha (sur)
    ((2, 1), ["left", "forward"]),               # a la izquierda (norte)
    ((1, 2), ["right", "right", "forward"]),     # detrás: media vuelta
    ((4, 2), []),                                # no es vecina
])
def test_motor_giro_mover(destino: Any, esperado: List[str]) -> None:
    motor = MotorCuadricula(3, "giro", GIRO)
    assert motor.primitivas(_intencion(Verbo.MOVER, f"celda_{destino[0]}_{destino[1]}"), _ctx((2, 2), (1, 0)), TODAS) == esperado


def test_motor_giro_interacciones_y_sinergia() -> None:
    motor = MotorCuadricula(3, "giro", GIRO)
    ctx = _ctx((2, 2), (1, 0))
    assert motor.primitivas(_intencion(Verbo.COMER, "meta_2_3"), ctx, TODAS) == ["right", "forward"]
    assert motor.primitivas(_intencion(Verbo.COGER, "llave_3_2"), ctx, TODAS) == ["pickup"]
    assert motor.primitivas(_intencion(Verbo.USAR, "puerta_2_1"), ctx, TODAS) == ["left", "toggle"]
    assert motor.primitivas(_intencion(Verbo.SOLTAR, ""), ctx, TODAS) == ["drop"]
    assert motor.primitivas(_intencion(Verbo.ATACAR, "bola_3_2"), ctx, TODAS) == []     # sin primitiva declarada
    corto = MotorCuadricula(2, "giro", GIRO)                                           # no cabe: lo que falta, otro latido
    assert corto.primitivas(_intencion(Verbo.MOVER, "celda_1_2"), ctx, TODAS) == ["right", "right"]


def test_motor_giro_juzga_el_avance() -> None:
    motor = MotorCuadricula(3, "giro", GIRO)
    mover = _intencion(Verbo.MOVER, "celda_3_2")
    assert motor.juzgar(mover, ["forward"], Efecto(medidas={"avance": True}))
    assert not motor.juzgar(mover, ["forward"], Efecto(medidas={"avance": False}))
    assert motor.juzgar(mover, ["right", "right"], Efecto(medidas={"avance": None}))   # G4a: un giro puro observa
    assert motor.observar_al_girar and not MotorCuadricula().observar_al_girar          # lo deduce de la locomoción
    directo = MotorCuadricula()                                                         # Crafter: como antes
    assert directo.juzgar(mover, ["move_right"], Efecto())


def test_locomocion_desconocida_o_incompleta() -> None:
    with pytest.raises(ValueError):
        Cuadricula(locomocion="volar")
    with pytest.raises(ValueError):
        Cuadricula(locomocion="giro", primitivas={"avanzar": "forward"})
    assert Cuadricula().locomocion == "directa"


# --- lo que el organismo no lee ---------------------------------------------------------------------------------------

def test_el_diagnostico_solo_lo_leen_las_herramientas() -> None:
    """Ningún módulo de ``ida`` fuera de los adaptadores de MiniGrid y MiniHack llama a ``diagnostico()`` ni lee la
    recompensa del entorno: son solo para medir (``herramientas/evaluar_minigrid.py`` y
    ``herramientas/evaluar_minihack.py``)."""
    patron = re.compile(r"\.diagnostico\(\)|\.recompensa\b")
    culpables = [str(p.relative_to(RAIZ)) for p in (RAIZ / "ida").rglob("*.py")
                 if not ({"minigrid", "minihack"} & set(p.parts)) and patron.search(p.read_text(encoding="utf-8"))]
    assert culpables == []
    assert "diagnostico()" in (RAIZ / "herramientas" / "evaluar_minigrid.py").read_text(encoding="utf-8")


def test_una_vida_llega_a_la_meta_en_la_sala_pequena() -> None:
    """Prueba de humo: un individuo recién nacido, con el manual, llega a la meta de Empty-5x5."""
    from ida.core.latido import Organismo
    from ida.nucleo.azar import Azar
    from ida.nucleo.linaje import Arquetipo
    from ida.nucleo.memoria import Memoria
    from ida.sistemas import crear_sistemas

    m = MundoMiniGrid(entorno="MiniGrid-Empty-5x5-v0")
    m.reiniciar(31)
    memoria = Memoria(m.perfil.memoria)
    memoria.aplicar_manual(m.manual())
    org = Organismo(m, crear_sistemas(), Arquetipo(linaje="MiniGrid"), memoria, Azar(31), con_experiencia=True)
    org.ops_por_ms = 40.0
    org.vivir(200)
    assert m.diagnostico()["causa_fin"] == "meta"
    m.cerrar()


# --- integración de trayectoria (G2) ------------------------------------------------------------------------------------

def test_odometria_integra_y_corrige_la_deriva() -> None:
    from ida.cuerpos.cuadricula.odometria import Odometria

    o = Odometria()
    import random

    rng = random.Random(3)
    escena = {(x, y): rng.choice(["pared", "vacio", "lava", "bola"]) for x in range(-6, 7) for y in range(-6, 7)}

    def vista(pos):     # lo que se ve desde la posición verdadera, relativo al cuerpo, sin la propia
        return {(x - pos[0], y - pos[1]): c for (x, y), c in escena.items() if abs(x - pos[0]) <= 3 and abs(y - pos[1]) <= 3 and (x, y) != pos}

    verdad = (0, 0)
    assert o.percibir(vista(verdad)) is None
    for paso in ((1, 0), (1, 0), (0, 1)):
        verdad = (verdad[0] + paso[0], verdad[1] + paso[1])
        o.avanzar(paso)
        assert o.percibir(vista(verdad)) is None and o.posicion == verdad   # propiocepción exacta: no corrige
    o.posicion = (o.posicion[0] + 1, o.posicion[1])                        # deriva de una casilla (un patinazo)
    assert o.percibir(vista(verdad)) == (-1, 0) and o.posicion == verdad and o.correcciones == 1


def test_error_de_posicion_cero_en_un_paseo() -> None:
    m = MundoMiniGrid(entorno="MiniGrid-FourRooms-v0")
    m.reiniciar(41)
    for _ in _paseo(m, 80, 41):
        assert m.error_posicion() == 0
    assert m.diagnostico()["correcciones"] == 0
    m.cerrar()


def test_odometria_no_corrige_si_hay_dos_alternativas() -> None:
    """Con una escena periódica (desplazar una casilla en diagonal la deja igual) la deriva es ambigua: no se corrige."""
    from ida.cuerpos.cuadricula.odometria import Odometria

    o = Odometria()
    escena = {(x, y): ("pared" if (x * 7 + y * 3) % 5 == 0 else "vacio") for x in range(-6, 7) for y in range(-6, 7)}
    o.percibir({(x, y): c for (x, y), c in escena.items() if abs(x) <= 3 and abs(y) <= 3 and (x, y) != (0, 0)})
    o.posicion = (1, 0)
    o.percibir({(x, y): c for (x, y), c in escena.items() if abs(x) <= 3 and abs(y) <= 3 and (x, y) != (0, 0)})
    assert o.correcciones == 0


# --- G3: la misión como señal --------------------------------------------------------------------------------------------

@pytest.mark.parametrize("mision, esperado", [
    ("get to the green goal square", ("COMER", "meta", None)),
    ("reach the goal", ("COMER", "meta", None)),
    ("use the key to open the door and then get to the goal", ("COMER", "meta", None)),
    ("open the door", ("USAR", "puerta_con_llave", None)),
    ("pick up the purple box", ("COGER", "caja", "morado")),
    ("pick up the red ball", ("COGER", "bola", "rojo")),
    ("pick up the grey key", ("COGER", "llave", "gris")),
])
def test_plantillas_de_mision(mision: str, esperado: Any) -> None:
    reconocida = adaptador.objetivo_de_mision(mision, adaptador.cargar_manual())
    assert reconocida is not None and reconocida[0] == esperado


@pytest.mark.parametrize("mision", ["pick up the pink box", "go to the red ball", "open the door please", ""])
def test_sin_lenguaje_libre(mision: str) -> None:
    """Lo que no casa con una plantilla fija no se interpreta."""
    assert adaptador.objetivo_de_mision(mision, adaptador.cargar_manual()) is None


@pytest.mark.parametrize("entorno", adaptador.ENTORNOS)
def test_cada_tarea_tiene_su_mision_y_su_meta(entorno: str) -> None:
    """Cada tarea del banco reconoce su misión; con manual, la meta del episodio entra como hecho «meta»."""
    m = MundoMiniGrid(entorno=entorno)
    m.reiniciar(31)
    assert m.diagnostico()["mision_reconocida"] and m.objetivo is not None
    metas = [h for h in m.manual()["hechos"] if h["tipo"] == "meta"]
    assert (metas[-1]["verbo"], metas[-1]["objetivo"]) == m.objetivo[:2]
    assert all(h["necesidad"] == "hambre" for h in metas)
    con_puerta = any(t in entorno for t in ("DoorKey", "UnlockPickup", "KeyCorridor"))
    assert [(h["verbo"], h["objetivo"]) for h in metas[:-1]] == ([("USAR", "puerta_con_llave")] if con_puerta else [])
    assert "mission" not in str(m.observar().cuerpo)
    m.cerrar()


def test_mision_desconocida_es_fallo() -> None:
    """Una misión sin plantilla: sin meta del episodio y, aunque MiniGrid termine con éxito, el episodio es un fallo."""
    m = MundoMiniGrid(entorno="MiniGrid-Empty-5x5-v0")
    m.reiniciar(31)
    m.objetivo, m.plantilla = None, None
    m.hitos["mision_reconocida"] = False
    assert not any(h["tipo"] == "meta" for h in m.manual()["hechos"])
    ef = m.ejecutar_primitivas(["forward", "forward", "right", "forward", "forward"])
    assert m.terminado() and m.diagnostico()["causa_fin"] == "otra" and not m.diagnostico()["exito"]
    assert "alimentacion" not in ef.delta or ef.delta["alimentacion"] < 0
    m.cerrar()


def _plan_bfs(m: MundoMiniGrid, destino: Any) -> List[str]:
    """Primitivas para quedar delante de ``destino`` (posición real), por BFS sobre (posición, rumbo) en la rejilla real
    (solo para preparar el test)."""
    from collections import deque

    base = m.env.unwrapped
    inicio = (tuple(int(v) for v in base.agent_pos), int(base.agent_dir))
    vec = adaptador.DIRECCIONES
    previo: Dict[Any, Any] = {inicio: None}
    cola = deque([inicio])
    while cola:
        (x, y), d = estado = cola.popleft()
        if (x + vec[d][0], y + vec[d][1]) == tuple(destino):
            pasos: List[str] = []
            while previo[estado] is not None:
                estado, accion = previo[estado]
                pasos.append(accion)
            return pasos[::-1]
        dx, dy = vec[d]
        celda = base.grid.get(x + dx, y + dy)
        for siguiente, accion in ((((x, y), (d - 1) % 4), "left"), (((x, y), (d + 1) % 4), "right"),
                                  (((x + dx, y + dy), d), "forward")):
            if accion == "forward" and not (celda is None or celda.can_overlap()):
                continue
            if siguiente not in previo:
                previo[siguiente] = (estado, accion)
                cola.append(siguiente)
    raise AssertionError("sin camino")


def test_unlock_abrir_la_puerta_sacia() -> None:
    """Unlock: coger la llave y abrir la puerta cumple la misión: termina con éxito y sube la alimentación."""
    m = MundoMiniGrid(entorno="MiniGrid-Unlock-v0")
    m.reiniciar(31)
    base = m.env.unwrapped
    llave = next((x, y) for x in range(base.width) for y in range(base.height)
                 if (c := base.grid.get(x, y)) is not None and c.type == "key")
    m.ejecutar_primitivas(_plan_bfs(m, llave) + ["pickup"])
    assert m.observar().inventario["llave"] == 1.0
    puerta = next((x, y) for x in range(base.width) for y in range(base.height)
                  if (c := base.grid.get(x, y)) is not None and c.type == "door")
    ef = m.ejecutar_primitivas(_plan_bfs(m, puerta) + ["toggle"])
    diag = m.diagnostico()
    assert m.terminado() and diag["causa_fin"] == "objetivo" and diag["exito"]
    assert ef.delta["alimentacion"] > 0 and ef.obtenido == "puerta_con_llave"
    assert diag["primera_llave"] is not None and diag["puerta_abierta"] is not None
    m.cerrar()


def test_esperar_gasta_un_paso() -> None:
    """Un latido sin acción en el mundo (dos observaciones seguidas) gasta un paso con la acción que no hace nada: el
    tiempo y el hambre corren; la primera observación tras nacer no gasta paso y «done» no termina el episodio."""
    m = MundoMiniGrid(entorno="MiniGrid-DoorKey-5x5-v0")
    m.reiniciar(31)
    tope = m.env.unwrapped.max_steps
    assert m.observar().vitales["alimentacion"] == 100.0 and m.t == 0
    pos = m.diagnostico()["pos"]
    obs = m.observar()
    assert m.t == 1 and not m.terminado() and m.diagnostico()["pos"] == pos
    assert obs.vitales["alimentacion"] == pytest.approx(100.0 * (1 - 1 / tope))
    m.ejecutar_primitivas(["left"])
    m.observar()
    assert m.t == 2                                   # tras actuar, la observación no gasta paso
    m.cerrar()


def test_percepcion_activa_lugares_por_ver() -> None:
    """Al nacer, la casilla de detrás no se ve: es un lugar «por ver» (detrás: rel = (-1, 0)); tras girarse a mirarla deja
    de serlo y la que queda a la espalda pasa a serlo."""
    m = MundoMiniGrid(entorno="MiniGrid-DoorKey-5x5-v0")
    m.reiniciar(31)
    por_ver = [e for e in m.observar().entidades if e.datos.get("por_ver")]
    assert por_ver and all(e.rasgos["lugar"] == 1.0 for e in por_ver)
    assert (-1, 0) in [tuple(e.datos["rel"]) for e in por_ver]
    m.ejecutar_primitivas(["left", "left"])
    assert not any(tuple(e.datos["rel"]) == (1, 0) for e in m.observar().entidades if e.datos.get("por_ver"))
    m.cerrar()


def test_percepcion_activa_no_ofrece_un_obstaculo_recordado() -> None:
    """G3-b: una puerta cerrada que queda a la espalda ya se vio y no se puede coger: no es un lugar «por ver» (si lo
    fuera, con dos puertas enfrentadas el cuerpo se giraría de una a otra sin fin). Lo que se puede coger sí lo es."""
    m = MundoMiniGrid(entorno="MiniGrid-KeyCorridorS3R1-v0")
    m.reiniciar(31)
    for _ in range(4):
        delante = m.observar().cuerpo["delante"]
        if delante is not None and delante["clase"] in ("puerta", adaptador.PUERTA_CON_LLAVE):
            break
        m.ejecutar_primitivas(["left"])
    assert delante is not None and delante["clase"] in ("puerta", adaptador.PUERTA_CON_LLAVE)
    m.ejecutar_primitivas(["left", "left"])
    detras = [e for e in m.observar().entidades if e.datos.get("por_ver") and tuple(e.datos["rel"]) == (-1, 0)]
    assert detras == []
    m.cerrar()


def test_en_crafter_perseguir_metas_no_sirve_al_hambre_ni_a_la_sed() -> None:
    """G3 (regla 1.a del arquitecto): ninguna meta del manual de Crafter declara la necesidad que sacia, así que
    PerseguirMetas no es elegible para hambre ni sed allí (comer o beber no pasa por S3)."""
    import json as _json
    from ida.mundos.crafter import adaptador as crafter

    for nombre in crafter.MANUALES.values():
        ruta = pathlib.Path(crafter.__file__).parent / nombre
        hechos = _json.loads(ruta.read_text(encoding="utf-8"))["hechos"]
        assert not any(h.get("tipo") == "meta" and h.get("necesidad") for h in hechos), nombre


# --- G3-c: puerta cerrada y puerta cerrada con llave ---------------------------------------------------------------------

def _delante(m: MundoMiniGrid) -> Any:
    """La entidad que el cuerpo tiene justo delante (rel = (1, 0)) en la observación de ahora."""
    return next(e for e in m.observar().entidades if tuple(e.datos["rel"]) == (1, 0) and not e.rasgos.get("lugar"))


def test_puerta_cerrada_y_con_llave_son_clases_distintas() -> None:
    """G3-c: la cerrada con llave se ve como «puerta_con_llave»; la cerrada y la abierta, como «puerta» (con su estado).
    USAR abre la cerrada sin llave; la cerrada con llave no se abre sin llave y, con ella, se abre y pasa a «puerta»."""
    from minigrid.core.world_object import Door, Key

    m = MundoMiniGrid(entorno="MiniGrid-Empty-5x5-v0")
    m.reiniciar(31)
    base = m.env.unwrapped
    base.grid.set(*base.front_pos, Door("yellow", is_locked=True))
    m.ejecutar_primitivas([adaptador.ESPERA])               # una observación nueva, con la puerta puesta
    e = _delante(m)
    assert e.clase == adaptador.PUERTA_CON_LLAVE and e.datos["estado"] == "con_llave"
    assert m.observar().cuerpo["delante"]["clase"] == adaptador.PUERTA_CON_LLAVE
    m.ejecutar_primitivas(["toggle"])                       # sin llave no se abre
    assert _delante(m).clase == adaptador.PUERTA_CON_LLAVE
    base.carrying = Key("yellow")
    m.ejecutar_primitivas(["toggle"])                       # con la llave se abre y se ve como una puerta abierta
    e = _delante(m)
    assert e.clase == "puerta" and e.datos["estado"] == "abierta"
    assert m.diagnostico()["con_llave_abierta"] == m.t and m.diagnostico()["puertas_abiertas"] == 1

    m.reiniciar(31)
    base = m.env.unwrapped
    base.grid.set(*base.front_pos, Door("blue"))
    m.ejecutar_primitivas([adaptador.ESPERA])
    e = _delante(m)
    assert e.clase == "puerta" and e.datos["estado"] == "cerrada"
    assert not any(x.rasgos.get("lugar") and tuple(x.datos["rel"]) == (1, 0) for x in m.observar().entidades)
    m.ejecutar_primitivas(["toggle"])                       # sin llave y sin requisitos: se abre
    assert _delante(m).datos["estado"] == "abierta"
    assert any(x.rasgos.get("lugar") and tuple(x.datos["rel"]) == (1, 0) for x in m.observar().entidades)
    assert m.diagnostico()["con_llave_abierta"] is None and m.diagnostico()["puertas_abiertas"] == 1
    m.cerrar()


def test_el_requisito_de_la_llave_solo_en_la_cerrada_con_llave() -> None:
    """G3-c: el manual solo pide llave para USAR la cerrada con llave; de la puerta cerrada no declara nada. Todo hecho que
    nombra la cerrada con llave lleva la cita literal que dice que está cerrada con llave («lock»)."""
    hechos = adaptador.cargar_manual()["hechos"]
    con_llave = [h for h in hechos if h["tipo"] == "requisito" and "llave" in (h.get("requiere_inventario") or {})]
    assert [(h["verbo"], h["objetivo"]) for h in con_llave] == [("USAR", adaptador.PUERTA_CON_LLAVE)]
    assert not any(h.get("objetivo") == "puerta" or ["USAR", "puerta"] in h.get("pasos", []) for h in hechos)
    for h in hechos:
        if h["tipo"] == "nota":
            continue
        nombra = h.get("objetivo") == adaptador.PUERTA_CON_LLAVE or any(o == adaptador.PUERTA_CON_LLAVE for _, o in h.get("pasos", []))
        if nombra:
            assert "lock" in h.get("cita_con_llave", ""), h["id"]


def test_keycorridor_tiene_puertas_de_las_dos_clases() -> None:
    """En KeyCorridor hay puertas cerradas sin llave alrededor de la sala donde se nace y una cerrada con llave."""
    m = MundoMiniGrid(entorno="MiniGrid-KeyCorridorS3R2-v0")
    m.reiniciar(31)
    base = m.env.unwrapped
    clases = [adaptador.clase_de_objeto(c) for x in range(base.width) for y in range(base.height)
              if (c := base.grid.get(x, y)) is not None and c.type == "door"]
    assert clases.count(adaptador.PUERTA_CON_LLAVE) == 1 and "puerta" in clases
    m.cerrar()

# --- Paso 2: clasificación del manual (D19) y misiones de las tareas reservadas (PROTOCOLO_MINIGRID.md, 4.2 y 8) --------

def test_hechos_del_manual_clasificados() -> None:
    """Todo hecho de tipo proposicion, requisito o mision declara su clase de D19: «invariante» o «tarea». Las notas,
    no (no son hechos)."""
    manual = adaptador.cargar_manual()
    for h in manual["hechos"]:
        if h["tipo"] in ("proposicion", "requisito", "mision"):
            assert h.get("clase") in ("invariante", "tarea"), h["id"]
        elif h["tipo"] == "nota":
            assert "clase" not in h, h["id"]
    clases = {h["id"]: h.get("clase") for h in manual["hechos"]}
    assert clases["P01"] == clases["P02"] == "invariante"
    assert all(clases[i] == "tarea" for i in ("R01", "R02", "R03", "R04", "M01", "M02", "M03", "M04", "M05", "M06"))


def test_misiones_de_las_reservadas_sin_pasos() -> None:
    """Regla 4.2: las plantillas de misión de las tareas reservadas solo dicen el verbo y el objetivo final, con cita;
    sin pasos ni requisitos nuevos, y de clase «tarea»."""
    manual = adaptador.cargar_manual()
    nuevas = [h for h in manual["hechos"] if h["id"] in ("M07", "M08", "M09")]
    assert len(nuevas) == 3
    for h in nuevas:
        assert h["tipo"] == "mision" and h["clase"] == "tarea" and h["cita"] and h["lugar"]
        assert not ({"pasos", "cita_pasos", "requiere_inventario", "requiere_cerca", "efecto"} & set(h)), h["id"]
    assert sum(1 for h in manual["hechos"] if h["tipo"] == "requisito") == 4


@pytest.mark.parametrize("mision, plantilla", [
    ("traverse the rooms to get to the goal", "M07"),                      # MultiRoom-N2-S4
    ("use the key to open the door and then get to the goal", "M03"),      # DoorKey-16x16
    ("pick up the yellow ball", "M06"),                                    # KeyCorridorS3R3
    ("avoid the lava and get to the green goal square", "M08"),            # LavaCrossingS9N1
    ("pick up the blue ball", "M06"),                                      # ObstructedMaze-1Dl
    ("pick up the green box", "M05"),                                      # BlockedUnlockPickup
])
def test_misiones_de_las_reservadas_reconocidas(mision: str, plantilla: str) -> None:
    """Las misiones literales de las tareas reservadas (minigrid 3.3.0) casan con su plantilla, sin ejecutar ninguna."""
    reconocida = adaptador.objetivo_de_mision(mision, adaptador.cargar_manual())
    assert reconocida is not None and reconocida[1] == plantilla
