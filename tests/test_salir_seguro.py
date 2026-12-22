"""Tests de reproducción, unidad e integración para conducta/salir-seguro (encargo 55).

Reproduce el fallo diagnosticado en ``DIAGNOSTICO_NOCHE_CRAFTER.md``:
IdA dentro de un refugio al amanecer (luz = 0,71, donde en Crafter aún sobrevive 1 zombi por chunk
hasta luz > 0,833) con hambre moderada (0,50) y sin zombi justo en el campo visual; en ``main``,
``SalirDelRecinto`` abre igualmente el refugio.
"""

from __future__ import annotations

from typing import Optional

from ida.mundos.crafter.s1.reaccionar.estrategias.salir_del_recinto import SalirDelRecinto
from ida.nucleo.arquitectura import Contexto
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.nucleo.mundo import Escala, Necesidad, Perfil
from ida.nucleo.onda import Onda
from ida.nucleo.pieza import Pieza
from ida.nucleo.soma import Soma
from ida.nucleo.vocabulario import Verbo
from ida.s1 import comun as s1_comun
from ida.s1.reaccionar.estrategias.proteger import Proteger


def _ctx_en_refugio(
    *,
    luz: Optional[float] = 0.71,
    deficit_hambre: float = 0.50,
    cobijo: float = 0.29,
    peligro: float = 0.0,
    luz_minima_salida: float = 0.85,
) -> Contexto:
    perfil = Perfil(
        vitales_propios=True,
        escala=Escala(luz_minima_salida=luz_minima_salida),
        necesidades=(
            Necesidad("hambre", ("comida",), 95.0, "nutritivo"),
            Necesidad("cobijo", ("cobijo",), 100.0),
        ),
        rasgos_declarados=(),
    )
    onda = Onda(ciclo=291, amplitud_max=10, frecuencia_ms=1000.0)
    if luz is not None:
        onda.percibir("Ambiente", Pieza(id="ambiente", tipo="Ambiente", carga={"luz": luz}))
    if peligro > 0.0:
        onda.percibir("Supervivencia", Pieza(id="alarma", tipo="Supervivencia", carga={"peligro": peligro}))
    onda.percibir(
        "Recinto",
        Pieza(
            id="recinto",
            tipo="Recinto",
            carga={
                "dentro": True,
                "abrir": [{"verbo": Verbo.COGER, "objetivo": "piedra_1_0", "clase": "piedra"}],
            },
        ),
    )
    onda.reactiva.ef["Impulso"] = {
        "hambre": Pieza(id="hambre", tipo="Impulso", carga={"intensidad": deficit_hambre, "deficit": deficit_hambre}),
        "cobijo": Pieza(id="cobijo", tipo="Impulso", carga={"intensidad": cobijo, "deficit": cobijo}),
    }
    return Contexto(
        onda=onda,
        soma=Soma(vitalidad=100.0, alimentacion=50.0, energia=100.0),
        arquetipo=Arquetipo(),
        memoria=Memoria(perfil.memoria),
        azar=Azar(1),
        perfil=perfil,
        con_experiencia=True,
        verbos={Verbo.MOVER, Verbo.COGER, Verbo.DORMIR, Verbo.ESPERAR},
    )


def test_reproduccion_no_salir_al_amanecer_con_luz_insuficiente() -> None:
    """Caso del diagnóstico: dentro de un refugio al amanecer (luz = 0,71 < 0,85), con hambre
    moderada (0,50) y sin peligro visible todavía. En ``main`` abre el refugio; con el arreglo
    debe esperar a luz plena."""
    ctx = _ctx_en_refugio(luz=0.71, deficit_hambre=0.50, cobijo=0.29, peligro=0.0)
    est = SalirDelRecinto()
    assert est.elegible(ctx, "hambre", 0.50) is False


def test_sale_con_luz_plena_y_sin_peligro() -> None:
    """Con luz plena (>= 0,85) y sin peligro exterior, ``SalirDelRecinto`` es elegible y propone abrir."""
    ctx = _ctx_en_refugio(luz=0.88, deficit_hambre=0.50, cobijo=0.12, peligro=0.0)
    est = SalirDelRecinto()
    assert est.elegible(ctx, "hambre", 0.50) is True
    props = est.actuar(ctx, Pieza(id="e_salir", tipo="Estrategia", carga={"impulso": "hambre"}))
    assert props and props[0].verbo == Verbo.COGER
    assert props[0].objetivo == "piedra_1_0"


