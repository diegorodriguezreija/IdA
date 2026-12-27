"""Pruebas mínimas reproducibles de los hallazgos de la auditoría del núcleo v2.

Se ejecutan sobre ``origin/nucleo/sueno-ineludible`` sin modificar ``ida/``:
    ..\\IdA\\.venv\\Scripts\\python.exe -m pytest -q auditoria/test_hallazgos_v2.py
o directamente:
    ..\\IdA\\.venv\\Scripts\\python.exe auditoria/test_hallazgos_v2.py
"""

from __future__ import annotations

import dataclasses
import math
import os
import sys
from typing import Any, Dict

import pytest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from ida.core.latido import Organismo
from ida.core.memoria.valor_actos import SECCION, ValorActos, impulso
from ida.cuerpos.cuadricula import Cuadricula
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.nucleo.mundo import Efecto, Entidad, Mundo, Necesidad, Observacion, Perfil, Registro
from ida.nucleo.vocabulario import Verbo
from ida.s1.reaccionar.valor_presente import SECCION_PELIGRO, empuje_defensa
from ida.sistemas import crear_sistemas

EQUILIBRADO = {
    "apertura": 0.5,
    "responsabilidad": 0.5,
    "neuroticismo": 0.5,
    "extraversion": 0.5,
    "umbral_miedo": 0.6,
}


def _nacer_v2(mundo: Mundo, semilla: int = 7050, legado: Dict[str, Any] | None = None, sin: tuple[str, ...] = ()) -> Organismo:
    mundo.perfil = dataclasses.replace(mundo.perfil, nucleo="v2", nucleo_sin=sin)
    mundo.reiniciar(semilla)
    mem = Memoria(mundo.perfil.memoria)
    if legado:
        mem.heredar(legado, mundo.perfil.mecanismos.tasa_herencia)
    org = Organismo(mundo, crear_sistemas(mundo.perfil), Arquetipo(linaje="Audit", **EQUILIBRADO), mem, Azar(semilla))
    org.ops_por_ms = 40.0
    return org


# ---------------------------------------------------------------------------
# FALLO 1: Ceguera al daño sufrido al dormirse / durante el sueño + trampa mortal con sueño ineludible
# ---------------------------------------------------------------------------

def test_fallo1a_dano_al_dormirse_se_pierde_en_valor_presente():
    """ida/s1/reaccionar/valor_presente.py:163-167
    Al elegir DORMIR con un agente en ``cerca``, el mordisco recibido en ese paso llega al latido siguiente con
    ``ctx.soma.dormido == True``: ``ValorPresente.aprender`` salta ``sec.contacto`` y sobreescribe ``sec.previo[0]``
    con la vitalidad ya reducida. El daño jamás se aprende."""
    from ida.mundos.minimo import MundoMinimo

    m = MundoMinimo(tamano=9, depredadores=1, comida=2)
    org = _nacer_v2(m, semilla=7050)
    # Colocamos al lobo adyacente y forzamos energía agotada (<= 5) para que pida DORMIR ineludible.
    m.pos = (4, 4)
    m.lobos[0]["pos"] = (4, 5)
    org.soma.energia = 4.0

    # Latido 1: ve al lobo en cerca=["lobo"], duerme por sueño ineludible, y en ejecutar() el lobo muerde (-8 vit).
    o1 = org.latir()
    assert o1.ev("Repertorio")["repertorio"].carga["cerca"] == ["lobo"]
    assert o1.notas.get("elegido") == "dormir"
    assert org.soma.dormido is True
    assert org.soma.vitalidad < 100.0  # recibió el mordisco al dormirse

    # Latido 2: entra dormido; ValorPresente.aprender salta contacto() y machaca previo[0] con la vitalidad ya baja.
    org.latir()
    peligro = org.memoria.seccion(SECCION_PELIGRO)
    assert peligro.dano.get("lobo", 0.0) == 0.0  # ¡0 miedo aprendido tras ser mordido a bocajarro!


