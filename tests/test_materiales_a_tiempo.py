"""Tests unitarios y de integración para conducta/materiales-a-tiempo (encargo 56)."""

from __future__ import annotations

from typing import Any, Dict, Optional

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


def _ctx_cobijo(
    *,
    prev_deficit: float,
    prev_tendencia: float,
    coste_recinto: Optional[float] = 60.0,
    requiere: Optional[Dict[str, float]] = None,
    cobijo_imp: float = 0.40,
    hambre_imp: float = 0.50,
    peligro: float = 0.0,
) -> Contexto:
    perfil = Perfil(
        vitales_propios=True,
        escala=Escala(coste_sin_sitio=45.0),
        necesidades=(
            Necesidad("hambre", ("comida",), 95.0, "nutritivo"),
            Necesidad("cobijo", ("cobijo",), 100.0),
        ),
        rasgos_declarados=(),
    )
    ef_ant: Dict[str, Dict[str, Pieza]] = {
        "Impulso": {
            "cobijo": Pieza(
                id="cobijo",
                tipo="Impulso",
                carga={"deficit": prev_deficit, "tendencia": prev_tendencia, "intensidad": prev_deficit},
            )
        }
    }
    onda = Onda(ciclo=80, amplitud_max=10, frecuencia_ms=1000.0, ef_anterior=ef_ant)
    onda.percibir(
        "Recinto",
        Pieza(
            id="recinto",
            tipo="Recinto",
            carga={
                "dentro": False,
                "coste": coste_recinto,
                "accion": None,
                "requiere": dict(requiere or {}),
                "explicacion": "conseguir piedra 2",
            },
        ),
    )
    if peligro > 0.0:
        onda.percibir("Supervivencia", Pieza(id="alarma", tipo="Supervivencia", carga={"peligro": peligro}))
    onda.reactiva.ef["Impulso"] = {
        "hambre": Pieza(id="hambre", tipo="Impulso", carga={"intensidad": hambre_imp, "deficit": hambre_imp}),
        "cobijo": Pieza(id="cobijo", tipo="Impulso", carga={"intensidad": cobijo_imp, "deficit": cobijo_imp}),
    }
    return Contexto(
        onda=onda,
        soma=Soma(vitalidad=100.0, alimentacion=50.0, energia=100.0),
        arquetipo=Arquetipo(),
        memoria=Memoria(perfil.memoria),
        azar=Azar(1),
        perfil=perfil,
        con_experiencia=True,
        verbos={Verbo.MOVER, Verbo.COGER, Verbo.USAR, Verbo.DORMIR, Verbo.ESPERAR},
    )


def test_alostasis_separa_inercia_y_ventana_rapida_en_todas_las_necesidades() -> None:
    """(a) ``SIN_INERCIA_TENDENCIA`` y (b) ``TENDENCIA_RAPIDA_SUBIDA`` son independientes y generales:
    actúan sobre cualquier necesidad (p. ej. ``cobijo`` y ``hambre``)."""
    ctx = _ctx_cobijo(prev_deficit=0.05, prev_tendencia=-0.004, coste_recinto=60.0)
    p_a, p_b, p_c = s1_comun.SIN_INERCIA_TENDENCIA, s1_comun.TENDENCIA_RAPIDA_SUBIDA, s1_comun.ANTICIPAR_COBIJO
    try:
        # Todo apagado (main): arrastra tendencia negativa
        s1_comun.SIN_INERCIA_TENDENCIA = False
        s1_comun.TENDENCIA_RAPIDA_SUBIDA = False
        s1_comun.ANTICIPAR_COBIJO = False
        int_main, tend_main, _ = s1_comun.alostasis(ctx, {"cobijo": 0.06})["cobijo"]
        assert tend_main < 0.0 and int_main == 0.06

        # Solo (a) sin (b): tendencia ya es positiva (0.02 * 0.01 = 0.0002)
        s1_comun.SIN_INERCIA_TENDENCIA = True
        s1_comun.TENDENCIA_RAPIDA_SUBIDA = False
        int_a, tend_a, _ = s1_comun.alostasis(ctx, {"cobijo": 0.06})["cobijo"]
        assert tend_a > 0.0 and int_a > int_main

        # (a) y (b): tendencia 5 veces mayor (0.10 * 0.01 = 0.001) -> anticipación más fuerte
        s1_comun.TENDENCIA_RAPIDA_SUBIDA = True
        int_ab, tend_ab, _ = s1_comun.alostasis(ctx, {"cobijo": 0.06})["cobijo"]
        assert tend_ab > tend_a and int_ab > int_a
    finally:
        s1_comun.SIN_INERCIA_TENDENCIA, s1_comun.TENDENCIA_RAPIDA_SUBIDA, s1_comun.ANTICIPAR_COBIJO = p_a, p_b, p_c


