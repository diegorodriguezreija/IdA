"""D29 (encargo 103): S3 aprende qué provoca cada acto, encadena hacia atrás desde lo que necesita y, sin plan, prueba lo que
no sabe (``Prevision``). Una prueba por regla de conducta.

Las clases de las pruebas de unidad son inventadas: nada de lo probado depende del nombre de una clase de un mundo."""

import copy
import dataclasses
import json
import os
import subprocess
import sys
from collections import Counter
from types import SimpleNamespace
from typing import Any, Collection, Dict, Iterable, List, Optional, Tuple

import pytest

from herramientas.dos_cajas import MundoDosCajas
from ida.core.latido import Organismo
from ida.core.memoria.valor_actos import SECCION as SECCION_VALOR
from ida.core.memoria.valor_actos import PesosActos
from ida.cuerpos.cuadricula.terreno import TerrenoCuadricula
from ida.mundos.pradera import MundoPradera
from ida.nucleo.arquitectura import Contexto
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.nucleo.memoria.secciones import Seccion
from ida.nucleo.memoria.susto import SECCION as SECCION_SUSTO
from ida.nucleo.memoria.susto import Susto
from ida.nucleo.mundo import Cuerpo, Necesidad, Perfil, Terreno
from ida.nucleo.onda import AutorCore, Onda
from ida.nucleo.pieza import Pieza
from ida.nucleo.soma import Soma
from ida.nucleo.vocabulario import Verbo
from ida.s3.actuar.hipotesis import NO_SABEN, Hipotesis, _estrategia
from ida.s3.interpretar.efectos import ALIVIA, APARECE, DESAPARECE, GANA, IGUAL, LLEVO, MANOS_LIBRES, PASO, PIERDE, Efectos
from ida.s3.interpretar.prevision import Antes, Imaginacion, Prevision
from ida.sistemas import crear_sistemas

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Pos = Tuple[int, int]
NADA: frozenset = frozenset()
HAMBRE = (ALIVIA, "hambre")
PERFIL = Perfil(necesidades=(Necesidad("hambre", ("comida",), 100.0, "nutritivo"), Necesidad("sed", ("agua",), 100.0, "nutritivo")),
                probar_hipotesis=True, proactiva_s3=True)


class Sitio(Terreno):
    """Un terreno de juguete: se llega a todo lo que no esté en ``lejos``, en línea recta desde (0, 0)."""

    actos = [("coger", Verbo.COGER), ("usar", Verbo.USAR)]

    def __init__(self, cosas: Optional[Dict[Pos, str]] = None, lejos: Collection[Pos] = (), ver: bool = False,
                 corta: Optional[Tuple[str, Any]] = None, esconden: Collection[Pos] = (), abiertas: Collection[Pos] = (),
                 datos: Optional[Dict[Pos, Dict[str, Any]]] = None, malas: Collection[Pos] = (), aqui: Pos = (0, 0)) -> None:
        self.aqui = aqui
        self.cosas = {p: (c, False) for p, c in (cosas or {}).items()}
        self.lejos, self.ver, self.corta, self.esconden, self.abiertas = lejos, ver, corta, esconden, abiertas
        self._datos, self.malas = datos or {}, malas

    def cerrada(self, p: Any) -> bool:
        return p not in self.abiertas

    def pisable(self, p: Any) -> bool:
        return p in self.abiertas

    def peligrosa(self, p: Any) -> bool:
        return p in self.malas

    def datos(self, p: Any) -> Dict[str, Any]:
        return self._datos.get(p, {})

    def sitio(self, objetivo: str) -> Any:
        partes = objetivo.rsplit("_", 2)
        return (int(partes[1]), int(partes[2])) if len(partes) == 3 else None

    def pasos(self, p: Any) -> Optional[int]:
        return None if p in self.lejos else max(0, abs(p[0] - self.aqui[0]) + abs(p[1] - self.aqui[1]) - 1)

    def hacia(self, p: Any) -> str:
        return f"celda_{p[0]}_{p[1]}"

    def sobre(self, p: Any) -> str:
        return f"{self.cosas[p][0]}_{p[0]}_{p[1]}"

    def queda_por_ver(self) -> bool:
        return self.ver

    def esconde(self, p: Any) -> bool:
        return p in self.esconden

    def estorbo(self, metas: Collection[Any], abribles: Collection[str]) -> Optional[Tuple[str, Any]]:
        return self.corta


