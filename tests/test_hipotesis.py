"""D25 (encargo 90): S3 prueba cadenas de actos en el núcleo actual (``Hipotesis``) y ``ValorActos`` aprende de las estrategias.

Las clases son inventadas: nada de lo probado depende del nombre de una clase de un mundo."""

import dataclasses
from typing import Any, Dict, Iterable, List, Optional, Tuple

import pytest

from ida.core.actuar.tribunal import Tribunal
from ida.core.latido import Organismo
from ida.core.memoria.valor_actos import SECCION, SECCION_VECES, PesosActos, ValorActos, acto_equivalente
from ida.mundos.pradera import MundoPradera
from ida.nucleo.arquitectura import Contexto
from ida.nucleo.azar import Azar
from ida.nucleo.estrategia import Catalogo, ConPropuestas, nueva
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.nucleo.mundo import Necesidad, Perfil
from ida.nucleo.onda import AutorCore, Onda
from ida.nucleo.pieza import Pieza
from ida.nucleo.soma import Soma
from ida.nucleo.vocabulario import Verbo
from ida.s3 import crear_s3
from ida.s3.actuar.hipotesis import Hipotesis
from ida.sistemas import crear_sistemas
from ida.sistemas.accion import Accion

NECESIDADES = (Necesidad("hambre", ("comida",), 100.0, "nutritivo"), Necesidad("cansancio", ("energia",), 100.0))
VERBOS = {Verbo.MOVER, Verbo.ESPERAR, Verbo.COMER, Verbo.DORMIR, Verbo.COGER}
MANUAL = {"hechos": [{"tipo": "proposicion", "sujeto": "comestible", "relacion": "NUTRITIVO", "veredicto": "afirma", "necesidad": "hambre"}]}


def _acto(clave: str, verbo: Verbo, objetivo: str = "", clase: str = "") -> Dict[str, Any]:
    return {"clave": clave, "verbo": verbo, "objetivo": objetivo, "clase": clase, "datos": {}, "hacia": None}


ACTOS = [_acto("recorrer", Verbo.MOVER, "celda_1_0"), _acto("ir:cosa", Verbo.MOVER, "celda_0_1", "cosa"),
         _acto("alejarse:bicho", Verbo.MOVER, "celda_-1_0", "bicho"), _acto("coger:cosa", Verbo.COGER, "cosa_0_1", "cosa"),
         _acto("esperar", Verbo.ESPERAR), _acto("dormir", Verbo.DORMIR)]


def _hip() -> Hipotesis:
    return next(c for c in crear_s3(Perfil(probar_hipotesis=True)).componentes() if isinstance(c, Hipotesis))


def _memoria(pesos: Optional[Dict[str, float]] = None, metas: Iterable[bool] = ()) -> Memoria:
    mem = Memoria()
    mem.aplicar_manual(MANUAL)
    sec = PesosActos()
    sec.pesos.update(pesos or {})
    mem.registrar_seccion(SECCION, "ValorActos", sec)
    if metas:
        class Metas(PesosActos):
            metas: Dict[int, Any]
        m = Metas()
        m.metas = {i: type("Meta", (), {"conseguida": c})() for i, c in enumerate(metas)}
        mem.registrar_seccion("requisitos", "Requisito", m)
    return mem


def _cand(sistema: str, nombre: str, impulso: str, clase: str = "", verbo: Verbo = Verbo.MOVER, objetivo: str = "celda_5_5",
          prueba: bool = False) -> Pieza:
    origen = {"impulso": impulso, "estrategia": f"{sistema}:{nombre}:{impulso}"} if nombre else {"impulso": impulso}
    if prueba:
        origen["prueba"] = "si"
    return Pieza(f"{sistema}:{nombre}:{objetivo}", "Accion", 0.9, 0.9, carga={"verbo": verbo, "objetivo": objetivo, "clase": clase,
                 "motivo": nombre, "datos": {}, "origen": origen}, sistema=sistema)


EXPLORAR = ("S2", "explorar", "exploracion")


