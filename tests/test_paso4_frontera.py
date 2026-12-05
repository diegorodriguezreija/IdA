"""Paso 4, B2 (exploración hacia la frontera): la cuadrícula ofrece el primer paso hacia la casilla conocida más cercana
que linda con lo no visto, y Explorar lo toma sin ver coordenadas. Un cuerpo que no ofrece frontera explora como antes."""

from types import SimpleNamespace
from typing import Any, Dict, List, Optional, Tuple

from ida.cuerpos.cuadricula import Cuadricula
from ida.cuerpos.cuadricula.mapa import ir_a_la_frontera
from ida.cuerpos.cuadricula.memoria import MapaCuadricula
from ida.nucleo.mundo import SIN_ESPACIO
from ida.nucleo.pieza import Pieza
from ida.s2.reaccionar.estrategias.explorar import Explorar


def _pasillo(abierta: bool = True) -> MapaCuadricula:
    """Un pasillo de (0, 0) a (3, 0) entre paredes. Con ``abierta``, la casilla (4, 0) nunca se ha visto."""
    mapa = MapaCuadricula()
    for x in range(-1, 6):
        for y in (-1, 1):
            mapa.casillas[(x, y)] = "pared"
    mapa.casillas[(-1, 0)] = "pared"
    for x in range(4):
        mapa.casillas[(x, 0)] = "vacio"
    if not abierta:
        mapa.casillas[(4, 0)] = "pared"
    mapa.paso_libre["vacio"] = 1
    mapa.paso_bloqueado["pared"] = 1
    mapa.pisadas.add("vacio")
    return mapa


def _lugar(x: int, y: int, novedad: float = 0.0) -> Pieza:
    return Pieza(f"celda_{x}_{y}", "Exterocepcion", carga={"clase": "suelo", "rasgos": {"lugar": 1.0, "proximidad": 1.0,
                                                                                       "novedad": novedad},
                                                           "datos": {"pos": (x, y)}})


class _Onda:
    def __init__(self, piezas: List[Pieza]) -> None:
        self._piezas = {p.id: p for p in piezas}
        self.estrategias: Dict[str, Pieza] = {}

    def ev(self, tipo: str) -> Dict[str, Pieza]:
        return dict(self._piezas) if tipo == "Exterocepcion" else {}

    def ei(self, tipo: str) -> Dict[str, Pieza]:
        return {}


def _ctx(mapa: Optional[MapaCuadricula], aqui: Tuple[int, int], piezas: List[Pieza], espacio: Any = None,
         peligrosas: Tuple[str, ...] = ()) -> Any:
    memoria = SimpleNamespace(tiene_seccion=lambda n: mapa is not None and n == "cuadricula", seccion=lambda n: mapa,
                              activa=True, valor_lugar=lambda lugar: 0.0, peligrosa=lambda clase: clase in peligrosas)
    return SimpleNamespace(memoria=memoria, con_experiencia=True, ubicacion=lambda: f"celda_{aqui[0]}_{aqui[1]}",
                           onda=_Onda(piezas), espacio=espacio if espacio is not None else Cuadricula(),
                           soma=SimpleNamespace(hambre=lambda: 0.0, cargando=None))


def test_la_frontera_es_la_casilla_conocida_mas_cercana_que_linda_con_lo_no_visto() -> None:
    assert ir_a_la_frontera(_ctx(_pasillo(), (0, 0), [])) == ((1, 0), 3)


def test_en_la_frontera_o_sin_frontera_no_hay_ruta() -> None:
    assert ir_a_la_frontera(_ctx(_pasillo(), (3, 0), [])) is None          # ya está en ella: basta mirar
    assert ir_a_la_frontera(_ctx(_pasillo(abierta=False), (0, 0), [])) is None   # todo visto
    assert ir_a_la_frontera(_ctx(None, (0, 0), [])) is None                 # sin mapa


def test_la_cuadricula_da_el_lugar_a_la_vista_del_primer_paso() -> None:
    piezas = [_lugar(1, 0)]
    assert Cuadricula().ir_a_la_frontera(_ctx(_pasillo(), (0, 0), piezas)) == "celda_1_0"
    assert Cuadricula().ir_a_la_frontera(_ctx(_pasillo(), (0, 0), [])) is None   # el primer paso no está a la vista


def test_un_cuerpo_sin_frontera_no_la_ofrece() -> None:
    assert SIN_ESPACIO.ir_a_la_frontera(_ctx(_pasillo(), (0, 0), [])) is None


def test_explorar_va_hacia_la_frontera_aunque_el_vecino_no_sea_nuevo() -> None:
    """De (1, 0): el vecino nuevo es (0, 0), pero la frontera está hacia (2, 0)."""
    piezas = [_lugar(0, 0, novedad=0.8), _lugar(2, 0, novedad=0.0)]
    assert Explorar._nuevo(_ctx(_pasillo(), (1, 0), piezas)).id == "celda_2_0"


def _con_meta(abierta: bool = False) -> MapaCuadricula:
    """El pasillo con una meta (clase nunca pisada) en (3, 0)."""
    mapa = _pasillo(abierta)
    mapa.casillas[(3, 0)] = "meta"
    return mapa


def test_paso4b_prueba_lo_no_probado_en_vez_de_rodearlo() -> None:
    """Todo visto (sin frontera): la meta, nunca pisada y no peligrosa, es destino; la ruta termina entrando en ella."""
    assert ir_a_la_frontera(_ctx(_con_meta(), (0, 0), [])) == ((1, 0), 3)
    assert ir_a_la_frontera(_ctx(_con_meta(), (2, 0), [])) == ((3, 0), 1)   # al lado: se prueba ya