def test_fallo1b_pradera_mordisco_durmiendo_no_ensena_peligro_y_repite_sueno_ineludible_hasta_morir():
    """ida/mundos/pradera/adaptador.py:199-216 + ida/s1/reaccionar/valor_presente.py:165,176 + ida/core/latido.py:184
    En la pradera, ``observar()`` devuelve ``entidades=[]`` mientras duerme. Si un lobo estaba a 3 casillas al dormirse
    (fuera de ``CERCA_AGENTE=2``), se acerca durmiendo y muerde (-66,7 % vitalidad, despertándola):
    1) al despertar junto al lobo, ``Peligro`` aprende 0,0 porque ``sec.previo`` tenía ``cerca=[]``;
    2) como la energía sigue en 0 (sube cada 10 pasos y el lobo mordió antes), ``ineludible`` le prohíbe huir y la
       obliga a volver a dormirse a los pies del lobo, que la remata 5 pasos después."""
    from ida.mundos.pradera import MundoPradera
    from ida.mundos.pradera.entorno import LLANURA

    m = MundoPradera(lobos=1, manual=False)
    org = _nacer_v2(m, semilla=7050)

    # Despejamos un claro llano para aislar la mecánica exacta sin obstáculos.
    cx, cy = 48, 48
    for x in range(cx - 6, cx + 7):
        for y in range(cy - 6, cy + 7):
            m.env.terreno[x][y] = LLANURA
            m.env.arbustos.pop((x, y), None)
    m.env.pos = (cx, cy)
    m.odometria.nacer()
    lobo = m.env.lobos[0]
    m.env._lobos_por_pos.clear()
    lobo.pos = (cx + 3, cy)  # distancia 3 (> CERCA_AGENTE = 2), dentro de RADIO_LOBO_DIA = 5
    lobo.espera_mordisco = 0
    m.env._lobos_por_pos[lobo.pos] = lobo
    m.env.energia = 0  # agotada -> sueño ineludible

    # Forzamos que el lobo avance directo hacia IdA sin azar de persecución.
    m.env.rng.random = lambda: 0.0  # type: ignore[method-assign]

    # Paso 1: IdA se duerme con el lobo a distancia 3 (cerca=[]); el lobo avanza a distancia 2.
    o1 = org.latir()
    assert o1.notas.get("ineludible") is True and o1.notas.get("elegido") == "dormir"
    assert o1.ev("Repertorio")["repertorio"].carga["cerca"] == []

    # Paso 2 (dormida): el lobo avanza a distancia 1; observar() oculta entidades durante el sueño.
    org.latir()
    assert m.env.dormido is True

    # Paso 3 (dormida): el lobo está a distancia 1 y MUERDE por doble daño (6 de 9) y DESPIERTA a IdA.
    org.latir()
    assert m.env.dormido is False
    assert m.env.salud == 3  # perdió 6/9 (66,7 %) de salud
    assert m.env.energia == 0  # aún no pasaron 10 pasos dormida: energía sigue en 0

    # Paso 4 (despierta con el lobo a distancia 1):
    # (a) ValorPresente.aprender corre, pero sec.previo tenía cerca=[] -> aprende 0.0 de daño del lobo.
    # (b) Aunque el lobo está contiguo, energia == 0 <= 5 dispara sueño ineludible y la obliga a DORMIRSE OTRA VEZ.
    o4 = org.latir()
    peligro = org.memoria.seccion(SECCION_PELIGRO)
    assert "lobo" in o4.ev("Repertorio")["repertorio"].carga["cerca"]
    assert peligro.dano.get("lobo", 0.0) == 0.0, "No aprendió ningún miedo tras perder 66,7 % de salud por mordisco"
    assert o4.notas.get("ineludible") is True and o4.notas.get("elegido") == "dormir", "Ineludible impide huir del lobo"

    # Caso mortal directo: si entra al sueño con salud <= 6 y el lobo a distancia 3 se acerca y la mata durmiendo,
    # muere devorada y su legado también hereda dano["lobo"] == 0.0.
    m2 = MundoPradera(lobos=1, manual=False)
    org2 = _nacer_v2(m2, semilla=7050)
    for x in range(cx - 6, cx + 7):
        for y in range(cy - 6, cy + 7):
            m2.env.terreno[x][y] = LLANURA
            m2.env.arbustos.pop((x, y), None)
    m2.env.pos = (cx, cy)
    m2.odometria.nacer()
    lobo2 = m2.env.lobos[0]
    m2.env._lobos_por_pos.clear()
    lobo2.pos = (cx + 3, cy)
    lobo2.espera_mordisco = 0
    m2.env._lobos_por_pos[lobo2.pos] = lobo2
    m2.env.energia = 0
    m2.env.salud = 6
    m2.env.rng.random = lambda: 0.0  # type: ignore[method-assign]
    org2.vivir(10)
    assert not org2.soma.esta_vivo and m2.env.causa_muerte == "lobo"
    assert org2.memoria.legado(org2.ciclo).get(SECCION_PELIGRO, {}).get("lobo", 0.0) == 0.0


