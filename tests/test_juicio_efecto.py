"""Fase 1, paso 1: el juicio del efecto.

El cuerpo juzga un acto sobre una cosa en tres resultados (no ejecutada, ejecutada sin efecto, ejecutada con efecto;
``MotorCuadricula.juicio``), y cada relación se juzga con el efecto que predice (``Proposiciones.aprender``):
NUTRITIVO, que suba una necesidad nutritiva; UTIL, cualquier cambio observable. Lo que no se ejecutó no es evidencia, ni
lo que no se podía observar (``sin_evidencia``: saciado o agente; ``actuador.sin_evidencia_nutritiva``). Con el valor
por defecto (``Efecto.juicio`` None) todo sigue como antes del paso.
"""

from types import SimpleNamespace
from typing import Any, Dict, List, Optional

import pytest

from ida.core.actuar.actuador import Actuador, sin_evidencia_nutritiva
from ida.cuerpos.cuadricula import MotorCuadricula
from ida.nucleo.arquitectura import Contexto
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.nucleo.mundo import CON_EFECTO, NO_EJECUTADA, SIN_EFECTO, Efecto, Necesidad, Perfil
from ida.nucleo.onda import Onda
from ida.nucleo.pieza import Pieza
from ida.nucleo.soma import Soma
from ida.nucleo.vocabulario import EstadoSaber, Relacion, Verbo

GIRO = {"izquierda": "left", "derecha": "right", "avanzar": "forward", Verbo.COMER.value: "toggle",
        Verbo.COGER.value: "pickup", Verbo.SOLTAR.value: "drop", Verbo.USAR.value: "toggle"}


def _intencion(verbo: Verbo, objetivo: str, clase: str, datos: Optional[Dict[str, Any]] = None) -> Pieza:
    return Pieza(id="decision", tipo="Decision", carga={"verbo": verbo, "objetivo": objetivo, "clase": clase,
                                                        "datos": dict(datos or {})})


def _efecto(delta: Optional[Dict[str, float]] = None, antes: Optional[Dict[str, int]] = None,
            despues: Optional[Dict[str, int]] = None, **medidas: Any) -> Efecto:
    m: Dict[str, Any] = {"inventario_antes": dict(antes or {}), "inventario_despues": dict(despues or antes or {}),
                         "objetos": ["llave", "wood"]}
    m.update(medidas)
    return Efecto(True, dict(delta or {}), medidas=m)


def _giro() -> MotorCuadricula:
    return MotorCuadricula(max_sinergia=3, locomocion="giro", primitivas=GIRO)


PUERTA_CERRADA = {"clase": "puerta", "color": "amarillo", "estado": "cerrada"}
PUERTA_ABIERTA = {"clase": "puerta", "color": "amarillo", "estado": "abierta"}
CAJA = {"clase": "caja", "color": "morado", "estado": None}
PARED = {"clase": "pared", "color": "gris", "estado": None}


# --- el juicio del cuerpo: tres resultados ---------------------------------------------------------------------------

@pytest.mark.parametrize("verbo", [Verbo.USAR, Verbo.COMER, Verbo.COGER])
def test_no_ejecutada_sin_primitivas_sinergia_cortada_o_fin(verbo):
    m, it = _giro(), _intencion(verbo, "caja_2_0", "caja")
    final = GIRO[verbo.value]
    assert m.juicio(it, [], Efecto(exito=False)) == NO_EJECUTADA
    assert m.juicio(it, ["left", "left"], _efecto(delante_antes=CAJA, delante_despues=CAJA)) == NO_EJECUTADA   # solo giros
    # el episodio terminó antes de la primitiva del verbo (el mundo dice cuántas ejecutó)
    assert m.juicio(it, ["left", final], _efecto(ejecutadas=1, delante_antes=CAJA, delante_despues=CAJA)) == NO_EJECUTADA


