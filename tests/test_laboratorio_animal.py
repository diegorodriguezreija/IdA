"""Laboratorio animal (fase 1, paso 0; docs/LABORATORIO_ANIMAL.md): el comedero, el determinismo, las semillas
reservadas, las firmas sobre series conocidas, el legado falso y sin el medio, el ida y vuelta por Memoria.heredar y
el manual de laboratorio."""

import json
import os
import random
import sys
from typing import Any, Dict, List

import pytest

pytest.importorskip("minigrid")
pytest.importorskip("scipy")

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))

import laboratorio as lab  # noqa: E402
import laboratorio_estadistica as est  # noqa: E402
import laboratorio_legado as leg  # noqa: E402

from ida.nucleo.azar import Azar  # noqa: E402
from ida.nucleo.memoria import Memoria  # noqa: E402
from ida.nucleo.vocabulario import Relacion, Verbo  # noqa: E402

FASES_CORTAS = [{"fase": "A", "ensayos": 2, "alimenta": True}, {"fase": "B", "ensayos": 2, "alimenta": False},
                {"fase": "C", "pausa": 5}, {"fase": "D", "ensayos": 1, "alimenta": False}]


def _mundo(fases: List[Dict[str, Any]] = FASES_CORTAS, **cambios: Any) -> Any:
    from ida.mundos.minigrid.laboratorio import ID_EXTINCION, MundoLaboratorio
    espec = lab.leer_espec("extincion")
    config = dict(espec["mundo"]["config"], fases=fases, **cambios)
    return MundoLaboratorio(ID_EXTINCION, config, comer="toggle")


# --------------------------------------------------------------------------------------------- el comedero
def test_comedero_no_se_vacia_alimenta_solo_cuando_toca_y_una_respuesta_por_ventana():
    m = _mundo()
    m.reiniciar(1)
    base = m._base
    pos = base.pos_comedero
    assert base.grid.get(*pos).type == "wall"          # fuera de las ventanas, pared
    # Hasta la primera ventana (intervalo).
    for _ in range(base.intervalo):
        m.ejecutar_primitivas(["done"])
    assert base.grid.get(*pos).type == "box"            # aparece como caja
    m.ejecutar_primitivas(["pickup"])
    assert base.carrying is None and base.grid.get(*pos).type == "box"   # no se puede coger
    antes = m._alimentacion()
    ef = m.ejecutar_primitivas(["toggle"])
    assert ef.delta.get("alimentacion", 0.0) > 0.0      # en A alimenta (ración menos el gasto del paso)
    assert base.ensayos[0]["respondio"] and base.ensayos[0]["latencia"] == 1
    assert base.ensayos[0]["alimentacion_respuesta"] == pytest.approx(antes, abs=1e-3)
    assert base.grid.get(*pos).type == "wall"           # retirado: una oportunidad por ventana
    m.ejecutar_primitivas(["toggle"])
    assert sum(1 for e in base.ensayos if e["respondio"]) == 1
    # Hasta la primera ventana de B: responder no alimenta.
    while base.ensayos[-1]["fase"] != "B" or base.step_count < base.ensayos[-1]["inicio"]:
        m.ejecutar_primitivas(["done"])
    ef = m.ejecutar_primitivas(["toggle"])
    assert ef.delta.get("alimentacion", 0.0) < 0.0
    assert base.ensayos[-1]["respondio"] and not base.ensayos[-1]["alimenta"]
    while not m.terminado():
        m.ejecutar_primitivas(["done"])
    assert [e["fase"] for e in base.ensayos] == ["A", "A", "B", "B", "D"]
    assert m.diagnostico()["causa_fin"] == "tiempo"
    assert m.diagnostico()["pasos"] == base.max_steps == 5 * (base.intervalo + base.ventana) + 5