# ---------------------------------------------------------------------------
# FALLO 2: Despertar ciego en Organismo.latir ([0, 0, 0] en TribunalV2) + bucle con sueño ineludible
# ---------------------------------------------------------------------------

def test_fallo2_despertar_por_alarma_omite_s1_s2_s3_y_sortea_a_ciegas_en_bucle():
    """ida/core/latido.py:165-185, 380-392 + ida/core/actuar/tribunal_v2.py:42-79
    Cuando ``obs.dormido`` es ``None`` (``minimo``, ``archivos``), ``_dormir`` despierta al soma poniendo
    ``soma.dormido = False`` después de haber entrado en la rama ``if soma.dormido:``, de modo que S1, S2 y S3 no
    corren, no hay piezas ``ValorActo``, todas las valoraciones valen ``[0, 0, 0]`` y ``TribunalV2`` elige al azar
    uniforme ignorando pesos y peligro. Si además ``descanso <= 5`` y ``alimentacion <= 15``, alterna dormir forzado
    y azar ciego."""
    from ida.mundos.minimo import MundoMinimo

    legado = {
        SECCION: {"comer:baya|sesgo": 2.0, "comer:seta|sesgo": -2.0, "dormir|sesgo": -2.0},
        SECCION_PELIGRO: {"lobo": 1.0},
    }
    m = MundoMinimo(tamano=9, depredadores=1, comida=1)
    org = _nacer_v2(m, semilla=7050, legado=legado)
    m.pos = (4, 4)
    # Ponemos una baya y una seta adyacentes, y al lobo adyacente (peligro = 0.8 * 1.0 >= 0.6 -> alarma).
    baya_id = next(k for k, v in m.cosas.items() if v["clase"] == "baya")
    seta_id = next(k for k, v in m.cosas.items() if v["clase"] == "seta")
    m.cosas[baya_id]["pos"] = (4, 3)
    m.cosas[seta_id]["pos"] = (3, 4)
    m.lobos[0]["pos"] = (5, 4)

    # Forzamos el estado de agotamiento + hambre crítica a la vez (descanso=0.5 <= 5.0, alimentacion=14.0 <= 15.0).
    org.soma.descanso = 0.5
    org.soma.alimentacion = 14.0

    # Latido 1 (despierto): pese al lobo pegado y al hambre crítica, ineludible fuerza DORMIR sin sorteo.
    o1 = org.latir()
    assert o1.notas.get("ineludible") is True and o1.notas.get("elegido") == "dormir"
    assert org.soma.dormido is True

    # Latido 2 (entra dormido; metabolismo sube descanso 0.5 -> 4.5 <= 5.0; _dormir despierta por alarma):
    # S1, S2 y S3 NO corren -> ValorActo vacío -> TODAS las valoraciones son [0.0, 0.0, 0.0] (ignora +2.0 y -2.0).
    o2 = org.latir()
    assert o2.notas.get("despierta") == "alarma"
    assert o2.ev("ValorActo") == {}
    vals = o2.notas["valoraciones"]
    assert vals["comer:baya"] == [0.0, 0.0, 0.0]
    assert vals["comer:seta"] == [0.0, 0.0, 0.0]
    assert all(fila == [0.0, 0.0, 0.0] for fila in vals.values())

    # Latido 3 (si en el sorteo ciego del latido 2 no eligió dormir y sigue vivo con descanso 4.5 - 0.3 = 4.2 <= 5.0):
    # ¡ineludible vuelve a forzar DORMIR otra vez!
    if org.soma.esta_vivo and not org.soma.dormido:
        o3 = org.latir()
        assert o3.notas.get("ineludible") is True and o3.notas.get("elegido") == "dormir"


