"""Encargo 80: el repertorio general de actos (cuerpo por defecto, núcleo v2). Las pruebas 1-5 y 7-10 del encargo.

La prueba 6 (``Perfil.nucleo="actual"`` sin cambios) son ``herramientas/equivalencia.py``, ``tests/test_pureza.py`` y
``tests/test_trinquete_mundos.py``, que no cambian.
"""

import ast
import dataclasses
import json
import pathlib
from typing import Any, Dict, List, Optional, Set, Tuple

import pytest

from ida.core.latido import Organismo
from ida.core.memoria.valor_actos import SECCION
from ida.core.sentir import repertorio_general
from ida.core.sentir.repertorio_general import RepertorioGeneral
from ida.mundos.minimo import MundoMinimo
from ida.mundos.snake import MundoSnake
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.nucleo.mundo import Efecto, Entidad, Mundo, Observacion, Perfil
from ida.nucleo.vocabulario import Verbo
from ida.sistemas import crear_sistemas

RAIZ = pathlib.Path(__file__).resolve().parent.parent


def nacer(mundo: Mundo, semilla: int = 1, sin: Tuple[str, ...] = (), verbos: Optional[Set[Verbo]] = None) -> Organismo:
    if verbos is not None:
        mundo.verbos = lambda: set(verbos)   # type: ignore[method-assign]
    mundo.perfil = dataclasses.replace(mundo.perfil, nucleo="v2", nucleo_sin=sin)
    mundo.reiniciar(semilla)
    org = Organismo(mundo, crear_sistemas(mundo.perfil), Arquetipo(), Memoria(mundo.perfil.memoria), Azar(semilla))
    org.ops_por_ms = 40.0
    return org


def repertorio(onda: Any) -> Any:
    return onda.ev("Repertorio")["repertorio"]


def vida(mundo: Mundo, n: int = 200, **k: Any) -> List[Any]:
    """Las ondas de una vida (hasta ``n`` latidos)."""
    org, ondas = nacer(mundo, **k), []
    for _ in range(n):
        ondas.append(org.latir())
        if not org.soma.esta_vivo or mundo.terminado():
            break
    return ondas


def claves(ondas: List[Any]) -> Set[str]:
    return {a["clave"] for w in ondas for a in repertorio(w).carga["actos"]}


# --- 1. Pureza ---------------------------------------------------------------------------------------------------------
METODOS_DE_TEXTO = {"split", "rsplit", "partition", "rpartition", "startswith", "endswith", "find", "rfind", "index",
                    "rindex", "replace", "strip", "lstrip", "rstrip", "removeprefix", "removesuffix", "lower", "upper",
                    "isdigit", "isnumeric", "encode", "count", "format"}


def test_pureza_no_lee_rasgos_valorados_ni_analiza_identificadores():
    arbol = ast.parse(pathlib.Path(repertorio_general.__file__).read_text(encoding="utf-8"))
    textos = {n.value for n in ast.walk(arbol) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
    assert not textos & {"nutritivo", "peligro", "recurso", "novedad"}
    for n in ast.walk(arbol):
        # ningún método de análisis de texto, ni cortes, ni conversiones a número de nada que no sea un valor
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute):
            assert n.func.attr not in METODOS_DE_TEXTO, f"línea {n.lineno}: .{n.func.attr}()"
        assert not (isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Slice)), f"línea {n.lineno}: corte"
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("int", "hash", "ord", "len"):
            assert not any(isinstance(x, ast.Attribute) and x.attr == "id" for a in n.args for x in ast.walk(a)), n.lineno
        # los identificadores (``.id`` y la ubicación) solo se comparan por igualdad o pertenencia
        if isinstance(n, ast.BinOp):
            for lado in (n.left, n.right):
                assert not any(isinstance(x, ast.Attribute) and x.attr == "id" for x in ast.walk(lado)), n.lineno
                assert not any(isinstance(x, ast.Name) and x.id in ("aqui", "destino") for x in ast.walk(lado)), n.lineno
        if isinstance(n, ast.Compare):
            ids = any(isinstance(x, ast.Attribute) and x.attr == "id" or isinstance(x, ast.Name) and x.id in ("aqui", "destino")
                      for x in [n.left, *n.comparators])
            if ids:
                assert all(isinstance(o, (ast.Eq, ast.NotEq, ast.In, ast.NotIn)) for o in n.ops), n.lineno



