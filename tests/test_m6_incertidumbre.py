"""M6-1 (``docs/historico/DISENO_M6.md``): la incertidumbre de (verbo, clase, contexto) en un solo sitio, ``Memoria.incertidumbre``.

Lo responde la sección que sabe de ese verbo (``Seccion.incertidumbre``): la del cuerpo de la cuadrícula para MOVER (pisadas,
descritas por el manual, paso bloqueado) y «requisitos» de S3 para COGER y USAR. El manual es un previo (incertidumbre 0, D19);
lo no probado, 1; lo probado, 0; una sorpresa sobre el par lo reabre a ``Memoria.REAPERTURA`` hasta que se vuelve a probar
sin sorpresa. Sin sección que sepa del verbo, los recuerdos agregados de la memoria: con alguno, 0; sin ninguno, 1."""

from typing import Tuple

from ida.cuerpos.cuadricula.memoria import MapaCuadricula
from ida.nucleo.memoria import Memoria
from ida.nucleo.vocabulario import Verbo
from ida.s3.interpretar.requisito import Requisitos


def _memoria() -> Memoria:
    mem = Memoria()
    mem.registrar_seccion("cuadricula", "cuadricula", MapaCuadricula())
    mem.registrar_seccion("requisitos", "Requisito", Requisitos())
    return mem


def test_mover_desde_el_mapa_del_cuerpo() -> None:
    mem = _memoria()
    mapa = mem.seccion("cuadricula")
    assert isinstance(mapa, MapaCuadricula)
    assert mem.incertidumbre(Verbo.MOVER, "arena") == 1.0          # no probada
    mapa.pisadas.add("arena")
    assert mem.incertidumbre(Verbo.MOVER, "arena") == 0.0          # pisada
    mapa.paso_bloqueado["agua"] = 1
    assert mem.incertidumbre(Verbo.MOVER, "agua") == 0.0           # vista cerrada al paso
    mapa.descritas.add("lava")
    assert mem.incertidumbre(Verbo.MOVER, "lava") == 0.0           # el manual la describe (D19)
    for clase in ("arena", "agua", "lava", "hierba"):              # la misma lectura que la prueba del cuerpo
        assert (mem.incertidumbre(Verbo.MOVER, clase) == 1.0) == mapa.no_probada(clase)


def test_coger_y_usar_desde_requisitos() -> None:
    mem = _memoria()
    req = mem.seccion("requisitos")
    assert isinstance(req, Requisitos)
    assert mem.incertidumbre(Verbo.USAR, "puerta") == 1.0
    req.aprender_requisito(Verbo.USAR, "puerta", {}, {}, set(), exito=True, cambio=True)    # con efecto
    assert mem.incertidumbre(Verbo.USAR, "puerta") == 0.0
    req.aprender_requisito(Verbo.COGER, "pared", {}, {}, set(), exito=False)               # sin efecto: probado
    assert mem.incertidumbre(Verbo.COGER, "pared") == 0.0
    assert mem.incertidumbre(Verbo.COGER, "llave") == 1.0


def test_el_manual_es_un_previo() -> None:
    mem = Memoria()
    mem.aplicar_manual({"hechos": [{"tipo": "requisito", "verbo": "USAR", "objetivo": "mesa",
                                    "requiere_inventario": {"madera": 1}}]})
    mem.registrar_seccion("requisitos", "Requisito", Requisitos())
    assert mem.incertidumbre(Verbo.USAR, "mesa") == 0.0
    assert mem.incertidumbre(Verbo.USAR, "horno") == 1.0


def test_sin_seccion_los_recuerdos_agregados() -> None:
    mem = Memoria()
    assert mem.incertidumbre(Verbo.COMER, "fruta") == 1.0
    mem.aprender(Verbo.COMER, "fruta", {"alimentacion": 5.0}, None, None, True, 1)
    assert mem.incertidumbre(Verbo.COMER, "fruta") == 0.0


def test_una_sorpresa_reabre_el_par_y_probarlo_lo_cierra() -> None:
    mem = _memoria()
    req = mem.seccion("requisitos")
    assert isinstance(req, Requisitos)
    req.aprender_requisito(Verbo.USAR, "puerta", {}, {}, set(), exito=True, cambio=True)
    assert mem.incertidumbre(Verbo.USAR, "puerta") == 0.0
    mem.reabrir(Verbo.USAR, "puerta")
    assert mem.incertidumbre(Verbo.USAR, "puerta") == Memoria.REAPERTURA == 0.5
    assert mem.incertidumbre(Verbo.USAR, "caja") == 1.0              # reabrir no baja lo que no se sabe
    mem.reabrir(Verbo.USAR, "caja")
    assert mem.incertidumbre(Verbo.USAR, "caja") == 1.0
    mem.aprender(Verbo.USAR, "puerta", {}, None, None, True, 5)       # se vuelve a probar, sin sorpresa
    assert mem.incertidumbre(Verbo.USAR, "puerta") == 0.0


def test_la_sorpresa_de_la_expectativa_reabre() -> None:
    mem = Memoria()
    for t in range(3):     # comer fruta ha sido bueno: se espera bueno
        mem.aprender(Verbo.COMER, "fruta", {"alimentacion": 5.0}, None, None, True, t)
    assert mem.incertidumbre(Verbo.COMER, "fruta") == 0.0
    assert mem.proyectar(Verbo.COMER, "fruta", 3) is not None
    ap = mem.aprender(Verbo.COMER, "fruta", {"vitalidad": -5.0}, None, None, True, 4)   # y resulta malo
    assert ap.sorpresa
    assert mem.incertidumbre(Verbo.COMER, "fruta") == Memoria.REAPERTURA