# ---------------------------------------------------------------------------
# FALLO 3: Desalineación confort=60 vs despertar=100 y APRIETA=0.5 envenena dormir|sesgo < 0
# ---------------------------------------------------------------------------

def test_fallo3_dormir_con_energia_sobre_confort_da_recompensa_negativa_y_envenena_sesgo():
    """ida/mundos/pradera/perfil.py:24 + entorno.py:875 + ida/core/memoria/valor_actos.py:73,251
    Con ``confort=60`` para ``cansancio`` y despertar obligatorio en ``energia=9`` (100), dormir desde ``energia >= 6``
    (o incluso moderada) no lleva el rasgo ``siento:cansancio`` (solo ``deficit > 0,5``, ``energia <= 2``), produce 0
    alivio de cansancio en los últimos 30 pasos obligatorios de sueño mientras suben hambre y sed, y deja ``dormir|sesgo``
    estrictamente negativo."""
    from ida.mundos.pradera import MundoPradera
    from ida.mundos.pradera.entorno import LLANURA

    m = MundoPradera(lobos=1, manual=False)
    org = _nacer_v2(m, semilla=7050, legado={SECCION: {"dormir|sesgo": 0.5}})
    # Alejamos al lobo para medir solo el metabolismo limpio del sueño.
    m.env._lobos_por_pos.clear()
    m.env.lobos[0].pos = (0, 0)
    m.env._lobos_por_pos[(0, 0)] = m.env.lobos[0]
    m.env.terreno[48][48] = LLANURA
    m.env.pos = (48, 48)
    m.env.energia = 6  # 66,7 % (>= 60 % -> deficit cansancio = 0.0, pero < 9 -> el mundo obliga a dormir 30 pasos)
    m.env._acc_sed = 15  # estado normal tras 8 pasos despierto: en 30 pasos dormido baja 1 de agua (r < 0)

    o1 = org.latir()
    assert o1.notas["elegido"] == "dormir"
    assert "siento:cansancio" not in o1.ev("Repertorio")["repertorio"].carga["rasgos"]

    # Avanza hasta el latido en que el mundo la despierta (energia=9): en ESE mismo latido ValorActos cierra el sueño.
    onda_desp = o1
    while org.soma.dormido:
        onda_desp = org.latir()
    sec = org.memoria.seccion(SECCION)
    assert onda_desp.notas["error_v2"] < 0.0
    assert sec.peso("dormir", "sesgo") < 0.5  # bajó el peso global de dormir


# ---------------------------------------------------------------------------
# FALLO 4: Crafter en v2: constantes vitales como objetos llevados, cobijo solar y defensa innata sin ataque
# ---------------------------------------------------------------------------