@pytest.mark.parametrize("verbo", [Verbo.USAR, Verbo.COMER, Verbo.COGER])
def test_no_ejecutada_si_la_cosa_ya_no_estaba_delante(verbo):
    """La primitiva actuó, pero sobre otra cosa: la de la intención se movió o desapareció (p. ej. la ventana del
    comedero se cerró durante el giro)."""
    m = _giro()
    it = _intencion(verbo, "caja_2_0", "caja")
    assert m.juicio(it, ["right", GIRO[verbo.value]], _efecto(delante_antes=PARED, delante_despues=PARED)) == NO_EJECUTADA
    assert m.juicio(it, [GIRO[verbo.value]], _efecto(delante_antes=None, delante_despues=None)) == NO_EJECUTADA


@pytest.mark.parametrize("verbo", [Verbo.USAR, Verbo.COMER, Verbo.COGER])
def test_sin_efecto_y_con_efecto(verbo):
    m, final = _giro(), GIRO[verbo.value]
    it = _intencion(verbo, "puerta_3_0", "puerta")
    assert m.juicio(it, [final], _efecto(delante_antes=PUERTA_CERRADA, delante_despues=PUERTA_CERRADA)) == SIN_EFECTO
    # la cosa cambia de estado (una puerta que se abre)
    assert m.juicio(it, [final], _efecto(delante_antes=PUERTA_CERRADA, delante_despues=PUERTA_ABIERTA)) == CON_EFECTO
    # algo que desaparece (lo de delante queda vacío)
    assert m.juicio(it, [final], _efecto(delante_antes=PUERTA_CERRADA, delante_despues=None)) == CON_EFECTO
    # sube una constante vital, o cambia el inventario
    assert m.juicio(it, [final], _efecto({"alimentacion": 0.3}, delante_antes=PUERTA_CERRADA,
                                         delante_despues=PUERTA_CERRADA)) == CON_EFECTO
    assert m.juicio(it, [final], _efecto(antes={"llave": 0}, despues={"llave": 1}, delante_antes=PUERTA_CERRADA,
                                         delante_despues=PUERTA_CERRADA)) == CON_EFECTO


def test_las_bajadas_vitales_son_el_gasto_y_no_un_efecto():
    """En MiniGrid el hambre baja en cada paso: una bajada no es efecto del acto."""
    m = _giro()
    it = _intencion(Verbo.USAR, "llave_1_0", "llave")
    ef = _efecto({"alimentacion": -0.04, "vitalidad": -1.0}, delante_antes={"clase": "llave"}, delante_despues={"clase": "llave"})
    assert m.juicio(it, ["toggle"], ef) == SIN_EFECTO


def test_sin_medidas_de_delante_no_se_comprueba_la_cosa():
    """Un mundo que no mide lo de delante: se juzga con el inventario y los vitales."""
    m = _giro()
    it = _intencion(Verbo.USAR, "llave_1_0", "llave")
    assert m.juicio(it, ["toggle"], _efecto()) == SIN_EFECTO
    assert m.juicio(it, ["toggle"], _efecto(antes={"llave": 1}, despues={"llave": 0})) == CON_EFECTO


def test_locomocion_directa():
    """[do] para COMER y COGER; USAR es una receta, que no actúa sobre una cosa de delante."""
    m = MotorCuadricula()
    vaca = {"clase": "vaca", "id": "vaca_1"}
    it = _intencion(Verbo.COMER, "vaca_1", "vaca")
    assert m.juicio(it, ["move_left"], _efecto(delante_antes=vaca, delante_despues=vaca)) == NO_EJECUTADA
    assert m.juicio(it, ["move_left", "do"], _efecto(delante_antes=vaca, delante_despues=vaca)) == SIN_EFECTO
    assert m.juicio(it, ["do"], _efecto({"alimentacion": 66.7}, delante_antes=vaca, delante_despues=None)) == CON_EFECTO
    receta = _intencion(Verbo.USAR, "mesa", "mesa", {"receta": "make_wood_pickaxe"})
    hierba = {"clase": "hierba"}
    assert m.juicio(receta, ["make_wood_pickaxe"], _efecto(antes={"wood": 0}, delante_antes=hierba,
                                                           delante_despues=hierba)) == SIN_EFECTO
    assert m.juicio(receta, ["make_wood_pickaxe"], _efecto(antes={"wood": 1}, despues={"wood": 0}, delante_antes=hierba,
                                                           delante_despues=hierba)) == CON_EFECTO


