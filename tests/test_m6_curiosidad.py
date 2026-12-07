"""M6-2 (``docs/DISENO_M6.md``): curiosidad que se apaga si no aprende.

``Soma.curiosidad`` es la media móvil del saber nuevo por latido (lo que sube ``Memoria.saber_conocido`` más las sorpresas),
con ``Soma.TASA_TONICA``. Arranca en 1, decae si el mundo deja de enseñar y una sorpresa la reaviva. Desde M6b escala solo
la fuerza del balbuceo de curiosidad de ``PerseguirMetas``; el impulso de exploración de S2 no depende de ella."""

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
        alarma = onda.ev("Supervivencia").get("alarma")
        if imp is not None:
            impulsos.append((float(imp.carga["intensidad"]), o.soma.curiosidad,
                             float(alarma.carga["peligro"]) if alarma else 0.0, o.soma.hambre()))

    org.vivir(latidos, al_latir=anotar)
    return curva, impulsos


def test_en_una_vida_la_curiosidad_baja() -> None:
    curva, _ = _vida_minimo()
    assert curva and max(curva) <= 1.0 and min(curva) >= 0.0
    assert curva[-1] < curva[0]                        # el mundo mínimo deja de enseñar


def test_m6b_la_curiosidad_no_modula_el_impulso_de_exploracion() -> None:
    """M6b: el impulso de exploración es apertura × novedad, con la curiosidad que sea (multiplicarlo apagaba la frontera)."""
    from types import SimpleNamespace

    from ida.nucleo.pieza import Pieza
    from ida.s2.reaccionar.impulso import Impulso

    def intensidad(curiosidad: float) -> float:
        lugar = Pieza(id="l", tipo="Exterocepcion", carga={"clase": "suelo", "rasgos": {"lugar": 1.0, "novedad": 0.8}})
        registradas = []
        soma = Soma()
        soma.curiosidad = curiosidad
        ctx = SimpleNamespace(soma=soma, arquetipo=SimpleNamespace(apertura=0.5), latido=1,
                              onda=SimpleNamespace(ev=lambda canal: {"l": lugar} if canal == "Exterocepcion" else {}))
        imp = Impulso()
        imp.registrar = lambda c, p: registradas.append(p)       # type: ignore[method-assign]
        imp.pieza = lambda c, nombre, arousal, carga: carga      # type: ignore[method-assign]
        imp.reactiva(ctx)
        return float(registradas[0]["intensidad"])

    assert intensidad(1.0) == intensidad(0.05) == 0.4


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


# --- M6-2c: curiosidad solo en calma -----------------------------------------------------------------------------------
def _ctx_impulso(alimentacion: float, peligro: float, curiosidad: float):
    from types import SimpleNamespace

    from ida.nucleo.pieza import Pieza

    soma = Soma(alimentacion=alimentacion)
    soma.curiosidad = curiosidad
    canales = {"Supervivencia": {"alarma": Pieza(id="alarma", tipo="Supervivencia", carga={"peligro": peligro})}}
    return SimpleNamespace(soma=soma, onda=SimpleNamespace(ev=lambda canal: canales.get(canal, {})))


def test_la_calma_de_la_exploracion() -> None:
    from ida.sistemas.motivacion import calma

    assert calma(_ctx_impulso(80.0, 0.0, 0.1))
    assert not calma(_ctx_impulso(80.0, 0.5, 0.1))       # peligro
    assert not calma(_ctx_impulso(20.0, 0.0, 0.1))       # hambre (≥ 0,6)


