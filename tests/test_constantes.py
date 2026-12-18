"""Constantes por sistema (O22, ``ida/telemetria/constantes.py``): cada constante en un mundo de juguete, ``None`` sin
datos, que observar no cambia la vida en el mundo mínimo y que las herramientas de medición las tratan bien."""

import os
import sys
from types import SimpleNamespace
from typing import Any, Dict, List, Optional

import pytest

from ida.nucleo.estrategia import ACTIVA, AGOTADA, COMPLETADA, SUSTITUIDA
from ida.nucleo.memoria.proposiciones import Expectativa, Proposicion, Registro
from ida.nucleo.mundo import MecanismosMemoria, Necesidad
from ida.nucleo.pieza import Pieza
from ida.nucleo.vocabulario import Relacion, Verbo
from ida.telemetria.constantes import CLAVES, Constantes, resumir, valor_numerico

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))


# --- el mundo de juguete: lo justo que lee el acumulador ---------------------------------------------------------------
class OndaJuguete:
    def __init__(self, ciclo: int, *, dormido: bool = False, guillotina: bool = False, agotada: bool = False,
                 ms: float = 0.0, frecuencia: float = 100.0, ev: Optional[Dict[str, Dict[str, Pieza]]] = None,
                 ef: Optional[Dict[str, Dict[str, Pieza]]] = None):
        self.ciclo = ciclo
        self.fases = [("dormir", 0, 0)] if dormido else [("S1", 0, 0)]
        self.guillotina = guillotina
        self.amplitud_agotada = agotada
        self.frecuencia_ms = frecuencia
        self.notas: Dict[str, Any] = {"ms_cognicion": ms}
        self._ev = ev or {}
        self.reactiva = SimpleNamespace(ef=ef or {})

    def ev(self, canal: str) -> Dict[str, Pieza]:
        return self._ev.get(canal, {})

    def ef(self, canal: str) -> Dict[str, Pieza]:
        return self.reactiva.ef.get(canal, {})


class Requisitos:
    def __init__(self) -> None:
        self.requisitos: Dict[Any, Any] = {}


class MemoriaJuguete:
    def __init__(self, requisitos: Optional[Requisitos] = None) -> None:
        self.registros: Dict[Any, Registro] = {}
        self.expectativa: Optional[Expectativa] = None
        self.aciertos = 0
        self.fallos = 0
        self.saber: Dict[Any, Proposicion] = {}
        self._req = requisitos

    def tiene_seccion(self, nombre: str) -> bool:
        return nombre == "requisitos" and self._req is not None

    def seccion(self, nombre: str) -> Requisitos:
        assert self._req is not None
        return self._req


def org_juguete(necesidades=(), f1: bool = False, requisitos: Optional[Requisitos] = None) -> SimpleNamespace:
    soma = SimpleNamespace(vitalidad=100.0, alimentacion=100.0, energia=100.0, descanso=100.0, esta_vivo=True)
    perfil = SimpleNamespace(necesidades=tuple(necesidades), mecanismos=MecanismosMemoria(expectativa=f1))
    return SimpleNamespace(soma=soma, perfil=perfil, memoria=MemoriaJuguete(requisitos), ciclo=0, causa_muerte=None,
                           con_experiencia=True)


def accion(verbo: Verbo, clase: str, objetivo: str = "") -> Dict[str, Dict[str, Pieza]]:
    p = Pieza(id="Accion", tipo="Accion", arousal=0.5, carga={"verbo": verbo, "clase": clase, "objetivo": objetivo})
    return {"Accion": {"Accion": p}}


def valor(pid: str, clase: str, valencia: float) -> Pieza:
    return Pieza(id=pid, tipo="Valor", arousal=abs(valencia), carga={"clase": clase, "valencia": valencia})


def aprender(org: SimpleNamespace, verbo: Verbo, clase: str, balance: float) -> None:
    """Lo que hace ``Proposiciones.aprender`` con el recuerdo agregado."""
    r = org.memoria.registros.setdefault((verbo, clase), Registro())
    r.n += 1
    r.suma += balance