def _sabe(*filas: Tuple[Any, ...]) -> Efectos:
    """(acto, lo que se lleva, cerrada, igual, efecto, veces[, intentos])."""
    sec = Efectos()
    for acto, llevo, cerrada, igual, efecto, veces, *intentos in filas:
        for k in range(intentos[0] if intentos else veces):
            sec.anotar(acto, (frozenset(llevo), cerrada, igual), [efecto] if k < veces else [],
                       [efecto[1]] if efecto[0] == ALIVIA else [])
    return sec


def _mente(sec: Efectos, sitio: Terreno, llevo: Iterable[str] = (), mano: Optional[Dict[str, Dict[str, Any]]] = None,
           dano: Optional[Dict[str, float]] = None) -> Imaginacion:
    return Imaginacion(sec, sitio, frozenset(llevo), mano or {}, dano or {})


COMER_FRUTO = (("comer", "fruto"), (), True, None, HAMBRE, 5)
COGER_PINZA = (("coger", "pinza"), (), True, None, (GANA, "pinza"), 5)
ABRIR_LOSA = (("usar", "losa"), ("pinza",), True, None, PASO, 5)
SIN_PINZA = (("usar", "losa"), (), True, None, PASO, 0, 5)
SOLTAR = (("soltar", ""), ("vara",), False, None, MANOS_LIBRES, 5)


# --- montaje -----------------------------------------------------------------------------------------------------------
def _organismo(mundo: Any, semilla: int = 1, legado: Optional[Dict[str, Any]] = None, **perfil: Any) -> Organismo:
    mundo.perfil = dataclasses.replace(mundo.perfil, **perfil)
    mundo.reiniciar(semilla)
    mem = Memoria(mundo.perfil.memoria)
    if legado:
        mem.heredar(legado)
    org = Organismo(mundo, crear_sistemas(mundo.perfil), Arquetipo(), mem, Azar(semilla))
    org.ops_por_ms = 40.0
    return org


def test_apagada_por_defecto_no_monta_nada() -> None:
    assert not Perfil().proactiva_s3 and not MundoPradera().perfil.proactiva_s3
    org = _organismo(MundoPradera(), probar_hipotesis=True)
    assert "Prevision" not in {c.__class__.__name__ for c in org.montados()} and not org.memoria.tiene_seccion("efectos")


def test_encendida_planea_antes_de_que_hipotesis_decida() -> None:
    nombres = [c.__class__.__name__ for c in _organismo(MundoPradera(), probar_hipotesis=True, proactiva_s3=True).montados()]
    assert nombres.index("Prevision") < nombres.index("ValorPlan" if "ValorPlan" in nombres else "Hipotesis")


@pytest.mark.parametrize("perfil, aviso", [({}, "probar_hipotesis"), ({"nucleo": "v2"}, "probar_hipotesis")])
def test_sin_hipotesis_es_un_error(perfil: Dict[str, Any], aviso: str) -> None:
    with pytest.raises(ValueError, match=aviso):
        _organismo(MundoPradera(), proactiva_s3=True, **perfil)


def test_pedirla_sin_montarla_es_un_error() -> None:
    mundo = MundoPradera()
    sistemas = crear_sistemas(dataclasses.replace(mundo.perfil, probar_hipotesis=True))
    mundo.perfil = dataclasses.replace(mundo.perfil, probar_hipotesis=True, proactiva_s3=True)
    with pytest.raises(ValueError, match="crear_sistemas"):
        Organismo(mundo, sistemas, Arquetipo(), Memoria(), Azar(1))


