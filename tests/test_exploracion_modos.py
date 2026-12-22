"""Tests unitarios y de integración para conducta/exploracion-modos (fase 3, subpaso 3.1)."""

from __future__ import annotations

from typing import Optional, Tuple

from ida.nucleo.arquitectura import Contexto
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.nucleo.mundo import Cuerpo, Escala, Necesidad, Perfil
from ida.nucleo.onda import Onda
from ida.nucleo.pieza import Pieza
from ida.nucleo.soma import Soma
from ida.nucleo.vocabulario import Verbo
from ida.s1.reaccionar.estrategias.seguir_en_movimiento import SeguirEnMovimiento
from ida.s2.reaccionar.estrategias.explorar import Explorar
from ida.sistemas import exploracion as mod_exp


class _Espacio2D(Cuerpo):
    con_espacio: bool = True
    def posicion(self, ubicacion: str) -> Optional[Tuple[int, int]]:
        if not ubicacion.startswith("celda_"):
            return None
        _, xs, ys = ubicacion.split("_")
        return (int(xs), int(ys))

    def distancia(self, a: Tuple[int, int], b: Tuple[int, int]) -> float:
        return float(abs(a[0] - b[0]) + abs(a[1] - b[1]))


def _ctx_en(
    pos: Tuple[int, int],
    *,
    latido: int,
    mem: Memoria,
    azar: Azar,
    urgencia: float = 0.0,
    peligro: float = 0.0,
    hallazgo: bool = False,
    con_esperar: bool = False,
    novedad: float = 1.0,
) -> Contexto:
    perfil = Perfil(
        vitales_propios=True,
        escala=Escala(alcance_gradiente=16.0),
        necesidades=(Necesidad("hambre", ("alimentacion",), 100.0, "nutritivo"),),
        rasgos_declarados=(),
    )
    ef_ant = {}
    if hallazgo:
        ef_ant["Accion"] = {
            "Accion": Pieza(
                id="Accion",
                tipo="Accion",
                carga={"verbo": Verbo.COMER, "exito": True, "delta": {"alimentacion": 10.0}},
            )
        }
    onda = Onda(ciclo=latido, amplitud_max=20, frecuencia_ms=1000.0, ef_anterior=ef_ant)
    onda.percibir("Propiocepcion", Pieza(id="yo", tipo="Propiocepcion", carga={"ubicacion": f"celda_{pos[0]}_{pos[1]}"}))
    if peligro > 0.0:
        onda.percibir("Supervivencia", Pieza(id="alarma", tipo="Supervivencia", carga={"peligro": peligro}))
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nx, ny = pos[0] + dx, pos[1] + dy
        onda.percibir(
            "Exterocepcion",
            Pieza(
                id=f"celda_{nx}_{ny}",
                tipo="Exterocepcion",
                carga={"clase": "baldosa", "rasgos": {"lugar": 1.0, "novedad": novedad, "peligro": 0.0, "nutritivo": 0.0}},
            ),
        )
    onda.reactiva.ef["Impulso"] = {
        "hambre": Pieza(id="hambre", tipo="Impulso", carga={"intensidad": urgencia, "rasgo": "nutritivo", "deficit": urgencia}),
    }
    verbos = {Verbo.MOVER, Verbo.COMER} | ({Verbo.ESPERAR} if con_esperar else set())
    return Contexto(
        onda=onda,
        soma=Soma(vitalidad=100.0, alimentacion=100.0 * (1.0 - urgencia), energia=100.0),
        arquetipo=Arquetipo(),
        memoria=mem,
        azar=azar,
        perfil=perfil,
        con_experiencia=True,
        verbos=verbos,
        cuerpo=_Espacio2D(),
    )