def test_el_balbuceo_por_curiosidad_solo_en_calma() -> None:
    """M6b: el balbuceo de curiosidad sirve a la intención «saber», sin metas (un mundo sin manual), solo en calma, y
    su fuerza es 0,3 × la curiosidad del soma. Sin esa intención, sin metas, no se balbucea."""
    from test_planificador import _ctx

    from ida.nucleo.memoria import Memoria as _Memoria
    from ida.nucleo.pieza import Pieza
    from ida.s3.reaccionar.estrategias import PerseguirMetas
    from _secciones import memoria_con_secciones

    m: _Memoria = memoria_con_secciones()
    m.aplicar_manual({})                                  # sin manual: ninguna meta
    explorar = Pieza(id="S3:perseguir_metas:saber", tipo="Estrategia", carga={"impulso": "saber"})
    ctx = _ctx(m, [], {}, delante={"id": "d_1_2", "clase": "d"}, latido=5)
    plan = PerseguirMetas()
    assert plan.sirve("saber", None) and plan.elegible(ctx, "saber", 0.4)
    assert not plan.elegible(ctx, "progresar", 0.5)
    assert plan.actuar(ctx, None) == []                   # sin metas, «progresar» no balbucea
    propuestas = plan.actuar(ctx, explorar)
    assert [(p.verbo, p.objetivo) for p in propuestas] == [(Verbo.COGER, "d_1_2")]
    assert abs(propuestas[0].arousal - 0.3) < 1e-9
    ctx.soma.curiosidad = 0.5                             # la curiosidad escala la fuerza de la prueba
    assert abs(plan.actuar(ctx, explorar)[0].arousal - 0.15) < 1e-9
    ctx.soma = Soma(alimentacion=20.0)                    # con hambre: no se balbucea por curiosidad
    assert not plan.elegible(ctx, "saber", 0.4) and plan.actuar(ctx, explorar) == []


def test_m6b_saber_cuenta_lo_que_no_se_sabe_usar() -> None:
    """M6b: la intención «saber» es también la fracción de lo que se podría hacer con las cosas a la vista (COGER y USAR,
    con lo que se lleva) cuyo efecto la memoria no sabe. Lo probado deja de contar; con otra cosa en la mano, vuelve."""
    from test_planificador import _ctx

    from ida.s3.reaccionar.intencion import Intencion
    from _secciones import memoria_con_secciones

    m = memoria_con_secciones()
    m.aplicar_manual({})
    ctx = _ctx(m, [], {}, delante={"id": "llave_0_1", "clase": "llave"})

    def saber() -> float:
        registradas = []
        comp = Intencion()
        comp.registrar = lambda c, p: registradas.append(p)       # type: ignore[method-assign]
        comp.pieza = lambda c, nombre, arousal, carga: (nombre, carga)   # type: ignore[method-assign]
        comp.reactiva(ctx)
        return float(dict(registradas)["saber"]["intensidad"])

    assert saber() == 1.0
    req = m.seccion("requisitos")
    req.aprender_requisito(Verbo.COGER, "llave", {}, {}, set(), exito=False)
    assert saber() == 0.5
    req.aprender_requisito(Verbo.USAR, "llave", {}, {}, set(), exito=False)
    assert saber() == 0.0
    ctx.onda.canales["Propiocepcion"]["yo"].carga["cargando"] = "bola"     # con otra cosa en la mano, no se sabe
    assert saber() == 1.0