# --- 1. qué cuenta como efecto -------------------------------------------------------------------------------------------
@pytest.mark.parametrize("llevaba, lleva, antes, ahora, efectos", [
    ((), ("pinza",), Sitio({(1, 0): "pinza"}), Sitio(), [(GANA, "pinza")]),
    (("vara",), (), Sitio(), Sitio(), [(PIERDE, "vara"), MANOS_LIBRES]),
    ((), (), Sitio({(1, 0): "losa"}), Sitio({(1, 0): "losa"}, abiertas=[(1, 0)]), [PASO]),
    ((), (), Sitio({(1, 0): "cofre"}), Sitio({(1, 0): "fruto"}), [(APARECE, "fruto")]),
    ((), (), Sitio({(1, 0): "fruto"}), Sitio(), [DESAPARECE]),
    ((), (), Sitio({(1, 0): "marca"}, abiertas=[(1, 0)]), Sitio(aqui=(1, 0), abiertas=[(1, 0)]), []),   # la está pisando
    ((), (), Sitio({(1, 0): "losa"}), Sitio({(1, 0): "losa"}), []),
])
def test_los_efectos_que_se_ven(llevaba: Tuple[str, ...], lleva: Tuple[str, ...], antes: Sitio, ahora: Sitio, efectos: List[Any]) -> None:
    a = Antes(frozenset(llevaba), antes, {}, {})
    assert Prevision()._cambios(a, ahora, frozenset(lleva), (1, 0), antes.cerrada((1, 0))) == efectos


def test_sin_deficit_previo_el_intento_no_cuenta_para_esa_necesidad() -> None:
    sec = _sabe(COMER_FRUTO)
    for _ in range(20):
        sec.anotar(("comer", "fruto"), (NADA, True, None), [], [])
    sabe = sec.sabe(("comer", "fruto"), HAMBRE)
    assert sabe is not None and sabe[0] > 0.9 and sabe[1] == ()


# --- 2. condiciones -------------------------------------------------------------------------------------------------------
def test_hasta_un_diez_por_ciento_de_fallos_no_pide_condicion() -> None:
    con = _sabe((("usar", "losa"), ("pinza",), True, None, PASO, 9), (("usar", "losa"), (), True, None, PASO, 0, 1))
    assert con.sabe(("usar", "losa"), PASO) == (pytest.approx(9.5 / 11), ())


def test_con_mas_fallos_busca_que_tienen_en_comun_los_exitos() -> None:
    sec = _sabe(ABRIR_LOSA, SIN_PINZA)
    assert sec.sabe(("usar", "losa"), PASO) == (pytest.approx(5.5 / 6), (LLEVO + "pinza",))


def test_los_mismos_datos_solo_si_lo_demas_no_basta() -> None:
    sec = _sabe((("usar", "losa"), ("pinza",), True, True, PASO, 5), (("usar", "losa"), ("pinza",), True, False, PASO, 0, 5),
                (("usar", "losa"), (), True, None, PASO, 0, 5))
    sabe = sec.sabe(("usar", "losa"), PASO)
    assert sabe is not None and sabe[1] == (LLEVO + "pinza", IGUAL)


def test_como_mucho_tres_condiciones() -> None:
    sec = Efectos()
    todo = ["a", "b", "c", "d"]
    for falta in [None, *todo]:
        for _ in range(6):
            sec.anotar(("usar", "losa"), (frozenset(x for x in todo if x != falta), True, None), [PASO] if falta is None else [], [])
    sabe = sec.sabe(("usar", "losa"), PASO)
    assert sabe is not None and len(sabe[1]) == 3


def test_lo_que_nunca_ha_pasado_no_se_sabe() -> None:
    assert _sabe(ABRIR_LOSA).sabe(("usar", "losa"), DESAPARECE) is None


# --- 3. herencia ----------------------------------------------------------------------------------------------------------
def test_lo_heredado_pesa_tres_y_conserva_la_proporcion() -> None:
    sec = _sabe((("comer", "fruto"), (), True, None, HAMBRE, 50, 100), (("usar", "losa"), ("pinza",), True, False, PASO, 2))
    hija = Efectos()
    hija.heredar(json.loads(json.dumps(sec.legado(0))))
    (c,), (d,) = hija.actos[("comer", "fruto")].values(), hija.actos[("usar", "losa")].values()
    assert (c.intentos, c.efectos[HAMBRE], c.ocasiones["hambre"]) == (pytest.approx(3.0), pytest.approx(1.5), pytest.approx(3.0))
    assert d.intentos == 2 and list(hija.actos[("usar", "losa")]) == [(frozenset({"pinza"}), True, False)]


