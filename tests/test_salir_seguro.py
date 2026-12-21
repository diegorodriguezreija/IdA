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
from ida.nucleo.mundo import Necesidad, Perfil
from ida.nucleo.onda import Onda
from ida.nucleo.pieza import Pieza
from ida.nucleo.soma import Soma
from ida.nucleo.vocabulario import Verbo


def _ctx_en_refugio(
    *,
    luz: Optional[float] = 0.71,
    deficit_hambre: float = 0.50,
    cobijo: float = 0.29,
    peligro: float = 0.0,
) -> Contexto:
    perfil = Perfil(
        vitales_propios=True,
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