@pytest.mark.parametrize("verbo", [Verbo.MOVER, Verbo.ATACAR, Verbo.DORMIR, Verbo.SOLTAR])
def test_los_demas_verbos_no_se_juzgan(verbo):
    assert _giro().juicio(_intencion(verbo, "x_1_0", "x"), ["forward"], _efecto()) is None


# --- lo que aprende la memoria de cada juicio -------------------------------------------------------------------------

def _nutritivo(mem: Memoria, clase: str) -> Any:
    return mem.proposicion(clase, Relacion.NUTRITIVO)


def test_por_defecto_la_conducta_de_siempre():
    """Con ``juicio`` None (mundos sin Motor), ``aprender`` hace lo de antes del paso: USAR con éxito confirma «útil»
    aunque no cambie nada, y COMER sin éxito no refuta."""
    assert Efecto().juicio is None and Efecto().sin_evidencia is None
    mem = Memoria()
    mem.aprender(Verbo.USAR, "llave", {}, None, None, True, 1)
    assert mem.proposicion("llave", Relacion.UTIL).confirmaciones == 1
    mem.aprender(Verbo.COMER, "caja", {}, None, None, False, 2)
    assert _nutritivo(mem, "caja") is None
    mem.aprender(Verbo.COMER, "piedra", {}, None, None, True, 3)   # mundo sin Motor: éxito sin alimentar refuta
    assert _nutritivo(mem, "piedra").refutaciones == 1


@pytest.mark.parametrize("verbo", [Verbo.USAR, Verbo.COGER])
def test_util_solo_con_efecto(verbo):
    mem = Memoria()
    mem.aprender(verbo, "llave", {}, None, None, True, 1, juicio=SIN_EFECTO)
    mem.aprender(verbo, "llave", {}, None, None, True, 2, juicio=NO_EJECUTADA)
    assert mem.proposicion("llave", Relacion.UTIL) is None
    mem.aprender(verbo, "llave", {}, None, None, True, 3, juicio=CON_EFECTO)
    assert mem.proposicion("llave", Relacion.UTIL).confirmaciones == 1
    mem.aprender(verbo, "llave", {}, None, None, False, 4, juicio=SIN_EFECTO)   # sin efecto no refuta «útil» (no es R2)
    assert mem.proposicion("llave", Relacion.UTIL).refutaciones == 0


def test_comer_sin_alimentar_refuta_nutritivo_aunque_la_cosa_cambie():
    mem = Memoria()
    mem.aprender(Verbo.COMER, "caja", {"alimentacion": -0.04}, None, None, False, 1, juicio=SIN_EFECTO)
    assert _nutritivo(mem, "caja").refutaciones == 1
    # la fase B del laboratorio: la caja se retira al responder (CON EFECTO), pero no alimenta: también refuta
    mem.aprender(Verbo.COMER, "caja", {"alimentacion": -0.04}, None, None, False, 2, juicio=CON_EFECTO)
    assert _nutritivo(mem, "caja").refutaciones == 2


def test_comer_no_ejecutada_o_sin_evidencia_no_es_evidencia():
    mem = Memoria()
    mem.aprender(Verbo.COMER, "caja", {}, None, None, False, 1, juicio=NO_EJECUTADA)
    mem.aprender(Verbo.COMER, "agua", {}, None, None, False, 2, juicio=SIN_EFECTO, sin_evidencia="saciado")
    mem.aprender(Verbo.COMER, "vaca", {}, None, None, False, 3, juicio=SIN_EFECTO, sin_evidencia="agente")
    assert all(_nutritivo(mem, c) is None for c in ("caja", "agua", "vaca"))


def test_comer_con_alimento_confirma_como_siempre():
    mem = Memoria()
    mem.aprender(Verbo.COMER, "caja", {"alimentacion": 0.28}, None, None, True, 1, juicio=CON_EFECTO)
    assert _nutritivo(mem, "caja").confirmaciones == 1 and _nutritivo(mem, "caja").refutaciones == 0