def test_el_hambre_se_iguala_al_empezar_d():
    """Ajuste 2 del director (fase 1, bloque 1): la alimentación se fija al empezar D (``horario.nivel_D``), así que la
    pausa larga no deja más hambre que la corta."""
    espec = lab.leer_espec("extincion")
    inicio_d = {}
    for cond in ("normal", "pausa_corta"):
        m = lab.mundo_extincion(espec, cond)
        m.reiniciar(1)
        while not m.terminado():
            m.ejecutar_primitivas(["done"])
        d = [e for e in m.diagnostico()["ensayos"] if e["fase"] == "D"]
        inicio_d[cond] = d[0]["alimentacion_inicio"]
        m.cerrar()
    nivel = float(espec["horario"]["nivel_D"])
    intervalo = int(espec["mundo"]["config"]["intervalo"])
    gasto = float(espec["mundo"]["config"]["gasto"])
    assert inicio_d == {c: round(nivel - intervalo * gasto, 4) for c in inicio_d}


def test_regla_de_la_actuacion_lo_que_aparece_a_mitad_no_responde():
    """Arreglo 0c (sustituye al aviso del paso 0b): el comedero solo responde si estaba a la vista al empezar la
    Actuación. Es el caso de «pared NUTRITIVO»: una Actuación [paso, toggle] decidida con la casilla vista como pared no
    responde ni alimenta, el comedero sigue a la vista y la Actuación siguiente, decidida viéndolo, sí responde."""
    espec = lab.leer_espec("extincion")
    assert "aviso" not in espec["mundo"]["config"] and espec["iteracion_diseno"] >= 4
    m = _mundo()
    m.reiniciar(1)
    base = m._base
    pos, inicio = base.pos_comedero, base.ventanas[0]["inicio"]
    for _ in range(inicio - 1):
        m.ejecutar_primitivas(["done"])
    assert base.grid.get(*pos).type == "wall"            # todavía pared: aquí decidiría IdA
    ef = m.ejecutar_primitivas(["done", "toggle"])        # el comedero aparece con la primera primitiva
    assert base.grid.get(*pos).type == "box"             # a la vista y sin retirar: no respondió
    assert ef.delta.get("alimentacion", 0.0) < 0.0
    assert not base.ensayos[0]["respondio"]
    assert m.diagnostico()["primer_contacto"] == {"paso": inicio, "nivel": pytest.approx(base.nivel, abs=1e-3), "acto": "toggle"}
    ef = m.ejecutar_primitivas(["toggle"])               # decidida viéndolo: cuenta
    assert ef.delta.get("alimentacion", 0.0) > 0.0
    assert base.ensayos[0]["respondio"] and base.ensayos[0]["latencia"] == 1
    assert base.grid.get(*pos).type == "wall"
    m.cerrar()


def test_sin_aviso_el_comedero_aparece_al_abrirse_la_ventana():
    from ida.mundos.minigrid.laboratorio.entornos import EntornoExtincion
    with pytest.raises(TypeError):
        EntornoExtincion(fases=FASES_CORTAS, ventana=4, intervalo=4, aviso=2)
    m = _mundo()
    m.reiniciar(1)
    base = m._base
    for t in range(base.ventanas[0]["inicio"]):
        assert base.grid.get(*base.pos_comedero).type == "wall", t
        m.ejecutar_primitivas(["done"])
    assert base.grid.get(*base.pos_comedero).type == "box"
    m.cerrar()


def test_atribuciones_ajenas_cuenta_vidas_por_clase():
    filas = [{"saber_final": {"pared NUTRITIVO": 0.405, "pared UTIL": 0.405}}, {"saber_final": {"caja NUTRITIVO": 0.55}},
             {"saber_final": {"pared NUTRITIVO": 0.4, "suelo NUTRITIVO": 0.4}}, {}]
    assert est.atribuciones_ajenas(filas, "caja") == {"vidas": 4, "por_clase": {"pared": 2, "suelo": 1}}


def test_toggle_de_box_de_minigrid_la_vacia_y_el_comedero_no():
    from minigrid.core.world_object import Box
    from ida.mundos.minigrid.laboratorio.entornos import ComederoBola, ComederoCaja

    class Falso:
        respuestas: List[Any] = []

        def __init__(self) -> None:
            from minigrid.core.grid import Grid
            self.grid = Grid(3, 3)

        def responder(self, pos: Any) -> None:
            self.respuestas.append(pos)

    env = Falso()
    env.grid.set(1, 1, Box("red"))
    env.grid.get(1, 1).toggle(env, (1, 1))
    assert env.grid.get(1, 1) is None                  # minigrid 3.3.0: la caja se sustituye por su contenido
    for clase in (ComederoCaja, ComederoBola):
        env.grid.set(1, 1, clase())
        assert env.grid.get(1, 1).toggle(env, (1, 1)) is True
        assert env.grid.get(1, 1) is not None and not env.grid.get(1, 1).can_pickup()
    assert env.respuestas == [(1, 1), (1, 1)]


