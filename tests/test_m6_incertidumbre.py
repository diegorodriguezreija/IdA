"""M6-1 (``docs/historico/DISENO_M6.md``): la incertidumbre de (verbo, clase, contexto) en un solo sitio, ``Memoria.incertidumbre``.

Lo responde la sección que sabe de ese verbo (``Seccion.incertidumbre``): la del cuerpo de la cuadrícula para MOVER (pisadas,
descritas por el manual, paso bloqueado) y «requisitos» de S3 para COGER y USAR. El manual es un previo (incertidumbre 0, D19);
lo no probado, 1; lo probado, 0; una sorpresa sobre el par lo reabre a ``Memoria.REAPERTURA`` hasta que se vuelve a probar
sin sorpresa. Sin sección que sepa del verbo, los recuerdos agregados de la memoria: con alguno, 0; sin ninguno, 1."""

from typing import Any, Dict, Tuple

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


LEGADO_R3 = {"requisitos": [
    {"verbo": "COGER", "objetivo": "llave", "efecto": {"llave": 1}, "fuente": "experiencia", "exitos": 1},
    {"verbo": "USAR", "objetivo": "puerta", "requiere_inventario": {"llave": 1}, "fuente": "experiencia", "exitos": 4},
    {"verbo": "USAR", "objetivo": "mesa", "fuente": "manual", "exitos": 1},
    {"verbo": "USAR", "objetivo": "horno", "fuente": "experiencia", "exitos": 1}]}


def _montar(legado: Dict[str, Any] = LEGADO_R3) -> Tuple[Memoria, Requisitos]:
    mem = Memoria()
    mem.aplicar_manual({"hechos": [{"tipo": "requisito", "verbo": "USAR", "objetivo": "horno"}]})
    mem.heredar(legado)
    req = Requisitos()
    mem.registrar_seccion("requisitos", "Requisito", req)
    return mem, req


def test_r3_lo_heredado_no_cierra_la_curiosidad() -> None:
    """Paso 3 (R3, ``Requisitos.HERENCIA_COMO_PREVIO``): un requisito heredado que esta vida aún no ha visto funcionar no
    cierra la incertidumbre ni cuenta como conocido, pero sigue para los planes. Lo que declara el manual sigue siendo un
    previo (D19). Los fallos van por el camino de siempre (intentos y su contexto): se vuelve a probar con otra cosa en la
    mano. El primer éxito vivido lo cierra."""
    mem, req = _montar()
    assert req.puede_salir(Verbo.COGER, "llave")                    # sigue ahí para los planes
    assert mem.incertidumbre(Verbo.COGER, "llave") == 1.0           # heredado, no vivido
    assert mem.incertidumbre(Verbo.USAR, "puerta") == 1.0
    assert mem.incertidumbre(Verbo.USAR, "mesa") == 0.0             # del manual en el linaje: previo D19
    assert mem.incertidumbre(Verbo.USAR, "horno") == 0.0            # lo declara el manual de esta vida
    assert req.conocidos() == 2
    req.aprender_requisito(Verbo.USAR, "puerta", {}, {}, set(), exito=False)               # sin la llave: falla
    assert mem.incertidumbre(Verbo.USAR, "puerta") == 0.0                                 # con las manos vacías, probado
    assert mem.incertidumbre(Verbo.USAR, "puerta", "llave") == 1.0                        # con la llave, por probar
    assert not req.requisitos[(Verbo.USAR, "puerta")].refutado                             # no cumplía lo que pide
    req.aprender_requisito(Verbo.COGER, "llave", {}, {"llave": 1}, set(), exito=True)     # con efecto
    assert mem.incertidumbre(Verbo.COGER, "llave") == 0.0 and req.conocidos() == 4
    assert not req.requisitos[(Verbo.COGER, "llave")].por_vivir


def test_r3_orienta_hasta_que_falla_cumpliendolo() -> None:
    """R3: lo heredado orienta (``orienta``) mientras lo que pide se lleva y no ha fallado así; al fallar cumpliéndolo,
    deja de orientar (``refutado``)."""
    mem, req = _montar()
    assert req.orienta(Verbo.COGER, "llave", {})                    # no pide nada
    assert not req.orienta(Verbo.USAR, "puerta", {})                # pide la llave
    assert req.orienta(Verbo.USAR, "puerta", {"llave": 1})
    assert not req.orienta(Verbo.USAR, "mesa", {})                  # del manual: no es herencia por vivir
    req.aprender_requisito(Verbo.USAR, "puerta", {"llave": 1}, {"llave": 1}, set(), exito=False)
    assert req.requisitos[(Verbo.USAR, "puerta")].refutado
    assert not req.orienta(Verbo.USAR, "puerta", {"llave": 1})