def test_pureza_las_recetas_son_simbolos_cerrados():
    """Encargo 85: el nombre de una receta (``hacer:<nombre>``) es un símbolo cerrado. Ni el cuerpo que decide qué es una
    receta (``propias``, ``recetas``) ni el Repertorio que la ofrece lo dividen ni lo analizan: solo lo comparan por
    igualdad o pertenencia y lo copian."""
    import inspect
    import textwrap

    from ida.cuerpos.cuadricula.core.sentir import repertorio as rep_cuadricula
    from ida.cuerpos.cuadricula.motor import MotorCuadricula
    from ida.mundos.minihack.cuerpo import MotorMiniHack

    for funcion in (MotorCuadricula.propias, MotorCuadricula.recetas, MotorMiniHack.propias):
        definicion = ast.parse(textwrap.dedent(inspect.getsource(funcion))).body[0]
        assert isinstance(definicion, ast.FunctionDef)
        for n in (x for linea in definicion.body for x in ast.walk(linea)):   # el cuerpo, sin las anotaciones
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute):
                assert n.func.attr not in METODOS_DE_TEXTO, f"{funcion.__qualname__}: .{n.func.attr}()"
            assert not isinstance(n, ast.Subscript), f"{funcion.__qualname__}: índice o corte"
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name):
                assert n.func.id not in ("int", "hash", "ord", "len"), f"{funcion.__qualname__}: {n.func.id}()"
    # en el Repertorio, la variable de la receta solo se copia (a la clave, el objetivo y los datos)
    arbol = ast.parse(pathlib.Path(rep_cuadricula.__file__).read_text(encoding="utf-8"))
    bucles = [n for n in ast.walk(arbol) if isinstance(n, ast.For) and "recetas" in ast.unparse(n.iter)]
    assert len(bucles) == 1
    receta = bucles[0].target
    assert isinstance(receta, ast.Name)
    for n in ast.walk(bucles[0]):
        if isinstance(n, (ast.Attribute, ast.Subscript, ast.Compare, ast.BinOp)):
            assert not any(isinstance(x, ast.Name) and x.id == receta.id for x in ast.walk(n)), f"línea {n.lineno}"


# --- 2. Proximidad: nunca baja cuando la distancia baja --------------------------------------------------------------
def _monotona(pares: List[Tuple[int, float]]) -> None:
    assert pares
    for d1, p1 in pares:
        for d2, p2 in pares:
            if d1 < d2:
                assert p1 >= p2, f"a distancia {d1} proximidad {p1} y a {d2}, {p2}"


def _manhattan(a: Tuple[int, int], b: Tuple[int, int]) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def test_proximidad_minimo():
    m, pares = MundoMinimo(depredadores=2), []
    for s in range(6):
        m.reiniciar(s)
        for x in range(m.tam):
            for y in range(m.tam):
                m.pos = (x, y)
                for e in m.observar().entidades:
                    if e.rasgos.get("lugar"):
                        continue
                    pos = m.cosas[e.id]["pos"] if e.id in m.cosas else next(l["pos"] for l in m.lobos if l["id"] == e.id)
                    pares.append((_manhattan(m.pos, pos), e.rasgos["proximidad"]))
    _monotona(pares)


def test_proximidad_snake():
    m, pares = MundoSnake(simulado=True), []
    for s in range(40):
        m.reiniciar(s)
        e = next(e for e in m.observar().entidades if e.clase == "comida")
        pares.append((_manhattan(m.cabeza, m.comida), e.rasgos["proximidad"]))
    _monotona(pares)


def test_proximidad_cuadricula():
    """La pradera, con el cuerpo cuadrícula: distancia en el marco del cuerpo (ubicación y ``datos["pos"]``)."""
    from ida.mundos.pradera import MundoPradera
    m, pares = MundoPradera(manual=False), []
    pasos = [p for p in m.primitivas() if p.startswith("move_")]   # la pradera solo ejecuta primitivas
    az = Azar(5)
    for s in range(3):
        m.reiniciar(s)
        for _ in range(150):
            obs = m.observar()
            aqui = tuple(int(v) for v in obs.ubicacion.split("_")[1:])
            for e in obs.entidades:
                if not e.rasgos.get("lugar") and e.datos.get("pos") is not None:
                    pares.append((_manhattan(aqui, tuple(e.datos["pos"])), e.rasgos["proximidad"]))
            if m.terminado():
                break
            m.ejecutar_primitivas([az.eleccion(pasos)])
    _monotona(pares)


# --- 3. Relaciones -----------------------------------------------------------------------------------------------------
def test_relaciones_en_minimo():
    vistas = claves(vida(MundoMinimo(depredadores=0)))
    assert {"mover:pradera:volver", "mover:pradera:conocido", "mover:pradera:nuevo"} <= vistas
    # tras moverse, el último destino es la casilla donde ya está: «mismo» no aparece si el movimiento no falla
    assert "mover:pradera:mismo" not in vistas