def test_fallo4_crafter_v2_contamina_llevo_impulso_cobijo_y_empuja_tocar_zombi_sin_atacar():
    """ida/mundos/crafter/adaptador.py:227,345,456,527 + repertorio.py:218 + motor.py:111,218 + valor_presente.py:124,183
    1) ``obs.inventario`` mete ``health``, ``food``, ``drink`` y ``energy`` como rasgos ``llevo:*`` en S2, contexto y firma.
    2) ``impulso`` suma ``cobijo`` (= ``daylight``), castigando la puesta de sol hasta -0,98 sin control del agente.
    3) Con un zombi contiguo y daño aprendido, ``Repertorio`` no ofrece ``atacar:zombi`` y ``ValorPresente`` suma +0,25
       de defensa innata a ``tocar:zombi`` (``Verbo.MOVER``), que ejecuta ``move_*`` sin ``do`` y no golpea al zombi."""
    pytest.importorskip("crafter")
    from ida.mundos.crafter import MundoCrafter
    from crafter import objects

    m = MundoCrafter(longitud=200)
    org = _nacer_v2(m, semilla=7050, legado={SECCION_PELIGRO: {"zombi": 0.4}})

    # Colocamos un zombi adyacente al este del jugador para inspeccionar el repertorio y la acción.
    px, py = int(m.jugador.pos[0]), int(m.jugador.pos[1])
    w = m.env._world
    _, obj_este = w[(px + 1, py)]
    if obj_este is not None:
        w.remove(obj_este)
    w[(px + 1, py)] = "grass"
    zombi = objects.Zombie(w, (px + 1, py), m.jugador)
    w.add(zombi)
    salud_zombi_antes = zombi.health

    onda = org.latir()
    rep = onda.ev("Repertorio")["repertorio"].carga

    # 4a: Las 4 constantes vitales del jugador aparecen como objetos llevados en la mano.
    llevo = [r for r in rep["rasgos"] if r.startswith("llevo:")]
    assert {"llevo:health", "llevo:food", "llevo:drink", "llevo:energy"} <= set(llevo)
    assert {"llevo:health", "llevo:food", "llevo:drink", "llevo:energy"} <= set(rep["contexto"])

    # 4b: El impulso depende directamente de la luz del sol (cobijo).
    imp_dia = impulso(m.perfil, {"comida": 100.0, "agua": 100.0, "energia": 100.0, "vitalidad": 100.0, "cobijo": 100.0})
    imp_noche = impulso(m.perfil, {"comida": 100.0, "agua": 100.0, "energia": 100.0, "vitalidad": 100.0, "cobijo": 2.0})
    assert imp_noche - imp_dia == pytest.approx(0.98)

    # 4c: No existe atacar:zombi en el repertorio, y S1 suma empuje_defensa (+0.25) a tocar:zombi,
    # cuyas primitivas en MotorCuadricula son solo [move_right], sin "do".
    claves_actos = {a["clave"]: a for a in rep["actos"]}
    assert "atacar:zombi" not in claves_actos
    assert "tocar:zombi" in claves_actos
    s1_tocar = onda.notas["valoraciones"]["tocar:zombi"][0]
    # Sin defensa sería -2 * 0.5 * 0.4 = -0.40; con defensa innata sube a -0.40 + 0.25 = -0.15.
    assert s1_tocar == pytest.approx(-0.4 + empuje_defensa())
    motor = org.cuerpo.motor()  # type: ignore[union-attr]
    decision_tocar = org.tribunal.pieza(
        org._ctx, "d_test", arousal=0.0, carga={**claves_actos["tocar:zombi"], "motivo": "tocar:zombi"}  # type: ignore[arg-type]
    )
    prims = motor.primitivas(decision_tocar, org._ctx, m.primitivas())  # type: ignore[union-attr, arg-type]
    assert prims == ["move_right"] and "do" not in prims
    assert salud_zombi_antes > 0
    m.cerrar()


# ---------------------------------------------------------------------------
# FALLO 5: Memoria espacial en Repertorio (bloqueadas fantasma, puerta abierta/cerrada, giro dinámico) y trazas/arquetipo
# ---------------------------------------------------------------------------