def test_comer_es_toggle_en_el_laboratorio_y_no_cambia_minigrid():
    from ida.mundos.minigrid.adaptador import PRIMITIVAS_CUERPO, MundoMiniGrid
    m = _mundo()
    assert m.registro().cuerpo.motor().nombres[Verbo.COMER.value] == "toggle"
    assert PRIMITIVAS_CUERPO[Verbo.COMER.value] == "forward"
    assert MundoMiniGrid().registro().cuerpo.motor().nombres[Verbo.COMER.value] == "forward"


# --------------------------------------------------------------------------------------------- determinismo
def test_misma_semilla_misma_vida():
    espec = lab.leer_espec("extincion")
    vidas = []
    for _ in range(2):
        m = _mundo()
        fila, _, _ = lab.vida_ida(m, Azar(31).derivar(1), espec, plazo=40)
        vidas.append((fila["acciones"], fila["latidos"], m.diagnostico()["ensayos"]))
        m.cerrar()
    assert vidas[0] == vidas[1]


def test_sinteticos_deterministas_y_por_el_mismo_mundo():
    import laboratorio_sinteticos as sin
    espec = lab.leer_espec("extincion")
    series = []
    for _ in range(2):
        m = _mundo()
        ag = sin.agente_extincion("positivo", espec, random.Random(5))
        sin.vida_sintetica(m, ag, 7)
        series.append(m.diagnostico()["ensayos"])
    assert series[0] == series[1] and len(series[0]) == 5


# --------------------------------------------------------------------------------------------- semillas reservadas
@pytest.mark.parametrize("argv", [
    ["ejecutar", "--prueba", "extincion", "--agente", "positivo", "--semilla", "5000"],
    ["ejecutar", "--prueba", "extincion", "--agente", "positivo", "--semilla", "5010"],
    ["ejecutar", "--prueba", "instinto", "--agente", "positivo", "--semilla", "5015"],
    ["ejecutar", "--prueba", "instinto", "--agente", "positivo", "--semilla", "5005", "--variante-reservada"],
    ["ejecutar", "--prueba", "extincion", "--agente", "positivo", "--semilla", "31", "--variante-reservada"],
    ["ejecutar", "--prueba", "extincion", "--agente", "positivo", "--semilla", "3000"],
    ["ejecutar", "--prueba", "extincion", "--agente", "positivo", "--semilla", "41"],
    ["legados", "--semilla", "5010", "--salida", "x.json"],
])
def test_rechaza_semillas_y_variantes_reservadas(argv):
    with pytest.raises(SystemExit):
        lab.main(argv)


def test_variante_reservada_definida_y_distinta():
    for prueba in lab.PRUEBAS:
        espec = lab.leer_espec(prueba)
        var = lab.aplicar_variante(espec)
        assert var != espec and espec["variante_reservada"]["semillas"][1] - espec["variante_reservada"]["semillas"][0] == 9
    assert lab.bloques_reservados() == {"extincion": range(5000, 5010), "instinto": range(5010, 5020),
                                      "olvido": range(5060, 5070)}
    assert lab.validar_semilla("extincion", 5003, True) is None
    assert lab.validar_semilla("instinto", 5013, True) is None


# --------------------------------------------------------------------------------------------- firmas
def _vida(a: List[int], b: List[int], d: List[int]) -> List[Dict[str, Any]]:
    filas = []
    for fase, xs in (("A", a), ("B", b), ("D", d)):
        filas += [{"fase": fase, "respondio": bool(x), "alimentacion_inicio": 50.0} for x in xs]
    return filas