class Rumbos(Mundo):
    """Mundo de prueba: los destinos son direcciones fijas («rumbo_n», «rumbo_s»...), de clase «llano», y la ubicación
    cambia con cada paso. Solo MOVER y ESPERAR."""

    nombre = "rumbos"
    perfil = Perfil(duerme=False, hogar=False)

    def __init__(self) -> None:
        self.reiniciar(None)

    def reiniciar(self, semilla: Optional[int]) -> None:
        self.x = 0

    def observar(self) -> Observacion:
        return Observacion(ubicacion=f"sitio_{self.x}",
                           entidades=[Entidad(f"rumbo_{d}", "llano", {"lugar": 1.0, "proximidad": 1.0}) for d in "nsev"])

    def verbos(self) -> Set[Verbo]:
        return {Verbo.MOVER, Verbo.ESPERAR}

    def ejecutar(self, verbo: Verbo, objetivo: str, datos: Dict[str, Any]) -> Efecto:
        if verbo == Verbo.MOVER:
            self.x += 1
        return Efecto(True)


def test_mismo_con_destinos_fijos():
    ondas = vida(Rumbos(), n=30)
    vistas = claves(ondas)
    assert "mover:llano:mismo" in vistas and "mover:llano:nuevo" in vistas
    # «mismo» es el destino elegido en el último MOVER
    for antes, despues in zip(ondas, ondas[1:], strict=False):
        accion = antes.ef("Accion")["Accion"]
        if str((accion.carga.get("origen") or {}).get("acto", "")).startswith("mover:"):
            mismo = [a for a in repertorio(despues).carga["actos"] if a["clave"] == "mover:llano:mismo"]
            assert mismo and mismo[0]["objetivo"] == accion.carga["objetivo"]


class _Ctx:
    """Lo mínimo de un Contexto para ``_situar``: la Accion del latido anterior."""

    def __init__(self, acto: Optional[str] = None, objetivo: str = "") -> None:
        accion = None if acto is None else type("P", (), {"carga": {"origen": {"acto": acto}, "objetivo": objetivo}})()
        self.onda = type("O", (), {"ei": lambda _s, t: {"Accion": accion} if accion is not None else {}})()


def test_relaciones_orden_y_volver_tras_esperar():
    r = RepertorioGeneral()
    r._situar(_Ctx(), "a")                          # nace en «a»
    r.ofrecidos = {"mover:x:nuevo": "b"}
    r._situar(_Ctx("mover:x:nuevo", "b"), "b")      # va a «b»
    r._situar(_Ctx(), "b")                          # espera
    r._situar(_Ctx(), "b")                          # come
    assert r.relacion("a") == "volver"              # «a» es a la vez «volver» y «conocido»: gana «volver»
    assert r.relacion("b") == "mismo"               # el último destino elegido
    assert r.relacion("c") == "nuevo"
    r.ofrecidos = {}
    r._situar(_Ctx(), "c")
    assert (r.relacion("a"), r.relacion("b")) == ("conocido", "mismo")
    r.elegido = None
    assert r.relacion("b") == "volver"


# --- 4. Actos sobre una cosa y desempate ---------------------------------------------------------------------------
def test_comer_y_coger_solo_contiguo_y_nunca_sobre_un_lugar():
    for semilla in (1, 2, 3):
        for w in vida(MundoMinimo(), n=150, semilla=semilla):
            percibido = w.ev("Exterocepcion")
            for a in repertorio(w).carga["actos"]:
                if a["verbo"] in (Verbo.COMER, Verbo.COGER, Verbo.ATACAR, Verbo.USAR):
                    e = percibido[a["objetivo"]]
                    assert e.rasgo("proximidad") >= 1.0 and e.rasgo("lugar") < 0.5


def test_con_dos_destinos_nuevos_la_eleccion_cambia_con_la_semilla():
    destinos = set()
    for semilla in range(12):
        m = MundoMinimo(depredadores=0)
        org = nacer(m, semilla=semilla)
        onda = org.latir()
        nuevos = [a for a in repertorio(onda).carga["actos"] if a["clave"] == "mover:pradera:nuevo"]
        destinos.add(nuevos[0]["objetivo"])
    assert len(destinos) > 1


# --- 7. Ablaciones -----------------------------------------------------------------------------------------------------
def _elegidos(sin: Tuple[str, ...], semilla: int = 4) -> List[str]:
    return [w.notas.get("elegido") for w in vida(MundoMinimo(), n=120, semilla=semilla, sin=sin)]


