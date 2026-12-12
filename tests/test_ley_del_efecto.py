"""Fase 1, bloque 1: R11 (la ley del efecto, como valor de la acción, con el primer contacto) y R2 (la extinción como
aprendizaje nuevo). Iteración 2, etapa 3: el valor de la acción va en el ``Registro`` (verbo, clase), la creencia sigue su
curso de main y R2 es la misma en los dos."""

import math
import os
import sys
from types import SimpleNamespace

import pytest

from ida.nucleo.memoria import Memoria
from ida.nucleo.memoria.proposiciones import TASA_ERROR, Proposicion, Registro
from ida.nucleo.mundo import CON_EFECTO, NO_EJECUTADA, SIN_EFECTO
from ida.nucleo.vocabulario import Relacion, Verbo
from ida.s1.reaccionar.estrategias.alimentarse import Alimentarse, probabilidad_de_probar

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "herramientas"))


@pytest.fixture(autouse=True)
def _interruptores():
    """Las ablaciones cambian atributos de clase: cada test vuelve a dejarlos como estaban."""
    previos = (Proposicion.LEY_DEL_EFECTO, Proposicion.INHIBICION, Alimentarse.PRIMER_CONTACTO, Proposicion.OLVIDO,
               Alimentarse.INCENTIVO)
    yield
    (Proposicion.LEY_DEL_EFECTO, Proposicion.INHIBICION, Alimentarse.PRIMER_CONTACTO, Proposicion.OLVIDO,
     Alimentarse.INCENTIVO) = previos


def _sin_olvido() -> None:
    """R10 (paso 4) lee el valor y lo esperado con lo que se recupera, que decae con los latidos: las cifras exactas de
    R11 y R2 se comprueban con el olvido apagado, como las demás ablaciones (tests/test_olvido_r10.py prueba R10)."""
    Proposicion.OLVIDO = False


def _comer(mem: Memoria, clase: str, nutre: bool, t: int, **kw) -> None:
    delta = {"alimentacion": 0.3 if nutre else -0.04}
    mem.aprender(Verbo.COMER, clase, delta, None, None, nutre, t, sacia=nutre, sobre=clase, juicio=CON_EFECTO if nutre else SIN_EFECTO,
                 subieron=("hambre",) if nutre else (), **kw)


def _valor(mem: Memoria, clase: str, verbo: Verbo = Verbo.COMER) -> Registro:
    return mem.registros[(verbo, clase)]


# --------------------------------------------------------------------------------------------- R11
def test_una_comida_da_valor_a_la_accion_pero_no_lleva_la_creencia_al_umbral():
    """R7: ningún refuerzo aislado cruza el umbral de la creencia; el valor de la acción sí sube con el error."""
    mem = Memoria()
    _comer(mem, "x", True, 1)
    p = mem.proposicion("x", Relacion.NUTRITIVO)
    assert p is not None and p.confianza == pytest.approx(0.3 + 0.15 * 0.7) and p.confianza < Proposicion.UMBRAL_CREENCIA
    assert _valor(mem, "x").valor == pytest.approx(TASA_ERROR) and mem.valor_accion(Verbo.COMER, "x") == pytest.approx(0.5)


def test_el_valor_sube_con_el_error_de_prediccion_y_lo_esperado_cuenta_poco():
    _sin_olvido()
    mem = Memoria()
    valores = []
    for t in (1, 2, 3):
        _comer(mem, "x", True, t)
        valores.append(_valor(mem, "x").valor)
    assert valores == pytest.approx([0.5, 0.75, 0.875])
    assert valores[2] - valores[1] < valores[1] - valores[0] < valores[0]