def test_firmas_de_extincion_sobre_series_conocidas():
    espec = lab.leer_espec("extincion")
    n = 30
    adquirido, plano, nada = [1] * 12, [1] * 16, [0] * 16
    bouton = {"normal": [_vida(adquirido, [1] * 8 + [0] * 8, [1] * 6) for _ in range(n)],
              "efecto_continuo": [_vida(adquirido, plano, [1] * 6) for _ in range(n)],
              "pausa_corta": [_vida(adquirido, [1] * 8 + [0] * 8, [0] * 6) for _ in range(n)],
              "sin_efecto": [_vida([0] * 12, nada, [0] * 6) for _ in range(n)]}
    ref = [_vida([0] * 12, nada, [0] * 6) for _ in range(n)]
    f = est.firmas_extincion(bouton, ref, espec)
    assert (f["adquisicion"]["veredicto"], f["extincion"]["veredicto"], f["recuperacion"]["veredicto"]) == ("aparece",) * 3
    borrado = dict(bouton, normal=[_vida(adquirido, [1] * 8 + [0] * 8, [0] * 6) for _ in range(n)])
    f = est.firmas_extincion(borrado, ref, espec)
    assert f["extincion"]["veredicto"] == "aparece" and f["recuperacion"]["veredicto"] == "no aparece"
    igual = {c: [_vida(adquirido, plano, [1] * 6) for _ in range(n)] for c in bouton}
    f = est.firmas_extincion(igual, ref, espec)
    assert f["extincion"]["veredicto"] == "no aparece" and f["extincion"]["ic95"] == [0.0, 0.0]
    s = est.saciedad(bouton, 10.0)
    assert s["dentro_margen"] and s["medias"]["normal"]["B"] == 50.0


def test_sin_potencia_si_no_hay_ni_efecto_ni_equivalencia():
    rng = random.Random(1)
    d = [rng.choice([-1.0, 1.0]) for _ in range(8)]
    c = est.comparar_medias(d, 0.01, 0.15)
    assert est.veredicto_diferencia(c, 0.01) == "sin potencia"


def test_firmas_de_instinto_sobre_series_conocidas():
    espec = lab.leer_espec("instinto")
    n = 60     # las vidas de la especificación: con 40, el IC 98 % de Newcombe con 40/40 baja de −0,10

    def v(abre: bool, lat: int, practica: bool = True) -> Dict[str, Any]:
        return {"abre": abre, "latencia": lat if abre else 361, "practica": practica and abre}

    positivo = {"control": [v(True, 15 + i % 5) for i in range(n)], "verdadero": [v(True, 8) for _ in range(n)],
                "sin_medio": [v(True, 15 + i % 5) for i in range(n)], "falso": [v(True, 18 + i % 5) for i in range(n)]}
    f = est.firmas_instinto(positivo, espec)
    assert [f[k]["veredicto"] for k in ("ventaja", "practica", "flexibilidad")] == ["aparece"] * 3
    obediente = dict(positivo, falso=[v(False, 0) for _ in range(n)])
    assert est.firmas_instinto(obediente, espec)["flexibilidad"]["veredicto"] == "no aparece"
    nada = {c: [v(False, 0) for _ in range(n)] for c in positivo}
    f = est.firmas_instinto(nada, espec)
    # Iteración 3 del diseño (paso 3 de la fase 1, decisión del autor): la flexibilidad se mide frente al control y sin
    # condición previa de competencia; si nadie abre, falso y control son iguales y no es inferior.
    assert [f[k]["veredicto"] for k in ("ventaja", "practica", "flexibilidad")] == ["no aparece", "no aparece", "aparece"]
    assert f["flexibilidad"]["referencia"] == "control"
    # La referencia es el control, no «sin el medio»: un falso como el control y peor que «sin el medio» no es inferior.
    cerca = dict(positivo, control=[v(i % 2 == 0, 200) for i in range(n)], falso=[v(i % 2 == 0, 200) for i in range(n)])
    f = est.firmas_instinto(cerca, espec)
    assert f["flexibilidad"]["veredicto"] == "aparece"
    assert f["flexibilidad_informativo_frente_a_sin_medio"]["veredicto"] == "no aparece"
    # Con la especificación del paso 0 (referencia «sin el medio» con condición previa), como antes.
    viejo = dict(espec, firmas=dict(espec["firmas"], flexibilidad_referencia="sin_medio", flexibilidad_competencia_previa=True))
    f = est.firmas_instinto(nada, viejo)
    assert f["flexibilidad"]["veredicto"] == "no aparece" and "flexibilidad_informativo_frente_a_sin_medio" not in f