def test_ablaciones_cambian_la_conducta_y_aprender_no_las_apaga():
    # varias semillas: en una vida corta (el lobo la acaba pronto) una ablación puede no llegar a notarse
    semillas = range(1, 9)
    base = {s: _elegidos((), s) for s in semillas}
    assert any(_elegidos(("relaciones",), s) != base[s] for s in semillas)
    assert any(_elegidos(("rastro",), s) != base[s] for s in semillas)
    sin_rel = claves(vida(MundoMinimo(depredadores=0), sin=("relaciones",)))
    assert {c for c in sin_rel if c.startswith("mover")} == {"mover:pradera"}
    # «aprender» no las apaga: siguen las relaciones y el rastro
    ondas = vida(MundoMinimo(), sin=("aprender",))
    assert {"mover:pradera:nuevo", "mover:pradera:volver"} <= claves(ondas)
    rasgos = {r for w in ondas for r in repertorio(w).carga["rasgos"]}
    assert any(r.startswith(("sube:", "baja:")) for r in rasgos)
    sin_rastro = {r for w in vida(MundoMinimo(), sin=("rastro",)) for r in repertorio(w).carga["rasgos"]}
    assert not any(r.startswith(("sube:", "baja:")) for r in sin_rastro)


# --- 8. Miedo -------------------------------------------------------------------------------------------------------
def test_miedo_tras_un_mordisco_del_lobo():
    """El cuerpo solo puede esperar y el lobo está al lado: muerde en el primer paso."""
    m = MundoMinimo(comida=1)
    org = nacer(m, verbos={Verbo.ESPERAR})
    m.lobos[0]["pos"] = (m.pos[0] + 1, m.pos[1])
    org.latir()
    org.latir()
    assert org.memoria.seccion("peligro").dano.get("lobo", 0.0) > 0.0


# --- 9. Cansancio con rastro ------------------------------------------------------------------------------------------
@pytest.mark.parametrize("d1,d2,sin_efecto", [(4, 3, True), (2, 1, False)])
def test_esperar_cuando_solo_cambia_el_rastro_es_sin_efecto(d1, d2, sin_efecto):
    """El lobo, quieto salvo donde lo pone el test, se acerca sin entrar ni salir de la vista ni de la contigüidad
    (4 → 3: solo cambia ``sube:lobo``), o pasa a estar contiguo (2 → 1). El cuerpo solo puede esperar."""
    m = MundoMinimo(comida=1)
    org = nacer(m, verbos={Verbo.ESPERAR})
    m.cosas = {}
    m.pos = (0, 4)
    m._mover_lobo = lambda ef: None   # type: ignore[method-assign]
    rasgos = []
    for d in (d1, d2):
        m.lobos[0]["pos"] = (d, 4)
        onda = org.latir()
        assert onda.notas.get("elegido") == "esperar"
        rasgos.append(repertorio(onda).carga["rasgos"])
    assert "sube:lobo" in rasgos[1] and "veo:lobo" in rasgos[0] and "veo:lobo" in rasgos[1]
    assert org.memoria.seccion(SECCION).cansancio.get("esperar", 0.0) == (1.0 if sin_efecto else 0.0)


# --- 10. Miedo a un lugar ---------------------------------------------------------------------------------------------
def test_morir_contra_la_pared_en_snake_teme_la_pared():
    vistas = 0
    for semilla in range(40):
        m = MundoSnake(simulado=True)
        org = nacer(m, semilla=semilla)
        # la cabeza en una esquina, rodeada de paredes y de su cuerpo: solo hay destinos mortales
        m.cuerpo = [(0, 0), (0, 1), (1, 1), (1, 0), (2, 0)]
        m.cabeza, m.direccion, m.comida = (0, 0), "N", (10, 10)
        elegidos: List[str] = []
        org.vivir(5, lambda _o, w, e=elegidos: e.append(w.notas.get("elegido")))
        if m.causa_muerte == "pared" and elegidos and str(elegidos[-1]).startswith("mover:pared"):
            vistas += 1
            assert org.memoria.seccion("peligro").dano.get("pared", 0.0) > 0.0
    assert vistas > 0