def _latido(hip: Hipotesis, mem: Memoria, *cands: Tuple[Any, ...], latido: int = 1, hambre: float = 0.0, estres: float = 0.0,
            soma: Optional[Soma] = None, perfil: Optional[Perfil] = None, semilla: int = 1,
            plan: Optional[str] = None) -> Tuple[Contexto, Pieza]:
    """Un latido desde que los demás han propuesto: S3 y después el Tribunal. Devuelve el contexto y la decisión."""
    onda = Onda(latido, 100, 1e9)
    soma = soma or Soma()
    soma.estres = estres
    ctx = Contexto(onda, soma, mem, Arquetipo(), Azar(semilla), perfil or Perfil(necesidades=NECESIDADES, probar_hipotesis=True), VERBOS)
    core = AutorCore("Repertorio")
    onda.percibir("Repertorio", Pieza("repertorio", "Repertorio", carga={
        "actos": [dict(a) for a in ACTOS], "rasgos": ["sesgo"], "contexto": [], "firma": [[0, 0], ["sesgo"]]}), autor=core)
    for nombre, deficit in (("comida", hambre), ("energia", 0.0)):
        onda.percibir("Interocepcion", Pieza(nombre, "Interocepcion", carga={"valor": 100.0 * (1.0 - deficit)}))
    for c in cands:
        onda.proponer("Accion", _cand(*c), autor=AutorCore("Accion"))
    if plan is not None:         # la necesidad del plan; "" es un experimento
        onda.registrar("Plan", Pieza("plan", "Plan", carga={"acto": "ir:cosa", "objetivo": "celda_0_1", "necesidad": plan, "valor": 0.5}),
                       autor=AutorCore("Plan"))
    hip.reactiva(ctx)
    tribunal = Tribunal()
    tribunal.sistema = "CORE"
    onda.exento = True
    tribunal.reactiva(ctx)
    return ctx, ctx.extra["decision"]


def _de_s3(d: Pieza) -> bool:
    return bool(d.carga["motivo"] == "hipotesis" and d.carga["sistema"] == "S3" and d.carga["origen"]["acto"])


# --- montaje -----------------------------------------------------------------------------------------------------------
def test_apagado_por_defecto_no_monta_nada() -> None:
    mundo = MundoPradera()
    assert not Perfil().probar_hipotesis and not mundo.perfil.probar_hipotesis
    mundo.reiniciar(1)
    org = Organismo(mundo, crear_sistemas(mundo.perfil), Arquetipo(), Memoria(), Azar(1))
    assert not {"Hipotesis", "ValorActos", "Repertorio"} & {c.__class__.__name__ for c in org.montados()}
    assert not org.memoria.tiene_seccion(SECCION)


def test_encendido_monta_las_tres_piezas_y_s3_propone_la_ultima() -> None:
    mundo = MundoPradera()
    mundo.perfil = dataclasses.replace(mundo.perfil, probar_hipotesis=True)
    mundo.reiniciar(1)
    org = Organismo(mundo, crear_sistemas(mundo.perfil), Arquetipo(), Memoria(), Azar(1))
    assert {"Hipotesis", "ValorActos", "Repertorio"} <= {c.__class__.__name__ for c in org.montados()}
    assert org.sentir.componentes[-1].__class__.__name__ == "Repertorio"
    assert isinstance(org.montados()[-1], Hipotesis)
    assert not org.memoria.tiene_seccion("peligro")      # el peligro sigue siendo cosa de Amenaza


def test_pedirla_sin_montarla_es_un_error() -> None:
    mundo = MundoPradera()
    mundo.perfil = dataclasses.replace(mundo.perfil, probar_hipotesis=True)
    with pytest.raises(ValueError, match="crear_sistemas"):
        Organismo(mundo, crear_sistemas(), Arquetipo(), Memoria(), Azar(1))


# --- 1. aprender de lo que deciden las estrategias ----------------------------------------------------------------------
@pytest.mark.parametrize("cand, acto", [
    (("S1", "alimentarse", "hambre", "cosa"), "ir:cosa"),
    (("S2", "explorar", "exploracion", "suelo"), "recorrer"),
    (("S1", "huir", "seguridad", "suelo"), "alejarse:bicho"),
    (("S1", "quieto_o_huir", "seguridad", "suelo"), "alejarse:bicho"),
    (("S3", "coger_lo_util", "x", "cosa", Verbo.COGER, "otra"), "coger:cosa"),
    (("S3", "coger_lo_util", "x", "", Verbo.COGER, "cosa_0_1"), "coger:cosa"),
    (("S1", "alimentarse", "hambre", "nada", Verbo.COMER, "nada_0_1"), None),
    (("S2", "refugiarse", "cansancio", "", Verbo.DORMIR, ""), "dormir"),
    (("S1", "quieto_o_huir", "seguridad", "", Verbo.ESPERAR, ""), "esperar"),
])
def test_que_acto_describe_lo_que_hizo_una_estrategia(cand: Tuple[Any, ...], acto: Optional[str]) -> None:
    assert acto_equivalente(_cand(*cand), ACTOS) == acto