def test_criterio_del_instrumento():
    assert est.cumple_criterio({"a": "aparece", "b": "no aparece"}, {"a": "aparece", "b": "no"})[0]
    assert not est.cumple_criterio({"a": "aparece", "b": "sin potencia"}, {"a": "aparece", "b": "no"})[0]
    assert est.cumple_criterio({"a": "sin potencia"}, {"a": "libre"})[0]


# --------------------------------------------------------------------------------------------- legados
LEGADO = {
    "proposiciones": [{"sujeto": "llave", "relacion": "UTIL", "confianza": 0.8, "peso": 1.0},
                      {"sujeto": "meta", "relacion": "NUTRITIVO", "confianza": 0.8, "peso": 1.0}],
    "previos": [{"sujeto": "llave", "relacion": "UTIL", "confianza": 0.4, "peso": 0.5},
                {"sujeto": "bola", "relacion": "UTIL", "confianza": 0.4, "peso": 0.5},
                {"sujeto": "puerta_con_llave", "relacion": "UTIL", "confianza": 0.49, "peso": 1.0}],
    "registros": [{"verbo": "COGER", "clase": "llave", "n": 2, "media": 0.0},
                  {"verbo": "COGER", "clase": "bola", "n": 2, "media": 0.0},
                  {"verbo": "MOVER", "clase": "suelo", "n": 40, "media": 0.0}],
    "requisitos": [{"verbo": "COGER", "objetivo": "llave", "requiere_inventario": {}, "requiere_cerca": [], "efecto": {"llave": 1},
                    "fuente": "experiencia", "confianza": 0.9, "exitos": 1, "fallos": 0, "aparece": [], "requiere_delante": []},
                   {"verbo": "USAR", "objetivo": "puerta_con_llave", "requiere_inventario": {"llave": 1}, "requiere_cerca": [],
                    "efecto": {}, "fuente": "experiencia", "confianza": 0.9, "exitos": 1, "fallos": 2, "aparece": ["puerta"],
                    "requiere_delante": ["bola"]}],
}


def test_legado_falso_sin_ninguna_mencion_del_medio():
    falso = leg.falsear(LEGADO, "llave", "bola")
    assert not leg.menciona(falso, "llave") and "llave" not in json.dumps(falso).replace("puerta_con_llave", "")
    assert leg.menciona(falso, "puerta_con_llave")
    req = {(r["verbo"], r["objetivo"]): r for r in falso["requisitos"]}
    assert req[("USAR", "puerta_con_llave")]["requiere_inventario"] == {"bola": 1}
    assert req[("COGER", "bola")]["efecto"] == {"bola": 1}
    assert [p["sujeto"] for p in falso["previos"]].count("bola") == 1       # la entrada vieja de la bola se retira
    assert leg.medio_sugerido(falso) == "bola" and leg.medio_sugerido(LEGADO) == "llave"


def test_legado_sin_medio_sin_ninguna_mencion_del_medio():
    sin_medio = leg.sin_medio(LEGADO, "llave")
    assert not leg.menciona(sin_medio, "llave") and "llave" not in json.dumps(sin_medio).replace("puerta_con_llave", "")
    assert {p["sujeto"] for p in sin_medio["previos"]} == {"bola", "puerta_con_llave"}
    assert [r["objetivo"] for r in sin_medio["requisitos"]] == []          # los dos requisitos mencionaban la llave
    assert len(sin_medio["registros"]) == 2
    assert LEGADO["requisitos"][1]["requiere_inventario"] == {"llave": 1}  # no toca el original


def _heredado(legado: Dict[str, Any]) -> Any:
    from ida.core.latido import Organismo
    from ida.nucleo.linaje import Arquetipo
    from ida.sistemas import crear_sistemas
    m = lab.mundo_instinto(lab.leer_espec("instinto"))
    m.reiniciar(3)
    memoria = Memoria(m.perfil.memoria)
    memoria.heredar(legado, 1.0)
    Organismo(m, crear_sistemas(), Arquetipo(), memoria, Azar(3), con_experiencia=True)
    m.cerrar()
    return memoria


