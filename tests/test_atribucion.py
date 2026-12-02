"""B7: el organismo atribuye la causa del daño (``Amenaza``), no el mundo.

- Ante un daño sin causa del mundo, los candidatos son lo que se percibía junto a uno en el latido del daño y lo que estaba
  junto a uno en el latido anterior y ya no está (un proyectil). El crédito se reparte en proporción al daño por golpe
  que ya se espera de cada clase (previo de la memoria y lo aprendido); lo que no se espera que dañe no recibe nada.
- Crafter da el daño en bruto con ``causa=None``; su atribución de siempre queda en un canal de diagnóstico que solo leen
  las herramientas de medición.
"""

import os
import re
from typing import Dict, Tuple

import pytest

from ida.core.latido import Organismo
from ida.cuerpos.cuadricula import Cuadricula
from ida.nucleo.onda import Onda
from ida.s1.sentir import amenaza as pel

Pos = Tuple[int, int]
ESPACIO = {"distancia": Cuadricula.distancia, "contiguos": Cuadricula.contiguos}
NADA: frozenset = frozenset()
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _peligrosa(clase: str) -> bool:
    return clase in ("erizo", "pua", "brasa")


def _latido(p: pel.Peligros, aqui: Pos, percibidos: Dict[str, Tuple[str, Pos]], perdida: float = 0.0) -> None:
    agentes = {i: v for i, v in percibidos.items() if v[0] != "brasa"}   # la brasa no se mueve
    p.aprender(aqui, agentes, set(), NADA, None, "", None, perdida, _peligrosa, percibidos=percibidos, **ESPACIO)


def test_sin_causa_del_mundo_el_credito_va_a_lo_que_se_espera_que_dane():
    p = pel.Peligros()
    junto = {"e": ("erizo", (5, 6)), "v": ("vaca", (4, 5))}
    _latido(p, (5, 5), junto)
    _latido(p, (5, 5), junto, perdida=20.0)
    assert p.atribucion == {"erizo": 1}                 # la vaca no se espera que dañe: nada
    assert p.dano_golpe["erizo"].n == 1 and p.dano_golpe["erizo"].media == 20.0
    assert "vaca" not in p.dano_golpe


def test_varios_candidatos_reparten_el_credito_en_proporcion_a_lo_que_se_espera():
    p = pel.Peligros()
    p.dano_golpe["erizo"] = pel.Media(20, 30.0)         # mucha experiencia: el erizo quita 30
    p.dano_golpe["brasa"] = pel.Media(20, 10.0)         # la brasa quita 10
    junto = {"e": ("erizo", (5, 6)), "b": ("brasa", (5, 4))}
    w_e, w_b = p.golpe("erizo", True), p.golpe("brasa", True)
    _latido(p, (5, 5), junto)
    _latido(p, (5, 5), junto, perdida=20.0)
    assert p.atribucion["erizo"] == pytest.approx(w_e / (w_e + w_b))
    assert p.atribucion["brasa"] == pytest.approx(w_b / (w_e + w_b))
    assert p.dano_golpe["erizo"].n == pytest.approx(20 + w_e / (w_e + w_b))   # cuenta solo su fracción


def test_un_proyectil_que_estaba_junto_y_ya_no_esta_es_candidato():
    p = pel.Peligros()
    _latido(p, (5, 5), {"p1": ("pua", (5, 6))})
    _latido(p, (5, 5), {}, perdida=10.0)                # la púa se deshace al dañar
    assert p.atribucion == {"pua": 1}
    assert p.dano_golpe["pua"].media == 10.0


def test_lo_que_sigue_a_la_vista_lejos_no_es_candidato():
    p = pel.Peligros()
    _latido(p, (5, 5), {"e": ("erizo", (5, 6))})
    _latido(p, (5, 5), {"e": ("erizo", (5, 8))}, perdida=10.0)   # se alejó: sigue ahí, no junto a uno
    assert p.atribucion == {}
    assert "erizo" not in p.dano_golpe


def test_sin_nada_que_se_espere_que_dane_el_dano_no_se_atribuye():
    p = pel.Peligros()
    _latido(p, (5, 5), {"v": ("vaca", (5, 6))})
    _latido(p, (5, 5), {"v": ("vaca", (5, 6))}, perdida=10.0)
    assert p.atribucion == {} and not p.dano_golpe


def test_la_causa_del_mundo_sigue_valiendo_donde_se_da():
    p = pel.Peligros()
    p.aprender((5, 5), {"e": ("erizo", (5, 6))}, set(), NADA, None, "", None, 0.0, _peligrosa, **ESPACIO)
    p.aprender((5, 5), {"e": ("erizo", (5, 6))}, set(), NADA, None, "", "erizo", 30.0, _peligrosa, **ESPACIO)
    assert p.atribucion == {"erizo": 1} and p.dano_golpe["erizo"].n == 1


def test_causa_del_core():
    """La del mundo si la da; si no y hubo daño, la clase con más crédito del reparto de Amenaza; sin daño, ninguna."""
    onda = Onda(1, 1.0, 100.0)
    dano = {"causa": None, "delta": {"vitalidad": -20.0}}
    assert Organismo._causa(dano, onda, "sospecha") is None
    onda.notas["sospecha"] = {"zombi": 0.4, "flecha": 0.6}
    assert Organismo._causa(dano, onda, "sospecha") == "flecha"
    assert Organismo._causa({"causa": None, "delta": {}}, onda, "sospecha") is None          # sin daño
    assert Organismo._causa({"causa": "lobo", "delta": {}}, onda, "sospecha") == "lobo"      # la del mundo
    onda.notas["atribucion"] = {"b": 0.5, "a": 0.5}
    assert Organismo._causa(dano, onda, "atribucion") == "a"      # empate: orden alfabético