def _simular(urgencia: float, pasos: int, *, hallazgo_paso: Optional[int] = None, semilla: int = 31) -> Tuple[int, int, int]:
    """Simula ``elegir_paso_modo`` sobre un plano 2D abierto y devuelve (desplaz_max, giros, distintas)."""
    mem = Memoria("completa")
    azar = Azar(semilla)
    pos = (62, 62)
    visitadas = {pos}
    desp_max = 0
    giros = 0
    rumbo_prev: Optional[Tuple[int, int]] = None
    for t in range(1, pasos + 1):
        ctx = _ctx_en(pos, latido=t, mem=mem, azar=azar, urgencia=urgencia, hallazgo=(hallazgo_paso == t))
        cands = list(ctx.onda.ev("Exterocepcion").values())
        paso, _ = mod_exp.elegir_paso_modo(ctx, cands, urgencia)
        assert paso is not None
        _, xs, ys = paso.id.split("_")
        nueva = (int(xs), int(ys))
        rumbo = (nueva[0] - pos[0], nueva[1] - pos[1])
        if rumbo_prev is not None and rumbo != rumbo_prev:
            giros += 1
        rumbo_prev = rumbo
        pos = nueva
        visitadas.add(pos)
        desp_max = max(desp_max, abs(pos[0] - 62) + abs(pos[1] - 62))
    return desp_max, giros, len(visitadas)


def test_seleccion_modos_m0_a_m4() -> None:
    """Verifica las cinco transiciones de modo (M0 seguridad, M1 saciado, M2 ARS, M3 moderada, M4 alta)."""
    mem = Memoria("completa")
    azar = Azar(1)
    # M0: peligro >= 0.3
    ctx0 = _ctx_en((10, 10), latido=1, mem=mem, azar=azar, urgencia=0.80, peligro=0.50)
    paso0, modo0 = mod_exp.elegir_paso_modo(ctx0, list(ctx0.onda.ev("Exterocepcion").values()), 0.80)
    assert paso0 is None and modo0 == "M0"
    # M1: saciado (< 0.30)
    ctx1 = _ctx_en((10, 10), latido=2, mem=mem, azar=azar, urgencia=0.10)
    paso1, modo1 = mod_exp.elegir_paso_modo(ctx1, list(ctx1.onda.ev("Exterocepcion").values()), 0.10)
    assert paso1 is not None and modo1 == "M1"
    # M3: moderada (0.30 <= u < 0.70)
    ctx3 = _ctx_en((10, 10), latido=3, mem=mem, azar=azar, urgencia=0.50)
    paso3, modo3 = mod_exp.elegir_paso_modo(ctx3, list(ctx3.onda.ev("Exterocepcion").values()), 0.50)
    assert paso3 is not None and modo3 == "M3"
    # M4: alta (>= 0.70)
    ctx4 = _ctx_en((10, 10), latido=4, mem=mem, azar=azar, urgencia=0.90)
    paso4, modo4 = mod_exp.elegir_paso_modo(ctx4, list(ctx4.onda.ev("Exterocepcion").values()), 0.90)
    assert paso4 is not None and modo4 == "M4"
    # M2 (ARS): tras hallazgo, permanece en M2 durante W_ARS latidos
    ctx2 = _ctx_en((10, 10), latido=5, mem=mem, azar=azar, urgencia=0.50, hallazgo=True)
    paso2, modo2 = mod_exp.elegir_paso_modo(ctx2, list(ctx2.onda.ev("Exterocepcion").values()), 0.50)
    assert paso2 is not None and modo2 == "M2"
    ctx2b = _ctx_en((10, 11), latido=5 + mod_exp.W_ARS, mem=mem, azar=azar, urgencia=0.50)
    _, modo2b = mod_exp.elegir_paso_modo(ctx2b, list(ctx2b.onda.ev("Exterocepcion").values()), 0.50)
    assert modo2b == "M2"
    ctx2c = _ctx_en((10, 11), latido=5 + mod_exp.W_ARS + 1, mem=mem, azar=azar, urgencia=0.50)
    _, modo2c = mod_exp.elegir_paso_modo(ctx2c, list(ctx2c.onda.ev("Exterocepcion").values()), 0.50)
    assert modo2c == "M3"


def test_gradiente_desplazamiento_m1_m3_m4() -> None:
    """En plano abierto (60 pasos), el desplazamiento crece monótonamente saciado (M1) < moderada (M3) < alta (M4)."""
    d_m1 = sum(_simular(0.05, 60, semilla=31 + k)[0] for k in range(10)) / 10.0
    d_m3 = sum(_simular(0.60, 60, semilla=31 + k)[0] for k in range(10)) / 10.0
    d_m4 = sum(_simular(0.92, 60, semilla=31 + k)[0] for k in range(10)) / 10.0
    assert d_m1 < d_m3 < d_m4
    assert d_m3 - d_m1 > 5.0
    assert d_m4 - d_m3 > 3.0