def test_un_efecto_heredado_falso_se_corrige_con_pruebas_propias() -> None:
    hija = Efectos()
    hija.heredar(_sabe((("usar", "cofre"), (), True, None, HAMBRE, 200)).legado(0))
    antes = hija.sabe(("usar", "cofre"), HAMBRE)
    for _ in range(6):
        hija.anotar(("usar", "cofre"), (NADA, True, None), [], ["hambre"])
    despues = hija.sabe(("usar", "cofre"), HAMBRE)
    assert antes is not None and despues is not None and antes[0] > 0.8 and despues[0] < 0.4


# --- 4. el plan -------------------------------------------------------------------------------------------------------------
def test_encadena_hacia_atras() -> None:
    sitio = Sitio({(5, 0): "fruto", (3, 0): "losa", (0, 2): "pinza"}, lejos=[(5, 0)], corta=("cosa", (3, 0)))
    j = _mente(_sabe(COMER_FRUTO, COGER_PINZA, ABRIR_LOSA, SIN_PINZA), sitio).lograr(HAMBRE, 4)
    assert j is not None and j.acto == ("ir", "pinza") and j.cadena == ("coger:pinza", "usar:losa", "comer:fruto")


def test_la_cadena_no_pasa_del_tope_de_sucesos() -> None:
    sitio = Sitio({(5, 0): "fruto", (3, 0): "losa", (0, 2): "pinza"}, lejos=[(5, 0)], corta=("cosa", (3, 0)))
    mente = _mente(_sabe(COMER_FRUTO, COGER_PINZA, ABRIR_LOSA, SIN_PINZA), sitio)
    assert mente.lograr(HAMBRE, 3) is not None and mente.lograr(HAMBRE, 2) is None


def test_el_dano_conocido_baja_la_probabilidad() -> None:
    sec = _sabe(COMER_FRUTO, (("comer", "baya"), (), True, None, HAMBRE, 5))
    sitio = Sitio({(1, 0): "fruto", (3, 0): "baya"})
    cerca, lejos = _mente(sec, sitio).lograr(HAMBRE, 4), _mente(sec, sitio, dano={"fruto": 0.5}).lograr(HAMBRE, 4)
    assert cerca is not None and cerca.acto == ("comer", "fruto") and lejos is not None and lejos.acto == ("ir", "baya")


# --- 5. no la ve, o la ve y no llega ----------------------------------------------------------------------------------------
def test_si_no_la_ve_busca() -> None:
    j = _mente(_sabe(COMER_FRUTO), Sitio(ver=True)).lograr(HAMBRE, 4)
    assert j is not None and j.acto == ("recorrer", "") and j.cadena == ("buscar fruto", "comer:fruto")


def test_antes_de_buscar_mira_si_un_acto_la_hace_aparecer() -> None:
    sec = _sabe(COMER_FRUTO, (("usar", "cofre"), (), True, None, (APARECE, "fruto"), 5))
    j = _mente(sec, Sitio({(1, 0): "cofre"}, ver=True)).lograr(HAMBRE, 4)
    assert j is not None and j.acto == ("usar", "cofre") and j.cadena == ("usar:cofre", "comer:fruto")


def test_si_no_queda_nada_por_ver_abre_lo_que_esconde_un_sitio() -> None:
    sec = _sabe(COMER_FRUTO, (("usar", "losa"), (), True, None, PASO, 5))
    sitio = Sitio({(1, 0): "losa", (0, 1): "losa"}, esconden=[(0, 1)])
    j = _mente(sec, sitio).lograr(HAMBRE, 4)
    assert j is not None and j.acto == ("usar", "losa") and j.sitio == (0, 1)


