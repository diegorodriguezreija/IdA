"""M6-2 (``docs/DISENO_M6.md``): curiosidad que se apaga si no aprende.

``Soma.curiosidad`` es la media móvil del saber nuevo por latido (lo que sube ``Memoria.saber_conocido`` más las sorpresas),
con ``Soma.TASA_TONICA``. Arranca en 1, decae si el mundo deja de enseñar y una sorpresa la reaviva. La intensidad del
impulso de exploración de S2 se multiplica por ella."""

from ida.cuerpos.cuadricula.memoria import MapaCuadricula
from ida.nucleo.memoria import Memoria
from ida.nucleo.soma import Soma
from ida.nucleo.vocabulario import Verbo
from ida.s3.interpretar.requisito import Requisitos


def test_arranca_en_1_decae_sin_saber_nuevo_y_se_reaviva() -> None:
    soma = Soma()
    assert soma.curiosidad == 1.0
    for _ in range(300):
        soma.aprender_curiosidad(0.0)
    baja = soma.curiosidad
    assert 0.0 < baja < 0.06            # (1 − 0,01)^300 ≈ 0,049
    soma.aprender_curiosidad(1.0)       # una sorpresa o un par nuevo
    assert soma.curiosidad > baja
    soma.aprender_curiosidad(5.0)       # acotada: nunca pasa de 1
    assert soma.curiosidad <= 1.0


def test_el_saber_conocido_solo_sube_con_lo_nuevo() -> None:
    mem = Memoria()
    mem.registrar_seccion("cuadricula", "cuadricula", MapaCuadricula())
    mem.registrar_seccion("requisitos", "Requisito", Requisitos())
    assert mem.saber_conocido() == 0
    mem.aprender(Verbo.COMER, "fruta", {"alimentacion": 5.0}, None, None, True, 1)
    assert mem.saber_conocido() == 1
    mem.aprender(Verbo.COMER, "fruta", {"alimentacion": 5.0}, None, None, True, 2)    # repetir lo sabido
    assert mem.saber_conocido() == 1
    req = mem.seccion("requisitos")
    assert isinstance(req, Requisitos)
    req.aprender_requisito(Verbo.USAR, "pared", {}, {}, set(), exito=False)
    req.aprender_requisito(Verbo.USAR, "pared", {}, {}, set(), exito=False)               # el mismo intento, otra vez
    assert mem.saber_conocido() == 2
    req.aprender_requisito(Verbo.USAR, "pared", {}, {}, set(), exito=False, contexto="llave")   # otro contexto: nuevo
    assert mem.saber_conocido() == 3
    mapa = mem.seccion("cuadricula")
    assert isinstance(mapa, MapaCuadricula)
    mapa.pisadas.add("arena")
    mapa.paso_bloqueado["agua"] = 2
    assert mem.saber_conocido() == 5


def _vida_minimo(semilla: int = 3, latidos: int = 400):
    from ida.core.latido import Organismo
    from ida.mundos.minimo import MundoMinimo
    from ida.nucleo.azar import Azar
    from ida.nucleo.linaje import Arquetipo
    from ida.sistemas import crear_sistemas

    mundo = MundoMinimo()
    mundo.reiniciar(semilla)
    azar = Azar(semilla)
    org = Organismo(mundo, crear_sistemas(), Arquetipo.nuevo(azar), Memoria(mundo.perfil.memoria), azar, True)
    curva, impulsos = [], []

    def anotar(o, onda):
        curva.append(o.soma.curiosidad)
        imp = onda.ef("Impulso").get("exploracion")
        if imp is not None:
            impulsos.append((float(imp.carga["intensidad"]), o.soma.curiosidad))

    org.vivir(latidos, al_latir=anotar)
    return curva, impulsos


def test_en_una_vida_la_curiosidad_baja_y_modula_la_exploracion() -> None:
    curva, impulsos = _vida_minimo()
    assert curva and max(curva) <= 1.0 and min(curva) >= 0.0
    assert curva[-1] < curva[0]                        # el mundo mínimo deja de enseñar
    assert all(i <= c + 1e-4 for i, c in impulsos)     # intensidad = apertura × novedad × curiosidad ≤ curiosidad


# --- M6-2b: sin «televisor ruidoso» -------------------------------------------------------------------------------------
def test_abrir_y_cerrar_no_es_saber_nuevo() -> None:
    """Un cambio que devuelve una cosa a su estado anterior no cuenta como saber nuevo: el saber se cuenta por pares
    conocidos, no por efectos vistos. Abrir una puerta enseña una vez; cerrarla y volver a abrirla, nada."""
    mem = Memoria()
    mapa = MapaCuadricula()
    mem.registrar_seccion("cuadricula", "cuadricula", mapa)
    mem.registrar_seccion("requisitos", "Requisito", Requisitos())
    req = mem.seccion("requisitos")
    assert isinstance(req, Requisitos)
    def cerrar_y_abrir() -> None:
        req.aprender_requisito(Verbo.USAR, "puerta", {}, {}, set(), exito=True, cambio=True)
        mapa.ver_casillas((0, 0), {(1, 0): "puerta"}, set(), set(), set())                     # cerrada: no deja pasar
        req.aprender_requisito(Verbo.USAR, "puerta", {}, {}, set(), exito=True, cambio=True)
        mapa.ver_casillas((0, 0), {(1, 0): "puerta_abierta"}, {(1, 0)}, set(), set())          # abierta: deja pasar
        mapa.pisadas.add("puerta_abierta")

    antes = mem.saber_conocido()
    cerrar_y_abrir()                       # la primera vez enseña: lo que hace USAR y que cerrada no deja pasar
    primera = mem.saber_conocido()
    assert primera > antes
    for _ in range(10):                    # cerrar y abrir, una y otra vez: nada nuevo
        cerrar_y_abrir()
    assert mem.saber_conocido() == primera