def test_sin_r11_no_hay_valor_de_la_accion_y_la_creencia_no_cambia():
    Proposicion.LEY_DEL_EFECTO = False
    mem = Memoria()
    _comer(mem, "x", True, 1)
    _comer(mem, "x", False, 2)
    p = mem.proposicion("x", Relacion.NUTRITIVO)
    assert mem.valor_accion(Verbo.COMER, "x") == 0.0 and _valor(mem, "x").inhibicion == 0.0
    assert p is not None and p.confirmaciones == 1 and p.refutaciones == 1


def test_el_registro_guarda_que_necesidad_subio():
    mem = Memoria()
    _comer(mem, "x", True, 1)
    _comer(mem, "x", False, 2)
    r = mem.registros[(Verbo.COMER, "x")]
    assert r.necesidades == {"hambre": 1} and r.saciaron == 1 and r.n == 2 and r.intentos == 2


def test_el_valor_de_la_accion_no_va_al_legado():
    mem = Memoria()
    for t in (1, 2):
        _comer(mem, "x", True, t)
    hijo = Memoria()
    hijo.heredar(mem.legado(10))
    assert hijo.valor_accion(Verbo.COMER, "x") == 0.0


# --------------------------------------------------------------------------------------------- R2
def test_un_fallo_no_borra_lo_excitatorio_y_lo_inhibitorio_se_debilita_con_los_latidos():
    _sin_olvido()
    mem = Memoria()
    for t in (1, 2, 3, 4, 5):
        _comer(mem, "x", True, t)
    p = mem.proposicion("x", Relacion.NUTRITIVO)
    r = _valor(mem, "x")
    assert p is not None and p.confianza_en(5) >= Proposicion.UMBRAL_CREENCIA
    excitatoria, valor = p.c_exp, r.valor
    _comer(mem, "x", False, 6)
    _comer(mem, "x", False, 7)
    assert p.c_exp == excitatoria and p.inhibicion > 0.0 and p.confianza_en(7) < Proposicion.UMBRAL_CREENCIA
    assert r.valor == valor and r.inhibicion > 0.0 and mem.valor_accion(Verbo.COMER, "x", 7) < valor / 2
    inhibida, inhibido = p.inhibicion, r.inhibicion
    t_despues = 7 + 400                                # pasan 400 latidos sin ninguna acción ni aprendizaje
    assert p.inhibicion_en(t_despues) == pytest.approx(inhibida * math.exp(-400 / Proposicion.TAU_INHIBICION), rel=1e-6)
    assert mem.valor_accion(Verbo.COMER, "x", t_despues) == pytest.approx(valor - inhibido * math.exp(-400 / Proposicion.TAU_INHIBICION), rel=1e-6)
    assert p.confianza_en(t_despues) >= Proposicion.UMBRAL_CREENCIA   # la recuperación espontánea
    assert mem.valor_accion(Verbo.COMER, "x", t_despues) > 0.9 * valor
    Proposicion.OLVIDO = True                          # R10: en 400 latidos también se olvida algo de lo excitatorio
    assert mem.valor_accion(Verbo.COMER, "x", t_despues) < valor - inhibido * math.exp(-400 / Proposicion.TAU_INHIBICION)
    assert r.valor == valor                            # sin perder lo guardado


def test_la_inhibicion_decae_con_latidos_sin_accion():
    """Etapa A (A1): la inhibición decae con el tiempo del organismo (latidos vividos), incluso si espera sin actuar."""
    from ida.nucleo.vocabulario import EstadoSaber
    mem = Memoria()
    for t in range(1, 6):
        _comer(mem, "x", True, t)
    for t in range(6, 12):
        _comer(mem, "x", False, t)
    p = mem.proposicion("x", Relacion.NUTRITIVO)
    assert p is not None
    inh_inicial = p.inhibicion_en(11)
    val_inicial = mem.valor_accion(Verbo.COMER, "x", 11)
    assert inh_inicial > 0.0
    # Sin ninguna acción ni llamada a aprender: el paso de latidos debilita la inhibición
    t_pausa = 11 + int(Proposicion.TAU_INHIBICION)
    assert p.inhibicion_en(t_pausa) == pytest.approx(inh_inicial * math.exp(-1.0), rel=1e-6)
    assert mem.valor_accion(Verbo.COMER, "x", t_pausa) > val_inicial
    assert p.estado(11 + 500) != EstadoSaber.REFUTADA