def test_si_la_ve_y_no_llega_abre_solo_lo_primero_que_corta() -> None:
    sec = _sabe(COMER_FRUTO, (("usar", "losa"), (), True, None, PASO, 5))
    sitio = Sitio({(1, 0): "losa", (4, 0): "losa", (6, 0): "fruto"}, lejos=[(6, 0)], corta=("cosa", (4, 0)))
    j = _mente(sec, sitio).lograr(HAMBRE, 4)
    assert j is not None and j.acto == ("ir", "losa") and j.sitio == (4, 0)


def test_sin_forma_de_llegar_no_hay_plan() -> None:
    assert _mente(_sabe(COMER_FRUTO), Sitio({(6, 0): "fruto"}, lejos=[(6, 0)])).lograr(HAMBRE, 4) is None


# --- 6. liberar las manos, lo último -------------------------------------------------------------------------------------------
def test_suelta_solo_cuando_ya_esta_junto_a_la_cosa() -> None:
    coger = ((("coger", "pinza"), (), True, None, (GANA, "pinza"), 5), (("coger", "pinza"), ("vara",), True, None, (GANA, "pinza"), 0, 5))
    sec = _sabe(*coger, SOLTAR)
    lejos = _mente(sec, Sitio({(4, 0): "pinza"}), ("vara",)).lograr((GANA, "pinza"), 4)
    cerca = _mente(sec, Sitio({(1, 0): "pinza"}), ("vara",)).lograr((GANA, "pinza"), 4)
    assert lejos is not None and lejos.acto == ("ir", "pinza") and cerca is not None and cerca.acto == ("soltar", "")


# --- 7. averiguar ------------------------------------------------------------------------------------------------------------------
def test_prueba_lo_que_no_sabe_y_deja_de_probarlo() -> None:
    sitio = Sitio({(1, 0): "raro"})
    sec = Efectos()
    for veces in range(3):
        j = _mente(sec, sitio).averiguar(["usar"], False)
        assert (j is not None) == (veces < 2)
        sec.anotar(("usar", "raro"), (NADA, True, None), [], [])


def test_no_repite_si_ya_vio_un_efecto() -> None:
    sec = _sabe((("usar", "raro"), (), True, None, PASO, 1))
    assert _mente(sec, Sitio({(1, 0): "raro"})).averiguar(["usar"], False) is None


def test_a_igual_promesa_lo_mas_cercano_y_nunca_lo_peligroso() -> None:
    sitio = Sitio({(1, 0): "malo", (2, 0): "raro", (5, 0): "otro"}, malas=[(1, 0)])
    j = _mente(Efectos(), sitio).averiguar(["usar"], False)
    assert j is not None and j.acto == ("ir", "raro")


def test_con_una_cosa_unica_cuenta_el_riesgo_de_perderla() -> None:
    mente = _mente(_sabe((("usar", "otra"), (), True, None, DESAPARECE, 4)), Sitio())
    assert mente._promesa("usar", NADA, True) < mente._promesa("usar", NADA, False)


def test_los_empates_no_dependen_del_orden_de_los_textos() -> None:
    cosas = {(1, 0): "uno", (0, 1): "dos", (-1, 0): "tres"}
    planes = {repr(_mente(Efectos(), Sitio(dict(orden))).averiguar(["usar", "coger"], False))
              for orden in (list(cosas.items()), list(cosas.items())[::-1])}
    assert len(planes) == 1


# --- 8. un latido de Prevision ------------------------------------------------------------------------------------------------------
class CuerpoDe(Cuerpo):
    def __init__(self, sitio: Optional[Terreno]) -> None:
        self._sitio = sitio

    def terreno(self, ctx: Contexto) -> Optional[Terreno]:
        return self._sitio


OFRECIDOS = ("recorrer", "ir:fruto", "comer:fruto", "ir:raro", "usar:raro", "coger:raro", "esperar")