class _PasilloEstrecho(Mundo):
    """Pasillo 1D de 5 casillas (x = 0..4, y = 0) con meta en x=4 y un agente móvil que bloquea x=2 en t=0 y se va."""

    nombre = "pasillo_estrecho"
    perfil = Perfil(
        tiempo_real=False,
        frecuencia_ms=1000.0,
        duerme=False,
        vitales_propios=True,
        necesidades=(Necesidad("hambre", ("alimentacion",), 100.0, "nutritivo"),),
    )

    def __init__(self) -> None:
        self.x = 1
        self.lobo_presente = True

    def reiniciar(self, semilla: int | None) -> None:
        self.x = 1
        self.lobo_presente = True

    def observar(self) -> Observacion:
        ents = [Entidad("meta_4_0", "meta", {"proximidad": 0.5}, {"pos": (4, 0)})]
        if self.lobo_presente:
            ents.append(Entidad("lobo_1", "lobo", {"proximidad": 1.0, "agente": 1.0}, {"pos": (2, 0)}))
        for dx in (-1, 1):
            nx = self.x + dx
            if 0 <= nx <= 4 and not (self.lobo_presente and nx == 2):
                ents.append(Entidad(f"celda_{nx}_0", "suelo", {"lugar": 1.0, "proximidad": 1.0}, {"pos": (nx, 0)}))
        casillas = {(x, 0): "suelo" for x in range(5)} | {(x, y): "pared" for x in range(5) for y in (-1, 1)}
        return Observacion(
            ubicacion=f"celda_{self.x}_0",
            entidades=ents,
            vitales={"vitalidad": 100.0, "alimentacion": 80.0, "energia": 100.0, "descanso": 100.0},
            inventario={},
            cuerpo={"orientacion": (1, 0), "casillas": casillas},
        )

    def verbos(self) -> set[Verbo]:
        return {Verbo.MOVER}

    def primitivas(self) -> list[str]:
        return ["move_left", "move_right", "move_up", "move_down", "noop"]

    def registro(self) -> Registro:
        return Registro(cuerpo=Cuadricula())

    def ejecutar_primitivas(self, primitivas: list[str]) -> Efecto:
        for p in primitivas:
            if p == "move_left" and self.x > 0:
                self.x -= 1
            elif p == "move_right" and self.x < 4 and not (self.lobo_presente and self.x + 1 == 2):
                self.x += 1
        return Efecto(True, medidas={})


def test_fallo5a_bloqueada_por_agente_movil_no_se_limpia_a_distancia_2():
    """ida/cuerpos/cuadricula/core/sentir/repertorio.py:116-121
    En x=1 el lobo ocupa x=2 -> ``(2, 0)`` entra en ``self.bloqueadas``. Al retroceder a x=0 el lobo desaparece y
    IdA ve claramente ``casillas[(2, 0)] == 'suelo'`` sin ninguna entidad encima, pero ``(2, 0)`` sigue en
    ``self.bloqueadas`` porque ``lugares`` solo contiene vecinas a distancia 1, cortando el único camino a ``meta``."""
    m = _PasilloEstrecho()
    org = _nacer_v2(m, semilla=7050, legado={SECCION: {"alejarse:lobo|sesgo": 2.0}})
    rep_comp = next(c for c in org.sentir.componentes if c.__class__.__name__ == "Repertorio")

    org.latir()  # en x=1 ve (2, 0) ocupada por el lobo -> bloqueadas.add((2, 0)) y retrocede a x=0
    assert m.x == 0
    assert (2, 0) in rep_comp.bloqueadas

    m.lobo_presente = False  # el lobo se marcha; todo el pasillo 0..4 está despejado y a la vista
    o2 = org.latir()
    assert (2, 0) in rep_comp.bloqueadas, "La casilla despejada a distancia 2 sigue falsamente bloqueada"
    # Como (2, 0) corta el único camino de (0, 0) a (4, 0), _paso_hacia devuelve None e ir:meta cae en _al_azar.
    libres = rep_comp._libres((0, 0))
    assert (2, 0) not in libres
    assert rep_comp._paso_hacia(org._ctx, (0, 0), {(4, 0)}, set(), libres) is None  # type: ignore[arg-type]