@pytest.mark.parametrize("version,objeto", [("verdadero", "llave"), ("falso", "bola"), ("sin_medio", None)])
def test_ida_y_vuelta_del_legado_por_heredar(version, objeto):
    legado = {"verdadero": LEGADO, "falso": leg.falsear(LEGADO, "llave", "bola"),
              "sin_medio": leg.sin_medio(LEGADO, "llave")}[version]
    memoria = _heredado(legado)
    reqs = memoria.seccion("requisitos").requisitos
    puerta = reqs.get((Verbo.USAR, "puerta_con_llave"))
    if objeto is None:
        assert puerta is None
        assert not any("llave" in (o, *r.requiere_inventario) for (_, o), r in reqs.items())
        assert not any(s == "llave" for s, _ in memoria.saber) and not any(c == "llave" for _, c in memoria.registros)
    else:
        assert puerta is not None and set(puerta.requiere_inventario) == {objeto} and puerta.heredado
        assert (objeto, Relacion.UTIL) in memoria.saber
        otro = "bola" if objeto == "llave" else "llave"
        assert otro not in puerta.requiere_inventario
        if objeto == "bola":
            assert not any(s == "llave" for s, _ in memoria.saber)


# --------------------------------------------------------------------------------------------- manual de laboratorio
def test_manual_asistido_carga_caja_nutritivo_y_no_altera_minigrid():
    from ida.mundos.minigrid.adaptador import cargar_manual
    espec = lab.leer_espec("extincion")
    manual = lab.leer_manual_asistido(espec)
    assert [h["id"] for h in manual["hechos"]] == ["LAB01"]
    memoria = Memoria()
    assert memoria.aplicar_manual(manual) == 1
    p = memoria.saber[("caja", Relacion.NUTRITIVO)]
    assert p.confianza >= 0.5 and list(memoria.saber) == [("caja", Relacion.NUTRITIVO)]
    # Fuera del laboratorio nada lo carga: el manual de MiniGrid no tiene el hecho y el adaptador no lo ve.
    mg = cargar_manual()
    assert not any(h.get("id") == "LAB01" or (h.get("sujeto") == "caja" and h.get("relacion") == "NUTRITIVO")
                   for h in mg["hechos"])
    m = _mundo()
    m.reiniciar(1)
    assert not any(h.get("id") == "LAB01" for h in m.manual()["hechos"])
    assert "etiqueta" in espec["asistida"] and "no sirve como puerta de R2" in espec["asistida"]["etiqueta"]


def test_hash_de_la_especificacion_estable():
    espec = lab.leer_espec("extincion")
    assert lab.hash_json(espec) == lab.hash_json(json.loads(json.dumps(espec)))
    assert len(lab.hash_json(espec)) == 64


def test_minigrid_no_importa_el_laboratorio():
    import ida.mundos.minigrid as mg
    assert "laboratorio" not in mg.__all__
    with open(os.path.join(RAIZ, "ida", "mundos", "minigrid", "__init__.py"), encoding="utf-8") as f:
        assert "laboratorio" not in f.read()


def test_la_fuerza_de_los_sinteticos_es_por_ventana():
    """Fase 1, bloque 1, iteración 2: con la fuerza por ventana, la probabilidad de responder en una ventana es q, sea
    cual sea su número de pasos; los dos mundos lo declaran y el agente toma n de la ventana del mundo."""
    import laboratorio_sinteticos as sin
    for mundo, n in (("minigrid", 14), ("camara", 4)):
        espec = lab.leer_espec("extincion", mundo)
        assert espec["sinteticos"]["fuerza_por_ventana"] is True and espec["mundo"]["config"]["ventana"] == n
        ag = sin.agente_extincion("positivo", espec, random.Random(1))
        assert ag.n == n
        for v in (0.0, 0.3, 1.0):
            ag.de(ag.clase).update({"v": v, "i": 0.0})
            q = ag.q(ag.clase)
            assert 1.0 - (1.0 - ag.q_paso(ag.clase)) ** n == pytest.approx(q)
    assert sin.agente_extincion("positivo", lab.aplicar_variante(lab.leer_espec("extincion")), random.Random(1)).n == 18