def test_el_estado_refutada_se_lee_debilitado_sin_acto_nuevo():
    """Etapa A (A2): un estado REFUTADA por inhibición no queda congelado sin un acto nuevo; al leer estado y
    confianza_en en un latido posterior, la inhibición ya está debilitada."""
    from ida.nucleo.vocabulario import EstadoSaber
    from ida.s1.sentir.valoracion import Valoracion
    mem = Memoria()
    for t in range(1, 6):
        _comer(mem, "x", True, t)
    for t in range(6, 16):
        _comer(mem, "x", False, t)
    p = mem.proposicion("x", Relacion.NUTRITIVO)
    assert p is not None and p.excitatoria >= Proposicion.UMBRAL_CREENCIA
    assert p.estado(15) == EstadoSaber.REFUTADA
    assert not Valoracion.cree(SimpleNamespace(memoria=mem, latido=15), "x", Relacion.NUTRITIVO)   # type: ignore[arg-type]
    # Tras 400 latidos sin ningún acto sobre "x", estado y Valoracion.cree ya leen la inhibición debilitada
    t_despues = 15 + 400
    assert p.estado(t_despues) != EstadoSaber.REFUTADA
    assert p.confianza_en(t_despues) >= Proposicion.UMBRAL_CREENCIA
    assert Valoracion.cree(SimpleNamespace(memoria=mem, latido=t_despues), "x", Relacion.NUTRITIVO)   # type: ignore[arg-type]


def test_los_parametros_no_son_los_del_control_sintetico():
    """3b / Etapa A: ni la beta (0,35) ni la tau (150) del control positivo; los de la iteración 3, con su argumento."""
    assert Proposicion.TASA_INHIBICION == TASA_ERROR == 0.5
    assert Proposicion.TAU_INHIBICION == 100.0
    assert Proposicion.TAU_INHIBICION != 150.0


def test_sin_lo_esperado_un_fallo_no_ensena_nada():
    mem = Memoria()
    _comer(mem, "x", True, 1)
    p = mem.proposicion("x", Relacion.NUTRITIVO)
    assert p is not None
    p.c_exp = 0.0
    _valor(mem, "x").valor = 0.0
    _comer(mem, "x", False, 2)
    assert p.inhibicion == 0.0 and _valor(mem, "x").inhibicion == 0.0


def test_sin_adquisicion_no_hay_extincion_un_primer_fallo_refuta_como_en_main():
    """R2 protege lo aprendido: sobre el previo solo (nada aprendido ni dicho), un fallo es evidencia en contra con el curso
    de main y no deja la creencia refutada de una vez."""
    mem = Memoria()
    _comer(mem, "x", False, 1)
    p = mem.proposicion("x", Relacion.NUTRITIVO)
    assert p is not None and p.inhibicion == 0.0 and p.c_exp == pytest.approx(0.3 * 0.7 - 0.05)
    assert p.estado(1).value != "refutada"
    mem.aplicar_manual({"hechos": [{"tipo": "proposicion", "sujeto": "y", "relacion": "NUTRITIVO", "veredicto": "afirma"}]})
    _comer(mem, "y", False, 2)
    q = mem.proposicion("y", Relacion.NUTRITIVO)
    assert q is not None and q.inhibicion > 0.0                       # lo dicho sí se extingue con R2