def _latido(prev: Prevision, sitio: Optional[Terreno], sec: Efectos, hambre: float = 0.6, latido: int = 1, susto: bool = False,
            dormido: bool = False, mem: Optional[Memoria] = None) -> Contexto:
    if mem is None:
        mem = Memoria()
        mem.registrar_seccion(SECCION_VALOR, "ValorActos", PesosActos())
        mem.registrar_seccion("efectos", "Prevision", sec)
        recuerdo = Susto()
        if susto:
            recuerdo.anotar_susto(latido, None)
        mem.registrar_seccion(SECCION_SUSTO, "Supervivencia", recuerdo)
    onda = Onda(latido, 100, 1e9)
    soma = Soma()
    soma.dormido = dormido
    ctx = Contexto(onda, soma, mem, Arquetipo(), Azar(1), PERFIL, {Verbo.MOVER, Verbo.COMER, Verbo.USAR, Verbo.COGER, Verbo.ESPERAR},
                   cuerpo=CuerpoDe(sitio))
    onda.percibir("Repertorio", Pieza("repertorio", "Repertorio", carga={
        "actos": [{"clave": k, "verbo": Verbo.ESPERAR, "objetivo": "", "clase": ""} for k in OFRECIDOS],
        "rasgos": ["sesgo"], "contexto": []}), autor=AutorCore("Repertorio"))
    for nombre, deficit in (("comida", hambre), ("agua", 0.0)):
        onda.percibir("Interocepcion", Pieza(nombre, "Interocepcion", carga={"valor": 100.0 * (1.0 - deficit)}))
    prev.aprender(ctx)
    prev.activa(ctx)
    prev.proactiva(ctx)
    return ctx


def _plan(ctx: Contexto) -> Optional[Dict[str, Any]]:
    p = ctx.onda.ef("Plan").get("plan")
    return None if p is None else p.carga


def test_el_plan_no_cuesta_atencion_y_entra_con_la_amplitud_llena() -> None:
    ctx = _latido(Prevision(), Sitio({(1, 0): "fruto"}), _sabe(COMER_FRUTO))
    plan = _plan(ctx)
    assert plan is not None and (plan["acto"], plan["objetivo"], plan["necesidad"]) == ("comer:fruto", "fruto_1_0", "hambre")
    assert ctx.onda.ev("Plan") == {} and ctx.onda.potencia_consumida == 0.0


@pytest.mark.parametrize("hambre, necesidad", [(0.36, "hambre"), (0.34, "")])
def test_solo_planea_para_lo_que_aprieta(hambre: float, necesidad: str) -> None:
    plan = _plan(_latido(Prevision(), Sitio({(1, 0): "fruto", (2, 0): "raro"}), _sabe(COMER_FRUTO), hambre))
    assert plan is not None and plan["necesidad"] == necesidad


def test_con_un_susto_reciente_no_averigua_pero_si_planea() -> None:
    sitio = Sitio({(1, 0): "fruto", (2, 0): "raro"})
    assert _plan(_latido(Prevision(), sitio, _sabe(COMER_FRUTO), 0.0, susto=True)) is None
    assert _plan(_latido(Prevision(), sitio, _sabe(COMER_FRUTO), 0.6, susto=True)) is not None


@pytest.mark.parametrize("sitio, dormido", [(None, False), (Sitio({(1, 0): "fruto"}), True)])
def test_sin_terreno_o_dormida_no_planea(sitio: Optional[Terreno], dormido: bool) -> None:
    assert _plan(_latido(Prevision(), sitio, _sabe(COMER_FRUTO), dormido=dormido)) is None


def test_repetir_lo_mismo_en_el_mismo_sitio_baja_el_valor() -> None:
    prev, sec, valores = Prevision(), _sabe(COMER_FRUTO), []
    for t in range(1, 6):
        ctx = _latido(prev, Sitio({(1, 0): "fruto"}), sec, latido=t)
        plan = _plan(ctx)
        assert plan is not None
        valores.append(plan["valor"])
        ctx.onda.proponer("Accion", Pieza("s3", "Accion", carga={"origen": {"acto": plan["acto"]}}), autor=AutorCore("Accion"))
        prev.marcar_elegibilidad(ctx)
        prev._antes = None
    assert valores[0] == valores[1] and valores[1] > valores[2] > valores[3] > valores[4]