def test_m6c_el_juego_cede_ante_la_tarea() -> None:
    """M6c (A1): el balbuceo de curiosidad («saber») no propone nada mientras «progresar» activa tiene un plan de S3
    (explotar con camino conocido); sin plan, o sin «progresar» activa, vuelve a balbucear (explorar sin él). Sin manual
    no hay metas y no cambia nada (``test_el_balbuceo_por_curiosidad_solo_en_calma``)."""
    from test_planificador import MANUAL, _ctx, _entidad

    from ida.nucleo.pieza import Pieza
    from ida.s3.reaccionar.estrategias import PerseguirMetas
    from _secciones import memoria_con_secciones

    explorar = Pieza(id="S3:perseguir_metas:saber", tipo="Estrategia", carga={"impulso": "saber"})
    progresar = Pieza(id="progresar", tipo="Intencion", carga={"intensidad": 0.5, "objetivo": 0.0, "rasgo": None})

    def contexto(manual: dict, intencion: bool, latido: int = 5):
        m = memoria_con_secciones()
        m.aplicar_manual(manual)
        ctx = _ctx(m, [_entidad("c_1", "c", 1.0)], {}, delante={"id": "d_1_2", "clase": "d"}, latido=latido)
        intenciones = {"progresar": progresar} if intencion else {}
        ctx.onda.ef = lambda canal: intenciones if canal == "Intencion" else {}
        return ctx

    ctx = contexto(MANUAL, intencion=True)                 # «progresar» tiene plan: COGER c para tener b
    plan = PerseguirMetas()
    assert plan.elegible(ctx, "progresar", 0.5)
    assert not plan.elegible(ctx, "saber", 0.4) and plan.actuar(ctx, explorar) == []
    ctx = contexto(MANUAL, intencion=False, latido=10)     # sin «progresar» activa: se balbucea
    assert PerseguirMetas().elegible(ctx, "saber", 0.4)
    assert [p.verbo for p in PerseguirMetas().actuar(ctx, explorar)] == [Verbo.COGER]
    sin_plan = {"hechos": [{"tipo": "meta", "verbo": "USAR", "objetivo": "imposible"},
                           {"tipo": "requisito", "verbo": "USAR", "objetivo": "imposible", "requiere_inventario": {"llave": 1}}],
                "inventario": ["llave"]}
    ctx = contexto(sin_plan, intencion=True, latido=15)    # «progresar» activa pero sin plan: se balbucea
    assert PerseguirMetas().elegible(ctx, "saber", 0.4)
    assert [p.verbo for p in PerseguirMetas().actuar(ctx, explorar)] == [Verbo.COGER]


def test_m_una_meta_sin_plan_no_apaga_el_juego() -> None:
    """Paso M (sustituye a la regla de M6c que hacía ceder el juego ante el balbuceo de G3-b): con hambre sin plan y algo
    que probar al alcance (G3-b disponible), el balbuceo de curiosidad sigue siendo elegible en todos los latidos: una meta
    sin plan no apaga la exploración de los medios; las dos exploraciones compiten en el Tribunal."""
    from test_planificador import _con_hambre

    from ida.nucleo.pieza import Pieza
    from ida.s3.reaccionar.estrategias import PerseguirMetas

    hambre = Pieza(id="hambre", tipo="Impulso", carga={"intensidad": 0.5, "objetivo": 0.0, "rasgo": "nutritivo"})
    for latido in (5, 6, 7):
        ctx = _con_hambre(latido=latido)
        ctx.onda.ef = lambda canal: {"hambre": hambre} if canal == "Impulso" else {}
        assert PerseguirMetas().elegible(ctx, "saber", 0.4), latido


def test_m_un_plan_frustrado_abre_el_juego() -> None:
    """Paso M: un plan de «progresar» corta el juego (M6c) mientras su estrategia no está frustrada; con el agotamiento
    lleno (paso 3), el juego vuelve a ser elegible."""
    from test_planificador import MANUAL, _ctx, _entidad

    from ida.nucleo.pieza import Pieza
    from ida.s3.reaccionar.estrategias import PerseguirMetas
    from _secciones import memoria_con_secciones

    progresar = Pieza(id="progresar", tipo="Intencion", carga={"intensidad": 0.5, "objetivo": 0.0, "rasgo": None})
    for agotamiento, juega in ((0.5, False), (1.0, True)):
        m = memoria_con_secciones()
        m.aplicar_manual(MANUAL)
        ctx = _ctx(m, [_entidad("c_1", "c", 1.0)], {}, delante={"id": "d_1_2", "clase": "d"}, latido=5)
        ctx.onda.ef = lambda canal: {"progresar": progresar} if canal == "Intencion" else {}
        ctx.onda.estrategias = {"S3:perseguir_metas:progresar": Pieza(
            id="S3:perseguir_metas:progresar", tipo="Estrategia",
            carga={"nombre": "perseguir_metas", "impulso": "progresar", "agotamiento": agotamiento})}
        assert PerseguirMetas().elegible(ctx, "saber", 0.4) == juega, agotamiento