def test_la_persistencia_del_arquetipo_escala_lo_inhibitorio():
    creencia, accion = [], []
    for r in (0.5, 1.0):
        mem = Memoria()
        _comer(mem, "x", True, 1)
        _comer(mem, "x", False, 2, persistencia=r)
        creencia.append(mem.proposicion("x", Relacion.NUTRITIVO).inhibicion)   # type: ignore[union-attr]
        accion.append(_valor(mem, "x").inhibicion)
    assert creencia[1] == pytest.approx(creencia[0] * 0.5) and accion[1] == pytest.approx(accion[0] * 0.5)


def test_sin_r2_vuelve_el_borrado():
    _sin_olvido()
    Proposicion.INHIBICION = False
    mem = Memoria()
    for t in (1, 2, 3):
        _comer(mem, "x", True, t)
    p = mem.proposicion("x", Relacion.NUTRITIVO)
    assert p is not None
    antes, valor = p.c_exp, _valor(mem, "x").valor
    _comer(mem, "x", False, 4)
    assert p.inhibicion == 0.0 and p.c_exp == pytest.approx(antes * 0.7 - 0.05)
    assert _valor(mem, "x").inhibicion == 0.0 and _valor(mem, "x").valor == pytest.approx(valor - TASA_ERROR * valor)


def test_la_evidencia_depende_del_efecto_no_del_verbo():
    """F1-5: USAR que alimentó confirma y da valor a USAR; USAR ejecutado sin que suba la necesidad, sobre la misma clase,
    es evidencia en contra. Un acto que nunca sació no la tiene."""
    mem = Memoria()
    mem.aprender(Verbo.USAR, "palanca", {"alimentacion": 0.3}, None, None, True, 1, sacia=True, sobre="palanca",
                 juicio=CON_EFECTO, subieron=("hambre",))
    p = mem.proposicion("palanca", Relacion.NUTRITIVO)
    assert p is not None and p.confirmaciones == 1 and mem.valor_accion(Verbo.USAR, "palanca") == pytest.approx(0.5)
    mem.aprender(Verbo.USAR, "palanca", {"alimentacion": -0.04}, None, None, True, 2, sobre="palanca", juicio=SIN_EFECTO)
    assert p.refutaciones == 1 and p.inhibicion > 0.0 and _valor(mem, "palanca", Verbo.USAR).inhibicion > 0.0
    mem.aprender(Verbo.COGER, "palanca", {"alimentacion": -0.04}, None, None, True, 3, sobre="palanca", juicio=SIN_EFECTO)
    assert p.refutaciones == 1


def test_lo_inhibido_no_se_olvida():
    mem = Memoria()
    for t in (1, 2, 3):
        _comer(mem, "x", True, t)
    for t in (4, 5, 6, 7):
        _comer(mem, "x", False, t)
    p = mem.proposicion("x", Relacion.NUTRITIVO)
    assert p is not None and p.confianza < 0.4 <= p.excitatoria
    mem._olvidar_hipotesis(1000)
    assert mem.proposicion("x", Relacion.NUTRITIVO) is p


# --------------------------------------------------------------------------------------------- 3c-c: el intento
def test_probada_cuenta_la_experiencia_y_el_intento_no_el_manual():
    mem = Memoria()
    assert not mem.probada("x", Relacion.NUTRITIVO)
    mem.aplicar_manual({"hechos": [{"tipo": "proposicion", "sujeto": "x", "relacion": "NUTRITIVO", "veredicto": "afirma"}]})
    assert not mem.probada("x", Relacion.NUTRITIVO)
    _comer(mem, "x", False, 1)
    assert mem.probada("x", Relacion.NUTRITIVO)


@pytest.mark.parametrize("juicio, sin_evidencia", [(NO_EJECUTADA, None), (SIN_EFECTO, "saciado")])
def test_un_intento_sin_evidencia_tambien_deja_la_clase_probada(juicio, sin_evidencia):
    mem = Memoria()
    mem.aprender(Verbo.COMER, "planta", {"alimentacion": -0.04}, None, None, False, 1, sobre="planta", juicio=juicio,
                 sin_evidencia=sin_evidencia)
    p = mem.proposicion("planta", Relacion.NUTRITIVO)
    assert p is None or (p.confirmaciones + p.refutaciones) == 0      # no es evidencia...
    assert mem.probada("planta", Relacion.NUTRITIVO)                  # ...pero ya se intentó


