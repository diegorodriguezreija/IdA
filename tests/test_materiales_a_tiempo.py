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


def test_registro_recinto_identidad_y_lectura_ef() -> None:
    """El registro de diagnóstico de Recinto en ``DiagnosticosCrafter`` es de solo lectura
    (identidad apagado/encendido) y lee la pieza ``Recinto`` de ``onda.ef``."""
    import sys
    from pathlib import Path
    from types import SimpleNamespace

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

    # Lectura de pieza registrada solo en ef (no en ev)
    m_fake = SimpleNamespace(t=50, jugador=SimpleNamespace(pos=(0, 0), inventory={"stone": 2}))
    org_fake = SimpleNamespace(perfil=SimpleNamespace(necesidades=()))
    diag = DiagnosticosCrafter(org_fake, m_fake, registrar_recinto=True)
    onda1 = Onda(ciclo=50, amplitud_max=10, frecuencia_ms=1000.0)
    onda1.registrar("Recinto", Pieza(id="recinto", tipo="Recinto", carga={"dentro": True, "coste": 0.0, "requiere": {"piedra": 1}}))
    diag._recinto(onda1)
    m_fake.t = 60
    onda2 = Onda(ciclo=60, amplitud_max=10, frecuencia_ms=1000.0)
    onda2.percibir("Ambiente", Pieza(id="ambiente", tipo="Ambiente", carga={"luz": 0.40}))
    onda2.registrar("Recinto", Pieza(id="recinto", tipo="Recinto", carga={"dentro": False, "coste": 4.0, "requiere": {}}))
    diag._recinto(onda2)
    rec = diag.cerrar()["recinto"]
    assert rec["primer_plan_paso"] == 50
    assert rec["latidos_peticion_proteger_antes_150"] == 0
    assert len(rec["salidas_recinto"]) == 1
    assert rec["salidas_recinto"][0]["paso"] == 60
    assert rec["salidas_recinto"][0]["luz"] == 0.4


def _ctx_metas_con_peticion(
    *,
    inv: Dict[str, float],
    peticiones: Dict[str, Dict[str, Any]],
) -> Contexto:
    from ida.s3.interpretar.requisito import Meta, RequisitoAccion, Requisitos

    perfil = Perfil(
        vitales_propios=True,
        necesidades=(Necesidad("hambre", ("comida",), 95.0, "nutritivo"),),
        intenciones=("progresar",),
        rasgos_declarados=(),
    )
    mem = Memoria(perfil.memoria)
    sec = Requisitos()
    sec.requisitos[(Verbo.COGER, "piedra")] = RequisitoAccion(Verbo.COGER, "piedra", efecto={"piedra": 1})
    sec.requisitos[(Verbo.USAR, "hacer_pico_piedra")] = RequisitoAccion(
        Verbo.USAR, "hacer_pico_piedra", requiere_inventario={"piedra": 1}, efecto={"pico_piedra": 1}
    )
    sec.requisitos[(Verbo.USAR, "hacer_espada_madera")] = RequisitoAccion(
        Verbo.USAR, "hacer_espada_madera", requiere_inventario={"madera": 1}, efecto={"espada_madera": 1}
    )
    sec.metas[(Verbo.USAR, "hacer_pico_piedra")] = Meta(Verbo.USAR, "hacer_pico_piedra")
    sec.metas[(Verbo.USAR, "hacer_espada_madera")] = Meta(Verbo.USAR, "hacer_espada_madera")
    mem.registrar_seccion("requisitos", "Requisito", sec)

    onda = Onda(ciclo=80, amplitud_max=20, frecuencia_ms=1000.0)
    onda.percibir("Propiocepcion", Pieza(id="yo", tipo="Propiocepcion", carga={"ubicacion": "celda_0_0", "inventario": dict(inv)}))
    onda.percibir(
        "Exterocepcion",
        Pieza(id="piedra_1_0", tipo="Exterocepcion", carga={"clase": "piedra", "rasgos": {"proximidad": 1.0, "lugar": 0.0}}),
    )
    for obj, carga in peticiones.items():
        onda.registrar("Peticion", Pieza(id=f"peticion:{obj}", tipo="Peticion", arousal=carga["urgencia"], carga=carga))
    return Contexto(
        onda=onda,
        soma=Soma(vitalidad=100.0, alimentacion=80.0, energia=100.0),
        arquetipo=Arquetipo(),
        memoria=mem,
        azar=Azar(1),
        perfil=perfil,
        con_experiencia=True,
        verbos={Verbo.MOVER, Verbo.COGER, Verbo.USAR, Verbo.ESPERAR},
    )