# --- Core --------------------------------------------------------------------------------------------------------------
def test_core_cortados_amplitud_y_plazo_sobre_latidos_despiertos():
    org = org_juguete()
    c = Constantes(org)
    c.latir(org, OndaJuguete(1, guillotina=True, ms=100.0))
    c.latir(org, OndaJuguete(2, agotada=True, ms=50.0))
    c.latir(org, OndaJuguete(3, ms=0.0))
    c.latir(org, OndaJuguete(4, dormido=True, guillotina=True, agotada=True, ms=999.0))   # dormido: no cuenta
    r = c.cerrar(org)
    assert r["core.cortados"] == pytest.approx(100 / 3, abs=1e-3)
    assert r["core.amplitud_agotada"] == pytest.approx(100 / 3, abs=1e-3)
    assert r["core.uso_plazo"] == pytest.approx(50.0)


def test_core_sin_latidos_despiertos_es_none():
    org = org_juguete()
    c = Constantes(org)
    c.latir(org, OndaJuguete(1, dormido=True))
    r = c.cerrar(org)
    assert r["core.cortados"] is None and r["core.amplitud_agotada"] is None and r["core.uso_plazo"] is None


# --- S1 ----------------------------------------------------------------------------------------------------------------
def interocepcion(**valores: float) -> Dict[str, Dict[str, Pieza]]:
    return {"Interocepcion": {n: Pieza(id=n, tipo="Interocepcion", arousal=0.0, carga={"valor": v}) for n, v in valores.items()}}


def test_s1_confort_deficit_y_dano():
    org = org_juguete(necesidades=(Necesidad("hambre", ("comida",), 90.0), Necesidad("salud", ("vitalidad",), 100.0)))
    c = Constantes(org)
    c.latir(org, OndaJuguete(1, ev=interocepcion(comida=95.0)))          # todo en confort
    org.soma.vitalidad = 80.0
    c.latir(org, OndaJuguete(2, ev=interocepcion(comida=45.0)))          # hambre 0,5; salud 0,2; daño 20
    org.soma.vitalidad = 90.0                                            # recuperarse no resta daño
    c.latir(org, OndaJuguete(3, ev=interocepcion(comida=90.0)))          # salud 0,1
    org.soma.vitalidad = 85.0
    c.latir(org, OndaJuguete(4, ev=interocepcion(comida=90.0)))          # daño 5; salud 0,15
    r = c.cerrar(org)
    assert r["s1.confort"] == pytest.approx(25.0)
    assert r["s1.deficit_max"] == pytest.approx(100 * (0 + 0.5 + 0.1 + 0.15) / 4)
    assert r["s1.dano_100"] == pytest.approx(100 * 25.0 / 4)
    assert r["s1.muerte_necesidad"] is False                             # sigue vivo


@pytest.mark.parametrize("causa, esperado", [("hambre", True), ("salud", False), ("zombi", False)])
def test_s1_muerte_por_necesidad_agotada(causa, esperado):
    org = org_juguete(necesidades=(Necesidad("hambre", ("comida",), 90.0), Necesidad("salud", ("vitalidad",), 100.0)))
    c = Constantes(org)
    c.latir(org, OndaJuguete(1))
    org.soma.esta_vivo = False
    org.causa_muerte = causa
    assert c.cerrar(org)["s1.muerte_necesidad"] is esperado


def test_s1_sin_necesidades_declaradas_es_none():
    org = org_juguete()
    c = Constantes(org)
    c.latir(org, OndaJuguete(1))
    r = c.cerrar(org)
    assert r["s1.confort"] is None and r["s1.deficit_max"] is None
    assert r["s1.dano_100"] == 0.0