def test_sin_recorrer_en_el_repertorio_vale_el_mismo_objetivo() -> None:
    actos = [_acto("mover:sala:nuevo", Verbo.MOVER, "sala_2", "sala")]
    assert acto_equivalente(_cand("S2", "explorar", "exploracion", objetivo="sala_2"), actos) == "mover:sala:nuevo"
    assert acto_equivalente(_cand("S2", "explorar", "exploracion", objetivo="sala_3"), actos) is None


@pytest.mark.parametrize("nucleo, cambia", [("actual", False), ("v2", True)])
def test_la_dopamina_no_se_cuenta_dos_veces(nucleo: str, cambia: bool) -> None:
    mem = _memoria()
    ctx, _ = _latido(_hip(), mem, perfil=Perfil(nucleo=nucleo))
    antes = ctx.soma.dopamina
    sec: Any = mem.seccion(SECCION)
    assert ValorActos()._td(ctx, sec, "recorrer", ["sesgo"], 1.0, 0.0) == pytest.approx(1.0)
    assert sec.q("recorrer", ["sesgo"]) > 0.0 and (ctx.soma.dopamina != antes) is cambia


def test_lo_ofrecido_se_marca_al_actuar_y_dormido_no() -> None:
    va = ValorActos()
    mem = _memoria()
    ctx, _ = _latido(_hip(), mem)
    va.marcar_elegibilidad(ctx)
    sec: Any = mem.seccion(SECCION)
    assert [a["clave"] for a in sec.ofrecidos] == [a["clave"] for a in ACTOS]
    ctx.soma.dormido = True
    va.marcar_elegibilidad(ctx)
    assert sec.ofrecidos == [] and va._hecho(ctx, sec, _cand("S1", "huir", "seguridad")) is None


# --- 2. cuándo decide S3 --------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("cands, decide", [
    ((), True),
    ((EXPLORAR,), True),
    ((("S3", "estudiar", "saber"), ("S1", "seguir_en_movimiento", "hambre")), True),
    ((("S2", "buscar_frontera", "hambre"),), False),
    ((EXPLORAR, ("S1", "alimentarse", "hambre", "cosa")), False),
    ((("S1", "", "seguridad"),), False),                      # sin estrategia: un reflejo o el Core
])
def test_decide_solo_sin_nada_sabido(cands: Tuple[Any, ...], decide: bool) -> None:
    ctx, d = _latido(_hip(), _memoria(), *cands)
    assert _de_s3(d) is decide and ("hipotesis" in ctx.onda.notas) is decide


def test_ni_dormido_ni_agotado() -> None:
    _, d = _latido(_hip(), _memoria(), soma=Soma(energia=5.0))
    assert not _de_s3(d)
    _, d = _latido(_hip(), _memoria(), soma=Soma(dormido=True))
    assert not _de_s3(d)


@pytest.mark.parametrize("estres", [0.0, 0.5, 1.0])
def test_manda_inhibiendo_y_sin_tocar_el_tribunal(estres: float) -> None:
    ctx, d = _latido(_hip(), _memoria(), EXPLORAR, estres=estres)
    otro = next(c for c in ctx.onda.acc("Accion").values() if c.sistema == "S2")
    assert _de_s3(d) and (otro.arousal, otro.confianza) == (0.0, 0.0)


def test_elige_lo_que_mas_vale_segun_los_tres_valoradores() -> None:
    mem = _memoria({"coger:cosa|sesgo": 1.0})
    assert [type(v).__name__ for v in _hip().valoradores] == ["ValorPresente", "ValorLlevado", "ValorPlan"]
    assert all(_latido(_hip(), mem, semilla=s)[1].carga["origen"]["acto"] == "coger:cosa" for s in range(20))
    sec: Any = mem.seccion(SECCION)
    sec.pesos.clear()
    sec.cansancio["recorrer"] = 10.0                          # el cansancio de lo inútil cuenta (ValorLlevado)
    elegidos = {_latido(_hip(), mem, semilla=s)[1].carga["origen"]["acto"] for s in range(60)}
    assert "recorrer" not in elegidos and len(elegidos) >= 4


# --- 2 bis. la voz del plan (D29, encargo 106) ----------------------------------------------------------------------------
def _prueba(sistema: str, nombre: str, impulso: str, clase: str = "cosa", verbo: Verbo = Verbo.COMER) -> Tuple[Any, ...]:
    return sistema, nombre, impulso, clase, verbo, "cosa_0_1", True


PRUEBA_S1 = _prueba("S1", "alimentarse", "hambre")
PRUEBA_S3 = _prueba("S3", "perseguir_metas", "saber", verbo=Verbo.COGER)