def test_no_sale_con_peligro_exterior_ni_a_plena_luz() -> None:
    """Con peligro exterior por encima del umbral de miedo, no sale aunque ya haya luz plena."""
    ctx = _ctx_en_refugio(luz=0.95, deficit_hambre=0.60, cobijo=0.05, peligro=0.75)
    est = SalirDelRecinto()
    assert est.elegible(ctx, "hambre", 0.60) is False


def test_emergencia_vital_permite_salir_con_poca_luz() -> None:
    """Con déficit extremo (>= 0,90), permite abrir para no morir encerrado."""
    ctx = _ctx_en_refugio(luz=0.71, deficit_hambre=0.95, cobijo=0.29, peligro=0.0)
    est = SalirDelRecinto()
    assert est.elegible(ctx, "hambre", 0.95) is True


def test_interruptor_apagado_reproduce_main() -> None:
    """Con ``SALIR_SEGURO = False``, vuelve a abrir al amanecer como en ``main``."""
    previo = SalirDelRecinto.SALIR_SEGURO
    SalirDelRecinto.SALIR_SEGURO = False
    try:
        ctx = _ctx_en_refugio(luz=0.71, deficit_hambre=0.50, cobijo=0.29, peligro=0.0)
        assert SalirDelRecinto().elegible(ctx, "hambre", 0.50) is True
    finally:
        SalirDelRecinto.SALIR_SEGURO = previo


def test_registro_recinto_identidad_apagado_y_encendido() -> None:
    """El registro de diagnóstico de Recinto en ``DiagnosticosCrafter`` es de solo lectura:
    una vida corta con el interruptor apagado y encendido produce la misma secuencia de acciones."""
    import sys
    from pathlib import Path

    raiz = Path(__file__).resolve().parents[1]
    if str(raiz) not in sys.path:
        sys.path.insert(0, str(raiz))
    from herramientas.evaluar_crafter import DiagnosticosCrafter
    from ida.core.latido import Organismo
    from ida.mundos.crafter import MundoCrafter
    from ida.sistemas import crear_sistemas

    def correr(registrar: bool):
        m = MundoCrafter(manual="estricto")
        m.reiniciar(31)
        mem = Memoria(m.perfil.memoria)
        mem.aplicar_manual(m.manual())
        org = Organismo(m, crear_sistemas(), Arquetipo(), mem, Azar(31))
        org.ops_por_ms = 40.0
        diag = DiagnosticosCrafter(org, m, registrar_recinto=registrar)
        acciones = []
        for _ in range(15):
            if m.terminado():
                break
            onda = org.latir()
            diag.latir(org, onda)
            acc = onda.reactiva.ef.get("Accion", {}).get("Accion")
            acciones.append((acc.carga.get("verbo") if acc else None, acc.carga.get("objetivo") if acc else None))
        return acciones, diag.cerrar()

    acc_off, d_off = correr(False)
    acc_on, d_on = correr(True)
    assert acc_off == acc_on
    assert "recinto" not in d_off
    assert "recinto" in d_on
    assert set(d_on["recinto"]) == {
        "primer_plan_paso",
        "piedras_paso_150",
        "sitio_valido_15_al_atardecer",
        "accesos_por_cerrar_al_morir",
        "salidas_recinto",
    }