def test_cuanto_sube_y_baja_no_cambia():
    """El paso no es R2: refutar y confirmar son los de siempre."""
    a, b = Memoria(), Memoria()
    a.aprender(Verbo.COMER, "caja", {}, None, None, True, 1)                         # la refutación de siempre
    b.aprender(Verbo.COMER, "caja", {}, None, None, False, 1, juicio=SIN_EFECTO)     # la del juicio
    assert _nutritivo(a, "caja").c_exp == pytest.approx(_nutritivo(b, "caja").c_exp)


# --- las trampas (a), (b) y (c) ----------------------------------------------------------------------------------------

def test_trampa_a_la_presa_que_resiste():
    """(a) Efecto diferido sin percepción: los golpes intermedios a una presa (rasgo «agente») no refutan; el que la
    abate y alimenta confirma."""
    mem = Memoria()
    for t in (1, 2):
        mem.aprender(Verbo.COMER, "vaca", {}, None, None, False, t, juicio=SIN_EFECTO, sin_evidencia="agente")
    mem.aprender(Verbo.COMER, "vaca", {"alimentacion": 66.7}, None, None, True, 3, juicio=CON_EFECTO)
    p = _nutritivo(mem, "vaca")
    assert p.confirmaciones == 1 and p.refutaciones == 0


def test_trampa_b_el_estado_que_se_percibe_como_otra_clase():
    """(b) Comer una planta sin madurar (clase «planta», distinta de «planta_madura», B12) refuta «planta», no la madura."""
    mem = Memoria()
    mem.aprender(Verbo.COMER, "planta", {}, None, None, False, 1, juicio=SIN_EFECTO)
    assert _nutritivo(mem, "planta").refutaciones == 1
    assert _nutritivo(mem, "planta_madura") is None


def test_trampa_b_el_aviso_del_comedero_refuta():
    """(b) del laboratorio: durante el aviso el comedero se ve como caja y ``toggle`` no hace nada, un estado que no se
    percibe. El juicio es SIN EFECTO y refuta «caja NUTRITIVO» (artefacto conocido; se cuenta en la medida)."""
    m = _giro()
    it = _intencion(Verbo.COMER, "caja_2_0", "caja")
    j = m.juicio(it, ["toggle"], _efecto({"alimentacion": -0.04}, delante_antes=CAJA, delante_despues=CAJA))
    assert j == SIN_EFECTO
    # respuesta en la ventana de B: se retira (caja → pared) sin alimentar: CON EFECTO, y NUTRITIVO se refuta igual
    j_b = m.juicio(it, ["toggle"], _efecto({"alimentacion": -0.04}, delante_antes=CAJA, delante_despues=PARED))
    assert j_b == CON_EFECTO
    mem = Memoria()
    mem.aprender(Verbo.COMER, "caja", {"alimentacion": -0.04}, None, None, False, 1, juicio=j)
    mem.aprender(Verbo.COMER, "caja", {"alimentacion": -0.04}, None, None, False, 2, juicio=j_b)
    assert _nutritivo(mem, "caja").refutaciones == 2


def _ctx(interocepcion: Dict[str, float], cosas: Dict[str, Dict[str, float]], necesidades: Any = None) -> Contexto:
    piezas = {"Interocepcion": {k: Pieza(id=k, tipo="Interocepcion", carga={"valor": v}) for k, v in interocepcion.items()},
              "Exterocepcion": {i: Pieza(id=i, tipo="Exterocepcion", carga={"clase": i.split("_")[0], "rasgos": r, "datos": {}})
                                for i, r in cosas.items()}}
    perfil = Perfil() if necesidades is None else Perfil(necesidades=necesidades)
    return SimpleNamespace(onda=SimpleNamespace(ev=lambda canal: piezas.get(canal, {})), perfil=perfil)  # type: ignore[return-value]