@pytest.mark.parametrize("distancia", [1, 2, 3])
def test_un_mordisco_no_se_culpa_al_terreno(distancia):
    """El lobo, a 1, 2 o 3 casillas antes de moverse el cuerpo, se pone al lado y muerde tras el paso."""
    m = MundoMinimo(comida=1)
    org = nacer(m, verbos={Verbo.MOVER})
    m.cosas = {}
    m.pos = (4, 4)
    m.lobos[0]["pos"] = (4, 4 - distancia)

    def morder(ef: Efecto) -> None:
        m.lobos[0]["pos"] = (m.pos[0] + 1, m.pos[1]) if m.pos[0] < m.tam - 1 else (m.pos[0] - 1, m.pos[1])
        ef.delta["vitalidad"] = ef.delta.get("vitalidad", 0.0) - 8.0
        ef.causa = "lobo"

    m._mover_lobo = morder   # type: ignore[method-assign]
    onda = org.latir()
    assert repertorio(onda).carga["cerca"] == ["lobo"]
    assert all(a["hacia"] is None for a in repertorio(onda).carga["actos"])
    org.latir()
    dano = org.memoria.seccion("peligro").dano
    assert dano.get("lobo", 0.0) > 0.0 and dano.get("pradera", 0.0) == 0.0


def test_sin_agente_cerca_mover_va_hacia_el_terreno():
    org = nacer(MundoMinimo(depredadores=0))
    actos = repertorio(org.latir()).carga["actos"]
    assert all(a["hacia"] == ["pradera", False] for a in actos if a["verbo"] == Verbo.MOVER)


# --- 5. La cuadrícula no cambia -------------------------------------------------------------------------------------
REFERENCIA = RAIZ / "tests" / "referencias" / "huella_cuadricula.json"


def _tarea_disponible(tarea: str) -> bool:
    modulo = "minihack" if tarea.startswith("MiniHack-") else "minigrid" if tarea.startswith("MiniGrid-") else None
    if modulo is None:
        return True
    try:
        __import__(modulo)
    except ImportError:
        return False
    return True


def _referencia() -> Dict[str, Any]:
    if not REFERENCIA.exists():
        return {}
    return json.loads(REFERENCIA.read_text(encoding="utf-8"))


@pytest.mark.parametrize("tarea", ["MiniGrid-KeyCorridorS3R2-v0", "MiniGrid-UnlockPickup-v0", "pradera",
                                   "MiniHack-Room-Monster-15x15-v0"])
def test_cuadricula_sin_cambios(tarea: str) -> None:
    """Acto a acto y en el legado, igual que la base de la rama (semilla 42, 2 linajes × 3 vidas). La referencia se
    escribe con ``herramientas/repertorio_general.py huella --escribir`` desde la base (``nucleo/sueno``). Encargo 84: en
    la pradera, donde el sueño ineludible cambia la conducta, se compara con el reflejo apagado («ineludible»); en las
    otras tres, que no duermen, con todo encendido."""
    ref = _referencia().get(tarea)
    if ref is None:
        pytest.skip(f"falta la referencia de {tarea} en {REFERENCIA.relative_to(RAIZ)}")
    if not _tarea_disponible(tarea):
        pytest.skip(f"{tarea} no se puede crear en esta máquina")
    import sys
    sys.path.insert(0, str(RAIZ / "herramientas"))
    from repertorio_general import huella_tarea   # type: ignore[import-not-found]
    ahora = huella_tarea(tarea, ("ineludible",) if tarea == "pradera" else ())
    assert ahora["cortados"] == 0 and ref["cortados"] == 0
    assert ahora["vidas"] == ref["vidas"]


def test_montaje_solo_donde_el_cuerpo_no_ofrece_actos():
    org = nacer(MundoMinimo())
    assert [type(c).__name__ for c in org.sentir.componentes][-1] == "RepertorioGeneral"
    m = MundoMinimo()
    org = Organismo(m, crear_sistemas(m.perfil), Arquetipo(), Memoria("completa"), Azar(1))   # núcleo actual
    assert "RepertorioGeneral" not in [type(c).__name__ for c in org.sentir.componentes]


def test_coger_una_baya_o_una_seta_fracasa_y_no_cambia_nada():
    for clase in ("baya", "seta"):
        m = MundoMinimo(depredadores=0)
        c = next(k for k, v in m.cosas.items() if v["clase"] == clase)
        m.pos = m.cosas[c]["pos"]
        antes = dict(m.cosas)
        assert not m.ejecutar(Verbo.COGER, c, {}).exito
        assert m.cosas == antes
    m = MundoMinimo(depredadores=0)
    p = next(k for k, v in m.cosas.items() if v["clase"] == "piedra")
    m.pos = m.cosas[p]["pos"]
    ef = m.ejecutar(Verbo.COGER, p, {})
    assert ef.exito and ef.obtenido == "piedra" and p not in m.cosas


