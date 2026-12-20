"""Tests propios de la pradera (encargo 33, fase 2)."""

from __future__ import annotations

import hashlib
import json
import os
import random
import subprocess
import sys

from ida.core.latido import Organismo
from ida.mundos import cargar
from ida.mundos.opciones import convertir, validar_declaracion
from ida.mundos.pradera import EntornoPradera, MundoPradera, PERFIL_PRADERA
from ida.mundos.pradera.entorno import (
    ACCIONES,
    ARBUSTO_CON_BAYAS,
    ARBUSTO_SIN_BAYAS,
    ARIDA,
    DURACION_DIA,
    LADO_MAPA,
    LLANURA,
    MAX_BAYAS,
    MAX_NECESIDAD,
    ORILLA,
    RADIO_DIA,
    RADIO_LOBO_DIA,
    RADIO_LOBO_NOCHE,
    RADIO_NOCHE,
    RIO,
    VADO,
    Arbusto,
    Lobo,
)
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.sistemas import crear_sistemas


# --- 1. Generación determinista e invariantes del paisaje --------------------

def test_generacion_determinista_e_invariantes() -> None:
    e1 = EntornoPradera()
    e2 = EntornoPradera()
    e1.reiniciar(31)
    e2.reiniciar(31)

    assert e1.lado == LADO_MAPA == 96
    assert e1.terreno == e2.terreno
    assert e1.pos == e2.pos
    assert sorted(e1.arbustos) == sorted(e2.arbustos)
    assert [l.pos for l in e1.lobos] == [l.pos for l in e2.lobos]

    # Distinta semilla produce distinto mapa
    e3 = EntornoPradera()
    e3.reiniciar(32)
    assert e1.terreno != e3.terreno or e1.pos != e3.pos

    # Invariantes del paisaje
    conteo = dict.fromkeys((RIO, VADO, ORILLA, LLANURA, ARIDA), 0)
    for x in range(LADO_MAPA):
        for y in range(LADO_MAPA):
            t = e1.terreno[x][y]
            conteo[t] += 1
            if t == ARIDA:
                assert e1.dist_agua[x][y] > 25
            elif t == LLANURA:
                assert e1.dist_agua[x][y] <= 25
            elif t == ORILLA:
                assert 1 <= e1.dist_agua[x][y] <= 6
    assert conteo[RIO] > 0
    assert conteo[VADO] >= 2
    assert conteo[ORILLA] > 0
    assert conteo[LLANURA] > 0

    # Manchas: 16..24 manchas, 3..6 arbustos cada una, ninguna en árida ni agua
    assert 16 <= len(e1.manchas) <= 24
    for arbustos in e1.manchas.values():
        assert 3 <= len(arbustos) <= 6
        for a in arbustos:
            assert e1.terreno[a.pos[0]][a.pos[1]] in (ORILLA, LLANURA)

    # Inicio de IdA: en llanura, a 10..20 del agua, sin arbusto
    px, py = e1.pos
    assert e1.terreno[px][py] == LLANURA
    assert 10 <= e1.dist_agua[px][py] <= 20
    assert e1.pos not in e1.arbustos
    assert len(e1.lobos) == 3


# --- 2. Reposición de bayas y agua -------------------------------------------

def test_reposicion_bayas_calculada_al_mirar() -> None:
    arb = Arbusto(id="arbusto_1", pos=(10, 10), mancha_id=0)
    assert arb.bayas(0, 60) == MAX_BAYAS == 5
    assert arb.clase(0, 60) == ARBUSTO_CON_BAYAS

    # Comer las 5 bayas en el paso 10
    for _ in range(5):
        assert arb.comer(10, 60) is True
    assert arb.bayas(10, 60) == 0
    assert arb.clase(10, 60) == ARBUSTO_SIN_BAYAS
    assert arb.comer(10, 60) is False

    # Reposición: +1 cada 60 pasos, 300 pasos para llenarse
    assert arb.bayas(69, 60) == 0
    assert arb.bayas(70, 60) == 1
    assert arb.clase(70, 60) == ARBUSTO_CON_BAYAS
    assert arb.bayas(130, 60) == 2
    assert arb.bayas(310, 60) == 5
    assert arb.bayas(1000, 60) == 5