# --- Crafter: daño en bruto y canal de diagnóstico ------------------------------------------------
def test_crafter_da_el_dano_sin_causa_y_lo_guarda_en_el_diagnostico():
    pytest.importorskip("crafter")
    from crafter import objects

    from ida.mundos.crafter.adaptador import MundoCrafter
    m = MundoCrafter()
    m.reiniciar(1)
    mundo, (px, py) = m.env._world, m.jugador.pos
    libre = next(q for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) for q in [(px + dx, py + dy)]
                 if mundo[q][1] is None and mundo[q][0] in ("grass", "sand", "path"))
    mundo.add(objects.Zombie(mundo, libre, m.jugador))
    assert m.causa_diagnostico() is None
    efectos = []
    for _ in range(3):
        efectos.append(m.ejecutar_primitivas(["noop"]))
        if efectos[-1].delta.get("vitalidad", 0.0) < 0.0:
            assert m.causa_diagnostico() == "zombi"     # el canal de diagnóstico conserva lo que pasó
            break
    else:
        pytest.fail("el zombi junto a uno debía dañar")
    assert all(e.causa is None for e in efectos)        # el mundo no atribuye (D4)
    m.cerrar()


def test_el_organismo_no_lee_el_canal_de_diagnostico():
    """Solo el adaptador de Crafter define ``causa_diagnostico`` y ``recompensa_diagnostico``, y solo las herramientas
    de medición lo leen: ningún módulo de ``ida`` (ni el Core, ni los sistemas, ni los mundos) los nombra."""
    patron = re.compile(r"causa_diagnostico|_diagnostico\b|recompensa_diagnostico|_recompensa_episodio\b")
    for raiz, _, ficheros in os.walk(os.path.join(RAIZ, "ida")):
        for f in ficheros:
            if not f.endswith(".py"):
                continue
            ruta = os.path.join(raiz, f)
            if os.path.normpath(ruta) == os.path.normpath(os.path.join(RAIZ, "ida", "mundos", "crafter", "adaptador.py")):
                continue
            with open(ruta, encoding="utf-8") as fh:
                assert not patron.search(fh.read()), f"{ruta} lee el canal de diagnóstico"
    with open(os.path.join(RAIZ, "herramientas", "evaluar_crafter.py"), encoding="utf-8") as fh:
        texto = fh.read()
        assert "causa_diagnostico()" in texto
        assert "recompensa_diagnostico()" in texto


def test_recompensa_diagnostico_coincide_con_env_step():
    """La recompensa de diagnóstico del adaptador acumula exactamente la suma de las recompensas de ``env.step``."""
    pytest.importorskip("crafter")
    from ida.mundos.crafter.adaptador import MundoCrafter

    m = MundoCrafter()
    m.reiniciar(31, longitud=50)
    suma_manual = 0.0
    step_orig = m.env.step

    def step_espia(accion):
        nonlocal suma_manual
        obs, rew, done, info = step_orig(accion)
        suma_manual += float(rew)
        return obs, rew, done, info

    m.env.step = step_espia
    for primitiva in ["move_left", "move_up", "do", "move_right", "sleep", "noop"] * 3:
        if m.terminado():
            break
        ef = m.ejecutar_primitivas([primitiva])
        assert ef.causa is None
    assert m.recompensa_diagnostico() == pytest.approx(suma_manual)
    m.cerrar()


def test_ningun_modulo_lee_mensaje_logro_de_accion():
    """R1 (M6): ningún módulo de ``ida`` fuera de ``ida/mundos`` ni de ``ida/telemetria`` lee el mensaje «logro» que el
    actuador copia en la pieza ``Accion`` (``ida/s3/sentir/comunicacion.py`` solo lee ``datos.mensaje`` de ``Observacion``)."""
    patron_logro = re.compile(r"""["']logro\s*:""")
    patron_leer_mensaje = re.compile(r"""(\[["']mensaje["']\]|\.get\(\s*["']mensaje["'])""")
    raiz_ida = os.path.normpath(os.path.join(RAIZ, "ida"))
    excluidos = (
        os.path.normpath(os.path.join(raiz_ida, "mundos")) + os.sep,
        os.path.normpath(os.path.join(raiz_ida, "telemetria")) + os.sep,
    )
    comunicacion = os.path.normpath(os.path.join(raiz_ida, "s3", "sentir", "comunicacion.py"))
    for raiz, _, ficheros in os.walk(raiz_ida):
        for f in ficheros:
            if not f.endswith(".py"):
                continue
            ruta = os.path.normpath(os.path.join(raiz, f))
            if ruta.startswith(excluidos):
                continue
            with open(ruta, encoding="utf-8") as fh:
                texto = fh.read()
            assert not patron_logro.search(texto), f"{ruta} nombra el mensaje de logro"
            if ruta != comunicacion:
                assert not patron_leer_mensaje.search(texto), f"{ruta} lee la clave 'mensaje' de una pieza"