def test_lo_imaginado_no_toca_efectos_ni_habitos_ni_saber() -> None:
    ctx = _latido(Prevision(), Sitio({(1, 0): "fruto", (2, 0): "raro"}), _sabe(COMER_FRUTO), 0.0)
    antes = copy.deepcopy(ctx.memoria.legado(1))
    prev = Prevision()
    for t in range(2, 30):
        assert _plan(_latido(prev, Sitio({(1, 0): "fruto", (2, 0): "raro"}), Efectos(), 0.6 * (t % 2), latido=t, mem=ctx.memoria)) is not None
    assert ctx.memoria.legado(1) == antes


def test_el_dano_sale_de_lo_que_aprende_amenaza() -> None:
    class Falsa(Seccion):
        def dano_esperado(self, clase: str, peligrosa: Any) -> float:
            return 500.0 if clase == "fruto" else 0.0

    mem = Memoria()
    mem.registrar_seccion(SECCION_VALOR, "ValorActos", PesosActos())
    mem.registrar_seccion("efectos", "Prevision", _sabe(COMER_FRUTO))
    mem.registrar_seccion("peligros", "Amenaza", Falsa())
    prev = Prevision()
    _latido(prev, Sitio({(1, 0): "fruto", (2, 0): "raro"}), Efectos(), mem=mem)
    assert prev._dano == {"fruto": 1.0}


# --- 9. Hipotesis y el plan --------------------------------------------------------------------------------------------------------
def test_el_acto_del_plan_va_a_la_cosa_del_plan() -> None:
    """Dos lugares con la misma clase de acto: el Repertorio sortea uno, el plan dice otro."""
    sec = _sabe(COMER_FRUTO)
    ctx = _latido(Prevision(), Sitio({(1, 0): "fruto"}), sec)
    hip = next(c for s in crear_sistemas(PERFIL) for c in s.componentes() if isinstance(c, Hipotesis))
    hip.reactiva(ctx)
    (acc,) = ctx.onda.acc("Accion").values()
    assert acc.carga["origen"]["acto"] == "comer:fruto" and acc.carga["objetivo"] == "fruto_1_0"


# --- 10. el terreno de la cuadrícula -----------------------------------------------------------------------------------------------
def _rejilla(*filas: str) -> TerrenoCuadricula:
    """«.» suelo, «#» muro, «L» losa (cosa que tapa), «F» fruto, «?» sin ver; el cuerpo en (0, 0)."""
    mapa = {(x, y): {"#": "muro", "L": "losa", "F": "fruto"}.get(c, "suelo") for y, f in enumerate(filas) for x, c in enumerate(f) if c != "?"}
    libres = {p for p, c in mapa.items() if c == "suelo"}
    rep: Any = SimpleNamespace(cosas={p: (c, False) for p, c in mapa.items() if c in ("losa", "fruto")}, motor=None, datos={},
                               malas=set(), mapa=mapa, pisado={(0, 0)}, pasables={"suelo"}, _libres=lambda aqui: libres | {aqui})
    return TerrenoCuadricula(rep, (0, 0))


def test_el_terreno_mide_pasos_y_da_objetivos() -> None:
    t = _rejilla("...F")
    assert (t.pasos((3, 0)), t.hacia((3, 0)), t.sobre((3, 0))) == (2, "celda_1_0", "fruto_3_0")
    assert t.sitio("fruto_3_0") == (3, 0) and t.cerrada((3, 0)) and t.pisable((1, 0))


def test_el_estorbo_es_lo_primero_que_corta_y_solo_si_se_sabe_abrir() -> None:
    t = _rejilla("..L.LF", "######")
    t_muros = _rejilla("#######", "#######")
    assert t.pasos((5, 0)) is None and t.estorbo({(5, 0)}, {"losa"}) == ("cosa", (2, 0))
    assert t.estorbo({(5, 0)}, set()) is not None and t.estorbo({(5, 0)}, set())[0] == "sin ver"   # type: ignore[index]
    assert t_muros.pasos((5, 0)) is None