def test_registro_recinto_lee_pieza_en_ef() -> None:
    """``DiagnosticosCrafter._recinto`` lee ``Recinto`` de ``onda.ef`` y registra una apertura real
    cuando, estando dentro, la acción ganadora rompe una pared del recinto."""
    import sys
    from pathlib import Path
    from types import SimpleNamespace

    raiz = Path(__file__).resolve().parents[1]
    if str(raiz) not in sys.path:
        sys.path.insert(0, str(raiz))
    from herramientas.evaluar_crafter import DiagnosticosCrafter

    m = SimpleNamespace(t=50, jugador=SimpleNamespace(pos=(0, 0), inventory={"stone": 2}))
    org = SimpleNamespace(perfil=SimpleNamespace(necesidades=()))
    diag = DiagnosticosCrafter(org, m, registrar_recinto=True)

    onda1 = Onda(ciclo=50, amplitud_max=10, frecuencia_ms=1000.0)
    onda1.registrar(
        "Recinto",
        Pieza(id="recinto", tipo="Recinto", carga={"dentro": True, "interior": [(0, 0)], "coste": 0.0, "requiere": {"piedra": 1}}),
    )
    diag._recinto(onda1)

    m.t = 60
    onda2 = Onda(ciclo=60, amplitud_max=10, frecuencia_ms=1000.0)
    onda2.percibir("Ambiente", Pieza(id="ambiente", tipo="Ambiente", carga={"luz": 0.40}))
    onda2.registrar(
        "Recinto",
        Pieza(
            id="recinto",
            tipo="Recinto",
            carga={
                "dentro": True,
                "interior": [(0, 0)],
                "coste": 0.0,
                "abrir": [{"verbo": Verbo.COGER, "objetivo": "piedra_1_0", "clase": "piedra"}],
                "requiere": {},
            },
        ),
    )
    onda2.reactiva.ef["Accion"] = {
        "Accion": Pieza(
            id="Accion",
            tipo="Accion",
            carga={
                "verbo": Verbo.COGER,
                "objetivo": "piedra_1_0",
                "exito": True,
                "motivo": "metas: collect_stone",
                "origen": {"estrategia": "S3:perseguir_metas"},
            },
        )
    }
    onda2.reactiva.ef["Impulso"] = {
        "hambre": Pieza(id="hambre", tipo="Impulso", carga={"intensidad": 0.55, "deficit": 0.55, "rasgo": "nutritivo"}),
        "cobijo": Pieza(id="cobijo", tipo="Impulso", carga={"intensidad": 0.60, "deficit": 0.60, "rasgo": None}),
    }
    diag._recinto(onda2)

    rec = diag.cerrar()["recinto"]
    assert rec["primer_plan_paso"] == 50
    assert len(rec["salidas_recinto"]) == 1
    assert rec["salidas_recinto"][0]["paso"] == 60
    assert rec["salidas_recinto"][0]["tipo"] == "romper_pared"
    assert rec["salidas_recinto"][0]["luz"] == 0.4
    assert rec["salidas_recinto"][0]["deficit_max"] == 0.55
    assert rec["salidas_recinto"][0]["estrategia"] == "S3:perseguir_metas"
    assert rec["salidas_recinto"][0]["motivo"] == "metas: collect_stone"


