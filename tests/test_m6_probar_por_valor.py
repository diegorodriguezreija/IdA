"""M6-3 (``docs/DISENO_M6.md``): probar por valor. El cuerpo elige entre la frontera y las pruebas por incertidumbre ×
curiosidad / (1 + pasos) (``mapa.mejor_destino``): probar deja de tener prioridad absoluta y con peligro a la vista no se
prueba. La fuerza del balbuceo por curiosidad es ``FUERZA_PRUEBA`` × la curiosidad."""

from types import SimpleNamespace

from test_paso4_frontera import _ctx, _pasillo

from ida.cuerpos.cuadricula.mapa import ir_a_la_frontera, mejor_destino
from ida.nucleo.pieza import Pieza
from ida.nucleo.soma import Soma
from ida.nucleo.vocabulario import Verbo


def _peligro(x: int, y: int) -> Pieza:
    return Pieza(f"lobo_{x}_{y}", "Exterocepcion", carga={"clase": "lobo", "rasgos": {"peligro": 0.8, "proximidad": 0.5},
                                                         "datos": {"pos": (x, y)}})


def test_en_la_frontera_no_se_va_a_probar_lo_de_al_lado() -> None:
    """Antes (4b), una prueba al lado se hacía antes de mirar alrededor; ahora estar en la frontera vale más."""
    mapa = _pasillo(abierta=True)
    mapa.casillas[(4, 0)] = "baldosa"         # nunca pisada, al lado de (3, 0); (3, 0) linda con lo no visto por (4, -1)…
    del mapa.casillas[(3, 1)]                 # …y por (3, 1): (3, 0) es frontera
    assert ir_a_la_frontera(_ctx(mapa, (3, 0), [])) is None
    assert ir_a_la_frontera(_ctx(mapa, (2, 0), [])) == ((3, 0), 1)       # desde (2, 0), la frontera a 1 paso, antes que la prueba a 2


def test_lo_no_probado_cercano_y_su_clase() -> None:
    mapa = _pasillo(abierta=True)
    mapa.casillas[(-1, 0)] = "baldosa"
    assert mejor_destino(_ctx(mapa, (0, 0), [])) == ((-1, 0), 1, "baldosa")
    assert mejor_destino(_ctx(mapa, (2, 0), [])) == ((3, 0), 1, None)     # la frontera, más cerca


def test_con_peligro_a_la_vista_no_se_prueba() -> None:
    mapa = _pasillo(abierta=True)
    mapa.casillas[(-1, 0)] = "baldosa"
    assert mejor_destino(_ctx(mapa, (0, 0), [_peligro(9, 9)])) == ((1, 0), 3, None)   # solo la frontera


def test_la_curiosidad_no_cambia_el_orden_entre_destinos() -> None:
    mapa = _pasillo(abierta=True)
    mapa.casillas[(-1, 0)] = "baldosa"
    ctx = _ctx(mapa, (0, 0), [])
    ctx.soma = SimpleNamespace(hambre=lambda: 0.0, cargando=None, curiosidad=0.05)
    assert mejor_destino(ctx) == ((-1, 0), 1, "baldosa")


def test_la_fuerza_del_balbuceo_por_curiosidad() -> None:
    from test_planificador import _ctx as _ctx_plan

    from _secciones import memoria_con_secciones
    from ida.s3.reaccionar.estrategias import PerseguirMetas

    m = memoria_con_secciones()
    m.aplicar_manual({"hechos": [{"tipo": "meta", "verbo": "USAR", "objetivo": "imposible"},
                                 {"tipo": "requisito", "verbo": "USAR", "objetivo": "imposible", "requiere_inventario": {"llave": 1}}],
                      "inventario": ["llave"]})
    ctx = _ctx_plan(m, [], {}, delante={"id": "d_1_2", "clase": "d"}, latido=5)
    ctx.soma = Soma()
    ctx.soma.curiosidad = 0.5
    propuestas = PerseguirMetas().actuar(ctx, None)
    assert [(p.verbo, p.objetivo) for p in propuestas] == [(Verbo.COGER, "d_1_2")]
    assert abs(propuestas[0].arousal - PerseguirMetas.FUERZA_PRUEBA * 0.5) < 1e-9