# --- 11. vidas enteras ------------------------------------------------------------------------------------------------------------------
GUION = """
import json, sys
sys.path[:0] = [{raiz!r}, {tests!r}]
from test_proactiva_s3 import vidas_de_escuela
print(json.dumps(vidas_de_escuela(), sort_keys=True))
"""


def vidas_de_escuela() -> List[Any]:
    """Cinco vidas en la escuela de las dos cajas, con su legado de una a otra (semilla de desarrollo). Abrir la segunda caja
    acaba la vida: de ese acto solo se ve si alivió, no qué apareció."""
    legado: Dict[str, Any] = {}
    salida: List[Any] = []
    for g, tipo in enumerate(("E1", "E1", "E2a", "E2a", "E2a"), 1):
        org = _organismo(MundoDosCajas(tipo, 1), 31 + g, legado, probar_hipotesis=True, proactiva_s3=True)
        actos: List[Any] = []

        def ver(_o: Any, onda: Onda, actos: List[Any] = actos) -> None:
            a = onda.reactiva.ef["Accion"]["Accion"].carga
            actos.append([str(a["verbo"]), a["objetivo"], a.get("motivo")])

        org.vivir(300, ver)
        legado = json.loads(json.dumps(org.memoria.legado(org.ciclo)))
        salida.append([actos, legado.get("efectos")])
    return salida


def test_la_misma_vida_en_dos_procesos() -> None:
    guion = GUION.format(raiz=RAIZ, tests=os.path.join(RAIZ, "tests"))
    vidas = [subprocess.run([sys.executable, "-c", guion], capture_output=True, text=True, check=True, cwd=RAIZ,
                            env={**os.environ, "PYTHONHASHSEED": h}).stdout for h in ("1", "2")]
    assert vidas[0] == vidas[1] and json.loads(vidas[0])


def test_en_la_escuela_aprende_que_sale_de_una_caja_y_que_quita_cada_cosa() -> None:
    *_, (_, efectos) = vidas_de_escuela()
    vistos = {(f[0], f[1], *e[:2]) for f in efectos for e in f[6]}
    de_cajas = {(v[1], v[3]) for v in vistos if v[0] == "usar" and v[2] == APARECE}
    assert de_cajas and de_cajas <= set(MundoDosCajas("E1", 1).contenido.items())
    assert ("comer", "llave", ALIVIA, "hambre") in vistos       # el último acto de la vida también enseña


def test_planea_tambien_cuando_otros_estan_probando() -> None:
    """Encargo 106: con plan para una necesidad, si los demás solo prueban o exploran, ``Hipotesis`` decide."""
    legado: Dict[str, Any] = {}
    con_plan: List[bool] = []

    def ver(_o: Any, onda: Onda) -> None:
        plan = onda.ef("Plan").get("plan")
        sabidos = [c for c in onda.acc("Accion").values() if c.carga["motivo"] != "hipotesis" and _estrategia(c) not in NO_SABEN]
        if plan is not None and plan.carga["necesidad"] and sabidos and all(c.carga["origen"].get("prueba") for c in sabidos):
            con_plan.append(onda.reactiva.ef["Accion"]["Accion"].carga.get("motivo") == "hipotesis")

    for g, tipo in enumerate(("E1",) * 6 + ("E2a", "E2b") * 3 + ("EXAMEN",) * 4, 1):
        org = _organismo(MundoDosCajas(tipo, 0), 61 + g, legado, probar_hipotesis=True, proactiva_s3=True)
        org.vivir(300, ver)
        legado = json.loads(json.dumps(org.memoria.legado(org.ciclo)))
    assert con_plan and all(con_plan)


def test_apagada_no_deja_planes_ni_efectos() -> None:
    planes: Counter[bool] = Counter()
    org = _organismo(MundoDosCajas("E1", 1), 31, probar_hipotesis=True)
    org.vivir(200, lambda _o, onda: planes.update([bool(onda.ef("Plan"))]))
    assert set(planes) == {False} and "efectos" not in org.memoria.legado(org.ciclo)