def test_fallo5b_giro_en_modo_dinamico_suma_cansancio_injusto():
    """ida/cuerpos/cuadricula/motor.py:173-180 + repertorio.py:283 + valor_actos.py:244
    Cuando ``MapaLocal`` marca ``seccion('cuadricula').dinamico = True`` en un cuerpo con ``locomocion='giro'``,
    ``MotorCuadricula._por_giro`` ejecuta solo el giro sin avanzar (``exito=True``), pero ``firma`` no incluye la
    orientación, así que ``ValorActos._cansancio`` castiga el giro válido como acto sin efecto."""
    pytest.importorskip("minigrid")
    from ida.mundos.minigrid import MundoMiniGrid

    m = MundoMiniGrid(entorno="MiniGrid-Empty-5x5-v0", contrato=2)
    org = _nacer_v2(m, semilla=7050, legado={SECCION: {"recorrer|sesgo": 2.0}})
    org.memoria.seccion("cuadricula").dinamico = True  # lo que activa MapaLocal ante cualquier cambio externo

    # Buscamos un latido donde recorrer pida girar antes de avanzar: ejecutará solo ['left'] o ['right'].
    giros_castigados = 0
    for _ in range(15):
        cara_antes = tuple(m._rumbo())
        pos_antes = m.odometria.posicion
        onda = org.latir()
        acc = onda.ef("Accion")["Accion"]
        prims = acc.carga.get("primitivas") or []
        if prims and "forward" not in prims and acc.carga["exito"] is True:
            assert m.odometria.posicion == pos_antes and tuple(m._rumbo()) != cara_antes
            # Siguiente latido: ValorActos evalúa el giro anterior.
            org.latir()
            if org.memoria.seccion(SECCION).cansancio.get("recorrer", 0.0) >= 1.0:
                giros_castigados += 1
                break
    m.cerrar()
    assert giros_castigados >= 1


def test_fallo5c_traza_congelada_en_pausa_sin_actos_y_deriva_arquetipo_sin_miedo():
    """ida/core/memoria/valor_actos.py:238 + ida/core/latido.py:394-410 + ida/nucleo/linaje.py:45
    1) En ``MundoCamara``, durante los latidos entre ensayos sin estímulos (``actos == []``), ``sec.traza`` no decae.
    2) En mundos sin ``rasgos_declarados`` (``Pradera``), ``soma.indicadores['peligro']`` es siempre 0,0 en v2 aunque
       el peligro aprendido en S1 sea máximo (1,0), dejando ``contadores['miedo'] == 0`` y derivando el arquetipo."""
    from ida.mundos.camara import MundoCamara
    from ida.mundos.pradera import MundoPradera

    # 1) Traza congelada durante intervalos sin actos en MundoCamara (palanca retráctil sin objetos inertes, intervalo 20)
    mc = MundoCamara(config={"inertes": [], "intervalo": 20})
    org_c = _nacer_v2(mc, semilla=7050, legado={SECCION: {"comer:dispensador|sesgo": 2.0}})
    sec_c = org_c.memoria.seccion(SECCION)
    pasos_sin_actos = 0
    traza_al_empezar_pausa: Dict[str, float] | None = None
    for _ in range(120):
        onda = org_c.latir()
        actos = onda.ev("Repertorio")["repertorio"].carga["actos"]
        if not actos and sec_c.traza:
            if traza_al_empezar_pausa is None:
                traza_al_empezar_pausa = dict(sec_c.traza)
            else:
                pasos_sin_actos += 1
                if pasos_sin_actos >= 10:
                    break
        else:
            traza_al_empezar_pausa = None
            pasos_sin_actos = 0
    assert pasos_sin_actos >= 10 and traza_al_empezar_pausa is not None
    assert sec_c.traza == traza_al_empezar_pausa  # 0 decaimiento tras >= 10 pasos del mundo

    # 2) Indicador de peligro siempre 0.0 en v2 pese a tener un lobo contiguo con dano=1.0
    mp = MundoPradera(lobos=1, manual=False)
    org_p = _nacer_v2(mp, semilla=7050, legado={SECCION_PELIGRO: {"lobo": 1.0}})
    px, py = mp.env.pos
    lobo = mp.env.lobos[0]
    mp.env._lobos_por_pos.clear()
    lobo.pos = (px + 1, py)
    mp.env._lobos_por_pos[lobo.pos] = lobo
    for _ in range(5):
        if not org_p.soma.esta_vivo:
            break
        org_p.latir()
    assert org_p.soma.indicadores["peligro"] == 0.0
    assert org_p.contadores["miedo"] == 0