def test_registro_recinto_solo_cuenta_aperturas_reales() -> None:
    """No cuenta cambios de ``dentro`` sin apertura real (latido dormido sin ``Recinto``,
    ``sin candidatos``, ``Proteger`` cerrando, o ``COGER`` fallido); sí cuenta romper una pared
    del recinto y salir por un hueco."""
    import sys
    from pathlib import Path
    from types import SimpleNamespace

    raiz = Path(__file__).resolve().parents[1]
    if str(raiz) not in sys.path:
        sys.path.insert(0, str(raiz))
    from herramientas.evaluar_crafter import DiagnosticosCrafter

    m = SimpleNamespace(t=160, jugador=SimpleNamespace(pos=(5, 5), inventory={"stone": 2}))
    org = SimpleNamespace(perfil=SimpleNamespace(necesidades=()))
    diag = DiagnosticosCrafter(org, m, registrar_recinto=True)

    def _accion(verbo: Verbo, objetivo: str, exito: bool, motivo: str, estrategia: str = "") -> dict[str, Pieza]:
        carga: dict[str, object] = {"verbo": verbo, "objetivo": objetivo, "exito": exito, "motivo": motivo}
        if estrategia:
            carga["origen"] = {"estrategia": estrategia}
        return {"Accion": Pieza(id="Accion", tipo="Accion", carga=carga)}

    # 1. Dentro del recinto, decide DORMIR: no es salida
    o1 = Onda(ciclo=160, amplitud_max=10, frecuencia_ms=1000.0)
    o1.registrar("Recinto", Pieza(id="recinto", tipo="Recinto", carga={"dentro": True, "interior": [(5, 5)], "coste": 0.0, "abrir": []}))
    o1.reactiva.ef["Accion"] = _accion(Verbo.DORMIR, "", True, "proteger: dentro")
    diag._recinto(o1)

    # 2. Latido dormido: S1 no corre, Recinto ausente, motivo "sigue dormido" -> NO cuenta
    m.t = 161
    o2 = Onda(ciclo=161, amplitud_max=10, frecuencia_ms=1000.0)
    o2.reactiva.ef["Accion"] = _accion(Verbo.DORMIR, "", True, "sigue dormido")
    diag._recinto(o2)

    # 3. Latido al despertar: S1 no corre, Recinto ausente, "sin candidatos" -> NO cuenta
    m.t = 162
    o3 = Onda(ciclo=162, amplitud_max=10, frecuencia_ms=1000.0)
    o3.reactiva.ef["Accion"] = _accion(Verbo.ESPERAR, "", True, "sin candidatos")
    diag._recinto(o3)

    # 4. Dentro, pero COGER sobre pared falla (exito=False) -> NO cuenta
    m.t = 163
    o4 = Onda(ciclo=163, amplitud_max=10, frecuencia_ms=1000.0)
    abrir4 = [{"verbo": Verbo.COGER, "objetivo": "piedra_6_5"}]
    o4.registrar("Recinto", Pieza(id="recinto", tipo="Recinto", carga={"dentro": True, "interior": [(5, 5)], "coste": 0.0, "abrir": abrir4}))
    o4.reactiva.ef["Accion"] = _accion(Verbo.COGER, "piedra_6_5", False, "proteger: abrir")
    diag._recinto(o4)

    # 5. Fuera (dentro=False) con Proteger cerrando (place_stone) -> NO cuenta
    m.t = 164
    o5 = Onda(ciclo=164, amplitud_max=10, frecuencia_ms=1000.0)
    o5.registrar("Recinto", Pieza(id="recinto", tipo="Recinto", carga={"dentro": False, "interior": [], "coste": 1.0, "abrir": []}))
    o5.reactiva.ef["Accion"] = _accion(Verbo.USAR, "place_stone", True, "proteger: cerrar place_stone")
    diag._recinto(o5)

    assert diag.cerrar()["recinto"]["salidas_recinto"] == []

    # 6. Dentro, rompe pared vecina al interior (aunque no esté en abrir) con exito=True -> SÍ cuenta ("romper_pared")
    m.t = 170
    o6 = Onda(ciclo=170, amplitud_max=10, frecuencia_ms=1000.0)
    o6.percibir("Ambiente", Pieza(id="ambiente", tipo="Ambiente", carga={"luz": 0.30}))
    o6.registrar("Recinto", Pieza(id="recinto", tipo="Recinto", carga={"dentro": True, "interior": [(5, 5)], "coste": 0.0, "abrir": []}))
    o6.reactiva.ef["Accion"] = _accion(Verbo.COGER, "piedra_5_6", True, "metas: collect_stone", "S3:perseguir_metas")
    diag._recinto(o6)

    # 7. Dentro, sale por un hueco (MOVER con exito=True y posición final fuera de interior) -> SÍ cuenta ("salir_hueco")
    m.t = 180
    m.jugador.pos = (6, 5)
    o7 = Onda(ciclo=180, amplitud_max=10, frecuencia_ms=1000.0)
    o7.percibir("Ambiente", Pieza(id="ambiente", tipo="Ambiente", carga={"luz": 0.90}))
    o7.registrar("Recinto", Pieza(id="recinto", tipo="Recinto", carga={"dentro": True, "interior": [(5, 5)], "coste": 0.0, "abrir": []}))
    o7.reactiva.ef["Accion"] = _accion(Verbo.MOVER, "celda_6_5", True, "explorar", "S1:explorar")
    diag._recinto(o7)

    salidas = diag.cerrar()["recinto"]["salidas_recinto"]
    assert len(salidas) == 2
    assert salidas[0]["paso"] == 170 and salidas[0]["tipo"] == "romper_pared"
    assert salidas[1]["paso"] == 180 and salidas[1]["tipo"] == "salir_hueco"


