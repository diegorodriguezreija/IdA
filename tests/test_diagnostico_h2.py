"""Tests de ``herramientas/diagnostico_h2.py`` (encargo 72)."""

from types import SimpleNamespace

from herramientas import diagnostico_h2 as dh
from herramientas.arnes.medicion import _ejecutar_vida_real, preparar_perfil
from ida.cuerpos.cuadricula.core.sentir.repertorio import DIRECCIONES, Repertorio
from ida.nucleo.azar import Azar
from ida.s1.reaccionar.valor_presente import Peligro, ValorPresente


def _previo(cerca, hacia=None, vit=100.0):
    return (vit, hacia or {}, "", list(cerca))


def test_encuentro_cuenta_un_contacto_con_todo_su_dano():
    sec = Peligro()
    for dano in (0.0, 0.1, 0.05):                     # tres pasos con el lobo cerca: un solo encuentro abierto
        dh._paso_encuentro(sec, _previo(["lobo"]), None, "", dano)
    assert sec.n.get("lobo", 0.0) == 0.0
    dh._paso_encuentro(sec, _previo([]), None, "hierba", 0.0)   # se va: se cierra con 0,15
    assert sec.n["lobo"] == 1.0 and abs(sec.dano["lobo"] - 0.15) < 1e-9
    assert sec.n["hierba"] == 1.0 and sec.dano.get("hierba", 0.0) == 0.0
    for dano in (0.0, 0.0):                           # segundo encuentro, inofensivo: la media de dos encuentros
        dh._paso_encuentro(sec, _previo(["lobo"]), None, "", dano)
    dh._cerrar(sec, list(dh._abiertos(sec)))
    assert sec.n["lobo"] == 2.0 and abs(sec.dano["lobo"] - 0.075) < 1e-9


def test_con_un_agente_cerca_las_cosas_no_aprenden():
    sec = Peligro()
    dh._paso_encuentro(sec, _previo(["lobo"], {"ir:rio": ["rio", False]}), "ir:rio", "orilla", 0.3)
    assert "rio" not in sec.n and "orilla" not in sec.n
    dh._cerrar(sec, ["lobo"])
    assert abs(sec.dano["lobo"] - 0.3) < 1e-9 and "rio" not in sec.dano


def test_sin_agentes_las_cosas_aprenden_como_hoy():
    hoy, nuevo = Peligro(), Peligro()
    previo = _previo([], {"ir:rio": ["rio", False]})
    hoy.contacto(["orilla", "rio"], 0.2)
    dh._paso_encuentro(nuevo, previo, "ir:rio", "orilla", 0.2)
    assert hoy.dano == nuevo.dano and hoy.n == nuevo.n


def test_morir_a_mitad_suma_la_vitalidad_que_quedaba_al_encuentro():
    sec = Peligro()
    dh._paso_encuentro(sec, _previo(["lobo"]), None, "", 0.1)
    vp = ValorPresente.__new__(ValorPresente)
    vp._peligro = lambda ctx: sec                    # type: ignore[method-assign]
    vp._agotada = lambda ctx, delta=None: False      # type: ignore[method-assign]
    sec.previo = _previo(["lobo"], vit=40.0)
    ctx = SimpleNamespace(soma=SimpleNamespace(esta_vivo=False), onda=SimpleNamespace(ef=lambda t: {}))
    dh._aprender_ultimo_encuentro(vp, ctx)
    assert sec.n["lobo"] == 1.0 and abs(sec.dano["lobo"] - 0.5) < 1e-9 and sec.previo is None


def test_al_azar_con_cuidado_evita_agentes_si_hay_salida():
    rep = Repertorio()
    rep.cosas = {(2, 0): ("lobo", True)}             # rodea (1,-1)..(3,1): la vecina (1,0) es mala
    rep.malas = set()
    for s in range(40):
        p = dh._al_azar_cuidado(rep, SimpleNamespace(azar=Azar(s)), (0, 0))
        assert p != (1, 0)
    rep.cosas = {(5, 5): ("lobo", True)}             # todas las vecinas rodean al lobo: se queda el primer sorteo
    for s in range(10):
        d = Azar(s).eleccion(DIRECCIONES)
        assert dh._al_azar_cuidado(rep, SimpleNamespace(azar=Azar(s)), (5, 5)) == (5 + d[0], 5 + d[1])