def test_comer_arbusto_vacio_y_beber_rio() -> None:
    env = EntornoPradera(n_lobos=1, reposicion=60)
    env.reiniciar(31)
    env.lobos.clear()
    env._lobos_por_pos.clear()

    # Colocar a IdA junto a un arbusto mirando hacia él
    arb_pos, arb = next(iter(env.arbustos.items()))
    vecina = next((arb_pos[0] + dx, arb_pos[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                  if env.es_transitable((arb_pos[0] + dx, arb_pos[1] + dy)))
    env.pos = vecina
    env.orientacion = (arb_pos[0] - vecina[0], arb_pos[1] - vecina[1])
    env.comida = 3

    for _ in range(5):
        res = env.step("do")
        assert res["comio"] is True
    assert env.comida == 8
    assert env.registro["bayas_comidas"] == 5

    # Ahora está vacío: interactuar no tiene efecto e incrementa interacciones_arbusto_vacio
    res_vacio = env.step("do")
    assert res_vacio["comio"] is False
    assert env.registro["interacciones_arbusto_vacio"] == 1

    # Beber en el río: no se agota
    rio_pos = next((x, y) for x in range(LADO_MAPA) for y in range(LADO_MAPA) if env.terreno[x][y] == RIO
                   and any(env.es_transitable((x + dx, y + dy)) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))))
    orilla_pos = next((rio_pos[0] + dx, rio_pos[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                      if env.es_transitable((rio_pos[0] + dx, rio_pos[1] + dy)))
    env.pos = orilla_pos
    env.orientacion = (rio_pos[0] - orilla_pos[0], rio_pos[1] - orilla_pos[1])
    env.agua = 5
    for _ in range(4):
        res_agua = env.step("do")
        assert res_agua["bebio"] is True
    assert env.agua == 9
    assert env.registro["tragos_bebidos"] == 4


# --- 3. Lobos: persecución, abandono, aridez y ataque ------------------------

def _entorno_plano(terreno_default: str = LLANURA) -> EntornoPradera:
    env = EntornoPradera(n_lobos=1, reposicion=60, longitud=3000)
    env.reiniciar(31)
    env.terreno = [[terreno_default for _ in range(LADO_MAPA)] for _ in range(LADO_MAPA)]
    env.dist_agua = [[10 for _ in range(LADO_MAPA)] for _ in range(LADO_MAPA)]
    env.arbustos.clear()
    env.manchas.clear()
    env.lobos.clear()
    env._lobos_por_pos.clear()
    env.paso = 50   # pleno día, fuera de crepúsculo
    env._en_crepusculo_previo = False
    return env


def test_lobo_persecucion_abandono_y_arida() -> None:
    env = _entorno_plano(LLANURA)
    env.pos = (40, 40)
    lobo = Lobo(id="lobo_1", pos=(45, 40), centro=(45, 40))   # distancia Chebyshev = 5 (justo a la vista de día)
    env.lobos = [lobo]
    env._lobos_por_pos = {lobo.pos: lobo}

    # Al ver a IdA entra en persecución
    env.step("noop")
    assert lobo.persiguiendo is True

    # Si IdA entra en zona árida, el lobo abandona inmediatamente
    env.terreno[40][40] = ARIDA
    env.step("noop")
    assert lobo.persiguiendo is False

    # Volver a llanura y perder de vista durante 10 pasos -> abandona
    env.terreno[40][40] = LLANURA
    lobo.pos = (44, 40)
    env._lobos_por_pos = {lobo.pos: lobo}
    env.step("noop")
    assert lobo.persiguiendo is True

    # Alejar a IdA fuera de vista del lobo (distancia > 5)
    env.pos = (10, 10)
    for _ in range(9):
        env.step("noop")
        assert lobo.persiguiendo is True
    env.step("noop")
    assert lobo.persiguiendo is False


def test_lobo_rechaza_arida_al_deambular() -> None:
    env = _entorno_plano(ARIDA)
    env.pos = (10, 10)
    lobo = Lobo(id="lobo_1", pos=(50, 50), centro=(50, 50))
    env.lobos = [lobo]
    env._lobos_por_pos = {lobo.pos: lobo}

    movimientos = 0
    pasos = 400
    for _ in range(pasos):
        antes = lobo.pos
        env.paso = 50
        env._en_crepusculo_previo = False
        env._deambular_lobo(lobo)
        if lobo.pos != antes:
            movimientos += 1
            # Devolver al centro para mantenerlo rodeado de árida
            del env._lobos_por_pos[lobo.pos]
            lobo.pos = (50, 50)
            env._lobos_por_pos[lobo.pos] = lobo
    # Con rechazo 0.8, la tasa de entrada debe estar cerca de 0.20 (rango amplio para evitar falsos fallos)
    tasa = movimientos / pasos
    assert 0.10 <= tasa <= 0.32, f"tasa esperada ~0.20, obtenida {tasa:.3f}"


def test_lobo_ataque_cooldown_y_dormida() -> None:
    env = _entorno_plano(LLANURA)
    env.pos = (40, 40)
    lobo = Lobo(id="lobo_1", pos=(41, 40), centro=(41, 40))
    env.lobos = [lobo]
    env._lobos_por_pos = {lobo.pos: lobo}

    # Mordisco despierta: quita 3 de salud y pone espera de 5 pasos
    res1 = env.step("noop")
    assert res1["mordido"] is True
    assert env.salud == 6
    assert lobo.espera_mordisco == 5

    # Durante 4 pasos siguientes no muerde (espera baja 4 -> 3 -> 2 -> 1)
    for _ in range(4):
        lobo.pos = (41, 40)
        env._lobos_por_pos = {lobo.pos: lobo}
        r = env.step("noop")
        assert r["mordido"] is False

    # En el 5.º paso (espera llega a 0) vuelve a morder; probamos dormida -> doble daño (6) y despierta
    env.salud = 9
    env.energia = 4
    env.dormido = True
    lobo.pos = (41, 40)
    env._lobos_por_pos = {lobo.pos: lobo}
    res2 = env.step("noop")
    assert res2["mordido"] is True
    assert env.salud == 3
    assert env.dormido is False


# --- 4. Ciclo del día y vista diurna / nocturna / dormida --------------------

def test_ciclo_dia_y_vista() -> None:
    mundo = MundoPradera(lobos=1)
    mundo.reiniciar(31)

    # Día: paso 0..179
    mundo.env.paso = 0
    assert mundo.env.es_dia() is True
    assert mundo.env.es_crepusculo() is True   # amanecer 285..14
    assert mundo.env.radio_vista() == RADIO_DIA == 4
    assert mundo.env.radio_lobo() == RADIO_LOBO_DIA == 5
    obs_dia = mundo.observar()
    assert obs_dia.ambiente == {"luz": 1.0}
    assert len(obs_dia.cuerpo["casillas"]) == (2 * RADIO_DIA + 1) ** 2   # 81

    # Mediodía: no crepúsculo
    mundo.env.paso = 100
    assert mundo.env.es_dia() is True
    assert mundo.env.es_crepusculo() is False

    # Atardecer: 165..194
    mundo.env.paso = 179
    assert mundo.env.es_dia() is True
    assert mundo.env.es_crepusculo() is True

    # Noche: 180..299
    mundo.env.paso = 180
    assert mundo.env.es_dia() is False
    assert mundo.env.es_crepusculo() is True
    assert mundo.env.radio_vista() == RADIO_NOCHE == 2
    assert mundo.env.radio_lobo() == RADIO_LOBO_NOCHE == 3
    obs_noche = mundo.observar()
    assert obs_noche.ambiente == {"luz": 0.0}
    assert len(obs_noche.cuerpo["casillas"]) == (2 * RADIO_NOCHE + 1) ** 2   # 25

    mundo.env.paso = 240
    assert mundo.env.es_dia() is False
    assert mundo.env.es_crepusculo() is False

    mundo.env.paso = 285
    assert mundo.env.es_crepusculo() is True
    assert (285 + 15) % DURACION_DIA == 0

    # Dormida: no ve nada
    mundo.env.dormido = True
    obs_dormida = mundo.observar()
    assert obs_dormida.dormido is True
    assert obs_dormida.entidades == []
    assert obs_dormida.cuerpo["casillas"] == {}


# --- 5. Necesidades, sueño y muerte ------------------------------------------

def test_necesidades_y_sueno() -> None:
    env = _entorno_plano(LLANURA)
    env.pos = (40, 40)

    # Despierta 60 pasos: agua baja 3 (cada 20), comida baja 2 (cada 30), energía baja 2 (cada 30)
    for _ in range(60):
        env.step("noop")
    assert env.agua == MAX_NECESIDAD - 3
    assert env.comida == MAX_NECESIDAD - 2
    assert env.energia == MAX_NECESIDAD - 2
    assert env.salud == MAX_NECESIDAD

    # Dormir recupera energía (+1 cada 10 pasos) y despierta al llegar a 9 (20 pasos para subir 2)
    env.step("sleep")
    assert env.dormido is True
    for _ in range(19):
        env.step("noop")
    assert env.energia == MAX_NECESIDAD
    assert env.dormido is False

    # Muerte por sed cuando agua llega a 0
    env.agua = 0
    env.comida = 9
    env.energia = 9
    env.salud = 1
    env._acc_dano = 0
    for _ in range(10):
        env.step("noop")
    assert env.terminado is True
    assert env.salud == 0
    assert env.causa_muerte == "sed"


def test_necesidades_dormida_y_curacion() -> None:
    env = _entorno_plano(LLANURA)
    env.pos = (40, 40)
    env.salud = 6
    env.energia = 1
    env._acc_hambre = 0
    env._acc_sed = 0
    env._acc_cura = 0
    env.dormido = True

    # 40 pasos dormida: sed baja 1 (umbral 40), hambre no baja aún (40 < 60), salud cura +3 (hasta 9)
    for _ in range(40):
        if not env.dormido:
            env.energia = 1
            env.dormido = True
        env.step("noop")
    assert env.agua == MAX_NECESIDAD - 1
    assert env.comida == MAX_NECESIDAD
    assert env.salud == MAX_NECESIDAD


def test_lobo_baja_a_orilla_en_crepusculo() -> None:
    env = _entorno_plano(LLANURA)
    env.pos = (90, 90)
    # Colocar gradiente de dist_agua hacia x=20 (orilla en x=20)
    for x in range(LADO_MAPA):
        for y in range(LADO_MAPA):
            env.dist_agua[x][y] = abs(x - 20)
            if x == 20:
                env.terreno[x][y] = ORILLA
    lobo = Lobo(id="lobo_1", pos=(30, 50), centro=(30, 50))
    env.lobos = [lobo]
    env._lobos_por_pos = {lobo.pos: lobo}

    env.paso = 164   # justo antes del atardecer (165..194)
    env._en_crepusculo_previo = False
    dist_inicial = env.dist_agua[lobo.pos[0]][lobo.pos[1]]
    for _ in range(10):
        env.step("noop")
    assert env.dist_agua[lobo.pos[0]][lobo.pos[1]] < dist_inicial


def test_registro_guionizado_completo() -> None:
    """B.2: agente guionizado (sin IdA) que recorre todos los registros de medidas."""
    env = _entorno_plano(LLANURA)
    env.paso = 0
    env.comida = 9
    env.agua = 9
    env.energia = 9
    env.salud = 9
    env._acc_hambre = 0
    env._acc_sed = 0
    env._acc_energia_baja = 0

    # Dos manchas separadas: mancha 0 en (40, 41) [visible al nacer desde (40, 40)],
    # mancha 1 en (60, 40) [fuera de vista y nunca vista antes].
    a1 = Arbusto(id="arbusto_1", pos=(40, 41), mancha_id=0, bayas_ref=5, paso_ref=0)
    a2 = Arbusto(id="arbusto_2", pos=(60, 40), mancha_id=1, bayas_ref=5, paso_ref=0)
    env.arbustos = {a1.pos: a1, a2.pos: a2}
    env.manchas = {0: [a1], 1: [a2]}
    env.pos = (40, 40)
    env.orientacion = (0, 1)
    vis = env._arbustos_visibles_ids()
    env._visibles_al_partir = set(vis)
    env._arbustos_vistos_en_vida = set(vis)
    env._vistos_antes_del_recorrido = set(vis)

    # 1. Vaciar arbusto_1 (5 bocados seguidos -> 1 sola llegada a la vista)
    for _ in range(5):
        assert env.step("do")["comio"] is True
    assert env.registro["bayas_comidas"] == 5
    assert env.registro["llegadas_a_la_vista"] == 1
    assert env.registro["descubrimientos"] == 0
    assert env.registro["vueltas_a_lo_recordado"] == 0
    paso_mancha0_agotada = env.paso

    # 2. Interactuar con arbusto_1 vacío -> 1 visita en vano
    assert env.step("do")["comio"] is False
    assert env.registro["interacciones_arbusto_vacio"] == 1

    # 3. Caminar hasta arbusto_2 (nunca visto antes) y comer 1 baya -> descubrimiento + tiempo siguiente comida
    for _ in range(19):
        env.step("move_right")
    assert env.pos == (59, 40)
    assert env.step("do")["comio"] is True
    assert env.registro["bayas_comidas"] == 6
    assert env.registro["descubrimientos"] == 1
    assert env.registro["tiempos_siguiente_comida"] == [env.paso - paso_mancha0_agotada]

    # 4. Esperar a que arbusto_1 reponga 1 baya (60 pasos desde paso 0) y volver a él -> vuelta a lo recordado
    for _ in range(40):
        env.step("noop")
    for _ in range(19):
        env.step("move_left")
    assert env.pos == (40, 40)
    env.step("move_down")   # gira hacia (40, 41) sin pisar arbusto_1
    assert env.step("do")["comio"] is True
    assert env.registro["bayas_comidas"] == 7
    assert env.registro["vueltas_a_lo_recordado"] == 1
    assert len(env.registro["llegadas_arbusto_con_bayas"]) == 3
    tipos = [e["tipo"] for e in env.registro["llegadas_arbusto_con_bayas"]]
    assert tipos == ["a_la_vista", "descubrimiento", "vuelta_a_lo_recordado"]

    # 5. Comprobar gasto de alimentación (despierta + dormida) y suma_alimentacion_despierta
    # Llevamos 5+1+19+1+40+19+1+1 = 87 pasos despierta -> floor(87 / 30) = 2 gastos despierta
    assert env.registro["pasos_despierta"] == 87
    assert env.registro["gasto_alimentacion_despierta"] == 2
    assert env.registro["gasto_alimentacion_dormida"] == 0
    assert env.registro["gasto_alimentacion"] == 2
    assert env.registro["suma_alimentacion_despierta"] > 0

    # Dormir 60 pasos (recargando sueño si se despierta): 27 pasos despierta sobrantes -> 3 pasos más para completar 30
    env.energia = 1
    env.step("sleep")   # paso 88 (despierta al ejecutar)
    for _ in range(60):
        if not env.dormido:
            env.energia = 1
            env.dormido = True
        env.step("noop")
    assert env.registro["gasto_alimentacion_dormida"] >= 1
    assert env.registro["gasto_alimentacion"] == (
        env.registro["gasto_alimentacion_despierta"] + env.registro["gasto_alimentacion_dormida"]
    )


def test_determinismo_entre_procesos() -> None:
    """B.3: la misma semilla en dos procesos Python distintos da el mismo hash (semillas 31-33)."""
    codigo = (
        "import hashlib, json, random, sys; "
        "from ida.mundos.pradera import MundoPradera; "
        "from ida.mundos.pradera.entorno import ACCIONES; "
        "s = int(sys.argv[1]); "
        "m = MundoPradera(); m.reiniciar(s); r = random.Random(s * 1009 + 7); tr = []; "
        "exec('while not m.terminado():\\n m.observar()\\n m.ejecutar_primitivas([r.choice(ACCIONES)])\\n "
        "tr.append((m.env.paso, m.env.pos, m.env.comida, m.env.agua, m.env.energia, m.env.salud, m.env.dormido))'); "
        "print(hashlib.sha256(json.dumps({'tr': tr, 'd': m.diagnostico()}, sort_keys=True).encode()).hexdigest())"
    )
    env_proc = dict(os.environ)
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    env_proc["PYTHONPATH"] = raiz
    for semilla in (31, 32, 33):
        p1 = subprocess.run([sys.executable, "-c", codigo, str(semilla)], capture_output=True, text=True, check=True, env=env_proc)
        p2 = subprocess.run([sys.executable, "-c", codigo, str(semilla)], capture_output=True, text=True, check=True, env=env_proc)
        h1, h2 = p1.stdout.strip(), p2.stdout.strip()
        assert len(h1) == 64
        assert h1 == h2


# --- 6. Determinismo con agente aleatorio (hash) -----------------------------

def test_determinismo_agente_aleatorio() -> None:
    def correr(semilla: int) -> str:
        env = EntornoPradera()
        env.reiniciar(semilla)
        rng = random.Random(semilla + 1000)
        traza = []
        for _ in range(300):
            if env.terminado:
                break
            a = rng.choice(ACCIONES)
            env.step(a)
            traza.append((env.paso, env.pos, env.comida, env.agua, env.energia, env.salud, env.dormido))
        datos = json.dumps({"traza": traza, "reg": env.registro}, sort_keys=True)
        return hashlib.sha256(datos.encode("utf-8")).hexdigest()

    assert correr(31) == correr(31)
    assert correr(31) != correr(32)


# --- 7. Contrato del adaptador con los demás mundos --------------------------

def test_contrato_adaptador_pradera() -> None:
    clase = cargar("pradera")
    assert clase is MundoPradera

    # Opciones válidas
    ops = clase.opciones()
    for d in ops:
        assert validar_declaracion(d) == []
        assert convertir(ops, {d["nombre"]: d["defecto"]}) == {d["nombre"]: d["defecto"]}

    # Sin escena (hereda None), con manual por defecto (3 hechos), Perfil congelado
    mundo = MundoPradera()
    assert mundo.escena() is None
    assert len(mundo.manual().get("hechos", [])) == 3
    assert mundo.perfil is PERFIL_PRADERA
    assert mundo.perfil.rasgos_declarados == ()
    assert mundo.perfil.duerme is True

    # Trinquete D18: 0 piezas propias de ida.mundos.pradera
    mundo.reiniciar(31)
    org = Organismo(mundo, crear_sistemas(), Arquetipo(), Memoria(), Azar(31))
    propias = [
        type(c).__name__
        for c in org.montados()
        if type(c).__module__.startswith("ida.mundos.pradera")
    ]
    assert propias == []

    # Comprobar interfaz unos pocos pasos sin mirar conducta
    for _ in range(5):
        if mundo.terminado():
            break
        org.latir()
    assert mundo.error_posicion() == 0
    diag = mundo.diagnostico()
    for clave in (
        "pasos",
        "pasos_despierta",
        "pasos_dormida",
        "bayas_comidas",
        "llegadas_arbusto_con_bayas",
        "vueltas_a_lo_recordado",
        "descubrimientos",
        "llegadas_a_la_vista",
        "interacciones_arbusto_vacio",
        "tiempos_siguiente_comida",
        "gasto_alimentacion",
        "gasto_alimentacion_despierta",
        "gasto_alimentacion_dormida",
        "suma_alimentacion_despierta",
        "causa_muerte",
    ):
        assert clave in diag


def test_manual_pradera() -> None:
    """Con manual=True (defecto) carga exactamente los tres hechos citados; con manual=False, ninguno."""
    m_con = MundoPradera()
    man = m_con.manual()
    hechos = man["hechos"]
    assert len(hechos) == 3
    triples = {(h["sujeto"], h["relacion"], h.get("necesidad")) for h in hechos}
    assert triples == {
        ("rio", "NUTRITIVO", "sed"),
        ("arbusto_con_bayas", "NUTRITIVO", "hambre"),
        ("lobo", "PELIGROSO", None),
    }
    # Cada cita literal aparece en la especificación congelada
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(raiz, "docs", "propuestas", "pradera.md"), encoding="utf-8") as f:
        espec = f.read()
    for h in hechos:
        assert h["cita"] in espec
        if "cita_necesidad" in h:
            assert h["cita_necesidad"] in espec

    # Aplicado a Memoria, los tres hechos quedan registrados
    from ida.nucleo.vocabulario import Relacion

    mem = Memoria()
    assert mem.aplicar_manual(man) == 3
    assert ("rio", Relacion.NUTRITIVO) in mem.saber
    assert ("arbusto_con_bayas", Relacion.NUTRITIVO) in mem.saber
    assert ("lobo", Relacion.PELIGROSO) in mem.saber

    # Sin la opción (manual=False): ningún hecho
    m_sin = MundoPradera(manual=False)
    assert m_sin.manual() == {}
    assert Memoria().aplicar_manual(m_sin.manual()) == 0


def test_registro_entre_ultimo_recurso_y_muerte() -> None:
    """Encargo 38 (paso 2): pasos desde último trago/baya hasta muerte y re-entradas en la ventana."""
    # Caso 1: muerte por sed tras beber, saliendo y volviendo a meter el río en la ventana 2 veces
    env = _entorno_plano(LLANURA)
    env.paso = 0
    env.terreno[41][40] = RIO
    env.pos = (40, 40)
    env.orientacion = (1, 0)
    env.agua = 5
    env.comida = 9
    env.energia = 9
    env.salud = 1

    assert env.step("do")["bebio"] is True   # paso 1: último trago
    assert env.registro["paso_ultimo_trago"] == 1

    # Alejarse 5 casillas al oeste (río en x=41 sale de radio 4 al llegar a x=36) y volver 2 veces
    for _ in range(2):
        for _ in range(5):
            env.step("move_left")   # llega a x=35 (dist 6 > 4 -> fuera de vista)
        for _ in range(5):
            env.step("move_right")  # vuelve a x=40 (dist 1 <= 4 -> entra en vista)

    # Forzar sed a 0 y dejar morir de sed en 10 pasos
    env.agua = 0
    env.salud = 1
    env._acc_dano = 0
    for _ in range(10):
        env.step("noop")
    assert env.terminado is True
    assert env.causa_muerte == "sed"
    mn = env.registro["muerte_necesidad"]
    assert mn == {
        "necesidad": "sed",
        "pasos_desde_ultimo": env.paso - 1,
        "volvio_a_entrar": True,
        "entradas_ventana": 2,
    }

    # Caso 2: muerte por sed sin haber bebido nunca -> "nunca"
    env2 = _entorno_plano(LLANURA)
    env2.pos = (40, 40)
    env2.agua = 0
    env2.salud = 1
    env2._acc_dano = 0
    for _ in range(10):
        env2.step("noop")
    assert env2.causa_muerte == "sed"
    assert env2.registro["muerte_necesidad"] == {
        "necesidad": "sed",
        "pasos_desde_ultimo": "nunca",
        "volvio_a_entrar": False,
        "entradas_ventana": 0,
    }

    # Caso 3: muerte por hambre tras comer, sin volver a ver bayas
    env3 = _entorno_plano(LLANURA)
    env3.paso = 0
    arb = Arbusto(id="arbusto_1", pos=(41, 40), mancha_id=0, bayas_ref=5, paso_ref=0)
    env3.arbustos = {arb.pos: arb}
    env3.manchas = {0: [arb]}
    env3.pos = (40, 40)
    env3.orientacion = (1, 0)
    env3.comida = 5
    env3.salud = 1
    assert env3.step("do")["comio"] is True   # paso 1: última baya
    for _ in range(6):
        env3.step("move_left")   # sale de vista y no vuelve
    env3.comida = 0
    env3.salud = 1
    env3._acc_dano = 0
    for _ in range(10):
        env3.step("noop")
    assert env3.causa_muerte == "hambre"
    assert env3.registro["muerte_necesidad"] == {
        "necesidad": "hambre",
        "pasos_desde_ultimo": env3.paso - 1,
        "volvio_a_entrar": False,
        "entradas_ventana": 0,
    }


def _entorno_dos_manchas(bayas_a1: int) -> tuple:
    """Llanura plana con IdA en (40, 40) mirando a (40, 41), un arbusto a1 en (40, 41) (mancha 0) y otro a2 lejos, en
    (60, 40) (mancha 1, fuera de la vista). Lo visible al empezar, como al nacer."""
    env = _entorno_plano(LLANURA)
    env.paso = 0
    env.comida = env.agua = env.energia = env.salud = 9
    env._acc_hambre = env._acc_sed = env._acc_energia_baja = 0
    a1 = Arbusto(id="arbusto_1", pos=(40, 41), mancha_id=0, bayas_ref=bayas_a1, paso_ref=0)
    a2 = Arbusto(id="arbusto_2", pos=(60, 40), mancha_id=1, bayas_ref=5, paso_ref=0)
    env.arbustos = {a1.pos: a1, a2.pos: a2}
    env.manchas = {0: [a1], 1: [a2]}
    env.pos = (40, 40)
    env.orientacion = (0, 1)
    vis = env._arbustos_visibles_ids()
    env._visibles_al_partir = set(vis)
    env._arbustos_vistos_en_vida = set(vis)
    env._vistos_antes_del_recorrido = set(vis)
    return env, a1, a2


def test_visitas_en_vano_distinguen_lo_recordado() -> None:
    """Encargo 43, A.3 (guionizado, sin IdA): una visita en vano cuenta como «recordada» con la definición de la vuelta a lo
    recordado (el arbusto se vio antes en esta vida y no estaba a la vista al empezar el recorrido); si no, «no
    recordada». Las dos suman el total."""
    env, a1, _ = _entorno_dos_manchas(bayas_a1=1)
    assert env.step("do")["comio"] is True                 # vacía a1 (su única baya): llegada a la vista
    assert env.step("do")["comio"] is False                # a1 vacío, a la vista al empezar el recorrido: no recordado
    assert env.registro["interacciones_arbusto_vacio_no_recordado"] == 1
    assert env.registro["interacciones_arbusto_vacio_recordado"] == 0
    for _ in range(19):                                    # a (59, 40): a1 sale de la vista
        env.step("move_right")
    assert env.step("do")["comio"] is True                 # come de a2: descubrimiento; nuevo recorrido sin a1 a la vista
    for _ in range(19):                                    # vuelve a (40, 40): a2 sale de la vista
        env.step("move_left")
    assert env.pos == (40, 40)
    env.step("move_down")                                  # gira hacia a1 sin pisarlo
    assert a1.bayas(env.paso, env.reposicion) == 0         # menos de 60 pasos: sigue vacío
    assert env.step("do")["comio"] is False                # a1 recordado y vacío: visita en vano recordada
    assert env.registro["interacciones_arbusto_vacio_recordado"] == 1
    assert env.registro["interacciones_arbusto_vacio_no_recordado"] == 1
    assert env.registro["interacciones_arbusto_vacio"] == 2
    tipos = [e["tipo"] for e in env.registro["llegadas_arbusto_con_bayas"]]
    assert tipos == ["a_la_vista", "descubrimiento"]


def test_tiempo_hasta_la_siguiente_comida_con_una_mancha_de_varios_arbustos() -> None:
    """Encargo 43, A.2 (guionizado, sin IdA): el registro del tiempo hasta la siguiente comida funciona con una mancha de
    varios arbustos, como las del mapa (3 a 6): solo cuenta cuando los arbustos de la mancha están todos vacíos a la vez,
    y no antes."""
    env = _entorno_plano(LLANURA)
    env.paso = 0
    env.comida = 5
    env.agua = env.energia = env.salud = 9
    env._acc_hambre = env._acc_sed = env._acc_energia_baja = 0
    m0 = [Arbusto(id=f"arbusto_{i}", pos=p, mancha_id=0, bayas_ref=1, paso_ref=0)
          for i, p in enumerate(((40, 41), (41, 40), (39, 40)))]
    lejos = Arbusto(id="arbusto_9", pos=(60, 40), mancha_id=1, bayas_ref=5, paso_ref=0)
    env.arbustos = {a.pos: a for a in (*m0, lejos)}
    env.manchas = {0: list(m0), 1: [lejos]}
    env.pos = (40, 40)
    env.orientacion = (0, 1)
    assert env.step("do")["comio"] is True                 # (40, 41) vacío; quedan 2 arbustos con bayas en la mancha
    env.step("move_right")                                 # gira hacia (41, 40) sin pisarlo
    assert env.step("do")["comio"] is True
    assert env.registro["tiempos_siguiente_comida"] == [] and env._paso_mancha_agotada is None
    env.step("move_left")                                  # gira hacia (39, 40)
    assert env.step("do")["comio"] is True                 # el último: la mancha queda agotada
    agotada = env.paso
    assert env._paso_mancha_agotada == agotada
    env.step("move_right")                                 # gira hacia (41, 40), vacío
    env.step("move_up")                                    # (40, 39)
    for _ in range(20):                                    # rodea la mancha hasta (59, 40)
        env.step("move_right") if env.pos[0] < 59 else env.step("move_down")
    while env.pos[1] < 40:
        env.step("move_down")
    assert env.pos == (59, 40)
    env.step("move_right")                                 # gira hacia el arbusto lejano
    assert env.step("do")["comio"] is True
    assert env.registro["tiempos_siguiente_comida"] == [env.paso - agotada]