@pytest.mark.parametrize("cands, plan, decide", [
    ((PRUEBA_S1,), "hambre", True),
    ((PRUEBA_S3,), "hambre", True),
    ((PRUEBA_S1, PRUEBA_S3, EXPLORAR), "hambre", True),
    ((PRUEBA_S1,), "", False),                                               # un experimento no habla por encima
    ((PRUEBA_S1,), None, False),
    ((PRUEBA_S3,), None, False),
    ((("S3", "perseguir_metas", "saber", "cosa", Verbo.COGER),), "hambre", False),     # sin la marca: persigue una meta
    ((("S1", "alimentarse", "hambre", "suelo"),), "hambre", False),          # va hacia comida: la clase es la del suelo
    ((_prueba("S1", "alimentarse", "hambre", "comestible"),), "hambre", False),        # ya sabe que alimenta
    ((_prueba("S1", "huir", "seguridad"),), "hambre", False),
    ((PRUEBA_S1, ("S1", "huir", "seguridad")), "hambre", False),
    ((PRUEBA_S1, ("S1", "", "x")), "hambre", False),                         # un reflejo
    ((PRUEBA_S1, ("S2", "refugiarse", "cansancio", "", Verbo.DORMIR, "")), "hambre", False),
    ((PRUEBA_S3, ("S2", "buscar_frontera", "hambre")), "hambre", False),
])
def test_un_plan_solo_habla_por_encima_de_lo_que_esta_probando(cands: Tuple[Any, ...], plan: Optional[str], decide: bool) -> None:
    hip = _hip()
    ctx, d = _latido(hip, _memoria(), *cands, hambre=0.6, plan=plan)
    assert _de_s3(d) is decide
    if decide:                       # decide como siempre: por el valor, e inhibiendo a los demás
        assert all(c.arousal == 0.0 for c in ctx.onda.acc("Accion").values() if c.sistema != "S3" or c.carga["motivo"] != "hipotesis")


def test_con_plan_y_sueno_ineludible_o_metas_pendientes_calla_igual_que_antes() -> None:
    assert not _de_s3(_latido(_hip(), _memoria(), PRUEBA_S1, hambre=0.6, plan="hambre", soma=Soma(descanso=4.0))[1])
    assert not _de_s3(_latido(_hip(), _memoria(metas=(False,)), PRUEBA_S1, hambre=0.6, plan="hambre")[1])
    assert not _de_s3(_latido(_hip(), _memoria(metas=(False,)), PRUEBA_S3, hambre=0.6, plan="hambre")[1])


@pytest.mark.parametrize("proactiva", [False, True])
def test_la_marca_va_en_el_origen_y_solo_con_la_proactiva(proactiva: bool) -> None:
    class Prueba(ConPropuestas):
        nombre = "tantea"

        def decidir(self, ctx: Any, estrategia: Optional[Pieza]) -> None:
            self.proponer(ctx, Verbo.COGER, "a_0_1", 0.3, 0.5, "x", prueba=True, n=1)
            self.proponer(ctx, Verbo.COMER, "a_0_1", 0.3, 0.5, "x")

    tantea = Prueba()
    accion = Accion(Catalogo([tantea]))
    accion.sistema = "S3"
    ctx, _ = _latido(_hip(), _memoria(), perfil=Perfil(probar_hipotesis=True, proactiva_s3=proactiva))
    ctx.onda.estrategias["S3:tantea:saber"] = nueva("S3", tantea, "saber", 0.5, 0.0, 1)
    accion.reactiva(ctx)
    marcas = {c.carga["verbo"]: c.carga["origen"].get("prueba") for c in ctx.onda.acc("Accion").values() if c.carga["motivo"] == "x"}
    assert marcas == {Verbo.COGER: "si" if proactiva else None, Verbo.COMER: None}


# --- 3. metas -------------------------------------------------------------------------------------------------------------
def test_con_metas_pendientes_solo_si_nadie_propone_y_sin_retener() -> None:
    hip, mem = _hip(), _memoria({"ir:cosa|sesgo": 0.5}, metas=(True, False))
    assert not _de_s3(_latido(hip, mem, EXPLORAR)[1])
    assert _de_s3(_latido(hip, mem, latido=2)[1]) and hip.activa_desde is None
    hechas = _memoria({"ir:cosa|sesgo": 0.5}, metas=(True, True))
    assert _de_s3(_latido(hip, hechas, EXPLORAR, latido=3)[1]) and hip.activa_desde == 3


