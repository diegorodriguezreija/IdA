"""Tests del modo simulado con reloj lógico de Snake (T0)."""

import sys
import tempfile

from ida.core.latido import Organismo
from ida.ejecutor import ejecutar
from ida.mundos.snake import ANCHO, MundoSnake
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.nucleo.vocabulario import Verbo
from ida.sistemas import crear_sistemas
from ida.telemetria.esquema import validar_escena


def test_simulado_perfil_y_sin_playwright():
    """En modo simulado, tiempo_real es False y no se conecta a Playwright."""
    m = MundoSnake(simulado=True)
    assert m.simulado is True
    assert m.perfil.tiempo_real is False
    assert MundoSnake.perfil.tiempo_real is True

    m.reiniciar(42)
    assert m._pw is None and m._navegador is None and m._pagina is None
    assert m.comida is not None and m.comida not in set(m.cuerpo)
    assert validar_escena(m.escena()) == []
    assert "puntos: 0" in m.vista()
    m.cerrar()


def test_simulado_fisica_pared_cuerpo_y_comida():
    """Comprueba movimiento, giro de 180° bloqueado, comer y muertes por pared/cuerpo."""
    m = MundoSnake(simulado=True)
    m.reiniciar(7)

    # Giro de 180° (está mirando a S, intentar N sigue yendo a S)
    cabeza_ini = m.cabeza
    m.comida = (0, 0)
    ef = m.ejecutar(Verbo.MOVER, "dir_N", {})
    assert ef.exito is True and not ef.muerte
    assert m.direccion == "S"
    assert m.cabeza == (cabeza_ini[0], cabeza_ini[1] + 1)

    # Comer comida adyacente hace crecer la serpiente y suma puntos
    hx, hy = m.cabeza
    m.comida = (hx + 1, hy)
    long_antes = len(m.cuerpo)
    ef = m.ejecutar(Verbo.COMER, "comida", {})
    assert ef.exito is True and ef.obtenido == "comida"
    assert len(m.cuerpo) == long_antes + 1
    assert m.puntos == 1 and m.max_puntos == 1
    assert m.comida != (hx + 1, hy)

    # Muerte contra pared
    m.cabeza = (ANCHO - 1, 5)
    m.cuerpo = [(ANCHO - 1, 5), (ANCHO - 2, 5), (ANCHO - 3, 5)]
    m.direccion = "E"
    m.comida = (0, 0)
    ef = m.ejecutar(Verbo.MOVER, "dir_E", {})
    assert ef.muerte is True and ef.causa == "pared"
    assert m.muerta is True and m.terminado() is True

    # Muerte contra el propio cuerpo
    m.reiniciar(7)
    m.cabeza = (5, 5)
    m.cuerpo = [(5, 5), (5, 4), (6, 4), (6, 5), (6, 6), (5, 6)]
    m.direccion = "E"
    m.comida = (0, 0)
    ef = m.ejecutar(Verbo.MOVER, "dir_E", {})
    assert ef.muerte is True and ef.causa == "cuerpo"
    assert m.causa_muerte == "cuerpo"


def test_simulado_repetible_con_semilla():
    """Dos vidas con la misma semilla producen exactamente la misma secuencia y puntuación. Con plazo lógico (O11): con
    el de reloj, la guillotina corta latidos según la carga de la máquina y en un latido cortado no se actúa."""
    def correr(semilla: int):
        traza = []
        cortados = []

        def anotar(o, onda, reg):
            accion = onda.reactiva.ef.get("Accion", {}).get("Accion")
            traza.append((onda.ciclo, accion.carga["objetivo"] if accion else "", o.mundo.cabeza, o.mundo.comida, o.mundo.puntos))
            if onda.guillotina:
                cortados.append(onda.ciclo)

        with tempfile.TemporaryDirectory(prefix="ida_snake_sim_") as datos:
            res = ejecutar(
                "snake",
                latidos=150,
                semilla=semilla,
                generaciones=1,
                tabula_rasa=True,
                consola=False,
                datos=datos,
                opciones_mundo={"simulado": True},
                plazo_logico=40,
                al_latir=anotar,
            )
        assert cortados == []
        return res[0]["puntuacion"], traza

    p1, t1 = correr(1)
    p2, t2 = correr(1)
    assert p1 == p2
    assert t1 == t2
    assert len(t1) > 0


def test_simulado_vive_con_organismo_y_plazo_logico():
    """Un Organismo vive con plazo lógico sin importar playwright."""
    playwright_antes = "playwright" in sys.modules
    m = MundoSnake(simulado=True)
    m.reiniciar(3)
    org = Organismo(m, crear_sistemas(), Arquetipo(), Memoria(), Azar(3))
    org.ops_por_ms = 40.0
    vividos = org.vivir(100)
    assert vividos > 0
    if not playwright_antes:
        assert "playwright" not in sys.modules