# --------------------------------------------------------------------------------------------- 3a y 3c-b: por encuentro
def test_la_decision_se_sortea_una_vez_por_encuentro():
    from ida.nucleo.azar import Azar
    a = Alimentarse()
    ctx = SimpleNamespace(latido=1, azar=Azar(5))
    primera = [a._sorteo(SimpleNamespace(latido=t, azar=ctx.azar), "k", 0.5) for t in range(1, 30)]
    assert len(set(primera)) == 1                                     # latidos seguidos: el mismo encuentro
    decisiones = {a._sorteo(SimpleNamespace(latido=100 + 3 * i, azar=ctx.azar), "k", 0.5) for i in range(40)}
    assert decisiones == {True, False}                                # cada hueco abre un encuentro nuevo
    assert a._sorteo(ctx, "otra", 1.0) and not a._sorteo(ctx, "otra2", 0.0)


def test_la_prueba_de_lo_nuevo_baja_con_la_urgencia_y_la_fuente_pero_no_llega_a_cero():
    assert probabilidad_de_probar(0.0, 1.0, 0.1) == 1.0
    assert probabilidad_de_probar(0.6, 0.0, 0.1) == pytest.approx(0.7)
    assert probabilidad_de_probar(0.6, 1.0, 0.1) == pytest.approx(0.4)
    assert probabilidad_de_probar(1.0, 1.0, 0.1) == pytest.approx(0.1)
    assert probabilidad_de_probar(0.6, 0.5, 0.1) < probabilidad_de_probar(0.3, 0.5, 0.1)


# --------------------------------------------------------------------------------------------- 3c-a: lo que se mueve solo
def test_en_minigrid_lo_que_se_mueve_solo_es_agente_y_lo_quieto_no():
    pytest.importorskip("minigrid")
    from ida.mundos.minigrid.adaptador import MundoMiniGrid
    m = MundoMiniGrid("MiniGrid-Dynamic-Obstacles-8x8-v0")
    m.reiniciar(3)
    vistos = set()
    try:
        for t in range(30):
            for e in m.observar().entidades:
                if e.rasgos.get("lugar", 0.0) < 0.5:
                    vistos.add((e.clase, e.rasgos.get("agente")))
            m.ejecutar_primitivas(["left" if t % 5 == 0 else "done"])
    finally:
        m.cerrar()
    assert ("bola", 1.0) in vistos and ("pared", 1.0) not in vistos


# --------------------------------------------------------------------------------------------- el primer contacto y el hábito
def _vida_camara(condicion: str = "normal", al_latir=None):
    pytest.importorskip("scipy")
    import laboratorio as lab
    from ida.nucleo.azar import Azar
    espec = lab.leer_espec("extincion", "camara")
    m = lab.mundo_extincion(espec, condicion, "camara")
    fila, _, _ = lab.vida_ida(m, Azar(31).derivar(1), espec, plazo=40, linaje="Camara", al_latir=al_latir)
    fila["ensayos"] = m.diagnostico()["ensayos"]
    return fila, m


def test_con_hambre_ida_prueba_lo_nuevo_y_el_habito_repite_lo_que_la_alimento_antes_de_creerlo():
    """El primer COMER sobre el dispensador es una prueba; el siguiente, con la creencia aún por debajo del umbral, lo
    propone el hábito (3a). Lo que no nutre se prueba una vez."""
    comeres = []

    def anotar(o, onda):
        a = onda.ef("Accion").get("Accion")
        if a is not None and getattr(a.carga.get("verbo"), "value", None) == "COMER" and a.carga.get("clase") == "dispensador":
            p = o.memoria.proposicion("dispensador", Relacion.NUTRITIVO)
            comeres.append((str(a.carga.get("motivo", "")), p.confianza if p is not None else 0.0))

    fila, _ = _vida_camara(al_latir=anotar)
    assert comeres and comeres[0][0].startswith("probar")
    assert any(motivo.endswith("(hábito)") and conf < Proposicion.UMBRAL_CREENCIA for motivo, conf in comeres[1:])
    assert fila["acciones"].get("COMER palanca", 0) <= 1 and fila["acciones"].get("COMER luz", 0) <= 1