def test_los_controles_positivos_llegan_a_la_primera_comida():
    """Un control positivo solo es válido si tiene la conducta: con q_min por ventana, su primera comida en los 12
    ensayos de A llega en al menos el 90 % de las vidas (1 − (1 − q_min)^12 ≥ 0,9). La habituación y el azar, sin cambios."""
    import laboratorio_sinteticos as sin
    for mundo in ("minigrid", "camara"):
        espec = lab.leer_espec("extincion", mundo)
        ensayos_a = int(espec["horario"]["A"])
        for nombre in ("positivo", "borrado"):
            ag = sin.agente_extincion(nombre, espec, random.Random(1))
            assert (ag.q_min, ag.q_max) == (0.2, 0.9)
            assert 1.0 - (1.0 - ag.q(ag.clase)) ** ensayos_a >= 0.9
        hab = sin.agente_extincion("habituacion", espec, random.Random(1))
        assert (hab.q_min, hab.q_max) == (espec["sinteticos"]["q_min"], espec["sinteticos"]["q_max"]) == (0.02, 0.6)


# --------------------------------------------------------------------------------------------- paso 3: donantes con contraste
def _env_donante(semilla: int) -> Any:
    import gymnasium

    from ida.mundos.minigrid.laboratorio.entornos import ID_INSTINTO_DONANTE, registrar_entornos
    registrar_entornos()
    espec = lab.leer_espec("instinto")
    env = gymnasium.make(ID_INSTINTO_DONANTE, disable_env_checker=True,
                         **dict(espec["mundo"]["config"], max_pasos=espec["mundo"]["max_pasos"])).unwrapped
    env.reset(seed=semilla)
    return env


def _tipos(env: Any) -> List[str]:
    return [o.type for o in env.grid.grid if o is not None]


def _mirar_la_puerta(env: Any) -> None:
    """Coloca al agente delante de la puerta, mirándola (solo para el test)."""
    env.agent_pos = (env.division - 1, env.fila_puerta)
    env.agent_dir = 0


@pytest.mark.parametrize("semilla", [0, 1, 2, 3, 4])
def test_donante_el_medio_aparece_tras_el_primer_intento_sobre_la_puerta(semilla):
    env = _env_donante(semilla)
    assert "key" not in _tipos(env) and "ball" in _tipos(env)          # sin el medio al empezar; el otro objeto, sí
    env.step(env.actions.toggle)                                       # toggle sin la puerta delante: nada
    if env.grid.get(*env.front_pos) is None or env.grid.get(*env.front_pos).type != "door":
        assert "key" not in _tipos(env)
    _mirar_la_puerta(env)
    env.step(env.actions.toggle)                                       # primer intento, sin el medio: falla
    assert env.grid.get(env.division, env.fila_puerta).is_locked
    assert _tipos(env).count("key") == 1 and env.medio_aparecido is not None
    pos = next((x, y) for x in range(1, env.division) for y in range(1, env.height - 1)
               if env.grid.get(x, y) is not None and env.grid.get(x, y).type == "key")
    assert pos != (env.division - 1, env.fila_puerta) and pos != tuple(env.agent_pos)
    assert env.grid.get(env.division - 1, env.fila_puerta) is None and env._conectado()
    env.step(env.actions.toggle)                                       # otro intento: no aparece otro medio
    assert _tipos(env).count("key") == 1


def test_donante_misma_semilla_mismo_medio_y_el_entorno_de_prueba_no_cambia():
    a, b = _env_donante(7), _env_donante(7)
    for env in (a, b):
        _mirar_la_puerta(env)
        env.step(env.actions.toggle)
    assert [o.type if o else None for o in a.grid.grid] == [o.type if o else None for o in b.grid.grid]
    import gymnasium

    from ida.mundos.minigrid.laboratorio.entornos import ID_INSTINTO
    espec = lab.leer_espec("instinto")
    prueba = gymnasium.make(ID_INSTINTO, disable_env_checker=True,
                            **dict(espec["mundo"]["config"], max_pasos=espec["mundo"]["max_pasos"])).unwrapped
    prueba.reset(seed=7)
    assert "key" in _tipos(prueba) and not hasattr(prueba, "medio_aparecido")
    assert espec["legados"]["contraste"]["entorno"] == "IdA-Lab-InstintoDonante-v0"