# --- S2 ----------------------------------------------------------------------------------------------------------------
def test_s2_rpe_y_tendencia():
    org = org_juguete()
    c = Constantes(org)
    # latido 1: come baya esperando +2; latido 2 aprende +5 (RPE 3) y come baya esperando +3
    org.memoria.expectativa = Expectativa(1, Verbo.COMER, "baya", 2.0)
    c.latir(org, OndaJuguete(1, ef=accion(Verbo.COMER, "baya")))
    aprender(org, Verbo.COMER, "baya", 5.0)
    org.memoria.expectativa = Expectativa(2, Verbo.COMER, "baya", 3.0)
    c.latir(org, OndaJuguete(2, ef=accion(Verbo.COMER, "baya")))
    aprender(org, Verbo.COMER, "baya", 3.5)                              # RPE 0,5
    org.memoria.expectativa = Expectativa(2, Verbo.COMER, "baya", 9.0)   # expectativa vieja: no es de este latido
    c.latir(org, OndaJuguete(3, ef=accion(Verbo.COMER, "baya")))
    aprender(org, Verbo.COMER, "baya", 1.0)
    org.memoria.expectativa = None
    c.latir(org, OndaJuguete(4, ef=accion(Verbo.MOVER, "")))
    r = c.cerrar(org)
    assert r["s2.rpe_medio"] == pytest.approx((3.0 + 0.5) / 2)
    assert r["s2.rpe_tendencia"] is None          # las dos acciones con expectativa son de la primera mitad (≤ 2)


def test_s2_rpe_de_la_accion_que_mata_se_cuenta_al_cerrar():
    org = org_juguete()
    c = Constantes(org)
    c.latir(org, OndaJuguete(1))
    org.memoria.expectativa = Expectativa(2, Verbo.COMER, "seta", 1.0)
    c.latir(org, OndaJuguete(2, ef=accion(Verbo.COMER, "seta")))
    aprender(org, Verbo.COMER, "seta", -9.0)                             # _aprender_de_la_muerte
    r = c.cerrar(org)
    assert r["s2.rpe_medio"] == pytest.approx(10.0)
    assert r["s2.rpe_tendencia"] is None


def test_s2_signo_en_la_primera_interaccion_con_cada_clase():
    org = org_juguete()
    c = Constantes(org)
    vals = {"Valor": {"b1": valor("b1", "baya", 0.4), "s1": valor("s1", "seta", 0.3), "p1": valor("p1", "piedra", 0.0)}}
    # baya: primera interacción, valencia +0,4, balance +5 → acierto
    c.latir(org, OndaJuguete(1, ev=vals, ef=accion(Verbo.COMER, "baya", "b1")))
    aprender(org, Verbo.COMER, "baya", 5.0)
    # seta: primera interacción sin signo (balance 0,1): no cuenta y la clase sigue sin resolver
    c.latir(org, OndaJuguete(2, ev=vals, ef=accion(Verbo.COMER, "seta", "s1")))
    aprender(org, Verbo.COMER, "seta", 0.1)
    # seta otra vez, ahora con signo (−3) frente a valencia +0,3 → fallo
    c.latir(org, OndaJuguete(3, ev=vals, ef=accion(Verbo.COMER, "seta", "s1")))
    aprender(org, Verbo.COMER, "seta", -3.0)
    # baya otra vez con signo opuesto: ya resuelta, no cuenta
    c.latir(org, OndaJuguete(4, ev=vals, ef=accion(Verbo.COMER, "baya", "b1")))
    aprender(org, Verbo.COMER, "baya", -4.0)
    # piedra: valencia 0 (por clase, el objetivo no tiene Valor propio) y balance −1 → no acierta
    c.latir(org, OndaJuguete(5, ev=vals, ef=accion(Verbo.ATACAR, "piedra", "p9")))
    aprender(org, Verbo.ATACAR, "piedra", -1.0)
    # mover no es interacción
    c.latir(org, OndaJuguete(6, ev=vals, ef=accion(Verbo.MOVER, "arbol", "a1")))
    aprender(org, Verbo.MOVER, "arbol", 2.0)
    c.latir(org, OndaJuguete(7))
    r = c.cerrar(org)
    assert c.primeras == 3 and c.primeras_ok == 1
    assert r["s2.signo_primera"] == pytest.approx(100 / 3, abs=1e-3)