def test_con_variante_restaura():
    antes = (ValorPresente.__dict__["aprender"], ValorPresente.__dict__["aprender_ultimo"], Repertorio.__dict__["_al_azar"])
    with dh.con_variante("ambos"):
        assert ValorPresente.__dict__["aprender"] is dh._aprender_encuentro
        assert Repertorio.__dict__["_al_azar"] is dh._al_azar_cuidado
    assert (ValorPresente.__dict__["aprender"], ValorPresente.__dict__["aprender_ultimo"], Repertorio.__dict__["_al_azar"]) == antes


def test_elegir_trasplante_toma_los_de_indice_mas_bajo():
    medias = {1: 900.0, 2: 300.0, 3: 399.9, 4: 400.0, 5: 250.0}
    dh_n = dh.N_TRASPLANTE
    try:
        dh.N_TRASPLANTE = 2
        assert dh.elegir_trasplante(medias) == ([2, 3], [1, 4])
    finally:
        dh.N_TRASPLANTE = dh_n


def test_procesos_maximos_deja_la_mitad():
    assert 1 <= dh.procesos_maximos()


def test_vivir_base_da_lo_mismo_que_el_arnes():
    """Con la variante ``base``, la instrumentación no cambia la vida: mismos pasos, causa y legado que el arnés."""
    from ida.mundos.pradera import MundoPradera

    def mundo():
        m = MundoPradera(manual=False, longitud=120)
        m.perfil = preparar_perfil(m.perfil, nucleo="v2")
        return m

    m1, m2 = mundo(), mundo()
    leg1, leg2 = {}, {}
    base = Azar(33)
    for g in (1, 2):
        az = base.derivar(10000 + g)
        r1, leg1 = _ejecutar_vida_real(m1, base.derivar(10000 + g), leg1, True, dh.PLAZO_LOGICO)
        with dh.con_variante("base"):
            r2, leg2 = dh.vivir(m2, az, leg2, True)
        assert (r1["pasos"], r1["latidos"]) == (r2["pasos"], r2["latidos"])
        assert leg1 == leg2


def test_legado_por_condiciones():
    leg = {"valor_actos": {"comer:rio|sesgo": 0.3, "ir:rio|veo:rio": 0.2, "esperar|sesgo": -0.1},
           "peligro": {"rio": 0.09}, "peligro_n": {"rio": 5.0}, "registros": [1]}
    assert dh.legado_condicion(leg, "todo") == leg
    assert dh.legado_condicion(leg, "sin") == {}
    assert dh.legado_condicion(leg, "pesos") == {"valor_actos": leg["valor_actos"]}
    assert dh.legado_condicion(leg, "peligro") == {"peligro": {"rio": 0.09}, "peligro_n": {"rio": 5.0}}
    sin_comer = dh.legado_condicion(leg, "sin_comer")
    assert sin_comer["valor_actos"] == {"ir:rio|veo:rio": 0.2, "esperar|sesgo": -0.1} and sin_comer["registros"] == [1]
    assert dh.legado_condicion(leg, "sin_resto")["valor_actos"] == {"comer:rio|sesgo": 0.3, "ir:rio|veo:rio": 0.2}
    assert dh.familia("esperar|sesgo") == "resto" and dh.familia("ir:rio|veo:rio") == "ir"


def test_condiciones_se_viven_y_cuentan():
    """Un legado parcial se hereda sin error, y la vida anota lo ofrecido y elegido con cada necesidad que aprieta."""
    from ida.mundos.pradera import MundoPradera

    m = MundoPradera(manual=False, longitud=300)
    m.perfil = preparar_perfil(m.perfil, nucleo="v2")
    base = Azar(33)
    _, leg = dh.vivir(m, base.derivar(10001), {}, True)
    for c in ("pesos", "peligro", "sin_comer"):
        fila, _ = dh.vivir(m, base.derivar(10002), dh.legado_condicion(leg, c), True)
        assert fila["hecho"] and fila["pasos"] > 0
    assert any(fila["ofrecido"].values()) and sum(fila["hecho"].values()) > 0