def test_memoria_apagada() -> None:
    mem = Memoria("apagada")
    assert mem.incertidumbre(Verbo.MOVER, "arena") == 1.0


# --- M6-1b: contexto de los intentos fallidos ---------------------------------------------------------------------------
def test_un_intento_fallido_vale_para_lo_que_se_llevaba() -> None:
    mem = _memoria()
    req = mem.seccion("requisitos")
    assert isinstance(req, Requisitos)
    req.aprender_requisito(Verbo.USAR, "puerta_con_llave", {}, {}, set(), exito=False)       # con las manos vacías
    assert mem.incertidumbre(Verbo.USAR, "puerta_con_llave") == 0.0
    assert mem.incertidumbre(Verbo.USAR, "puerta_con_llave", "llave") == 1.0                 # con la llave, otra vez
    req.aprender_requisito(Verbo.USAR, "puerta_con_llave", {}, {}, set(), exito=False, contexto="llave")
    assert mem.incertidumbre(Verbo.USAR, "puerta_con_llave", "llave") == 0.0
    assert mem.incertidumbre(Verbo.USAR, "puerta_con_llave", "bola") == 1.0
    req.aprender_requisito(Verbo.USAR, "puerta_con_llave", {}, {}, set(), exito=True, cambio=True, contexto="llave")
    assert mem.incertidumbre(Verbo.USAR, "puerta_con_llave", "bola") == 0.0                  # con efecto: se sabe
    assert (Verbo.USAR, "puerta_con_llave") not in req.contextos


def test_el_balbuceo_vuelve_a_probar_con_otra_cosa_en_la_mano() -> None:
    from test_planificador import _con_hambre

    from ida.nucleo.pieza import Pieza
    from ida.s3.reaccionar.estrategias import PerseguirMetas

    ctx = _con_hambre()
    plan = PerseguirMetas()
    hambre = Pieza(id="S3:perseguir_metas:hambre", tipo="Estrategia", carga={"impulso": "hambre"})
    req = ctx.memoria.seccion("requisitos")
    for verbo, clase in ((Verbo.COGER, "pared"), (Verbo.USAR, "pared"), (Verbo.COGER, "puerta"), (Verbo.USAR, "puerta")):
        req.aprender_requisito(verbo, clase, {}, {}, set(), False)                            # todo probado, sin nada
    assert plan.actuar(ctx, hambre) == []
    ctx.onda.canales["Propiocepcion"]["yo"].carga["cargando"] = "llave"
    assert [(p.verbo, p.objetivo) for p in plan.actuar(ctx, hambre)] == [(Verbo.COGER, "pared_0_-1")]


def test_lo_heredado_se_practica_con_el_interruptor(monkeypatch) -> None:
    """Paso 3, etapa 1b (L2c-A detrás de ``Requisitos.LO_HEREDADO_SE_PRUEBA``): un requisito heredado y aún no ejecutado
    en esta vida guía, pero no cierra la incertidumbre ni cuenta como conocido; la primera ejecución (con efecto o sin él)
    lo cierra. Lo que declara el manual sigue siendo un previo. Con el interruptor apagado, como main."""
    legado = {"requisitos": [
        {"verbo": "COGER", "objetivo": "llave", "efecto": {"llave": 1}, "fuente": "experiencia", "exitos": 1},
        {"verbo": "USAR", "objetivo": "puerta", "fuente": "experiencia", "exitos": 2, "requiere_delante": ["vacio"]},
        {"verbo": "USAR", "objetivo": "mesa", "fuente": "manual", "exitos": 1},
        {"verbo": "USAR", "objetivo": "horno", "fuente": "experiencia", "exitos": 1}]}

    def montar() -> Tuple[Memoria, Requisitos]:
        mem = Memoria()
        mem.aplicar_manual({"hechos": [{"tipo": "requisito", "verbo": "USAR", "objetivo": "horno"}]})
        mem.heredar(legado)
        req = Requisitos()
        mem.registrar_seccion("requisitos", "Requisito", req)
        return mem, req

    mem, req = montar()                                            # apagado: como main
    assert mem.incertidumbre(Verbo.COGER, "llave") == 0.0 and req.conocidos() == 4
    assert req.requisitos[(Verbo.USAR, "puerta")].requiere_delante == set()
    monkeypatch.setattr(Requisitos, "LO_HEREDADO_SE_PRUEBA", True)
    monkeypatch.setattr(Requisitos, "HEREDAR_DELANTE", True)
    mem, req = montar()
    assert req.requisitos[(Verbo.USAR, "puerta")].requiere_delante == {"vacio"}
    assert req.puede_salir(Verbo.COGER, "llave")                    # sigue ahí para los planes
    assert mem.incertidumbre(Verbo.COGER, "llave") == 1.0           # heredado, no vivido
    assert mem.incertidumbre(Verbo.USAR, "puerta") == 1.0
    assert mem.incertidumbre(Verbo.USAR, "mesa") == 0.0             # del manual en el linaje: previo D19
    assert mem.incertidumbre(Verbo.USAR, "horno") == 0.0            # lo declara el manual de esta vida
    assert req.conocidos() == 2
    req.aprender_requisito(Verbo.COGER, "llave", {}, {"llave": 1}, set(), exito=True)   # con efecto
    req.aprender_requisito(Verbo.USAR, "puerta", {}, {}, set(), exito=False)             # sin efecto
    assert mem.incertidumbre(Verbo.COGER, "llave") == 0.0
    assert mem.incertidumbre(Verbo.USAR, "puerta") == 0.0
    assert req.conocidos() == 5                                   # y el contexto del intento fallido