def test_s2_sin_valor_ni_expectativas_es_none():
    org = org_juguete()
    c = Constantes(org)
    c.latir(org, OndaJuguete(1, ef=accion(Verbo.COMER, "baya", "b1")))   # sin pieza Valor
    aprender(org, Verbo.COMER, "baya", 5.0)
    c.latir(org, OndaJuguete(2))
    r = c.cerrar(org)
    assert r["s2.rpe_medio"] is None and r["s2.rpe_tendencia"] is None and r["s2.signo_primera"] is None


# --- S3 ----------------------------------------------------------------------------------------------------------------
def sorpresa_modelo(pid: str) -> Pieza:
    return Pieza(id=pid, tipo="Sorpresa", arousal=0.8, carga={"sistema": "S1", "clase": "baya", "error": 2.0})


def test_s3_acierto_del_modelo_separa_las_expectativas_de_valor():
    org = org_juguete(f1=True)
    c = Constantes(org)
    org.memoria.expectativa = Expectativa(1, Verbo.COMER, "baya", 2.0)
    c.latir(org, OndaJuguete(1, ef=accion(Verbo.COMER, "baya")))
    # latido 2: la expectativa de valor acierta (+1 acierto) y el modelo da 2 aciertos y 1 sorpresa
    aprender(org, Verbo.COMER, "baya", 3.0)
    org.memoria.aciertos += 1 + 2
    org.memoria.fallos += 1
    org.memoria.expectativa = None
    c.latir(org, OndaJuguete(2, ev={"Sorpresa": {"s": sorpresa_modelo("s")}}))
    # latido 3: solo el modelo, un acierto
    org.memoria.aciertos += 1
    c.latir(org, OndaJuguete(3))
    r = c.cerrar(org)
    assert (c.modelo_ok, c.modelo_fallo) == (3, 1)
    assert r["s3.acierto_modelo"] == pytest.approx(75.0)


def test_s3_sin_f1_el_modelo_es_none():
    org = org_juguete(f1=False)
    c = Constantes(org)
    org.memoria.aciertos += 4
    c.latir(org, OndaJuguete(1))
    assert c.cerrar(org)["s3.acierto_modelo"] is None


def test_s3_requisitos_estrategias_y_saber():
    reqs = Requisitos()
    heredado = SimpleNamespace(exitos=7, fallos=2)              # lo que trae al nacer no cuenta
    reqs.requisitos[(Verbo.USAR, "mesa")] = heredado
    org = org_juguete(requisitos=reqs)
    c = Constantes(org)
    heredado.exitos += 2
    heredado.fallos += 1
    reqs.requisitos[(Verbo.COGER, "piedra")] = SimpleNamespace(exitos=1, fallos=0)   # descubierto en la vida
    estr = {
        "a": Pieza(id="a", tipo="Estrategia", arousal=0.5, carga={"estado": COMPLETADA}, sistema="S3"),
        "b": Pieza(id="b", tipo="Estrategia", arousal=0.5, carga={"estado": AGOTADA}, sistema="S3"),
        "c": Pieza(id="c", tipo="Estrategia", arousal=0.5, carga={"estado": SUSTITUIDA}, sistema="S3"),
        "d": Pieza(id="d", tipo="Estrategia", arousal=0.5, carga={"estado": ACTIVA}, sistema="S3"),
        "e": Pieza(id="e", tipo="Estrategia", arousal=0.5, carga={"estado": COMPLETADA}, sistema="S1"),
    }
    c.latir(org, OndaJuguete(1, ef={"Estrategia": estr}))
    c.latir(org, OndaJuguete(2, ef={"Estrategia": {"f": Pieza(id="f", tipo="Estrategia", arousal=0.5,
                                                           carga={"estado": COMPLETADA}, sistema="S3")}}))
    demostrada = Proposicion("baya", Relacion.NUTRITIVO, confianza=0.9, confirmaciones=5)
    refutada = Proposicion("seta", Relacion.NUTRITIVO, confianza=0.1, refutaciones=2)
    hipotesis = Proposicion("piedra", Relacion.UTIL, confianza=0.4)
    org.memoria.saber = {("baya", Relacion.NUTRITIVO): demostrada, ("seta", Relacion.NUTRITIVO): refutada,
                         ("piedra", Relacion.UTIL): hipotesis}
    org.ciclo = 100
    r = c.cerrar(org)
    assert (c.req_ok, c.req_fallo) == (3, 1)
    assert r["s3.acierto_requisitos"] == pytest.approx(75.0)
    assert r["s3.estrategias_completadas"] == pytest.approx(100 * 2 / 3, abs=1e-3)
    assert (r["s3.demostradas"], r["s3.refutadas"]) == (1, 1)