def test_reproduccion_oscilador_periodo_2_alostasis_dentro() -> None:
    """Reproduce el oscilador abrir/cerrar de periodo 2: al entrar en el recinto (``coste=0``)
    con tendencia positiva (la noche avanza), ``main`` borra el horizonte y la intensidad cae
    de golpe; con ``MANTENER_HORIZONTE_DENTRO = True`` se conserva el horizonte mientras ``t > 0``."""
    perfil = Perfil(
        vitales_propios=True,
        necesidades=(Necesidad("cobijo", ("cobijo",), 100.0),),
        rasgos_declarados=(),
    )
    ef_ant = {
        "Impulso": {
            "cobijo": Pieza(
                id="cobijo",
                tipo="Impulso",
                carga={"deficit": 0.50, "tendencia": 0.01, "horizonte": 20.0, "intensidad": 0.70},
            )
        }
    }
    onda = Onda(ciclo=160, amplitud_max=10, frecuencia_ms=1000.0, ef_anterior=ef_ant)
    onda.registrar("Recinto", Pieza(id="recinto", tipo="Recinto", carga={"dentro": True, "coste": 0.0, "abrir": []}))
    ctx = Contexto(
        onda=onda,
        soma=Soma(vitalidad=100.0, alimentacion=50.0, energia=100.0),
        arquetipo=Arquetipo(),
        memoria=Memoria(perfil.memoria),
        azar=Azar(1),
        perfil=perfil,
        con_experiencia=True,
        verbos={Verbo.MOVER, Verbo.COGER, Verbo.DORMIR},
    )
    prev = s1_comun.MANTENER_HORIZONTE_DENTRO
    try:
        s1_comun.MANTENER_HORIZONTE_DENTRO = False
        int_off, _, h_off = s1_comun.alostasis(ctx, {"cobijo": 0.51})["cobijo"]
        assert h_off == 0.0 and int_off == 0.51  # caída brusca: permite abrir en el siguiente latido

        s1_comun.MANTENER_HORIZONTE_DENTRO = True
        int_on, _, h_on = s1_comun.alostasis(ctx, {"cobijo": 0.51})["cobijo"]
        assert h_on == 20.0 and int_on > 0.70  # mantiene la razón para seguir dentro
    finally:
        s1_comun.MANTENER_HORIZONTE_DENTRO = prev


def test_proteger_comparte_regla_apertura_y_fuerza_permanencia() -> None:
    """``Proteger.decidir`` no abre con poca luz ni con peligro (salvo emergencia >= 0,90) y
    propone quedarse dentro con fuerza suficiente para derrotar a estrategias oportunistas."""
    est = Proteger()
    # Amanecer (luz=0,57, cobijo=0,43) con hambre=0,60 y peligro=1,0: Proteger no debe abrir y debe proponer DORMIR fuerte
    ctx = _ctx_en_refugio(luz=0.57, deficit_hambre=0.60, cobijo=0.43, peligro=1.0)
    props = est.actuar(ctx, Pieza(id="e_prot", tipo="Estrategia", carga={"impulso": "cobijo"}))
    assert len(props) == 1
    assert props[0].verbo == Verbo.DORMIR
    assert props[0].arousal >= 0.85
    assert props[0].confianza >= 0.95

    # Poca luz sin peligro (luz=0,71, cobijo=0,29) con hambre=0,50: tampoco abre y propone DORMIR fuerte
    ctx_luz = _ctx_en_refugio(luz=0.71, deficit_hambre=0.50, cobijo=0.29, peligro=0.0)
    props_luz = est.actuar(ctx_luz, Pieza(id="e_prot", tipo="Estrategia", carga={"impulso": "cobijo"}))
    assert len(props_luz) == 1
    assert props_luz[0].verbo == Verbo.DORMIR
    assert props_luz[0].arousal >= 0.85

    # Emergencia vital (hambre=0,95 >= 0,90): Proteger sí abre
    ctx_em = _ctx_en_refugio(luz=0.71, deficit_hambre=0.95, cobijo=0.29, peligro=0.0)
    props_em = est.actuar(ctx_em, Pieza(id="e_prot", tipo="Estrategia", carga={"impulso": "cobijo"}))
    assert len(props_em) == 1
    assert props_em[0].verbo == Verbo.COGER

    # En mundos sin ciclo de luz (luz_minima_salida=0,0), la guarda de luz no actúa
    ctx_sin_ciclo = _ctx_en_refugio(luz=0.71, deficit_hambre=0.50, cobijo=0.29, peligro=0.0, luz_minima_salida=0.0)
    props_sc = est.actuar(ctx_sin_ciclo, Pieza(id="e_prot", tipo="Estrategia", carga={"impulso": "cobijo"}))
    assert len(props_sc) == 1
    assert props_sc[0].verbo == Verbo.COGER