# --- 4. no soltar ---------------------------------------------------------------------------------------------------------
def _con_cadena() -> Tuple[Hipotesis, Memoria]:
    hip, mem = _hip(), _memoria({"ir:cosa|sesgo": 0.5})
    assert _de_s3(_latido(hip, mem)[1]) and hip.activa_desde == 1
    return hip, mem


@pytest.mark.parametrize("cand, hambre, corta", [
    (("S2", "buscar_frontera", "hambre"), 0.34, False),
    (("S2", "buscar_frontera", "hambre"), 0.36, True),
    (("S3", "perseguir_metas", "saber"), 0.9, False),
    (("S1", "huir", "seguridad"), 0.0, True),
    (("S1", "", "x"), 0.0, True),
    (("S1", "alimentarse", "hambre", "comestible"), 0.1, True),    # lo cree nutritivo
    (("S1", "alimentarse", "hambre", "cosa"), 0.9, False),         # probar lo desconocido no interrumpe
])
def test_que_corta_una_cadena(cand: Tuple[Any, ...], hambre: float, corta: bool) -> None:
    hip, mem = _con_cadena()
    _, d = _latido(hip, mem, cand, latido=2, hambre=hambre)
    assert _de_s3(d) is not corta and (hip.activa_desde is None) is corta


def test_el_sueno_ineludible_la_corta() -> None:
    hip, mem = _con_cadena()
    _latido(hip, mem, latido=2, soma=Soma(descanso=4.0))
    assert hip.activa_desde is None


def test_sin_valor_aprendido_no_hay_cadena() -> None:
    hip, mem = _hip(), _memoria({"ir:cosa|sesgo": -0.5})
    sec: Any = mem.seccion(SECCION)
    sec.pesos.update({f"{a['clave']}|sesgo": -0.1 for a in ACTOS})
    assert _de_s3(_latido(hip, mem)[1]) and hip.activa_desde is None
    assert not _de_s3(_latido(hip, mem, ("S2", "buscar_frontera", "hambre"), latido=2)[1])


def test_se_agota_sin_progreso_con_las_constantes_de_las_estrategias() -> None:
    hip, mem = _con_cadena()
    otro = ("S2", "buscar_frontera", "hambre")
    activos: List[int] = [n for n in range(2, 80) if _de_s3(_latido(hip, mem, otro, latido=n)[1])]
    p = Perfil()
    assert activos == list(range(2, 1 + p.gracia_estrategia + 19))       # 20 subidas de 0,05 tras la gracia: a la 20.ª cede
    fin = activos[-1] + 1
    assert hip.enfria_hasta == fin + p.enfriamiento_estrategia
    hip2, _ = _con_cadena()
    sec: Any = mem.seccion(SECCION)
    for n in range(2, 80):                                               # mientras sube el mejor valor, no se agota
        sec.pesos["ir:cosa|sesgo"] += 0.01
        assert _de_s3(_latido(hip2, mem, otro, latido=n)[1])


def test_agotada_no_vuelve_hasta_enfriarse() -> None:
    hip, mem = _con_cadena()
    hip._soltar()
    hip.enfria_hasta = 12
    _latido(hip, mem, latido=11)
    assert hip.activa_desde is None
    _latido(hip, mem, latido=12)
    assert hip.activa_desde == 12


# --- entero ---------------------------------------------------------------------------------------------------------------
def _vivir(legado: Optional[Dict[str, Any]] = None) -> Tuple[int, Dict[str, Any], int, int]:
    mundo = MundoPradera(longitud=300)
    mundo.perfil = dataclasses.replace(mundo.perfil, probar_hipotesis=True, formas_de_buscar=True)
    mundo.reiniciar(31)
    mem = Memoria()
    if legado:
        mem.heredar(legado)
    org = Organismo(mundo, crear_sistemas(mundo.perfil), Arquetipo(), mem, Azar(31))
    org.ops_por_ms = 40.0
    de_s3: List[bool] = []
    org.vivir(900, lambda _o, onda: de_s3.append("hipotesis" in onda.notas))
    return mundo.t, mem.legado(org.ciclo), org.contadores["guillotinas"], sum(de_s3)


def test_una_vida_aprende_hereda_y_es_reproducible() -> None:
    a = _vivir()
    assert a == _vivir()
    pasos, legado, cortados, de_s3 = a
    assert pasos > 0 and cortados == 0 and de_s3 > 0 and legado[SECCION] and legado[SECCION_VECES]
    hijo = Memoria()
    hijo.heredar(legado)
    sec = PesosActos(familiaridad=True)
    hijo.registrar_seccion(SECCION, "ValorActos", sec)
    assert sec.pesos == legado[SECCION]