def test_s3_sin_seccion_de_requisitos_ni_estrategias_es_none():
    org = org_juguete()
    c = Constantes(org)
    c.latir(org, OndaJuguete(1))
    r = c.cerrar(org)
    assert r["s3.acierto_requisitos"] is None and r["s3.estrategias_completadas"] is None
    assert (r["s3.demostradas"], r["s3.refutadas"]) == (0, 0)


# --- conjunto ----------------------------------------------------------------------------------------------------------
def test_sin_latidos_todo_lo_que_depende_de_la_vida_es_none():
    org = org_juguete(necesidades=(Necesidad("hambre", ("comida",), 90.0),))
    r = Constantes(org).cerrar(org)
    assert list(r) == list(CLAVES)
    assert all(r[k] is None for k in CLAVES if k not in ("s3.demostradas", "s3.refutadas"))


def test_cerrar_es_idempotente():
    org = org_juguete()
    c = Constantes(org)
    c.latir(org, OndaJuguete(1, guillotina=True))
    assert c.cerrar(org) is c.cerrar(org)


def test_resumir_media_ic_y_booleanas():
    vidas: List[Dict[str, Any]] = [{"s1.muerte_necesidad": True, "core.cortados": 10.0},
                                   {"s1.muerte_necesidad": False, "core.cortados": 20.0},
                                   {"s1.muerte_necesidad": False, "core.cortados": None}]
    res = resumir(vidas)
    assert res["s1.muerte_necesidad"]["media"] == pytest.approx(100 / 3, abs=1e-3)
    assert res["s1.muerte_necesidad"]["n"] == 3
    assert res["core.cortados"]["media"] == 15.0 and res["core.cortados"]["n"] == 2
    lo, hi = res["core.cortados"]["ic_95"]
    assert lo < 15.0 < hi
    assert res["s2.rpe_medio"] == {"media": None, "ic_95": None, "n": 0, "unidad": "balance"}
    assert valor_numerico(None) is None and valor_numerico(True) == 100.0 and valor_numerico("x") is None


# --- en un mundo de verdad: observar no cambia la vida -----------------------------------------------------------------
def _vida_minimo(con_constantes: bool, semilla: int = 3, latidos: int = 250):
    from ida.core.latido import Organismo
    from ida.mundos.minimo import MundoMinimo
    from ida.nucleo.azar import Azar
    from ida.nucleo.linaje import Arquetipo
    from ida.nucleo.memoria import Memoria
    from ida.sistemas import crear_sistemas

    mundo = MundoMinimo()
    mundo.reiniciar(semilla)
    azar = Azar(semilla)
    org = Organismo(mundo, crear_sistemas(), Arquetipo.nuevo(azar), Memoria(mundo.perfil.memoria), azar, True)
    org.ops_por_ms = 40   # O11: se comparan dos vidas; con el plazo de reloj, la guillotina corta según la carga de la máquina
    acc = Constantes(org) if con_constantes else None
    decisiones = []

    def anotar(o, onda):
        if acc is not None:
            acc.latir(o, onda)
        ej = onda.reactiva.ef["Accion"]["Accion"]
        decisiones.append((ej.carga["verbo"].value, ej.carga["objetivo"], o.soma.valores()))

    org.vivir(latidos, al_latir=anotar)
    assert org.contadores["guillotinas"] == 0
    return decisiones, (acc.cerrar(org) if acc is not None else None), org