def test_r3_lo_refutado_es_el_medio_no_el_fin() -> None:
    """Iteración 3: al fallar cumpliendo lo que pedía, se descarta lo que pedía llevar (sin subir cantidades); la acción
    sigue orientando solo con algo en la mano con lo que no se ha probado, y lo que se lleva por ese requisito refutado
    queda señalado para soltarlo."""
    falso = {"requisitos": [{"verbo": "USAR", "objetivo": "puerta", "requiere_inventario": {"bola": 1},
                             "fuente": "experiencia", "exitos": 2}]}
    mem, req = _montar(falso)
    assert not req.llevado_por_refutado("bola")
    req.aprender_requisito(Verbo.USAR, "puerta", {"bola": 1}, {"bola": 1}, set(), exito=False, contexto="bola")
    r = req.requisitos[(Verbo.USAR, "puerta")]
    assert r.refutado and r.descartado == {"bola"} and r.requiere_inventario == {}
    assert req.llevado_por_refutado("bola") and not req.llevado_por_refutado("llave")
    assert not req.orienta(Verbo.USAR, "puerta", {"bola": 1}, "bola")      # ya probado con la bola
    assert not req.orienta(Verbo.USAR, "puerta", {}, None)                 # sin nada en la mano: no
    assert req.orienta(Verbo.USAR, "puerta", {"llave": 1}, "llave")        # con otra cosa: sí


def test_r3_el_primer_exito_vivido_deja_solo_lo_que_se_llevaba() -> None:
    """Al primer éxito vivido de un requisito heredado, de lo que pedía llevar queda lo que se llevaba; la inducción por
    diferencia con los intentos de esta vida hace el resto (un legado falso que pedía la bola se corrige a la llave)."""
    falso = {"requisitos": [{"verbo": "USAR", "objetivo": "puerta", "requiere_inventario": {"bola": 1},
                             "fuente": "experiencia", "exitos": 2}]}
    mem, req = _montar(falso)
    req.aprender_requisito(Verbo.USAR, "puerta", {"bola": 1}, {"bola": 1}, set(), exito=False)   # con la bola: falla
    r = req.requisitos[(Verbo.USAR, "puerta")]
    assert r.refutado and r.por_vivir
    req.aprender_requisito(Verbo.USAR, "puerta", {"llave": 1}, {"llave": 1}, set(), exito=True, cambio=True)
    assert r.requiere_inventario == {"llave": 1} and not r.por_vivir and not r.refutado


def test_r4_lo_no_vivido_pasa_con_la_mitad_de_sus_exitos() -> None:
    """R4: el legado transmite un requisito heredado que esta vida no ha visto funcionar con la mitad de sus éxitos
    (hacia abajo); sin ninguno, no pasa. Lo vivido pasa como siempre."""
    mem, req = _montar()       # heredados: COGER llave 1 -> 1 (máx. 1), USAR puerta 4 -> 2, USAR horno 1 -> 1
    req.aprender_requisito(Verbo.USAR, "horno", {}, {}, set(), exito=True, cambio=True)       # vivido
    pasa = {(d["verbo"], d["objetivo"]): d["exitos"] for d in req.legado(0)["requisitos"]}
    assert pasa[("USAR", "puerta")] == 1                            # 2 // 2
    assert ("COGER", "llave") not in pasa                           # 1 // 2 = 0: no pasa
    assert pasa[("USAR", "horno")] == 2                             # el heredado más el vivido


def test_sin_previo_es_la_conducta_de_main(monkeypatch) -> None:
    """Ablación ``sin_previo``: con ``HERENCIA_COMO_PREVIO`` apagado, lo heredado cierra la curiosidad y pasa entero."""
    monkeypatch.setattr(Requisitos, "HERENCIA_COMO_PREVIO", False)
    mem, req = _montar()
    assert mem.incertidumbre(Verbo.COGER, "llave") == 0.0 and req.conocidos() == 4
    assert not req.orienta(Verbo.COGER, "llave", {})
    pasa = {(d["verbo"], d["objetivo"]): d["exitos"] for d in req.legado(0)["requisitos"]}
    assert pasa[("COGER", "llave")] == 1 and pasa[("USAR", "puerta")] == 2