def test_perseguir_metas_prioriza_peticion_sobre_metas_libres() -> None:
    """Con ``PRIORIZAR_PETICIONES = True``, una ``Peticion`` atendible prevalece y no emite
    metas libres de ``progresar`` en paralelo; con ``False`` emite ambas como en ``main``."""
    from ida.s3.reaccionar.estrategias.perseguir_metas import PerseguirMetas

    pet = {"piedra": {"objeto": "piedra", "cantidad": 2.0, "urgencia": 0.40, "origen": "proteger", "motivo": "cerrar"}}
    est = PerseguirMetas()
    pieza_est = Pieza(id="e_meta", tipo="Estrategia", carga={"impulso": "progresar"})

    p_pri, p_res = PerseguirMetas.PRIORIZAR_PETICIONES, PerseguirMetas.RESERVAR_PEDIDO
    try:
        PerseguirMetas.PRIORIZAR_PETICIONES = True
        PerseguirMetas.RESERVAR_PEDIDO = True
        props_on = est.actuar(_ctx_metas_con_peticion(inv={"madera": 2.0}, peticiones=pet), pieza_est)
        assert len(props_on) == 1
        assert props_on[0].verbo == Verbo.COGER
        assert props_on[0].motivo.startswith("proteger: pide piedra")

        PerseguirMetas.PRIORIZAR_PETICIONES = False
        PerseguirMetas.RESERVAR_PEDIDO = False
        props_off = est.actuar(_ctx_metas_con_peticion(inv={"madera": 2.0}, peticiones=pet), pieza_est)
        assert len(props_off) == 2
        assert any(p.motivo.startswith("metas:") for p in props_off)
        assert any(p.motivo.startswith("proteger: pide piedra") for p in props_off)
    finally:
        PerseguirMetas.PRIORIZAR_PETICIONES, PerseguirMetas.RESERVAR_PEDIDO = p_pri, p_res


def test_perseguir_metas_reserva_inventario_pedido() -> None:
    """Con ``RESERVAR_PEDIDO = True``, una receta libre de ``progresar`` no puede consumir
    la piedra reservada por una ``Peticion`` activa (sí puede usar el excedente)."""
    from ida.s3.reaccionar.estrategias.perseguir_metas import PerseguirMetas

    pet = {"piedra": {"objeto": "piedra", "cantidad": 1.0, "urgencia": 0.60, "origen": "proteger", "motivo": "cerrar"}}
    est = PerseguirMetas()
    pieza_est = Pieza(id="e_meta", tipo="Estrategia", carga={"impulso": "progresar"})

    # Con piedra=1 y peticion piedra=1 (ya cubierta, no pendiente): no debe gastar la piedra en hacer_pico_piedra
    props_res = est.actuar(_ctx_metas_con_peticion(inv={"piedra": 1.0}, peticiones=pet), pieza_est)
    assert all(p.objetivo != "hacer_pico_piedra" for p in props_res)

    # Con piedra=2 (1 reservada + 1 libre): sí puede usar el excedente para hacer_pico_piedra
    props_exc = est.actuar(_ctx_metas_con_peticion(inv={"piedra": 2.0}, peticiones=pet), pieza_est)
    assert any(p.objetivo == "hacer_pico_piedra" for p in props_exc)


def test_fuga_piedra_al_vaciarse_requiere_se_evita_con_reserva_necesario() -> None:
    """Reproduce la fuga de B.0: IdA consigue piedra para cerrar (``requiere`` queda vacío,
    ``necesita`` sigue pidiendo ``piedra: 1``) con ``cobijo > 0``. Sin el arreglo, ``Proteger.pedir``
    devuelve vacío y ``PerseguirMetas`` gasta la piedra en ``hacer_pico_piedra``; con
    ``RESERVAR_NECESARIO = True``, ``Proteger`` mantiene la reserva y ``progresar`` no la gasta."""
    from ida.s3.reaccionar.estrategias.perseguir_metas import PerseguirMetas

    def _correr(inv: dict[str, float]) -> list[object]:
        ctx = _ctx_metas_con_peticion(inv=inv, peticiones={})
        ctx.onda.registrar(
            "Recinto",
            Pieza(
                id="recinto",
                tipo="Recinto",
                carga={
                    "dentro": False,
                    "coste": 3.0,
                    "accion": ("usar", "cerrar"),
                    "explicacion": "cerrar sitio",
                    "requiere": {},
                    "necesita": {"piedra": 1.0},
                },
            ),
        )
        ctx.onda.reactiva.ef["Impulso"] = {
            "cobijo": Pieza(id="cobijo", tipo="Impulso", carga={"intensidad": 0.25, "deficit": 0.10, "rasgo": None}),
        }
        est_prot = Proteger()
        pets = est_prot.pedir(ctx, Pieza(id="e_prot", tipo="Estrategia", carga={"impulso": "cobijo"}))
        for p in pets:
            obj = str(p["objeto"])
            ctx.onda.registrar("Peticion", Pieza(id=f"peticion:{obj}", tipo="Peticion", arousal=float(p["urgencia"]), carga=p))
        est_meta = PerseguirMetas()
        return list(est_meta.actuar(ctx, Pieza(id="e_meta", tipo="Estrategia", carga={"impulso": "progresar"})))

    # Con el arreglo activo: piedra=1 queda reservada y progresar NO propone hacer_pico_piedra
    props_on = _correr({"piedra": 1.0})
    assert all(getattr(p, "objetivo", "") != "hacer_pico_piedra" for p in props_on)

    # Con piedra=2 (1 reservada + 1 excedente): sí puede usar el excedente
    props_exc = _correr({"piedra": 2.0})
    assert any(getattr(p, "objetivo", "") == "hacer_pico_piedra" for p in props_exc)

    # Con RESERVAR_NECESARIO apagado: se reproduce la fuga (progresar gasta la piedra)
    prev = s1_comun.RESERVAR_NECESARIO
    try:
        s1_comun.RESERVAR_NECESARIO = False
        props_off = _correr({"piedra": 1.0})
        assert any(getattr(p, "objetivo", "") == "hacer_pico_piedra" for p in props_off)
    finally:
        s1_comun.RESERVAR_NECESARIO = prev