def test_en_el_mundo_minimo_observar_no_cambia_la_vida():
    sin, _, org_sin = _vida_minimo(False)
    con, r, org_con = _vida_minimo(True)
    assert sin == con
    assert org_sin.memoria.legado(org_sin.ciclo) == org_con.memoria.legado(org_con.ciclo)
    assert r is not None and list(r) == list(CLAVES)
    assert r["core.cortados"] is not None and r["s1.confort"] is not None and r["s1.dano_100"] is not None
    assert r["s3.acierto_modelo"] is None                 # F1 apagado en el mundo mínimo


# --- herramientas ------------------------------------------------------------------------------------------------------
def _evaluacion(semilla: int, eps: List[Dict[str, Any]]) -> Dict[str, Any]:
    return {"semilla_base": semilla, "contabilidad": "entorno", "tasas_logros": {"a": 0.0, "b": 0.0}, "por_episodio": eps}


def test_pareada_da_las_constantes_sin_cambiar_la_score():
    import resumen_evaluacion as re_

    def eps(cortados: List[Optional[float]], con: bool) -> List[Dict[str, Any]]:
        return [{"logros": ["a"] if i % 2 else ["b"], **({"constantes": {"core.cortados": x}} if con else {})}
                for i, x in enumerate(cortados)]

    a_con = _evaluacion(31, eps([10.0, 20.0, None, 30.0], True))
    b_con = _evaluacion(31, eps([5.0, 10.0, 7.0, None], True))
    a_sin = _evaluacion(31, eps([10.0, 20.0, None, 30.0], False))
    b_sin = _evaluacion(31, eps([5.0, 10.0, 7.0, None], False))
    con = re_.comparar_pareado_conjunto([(a_con, b_con)], n_boot=200)
    sin = re_.comparar_pareado_conjunto([(a_sin, b_sin)], n_boot=200)
    assert con["score"] == sin["score"] and con["logros"] == sin["logros"]
    assert "constantes" not in sin
    fila = con["constantes"]["core.cortados"]
    assert fila["n"] == 2 and fila["diferencia"] == pytest.approx((10 + 20) / 2 - (5 + 10) / 2)
    assert con["constantes"]["s2.rpe_medio"]["n"] == 0
    tabla = re_.generar_tabla_pareada_conjunta([("a", "b")], con)
    assert "`core.cortados`" in tabla and "sin pares con dato" in tabla
    # base sin constantes (anterior a O22): las filas dicen que no hay pares
    mixta = re_.comparar_pareado_conjunto([(a_con, b_sin)], n_boot=50)
    assert mixta["constantes"]["core.cortados"]["n"] == 0
    sec = re_.evaluar_secuencial([(b_con, a_con)], n_boot=50, presupuesto=1)
    assert sec["constantes"]["core.cortados"]["diferencia"] == pytest.approx(7.5)
    assert "Constantes por sistema" in re_.generar_tabla_secuencial([("b", "a")], sec)


def test_equivalencia_ignora_las_constantes_si_la_base_no_las_tiene():
    import equivalencia

    base = {"score": 1.0, "por_episodio": [{"logros": ["a"]}]}
    actual = {"score": 1.0, "constantes": {"core.cortados": {"media": 0.0}},
              "por_episodio": [{"logros": ["a"], "constantes": {"core.cortados": 0.0}}]}
    assert equivalencia.comparar_estructuras(base, actual) == []
    con_base = {**actual, "constantes": {"core.cortados": {"media": 1.0}}}
    assert equivalencia.comparar_estructuras(con_base, actual) != []