def test_paso4b_no_prueba_lo_peligroso_ni_lo_ya_probado() -> None:
    assert ir_a_la_frontera(_ctx(_con_meta(), (0, 0), [], peligrosas=("meta",))) is None
    pisada = _con_meta()
    pisada.pisadas.add("meta")
    assert ir_a_la_frontera(_ctx(pisada, (0, 0), [])) is None
    cerrada = _con_meta()
    cerrada.paso_bloqueado["meta"] = 1          # a su lado se vio que no deja pasar
    assert ir_a_la_frontera(_ctx(cerrada, (0, 0), [])) is None


def test_paso4b_lo_no_probado_cercano_gana_a_la_frontera_lejana() -> None:
    mapa = _pasillo(abierta=True)
    mapa.casillas[(-1, 0)] = "baldosa"            # a un paso del origen, nunca pisada; la frontera está a 4
    assert ir_a_la_frontera(_ctx(mapa, (0, 0), [])) == ((-1, 0), 1)


def test_no_probada_es_lo_nunca_pisado() -> None:
    mapa = MapaCuadricula()
    assert mapa.no_probada("meta")
    mapa.pisadas.add("meta")
    assert not mapa.no_probada("meta") and not mapa.no_probada(None)


def test_paso4c_lo_que_describe_el_manual_no_se_prueba() -> None:
    """D19: una clase que nombra algún hecho del manual no es destino de una prueba; sin manual, sí."""
    mapa = _con_meta()
    mapa.aplicar_manual({"hechos": [{"id": "g", "tipo": "meta", "verbo": "COMER", "objetivo": "meta", "cita": "x"}]})
    assert "meta" in mapa.descritas and not mapa.no_probada("meta")
    assert ir_a_la_frontera(_ctx(mapa, (0, 0), [])) is None
    assert ir_a_la_frontera(_ctx(_con_meta(), (0, 0), [])) == ((1, 0), 3)


def test_paso4c_la_seccion_recibe_el_manual_al_registrarse() -> None:
    from ida.nucleo.memoria import Memoria
    mem = Memoria()
    mem.aplicar_manual({"hechos": [{"id": "a", "tipo": "requisito", "verbo": "COGER", "objetivo": "madera", "lugar": "arbol"}]})
    mapa = MapaCuadricula()
    mem.registrar_seccion("cuadricula", "cuadricula", mapa)
    assert {"arbol", "madera"} <= mapa.descritas and not mapa.no_probada("arbol") and mapa.no_probada("arena")


def test_explorar_sin_frontera_elige_como_antes() -> None:
    piezas = [_lugar(0, 0, novedad=0.8), _lugar(2, 0, novedad=0.0)]
    assert Explorar._nuevo(_ctx(_pasillo(), (1, 0), piezas, espacio=SIN_ESPACIO)).id == "celda_0_0"
    assert Explorar._nuevo(_ctx(_pasillo(abierta=False), (1, 0), piezas)).id == "celda_0_0"


def test_5b_la_frontera_cede_ante_un_plan_con_camino_conocido() -> None:
    """Paso 5b: con una estrategia activa en la fase ``CAMINO_CONOCIDO`` (un plan de S3 hacia algo localizado), Explorar no
    pide la frontera y elige el vecino más nuevo, como antes del paso 4; en otra fase, va a la frontera como en el paso 4."""
    from ida.sistemas.motivacion import CAMINO_CONOCIDO

    piezas = [_lugar(0, 0, novedad=0.8), _lugar(2, 0, novedad=0.0)]
    ctx = _ctx(_pasillo(), (1, 0), piezas)
    plan = Pieza("S3:perseguir_metas:progresar", "Estrategia", carga={"impulso": "progresar", "paso": CAMINO_CONOCIDO})
    ctx.onda.estrategias[plan.id] = plan
    assert Explorar._nuevo(ctx).id == "celda_0_0"
    plan.carga["paso"] = 0                                 # sin plan (o sin camino conocido): se explora como ahora
    assert Explorar._nuevo(ctx).id == "celda_2_0"


def test_5b_el_planificador_marca_el_camino_conocido_solo_con_plan() -> None:
    """Paso 5b: ``PerseguirMetas.paso`` da ``CAMINO_CONOCIDO`` si «progresar» tiene un primer paso (COGER c, a la vista) y 0
    sin él (la meta pide algo que nada da); para «saber», siempre 0."""
    from test_planificador import MANUAL, _ctx as _ctx_plan, _entidad

    from _secciones import memoria_con_secciones
    from ida.s3.reaccionar.estrategias import PerseguirMetas
    from ida.sistemas.motivacion import CAMINO_CONOCIDO

    def contexto(manual: dict) -> Any:
        m = memoria_con_secciones()
        m.aplicar_manual(manual)
        return _ctx_plan(m, [_entidad("c_1", "c", 1.0)], {}, delante={"id": "d_1_2", "clase": "d"}, latido=5)

    progresar = Pieza("S3:perseguir_metas:progresar", "Estrategia", carga={"impulso": "progresar"})
    saber = Pieza("S3:perseguir_metas:saber", "Estrategia", carga={"impulso": "saber"})
    assert PerseguirMetas().paso(contexto(MANUAL), progresar) == CAMINO_CONOCIDO
    assert PerseguirMetas().paso(contexto(MANUAL), saber) == 0
    sin_plan = {"hechos": [{"tipo": "meta", "verbo": "USAR", "objetivo": "imposible"},
                           {"tipo": "requisito", "verbo": "USAR", "objetivo": "imposible", "requiere_inventario": {"llave": 1}}],
                "inventario": ["llave"]}
    assert PerseguirMetas().paso(contexto(sin_plan), progresar) == 0