def test_proteger_pedir_no_se_silencia_con_hambre_moderada() -> None:
    """Con hambre moderada (0,50) mayor que cobijo (0,40), ``Proteger.pedir`` debe emitir las
    peticiones de materiales para que compitan en el Tribunal (en ``main`` las silenciaba)."""
    ctx = _ctx_cobijo(
        prev_deficit=0.35,
        prev_tendencia=0.005,
        coste_recinto=50.0,
        requiere={"piedra": 2.0, "pico_madera": 1.0},
        cobijo_imp=0.40,
        hambre_imp=0.50,
    )
    est = Proteger()
    pieza_est = Pieza(id="e_prot", tipo="Estrategia", carga={"impulso": "cobijo"})
    previo = s1_comun.ANTICIPAR_COBIJO
    try:
        s1_comun.ANTICIPAR_COBIJO = False
        assert est.pedir(ctx, pieza_est) == []
        s1_comun.ANTICIPAR_COBIJO = True
        pets = est.pedir(ctx, pieza_est)
        assert {p["objeto"] for p in pets} == {"piedra", "pico_madera"}
        assert all(p["urgencia"] == 0.40 for p in pets)
    finally:
        s1_comun.ANTICIPAR_COBIJO = previo


def test_proteger_pedir_cede_en_emergencia_vital_o_peligro() -> None:
    """Con emergencia vital unificada (hambre >= 0,90) o peligro exterior (>= umbral_miedo), ``pedir`` cede."""
    est = Proteger()
    pieza_est = Pieza(id="e_prot", tipo="Estrategia", carga={"impulso": "cobijo"})
    ctx_emerg = _ctx_cobijo(
        prev_deficit=0.35,
        prev_tendencia=0.005,
        requiere={"piedra": 2.0},
        cobijo_imp=0.40,
        hambre_imp=0.92,
    )
    assert est.pedir(ctx_emerg, pieza_est) == []
    ctx_pel = _ctx_cobijo(
        prev_deficit=0.35,
        prev_tendencia=0.005,
        requiere={"piedra": 2.0},
        cobijo_imp=0.40,
        hambre_imp=0.20,
        peligro=0.75,
    )
    assert est.pedir(ctx_pel, pieza_est) == []


def test_sin_cobijo_intensidad_alostasis_identica_a_main() -> None:
    """En mundos sin ``cobijo`` (horizonte 0), aunque (a) y (b) mejoren ``tendencia``, la intensidad
    de los impulsos es 100 % idéntica a ``main``."""
    ctx = _ctx_cobijo(prev_deficit=0.0, prev_tendencia=0.0, coste_recinto=None)
    p_a, p_b, p_c = s1_comun.SIN_INERCIA_TENDENCIA, s1_comun.TENDENCIA_RAPIDA_SUBIDA, s1_comun.ANTICIPAR_COBIJO
    try:
        s1_comun.SIN_INERCIA_TENDENCIA = False
        s1_comun.TENDENCIA_RAPIDA_SUBIDA = False
        s1_comun.ANTICIPAR_COBIJO = False
        out_off: Dict[str, Any] = s1_comun.alostasis(ctx, {"hambre": 0.40, "seguridad": 0.0})
        s1_comun.SIN_INERCIA_TENDENCIA = True
        s1_comun.TENDENCIA_RAPIDA_SUBIDA = True
        s1_comun.ANTICIPAR_COBIJO = True
        out_on: Dict[str, Any] = s1_comun.alostasis(ctx, {"hambre": 0.40, "seguridad": 0.0})
        assert out_off["hambre"][0] == out_on["hambre"][0] == 0.40
        assert out_off["seguridad"] == out_on["seguridad"]
    finally:
        s1_comun.SIN_INERCIA_TENDENCIA, s1_comun.TENDENCIA_RAPIDA_SUBIDA, s1_comun.ANTICIPAR_COBIJO = p_a, p_b, p_c