def test_trampa_c_saciado_y_agente():
    """(c) Estado del cuerpo: con una constante de una necesidad nutritiva a 100, el efecto que predice NUTRITIVO no se
    puede observar. Y la presa (rasgo en bruto «agente» ≥ 0,5)."""
    dos = (Necesidad("hambre", ("comida",), 95.0, "nutritivo"), Necesidad("sed", ("agua",), 95.0, "nutritivo"),
           Necesidad("cansancio", ("energia",), 60.0))
    assert sin_evidencia_nutritiva(_ctx({"comida": 40.0, "agua": 100.0}, {}, dos), "agua_1_1") == "saciado"
    assert sin_evidencia_nutritiva(_ctx({"comida": 40.0, "agua": 90.0, "energia": 100.0}, {}, dos), "agua_1_1") is None
    cosas = {"vaca_1": {"agente": 1.0}, "planta_2": {"agente": 0.0}}
    assert sin_evidencia_nutritiva(_ctx({"comida": 40.0, "agua": 90.0}, cosas, dos), "vaca_1") == "agente"
    assert sin_evidencia_nutritiva(_ctx({"comida": 40.0, "agua": 90.0}, cosas, dos), "planta_2") is None
    assert sin_evidencia_nutritiva(_ctx({"alimentacion": 100.0}, {}), "caja_2_0") == "saciado"   # NECESIDADES_BASE


# --- el Actuador de punta a punta -------------------------------------------------------------------------------------