def test_fallo5d_puerta_abierta_y_cerrada_indistinguibles_en_repertorio_minigrid():
    """ida/cuerpos/cuadricula/core/sentir/repertorio.py:113-115,266 + ida/mundos/minigrid/adaptador.py:217-220
    En MiniGrid, una puerta abierta y una puerta cerrada sin llave tienen la misma clase ``'puerta'``.
    Al estar junto a una puerta abierta:
    1) ``'puerta'`` entra en ``self.pasables``, por lo que otra puerta CERRADA vista a distancia >= 2 parece pasillo libre;
    2) junto a la puerta YA ABIERTA se sigue ofreciendo ``usar:puerta`` con los mismos rasgos ``junto:puerta``, que al
       ejecutarse la vuelve a cerrar."""
    pytest.importorskip("minigrid")
    from ida.mundos.minigrid import MundoMiniGrid

    m = MundoMiniGrid(entorno="MiniGrid-KeyCorridorS3R2-v0", contrato=2)
    org = _nacer_v2(m, semilla=7050)
    rep_comp = next(c for c in org.sentir.componentes if c.__class__.__name__ == "Repertorio")

    # Localizamos dos puertas sin llave en la rejilla real de KeyCorridorS3R2 y ponemos a IdA junto a la primera (abierta)
    # viendo también la segunda (cerrada) a distancia >= 2.
    grid = m._base.grid
    puertas = []
    for x in range(grid.width):
        for y in range(grid.height):
            obj = grid.get(x, y)
            if obj is not None and obj.type == "door" and not obj.is_locked:
                puertas.append((x, y, obj))
    assert len(puertas) >= 2
    (x1, y1, d1), (x2, y2, d2) = puertas[0], puertas[1]
    d1.is_open = True
    d2.is_open = False
    # Ponemos a IdA en el pasillo central (la casilla vacía vecina de d1 desde la que el pasillo llega hasta la vecina de d2).
    pos0 = (0, 0)
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        px, py = int(x1 + dx), int(y1 + dy)
        qx, qy = int(x2 + dx), int(y2 + dy)
        if 0 <= px < grid.width and 0 <= qx < grid.width and grid.get(px, py) is None and grid.get(qx, qy) is None:
            pos0 = (px, py)
            m._base.agent_pos = pos0
            m._base.agent_dir = 1 if y2 > py else 3
            break
    m._obs = m._base.gen_obs()
    m.odometria.nacer()

    onda = org.latir()
    rep = onda.ev("Repertorio")["repertorio"].carga
    assert "puerta" in rep_comp.pasables, "La puerta abierta metió 'puerta' en pasables"
    # La segunda puerta (CERRADA, a distancia >= 2) está en el mapa como 'puerta' y NO en bloqueadas -> parece libre.
    pos_d2_marco = (int(x2) - pos0[0], int(y2) - pos0[1])
    assert rep_comp.mapa.get(pos_d2_marco) == "puerta"
    assert pos_d2_marco in rep_comp._libres((0, 0)), "La puerta CERRADA lejana figura como casilla transitable libre"
    # Y junto a la puerta YA ABIERTA sigue ofreciéndose usar:puerta (que la cerraría).
    assert "usar:puerta" in {a["clave"] for a in rep["actos"]}
    m.cerrar()


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