def test_sin_primer_contacto_no_hay_comer():
    Alimentarse.PRIMER_CONTACTO = False
    fila, _ = _vida_camara()
    assert not any(k.startswith("COMER") for k in fila["acciones"])
    assert not any(e["respondio"] for e in fila["ensayos"])


def test_saciado_no_hay_primer_contacto():
    """Etapa B (B2): el primer contacto solo se activa con hambre real (alimentación < 70, soma.hambre() > 0)."""
    from ida.nucleo.azar import Azar
    from ida.nucleo.pieza import Pieza
    from ida.nucleo.soma import Soma

    a = Alimentarse()
    mem = Memoria()
    cosa = Pieza(id="caja_1_0", tipo="Objeto", arousal=0.5, confianza=1.0,
                 carga={"clase": "caja", "rasgos": {"proximidad": 1.0, "agente": 0.0, "peligro": 0.0}},
                 sistema="S1", creada=1, actualizada=1)
    onda = SimpleNamespace(
        ev=lambda canal: {"caja_1_0": cosa} if canal == "Objeto" else {},
        ei=lambda canal: {},
        ef=lambda canal: {},
    )
    ctx_saciado = SimpleNamespace(
        latido=1, azar=Azar(1), memoria=mem, con_experiencia=True,
        verbos={Verbo.COMER, Verbo.MOVER}, cuerpo=None, onda=onda,
        soma=Soma(alimentacion=85.0),
    )
    assert ctx_saciado.soma.hambre() == 0.0
    assert not a.elegible(ctx_saciado, "hambre", 0.15)     # type: ignore[arg-type]
    ctx_hambre = SimpleNamespace(
        latido=2, azar=Azar(1), memoria=mem, con_experiencia=True,
        verbos={Verbo.COMER, Verbo.MOVER}, cuerpo=None, onda=onda,
        soma=Soma(alimentacion=60.0),
    )
    assert ctx_hambre.soma.hambre() > 0.0
    assert a.elegible(ctx_hambre, "hambre", 0.4)           # type: ignore[arg-type]


def test_la_prueba_de_lo_nuevo_crece_con_la_privacion():
    """Paso 5b (F1-8): sin fuente conocida, la probabilidad de probar lo nuevo en un encuentro es la urgencia de la
    necesidad (motivación de incentivo); con ``INCENTIVO`` apagado (ablación), 1 como antes."""
    from ida.nucleo.soma import Soma

    a = Alimentarse()
    onda = SimpleNamespace(ev=lambda canal: {}, ei=lambda canal: {}, ef=lambda canal: {})
    probs = []
    for alimentacion in (69.0, 60.0, 35.0, 0.0):
        ctx = SimpleNamespace(latido=1, memoria=Memoria(), onda=onda, soma=Soma(alimentacion=alimentacion))
        probs.append(a._prob_probar(ctx, None))                     # type: ignore[arg-type]
        assert probs[-1] == pytest.approx(ctx.soma.hambre())
    assert probs == sorted(probs) and probs[0] < 0.05 and probs[-1] == 1.0
    Alimentarse.INCENTIVO = False
    ctx = SimpleNamespace(latido=1, memoria=Memoria(), onda=onda, soma=Soma(alimentacion=69.0))
    assert a._prob_probar(ctx, None) == 1.0                          # type: ignore[arg-type]
