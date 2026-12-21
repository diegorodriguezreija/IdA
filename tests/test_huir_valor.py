"""Tests del desempate de Huir entre salidas igual de seguras (encargo 49, conducta/huir-valor).

Comprueba:
1. Reproducción del defecto: con varias salidas con peligro 0 y distinto valor, Huir elige
   la mejor valorada y no la primera por orden de percepción.
2. Prioridad estricta de la seguridad: nunca sacrifica seguridad por valor ni por novedad.
3. Desempate secundario por novedad cuando peligro y valor empatan.
4. Interruptor ``DESEMPATAR_SALIDA = False`` devuelve la conducta de ``main``.
5. Integración con ``Organismo`` y piezas reales (sin simulaciones internas de piezas).
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Set

from ida.core.latido import Organismo
from ida.nucleo.arquitectura import Contexto
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.nucleo.mundo import Efecto, Entidad, Mundo, Observacion, Perfil
from ida.nucleo.onda import AutorCore, Onda
from ida.nucleo.pieza import Pieza
from ida.nucleo.soma import Soma
from ida.nucleo.vocabulario import Verbo
from ida.s1 import comun as s1_comun
from ida.s1.reaccionar.estrategias.huir import Huir
from ida.sistemas import crear_sistemas


def _ctx_con_salidas(salidas: List[Pieza], peligro_alarma: float = 0.8) -> Contexto:
    perfil = Perfil(duerme=False, hogar=False, vitales_propios=True, rasgos_declarados=("peligro", "nutritivo"))
    onda = Onda(1, 100, 100.0)
    for p in salidas:
        onda.percibir("Exterocepcion", p, autor=AutorCore("Exterocepcion"))
    alarma = Pieza(
        id="alarma",
        tipo="Supervivencia",
        arousal=peligro_alarma,
        carga={"peligro": peligro_alarma, "clase_amenaza": "amenaza_prueba"},
        sistema="S1",
        creada=1,
    )
    onda.percibir("Supervivencia", alarma, autor=AutorCore("Supervivencia"))
    return Contexto(
        onda=onda,
        soma=Soma(),
        memoria=Memoria("ligera"),
        arquetipo=Arquetipo(),
        azar=Azar(1),
        perfil=perfil,
        verbos={Verbo.MOVER},
    )


def _lugar(pid: str, peligro: float, nutritivo: float, novedad: float = 0.0) -> Pieza:
    return Pieza(
        id=pid,
        tipo="Exterocepcion",
        arousal=0.5,
        carga={
            "clase": "suelo",
            "rasgos": {"lugar": 1.0, "proximidad": 1.0, "peligro": peligro, "nutritivo": nutritivo, "novedad": novedad},
        },
        sistema="CORE",
        creada=1,
    )


def test_huir_elige_mejor_valor_entre_salidas_igual_de_seguras() -> None:
    """Reproduce el defecto de main: varias salidas con peligro 0 y distinto valor."""
    salidas = [
        _lugar("salida_mala", peligro=0.0, nutritivo=0.0),
        _lugar("salida_media", peligro=0.0, nutritivo=0.3),
        _lugar("salida_buena", peligro=0.0, nutritivo=0.9),
    ]
    ctx = _ctx_con_salidas(salidas, peligro_alarma=0.8)
    estrategia = Pieza(id="S1:huir:seguridad", tipo="Estrategia", arousal=0.8, carga={"impulso": "seguridad"}, sistema="S1")
    prop = Huir().actuar(ctx, estrategia)
    assert prop is not None
    assert prop.objetivo == "salida_buena"


def test_huir_nunca_sacrifica_seguridad_por_valor() -> None:
    """La seguridad es prioridad estricta: peligro 0,0 sin valor vence a peligro 0,1 con valor 1,0."""
    salidas = [
        _lugar("peligrosa_rica", peligro=0.1, nutritivo=1.0, novedad=1.0),
        _lugar("segura_pobre", peligro=0.0, nutritivo=0.0, novedad=0.0),
    ]
    ctx = _ctx_con_salidas(salidas, peligro_alarma=0.8)
    estrategia = Pieza(id="S1:huir:seguridad", tipo="Estrategia", arousal=0.8, carga={"impulso": "seguridad"}, sistema="S1")
    prop = Huir().actuar(ctx, estrategia)
    assert prop is not None
    assert prop.objetivo == "segura_pobre"


def test_huir_desempata_por_novedad_a_igual_peligro_y_valor() -> None:
    """A igual peligro y valor, prefiere la salida más nueva."""
    salidas = [
        _lugar("vieja", peligro=0.0, nutritivo=0.2, novedad=0.1),
        _lugar("nueva", peligro=0.0, nutritivo=0.2, novedad=0.9),
    ]
    ctx = _ctx_con_salidas(salidas, peligro_alarma=0.8)
    estrategia = Pieza(id="S1:huir:seguridad", tipo="Estrategia", arousal=0.8, carga={"impulso": "seguridad"}, sistema="S1")
    prop = Huir().actuar(ctx, estrategia)
    assert prop is not None
    assert prop.objetivo == "nueva"


def test_interruptor_apagado_reproduce_main() -> None:
    """Con DESEMPATAR_SALIDA = False se conserva el orden de percepción de main."""
    salidas = [
        _lugar("primera_pobre", peligro=0.0, nutritivo=0.0),
        _lugar("segunda_rica", peligro=0.0, nutritivo=0.9),
    ]
    ctx = _ctx_con_salidas(salidas, peligro_alarma=0.8)
    estrategia = Pieza(id="S1:huir:seguridad", tipo="Estrategia", arousal=0.8, carga={"impulso": "seguridad"}, sistema="S1")
    previo = s1_comun.DESEMPATAR_SALIDA
    try:
        s1_comun.DESEMPATAR_SALIDA = False
        prop = Huir().actuar(ctx, estrategia)
        assert prop is not None
        assert prop.objetivo == "primera_pobre"
    finally:
        s1_comun.DESEMPATAR_SALIDA = previo


class _MundoHuidaPrueba(Mundo):
    """Mundo mínimo con piezas reales para probar Huir a través de Organismo.latir()."""

    nombre = "prueba_huir"
    perfil = Perfil(
        frecuencia_ms=100.0,
        amplitud=120,
        memoria="ligera",
        duerme=False,
        hogar=False,
        vitales_propios=True,
        rasgos_declarados=("peligro", "nutritivo"),
    )

    def __init__(self, peligro_amenaza: float = 0.9) -> None:
        self.peligro_amenaza = peligro_amenaza
        self.elegida: Optional[str] = None

    def reiniciar(self, semilla: Optional[int]) -> None:
        self.elegida = None

    def observar(self) -> Observacion:
        entidades = [
            Entidad("salida_0", "suelo", {"lugar": 1.0, "proximidad": 1.0, "peligro": 0.0, "nutritivo": 0.0}),
            Entidad("salida_valiosa", "suelo", {"lugar": 1.0, "proximidad": 1.0, "peligro": 0.0, "nutritivo": 0.9}),
            Entidad("depredador", "depredador", {"proximidad": 1.0, "peligro": self.peligro_amenaza, "agente": 1.0}),
        ]
        return Observacion(
            ubicacion="centro",
            entidades=entidades,
            vitales={"vitalidad": 100.0, "alimentacion": 60.0, "energia": 100.0, "descanso": 100.0},
        )

    def verbos(self) -> Set[Verbo]:
        return {Verbo.MOVER}

    def ejecutar(self, verbo: Verbo, objetivo: str, datos: Dict[str, Any]) -> Efecto:
        self.elegida = objetivo
        return Efecto(True)

    def terminado(self) -> bool:
        return self.elegida is not None


def test_integracion_organismo_huir_y_sobresalto_eligen_salida_valiosa() -> None:
    """Integración con Organismo y piezas reales: tanto Sobresalto (salto brusco) como Huir eligen salida_valiosa."""
    # Salto brusco de peligro (0 -> 0.9): actúa Sobresalto (usa _salida)
    m_salto = _MundoHuidaPrueba(peligro_amenaza=0.9)
    m_salto.reiniciar(31)
    org1 = Organismo(m_salto, crear_sistemas(), Arquetipo(), Memoria(m_salto.perfil.memoria), Azar(31))
    org1.ops_por_ms = 40.0
    onda1 = org1.latir()
    assert org1.contadores["guillotinas"] == 0
    acc1 = onda1.reactiva.ef.get("Accion", {}).get("Accion")
    assert acc1 is not None
    assert "sobresalto" in str((acc1.carga.get("origen") or {}).get("estrategia", ""))
    assert m_salto.elegida == "salida_valiosa"

    # Peligro sostenido por encima de umbral_miedo (0.4) tras expirar reflejo (duracion_reflejo=3): actúa Huir
    m_huir = _MundoHuidaPrueba(peligro_amenaza=0.9)
    m_huir.reiniciar(31)
    org2 = Organismo(m_huir, crear_sistemas(), Arquetipo(), Memoria(m_huir.perfil.memoria), Azar(31))
    org2.ops_por_ms = 40.0
    for _ in range(4):
        m_huir.elegida = None
        onda2 = org2.latir()
    assert org2.contadores["guillotinas"] == 0
    acc2 = onda2.reactiva.ef.get("Accion", {}).get("Accion")
    assert acc2 is not None
    assert "huir" in str((acc2.carga.get("origen") or {}).get("estrategia", ""))
    assert m_huir.elegida == "salida_valiosa"