def _actuar(verbo: Verbo, efecto: Efecto, primitivas: List[str], interocepcion: Dict[str, float],
            rasgos: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
    onda = Onda(10, 10, 100.0)
    for k, v in interocepcion.items():
        onda.percibir("Interocepcion", Pieza(id=k, tipo="Interocepcion", carga={"valor": v}))
    onda.percibir("Exterocepcion", Pieza(id="caja_2_0", tipo="Exterocepcion",
                                          carga={"clase": "caja", "rasgos": dict(rasgos or {}), "datos": {"pos": (2, 0)}}))
    ctx = Contexto(onda, Soma(), Memoria(), Arquetipo(), Azar(1), Perfil(), set(Verbo), None, True)
    ctx.extra["decision"] = _intencion(verbo, "caja_2_0", "caja")
    motor = _giro()
    motor.primitivas = lambda *a, **k: list(primitivas)   # type: ignore[method-assign]
    Actuador(verbo, lambda *a: Efecto(), motor, ejecutar_primitivas=lambda p: efecto, disponibles=list(GIRO.values())).reactiva(ctx)
    return dict(onda.reactiva.ef["Accion"]["Accion"].carga)


def test_actuador_lleva_el_juicio_a_la_accion():
    c = _actuar(Verbo.COMER, _efecto({"alimentacion": -0.04}, delante_antes=CAJA, delante_despues=CAJA), ["toggle"],
                {"alimentacion": 60.0})
    assert c["juicio"] == SIN_EFECTO and "sin_evidencia" not in c and c["exito"] is False
    c = _actuar(Verbo.COMER, _efecto({"alimentacion": -0.04}, delante_antes=CAJA, delante_despues=CAJA), ["toggle"],
                {"alimentacion": 100.0})
    assert c["sin_evidencia"] == "saciado"
    c = _actuar(Verbo.COMER, _efecto({"alimentacion": -0.04}, delante_antes=CAJA, delante_despues=CAJA), ["toggle"],
                {"alimentacion": 60.0}, {"agente": 1.0})
    assert c["sin_evidencia"] == "agente"
    c = _actuar(Verbo.COMER, _efecto({"alimentacion": 0.28}, delante_antes=CAJA, delante_despues=PARED), ["toggle"],
                {"alimentacion": 100.0})
    assert c["juicio"] == CON_EFECTO and c["exito"] is True and "sin_evidencia" not in c   # confirmar no se bloquea
    c = _actuar(Verbo.USAR, _efecto(delante_antes=CAJA, delante_despues=CAJA), ["toggle"], {"alimentacion": 60.0})
    assert c["juicio"] == SIN_EFECTO and c["exito"] is True     # ``exito`` no cambia (MapaLocal: «la acción salió»)


# --- los mundos: medidas en bruto ---------------------------------------------------------------------------------------

def test_minigrid_cosa_en_bruto():
    pytest.importorskip("minigrid")
    from minigrid.core.world_object import Door, Key
    from ida.mundos.minigrid.adaptador import cosa_en_bruto
    puerta = Door("yellow", is_open=False, is_locked=True)
    antes = cosa_en_bruto(puerta)
    puerta.is_locked, puerta.is_open = False, True
    assert antes == {"clase": "puerta_con_llave", "color": "yellow", "estado": "con_llave"}
    assert cosa_en_bruto(puerta) == {"clase": "puerta", "color": "yellow", "estado": "abierta"} != antes
    assert cosa_en_bruto(Key("red")) == {"clase": "llave", "color": "red", "estado": None}
    assert cosa_en_bruto(None) is None


def test_minigrid_usar_la_llave_no_tiene_efecto_y_abrir_la_puerta_si():
    """B16 en un mundo real: USAR (toggle) sobre la llave no cambia nada; sobre la puerta cerrada, la abre."""
    pytest.importorskip("minigrid")
    from minigrid.core.world_object import Door, Key
    from ida.mundos.minigrid.adaptador import MundoMiniGrid
    m = MundoMiniGrid(entorno="MiniGrid-Empty-5x5-v0")
    m.reiniciar(1)
    base = m._base
    motor = _giro()
    base.grid.set(*base.front_pos, Key("red"))
    ef = m.ejecutar_primitivas(["toggle"])
    assert ef.medidas["ejecutadas"] == 1
    assert motor.juicio(_intencion(Verbo.USAR, "llave", "llave"), ["toggle"], ef) == SIN_EFECTO
    base.grid.set(*base.front_pos, Door("yellow", is_open=False))
    ef = m.ejecutar_primitivas(["toggle"])
    assert motor.juicio(_intencion(Verbo.USAR, "puerta", "puerta"), ["toggle"], ef) == CON_EFECTO


def test_crafter_la_vaca_pide_tres_golpes_y_la_medida_no_asigna_ids():
    """(a) en Crafter: sin espada, la vaca (3 de vida) pide 3 golpes y los dos primeros no cambian nada observable; el
    tercero alimenta. ``_cosa_delante`` no asigna ids (no cambia la percepción)."""
    pytest.importorskip("crafter")
    from crafter import objects
    from ida.mundos.crafter.adaptador import MundoCrafter
    m = MundoCrafter()
    m.reiniciar(1)
    w, p = m.env._world, m.jugador
    delante = (int(p.pos[0] + p.facing[0]), int(p.pos[1] + p.facing[1]))
    if w[delante][1] is not None:
        w.remove(w[delante][1])
    w[delante] = "grass"
    vaca = objects.Cow(w, delante)
    w.add(vaca)
    vaca.random = SimpleNamespace(uniform=lambda *a, **k: 0.9)   # no se mueve (Cow.update: se mueve si < 0,5)
    n_ids = len(m._ids)
    assert m._cosa_delante() == {"clase": "vaca", "id": None} and len(m._ids) == n_ids
    obs = m.observar()
    vid = next(e.id for e in obs.entidades if e.clase == "vaca" and (e.datos or {}).get("pos") is not None
               and e.rasgos.get("proximidad", 0.0) >= 1.0)
    p.inventory["food"] = 3
    motor = MotorCuadricula()
    it = _intencion(Verbo.COMER, vid, "vaca")
    juicios = []
    for _ in range(3):
        ef = m.ejecutar_primitivas(["do"])
        ef.exito = motor.juzgar(it, ["do"], ef)
        juicios.append((motor.juicio(it, ["do"], ef), ef.exito))
    assert juicios == [(SIN_EFECTO, False), (SIN_EFECTO, False), (CON_EFECTO, True)]
    assert any(e.rasgos.get("agente", 0.0) >= 0.5 for e in obs.entidades if e.id == vid)


def test_estado_saber_no_cambia_con_el_juicio_por_defecto():
    """El juicio por defecto no cambia el estado de lo que se sabe (control de la refactorización)."""
    a, b = Memoria(), Memoria()
    for t in range(6):
        a.aprender(Verbo.COMER, "baya", {"alimentacion": 20.0}, None, None, True, t)
        b.aprender(Verbo.COMER, "baya", {"alimentacion": 20.0}, None, None, True, t, juicio=None, sin_evidencia=None)
    assert a.proposicion("baya", Relacion.NUTRITIVO) == b.proposicion("baya", Relacion.NUTRITIVO)
    assert a.proposicion("baya", Relacion.NUTRITIVO).estado(50) == EstadoSaber.DEMOSTRADA