def test_ars_reduce_desplazamiento_y_aumenta_giros() -> None:
    """Tras un hallazgo (M2), el desplazamiento en 20 pasos baja y los giros suben frente a sin hallazgo."""
    d_con, g_con = 0.0, 0.0
    d_sin, g_sin = 0.0, 0.0
    for k in range(10):
        dc, gc, _ = _simular(0.60, 20, hallazgo_paso=1, semilla=100 + k)
        ds, gs, _ = _simular(0.60, 20, hallazgo_paso=None, semilla=100 + k)
        d_con += dc
        g_con += gc
        d_sin += ds
        g_sin += gs
    assert (d_sin - d_con) / 10.0 > 3.0
    assert (g_con - g_sin) / 10.0 > 3.0


def test_explorar_con_esperar_usa_modos_en_quietud_y_no_sustituye_main() -> None:
    """En v2, ``Explorar`` no sustituye el movimiento existente cuando hay lugar nuevo; solo activa
    los modos en quietud (``_nuevo is None``), y con ``MODOS_EXPLORACION = False`` vuelve a ``main``.
    ``SeguirEnMovimiento`` queda sin interceptar."""
    mem = Memoria("completa")
    est = Explorar()
    pieza_est = Pieza(id="e_exp", tipo="Estrategia", carga={"impulso": "hambre"})

    # 1. Con lugar nuevo (novedad=1.0), no sustituye el movimiento de main
    ctx_nuevo = _ctx_en((20, 20), latido=1, mem=mem, azar=Azar(7), urgencia=0.99, con_esperar=True, novedad=1.0)
    props_nuevo = est.actuar(ctx_nuevo, pieza_est)
    assert len(props_nuevo) == 1
    assert props_nuevo[0].motivo == "buscar por necesidad"

    # 2. En quietud (novedad=0.0, _nuevo is None), los modos llenan el hueco
    ctx_quieto = _ctx_en((20, 20), latido=2, mem=mem, azar=Azar(7), urgencia=0.60, con_esperar=True, novedad=0.0)
    props = est.actuar(ctx_quieto, pieza_est)
    assert len(props) == 1
    assert props[0].verbo == Verbo.MOVER
    assert "M3" in props[0].motivo

    # 3. SeguirEnMovimiento no es interceptado por los modos
    mov = SeguirEnMovimiento()
    ctx_mov = _ctx_en((20, 20), latido=3, mem=mem, azar=Azar(7), urgencia=0.60, con_esperar=False, novedad=1.0)
    prop_mov = mov.actuar(ctx_mov, Pieza(id="e_mov", tipo="Estrategia", carga={"impulso": "hambre"}))
    assert prop_mov is not None and "M3" not in prop_mov.motivo

    previo = mod_exp.MODOS_EXPLORACION
    mod_exp.MODOS_EXPLORACION = False
    try:
        ctx_off = _ctx_en((20, 20), latido=4, mem=mem, azar=Azar(7), urgencia=0.60, con_esperar=True, novedad=0.0)
        assert est.actuar(ctx_off, pieza_est) == []
        paso, modo = mod_exp.elegir_paso_modo(ctx_off, list(ctx_off.onda.ev("Exterocepcion").values()), 0.60)
        assert paso is None and modo is None
    finally:
        mod_exp.MODOS_EXPLORACION = previo


def test_determinismo_azar_sembrado() -> None:
    """Todas las probabilidades de giro usan ``ctx.azar``: misma semilla produce exactamente
    la misma trayectoria (desplazamiento, giros y casillas distintas) en M1, M2, M3 y M4."""
    for u, hp in ((0.05, None), (0.60, 1), (0.60, None), (0.92, None)):
        r1 = _simular(u, 40, hallazgo_paso=hp, semilla=777)
        r2 = _simular(u, 40, hallazgo_paso=hp, semilla=777)
        assert r1 == r2

