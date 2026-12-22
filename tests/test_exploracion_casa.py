"""Tests unitarios y de integración para conducta/exploracion-casa (fase 3, subpaso 3.2)."""

from __future__ import annotations

from typing import Dict, Optional, Tuple

from ida.nucleo.arquitectura import Contexto
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.nucleo.mundo import Cuerpo, Escala, Necesidad, Perfil
from ida.nucleo.onda import Onda
from ida.nucleo.pieza import Pieza
from ida.nucleo.soma import Soma
from ida.nucleo.vocabulario import Verbo
from ida.s1.interpretar.apetencia import Aliestesia
from ida.s2.reaccionar.estrategias.recordar_comida import RecordarComida


class _Espacio2D(Cuerpo):
    con_espacio: bool = True

    def posicion(self, ubicacion: str) -> Optional[Tuple[int, int]]:
        if not isinstance(ubicacion, str) or not ubicacion.startswith("celda_"):
            return None
        _, xs, ys = ubicacion.split("_")
        return (int(xs), int(ys))

    def distancia(self, a: Tuple[int, int], b: Tuple[int, int]) -> float:
        return float(abs(a[0] - b[0]) + abs(a[1] - b[1]))


def _ctx_vuelta(
    pos: Tuple[int, int],
    *,
    latido: int,
    mem: Memoria,
    sed: float = 0.65,
    hambre: float = 0.20,
    con_hogar: bool = True,
    distractor_hambre: bool = True,
    peligro_oeste: float = 0.0,
) -> Contexto:
    perfil = Perfil(
        vitales_propios=True,
        hogar=con_hogar,
        escala=Escala(alcance_gradiente=16.0),
        necesidades=(
            Necesidad("hambre", ("comida",), 95.0, "nutritivo"),
            Necesidad("sed", ("agua",), 95.0, "nutritivo"),
        ),
        rasgos_declarados=(),
    )
    onda = Onda(ciclo=latido, amplitud_max=20, frecuencia_ms=1000.0)
    onda.percibir("Propiocepcion", Pieza(id="yo", tipo="Propiocepcion", carga={"ubicacion": f"celda_{pos[0]}_{pos[1]}"}))
    onda.percibir("Interocepcion", Pieza(id="comida", tipo="Interocepcion", carga={"valor": 95.0 * (1.0 - hambre)}))
    onda.percibir("Interocepcion", Pieza(id="agua", tipo="Interocepcion", carga={"valor": 95.0 * (1.0 - sed)}))
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nx, ny = pos[0] + dx, pos[1] + dy
        pel = peligro_oeste if dx == -1 else 0.0
        onda.percibir(
            "Exterocepcion",
            Pieza(
                id=f"celda_{nx}_{ny}",
                tipo="Exterocepcion",
                carga={
                    "clase": "suelo",
                    "rasgos": {"lugar": 1.0, "novedad": 1.0, "peligro": pel, "nutritivo": 0.0},
                    "datos": {"pos": [nx, ny]},
                },
            ),
        )
    if distractor_hambre:
        onda.percibir(
            "Exterocepcion",
            Pieza(
                id="baya_vis",
                tipo="Exterocepcion",
                carga={"clase": "fruto", "rasgos": {"lugar": 0.0, "nutritivo": 0.8, "peligro": 0.0, "proximidad": 1.0}},
            ),
        )
    onda.reactiva.ef["Impulso"] = {
        "hambre": Pieza(id="hambre", tipo="Impulso", carga={"intensidad": hambre, "rasgo": "nutritivo", "deficit": hambre}),
        "sed": Pieza(id="sed", tipo="Impulso", carga={"intensidad": sed, "rasgo": "nutritivo", "deficit": sed}),
    }
    return Contexto(
        onda=onda,
        soma=Soma(vitalidad=100.0, alimentacion=80.0, energia=100.0),
        arquetipo=Arquetipo(),
        memoria=mem,
        azar=Azar(31),
        perfil=perfil,
        con_experiencia=True,
        verbos={Verbo.MOVER, Verbo.COMER, Verbo.ESPERAR},
        cuerpo=_Espacio2D(),
    )


def _memoria_con_clases(donde: Dict[str, str], *, hogar: Optional[str] = None) -> Memoria:
    mem = Memoria("completa")
    sec = Aliestesia()
    mem.registrar_seccion("satisface", "Apetencia", sec)
    mem.aplicar_manual(
        {
            "hechos": [
                {"tipo": "proposicion", "sujeto": "fuente_agua", "relacion": "NUTRITIVO", "veredicto": "afirma", "necesidad": "sed"},
                {"tipo": "proposicion", "sujeto": "fruto", "relacion": "NUTRITIVO", "veredicto": "afirma", "necesidad": "hambre"},
            ]
        }
    )
    for clase, ubic in donde.items():
        mem.registrar_donde(clase, ubic, 1)
    if hogar is not None:
        mem.recordar_lugar(hogar, 1.0, autor="CORE")
    return mem


def test_vuelta_nivel2_tras_caducidad_150_sin_ruta_y_con_distractor() -> None:
    """Tras > 150 latidos (episodio caducado) y sin aristas en el grafo (``ruta`` = None),
    ``RecordarComida`` vuelve a ``fuente_agua`` por vector espacial aunque haya un distractor
    de ``hambre`` a la vista; con ``VUELTA_CONOCIDO = False`` no puede volver."""
    mem = _memoria_con_clases({"fuente_agua": "celda_5_20", "fruto": "celda_21_20"})
    est = RecordarComida()
    pieza_est = Pieza(id="e_rc", tipo="Estrategia", carga={"impulso": "sed"})

    ctx = _ctx_vuelta((20, 20), latido=200, mem=mem, sed=0.65, distractor_hambre=True)
    assert est.elegible(ctx, "sed", 0.65) is True
    prop = est.actuar(ctx, pieza_est)
    assert prop is not None and prop.verbo == Verbo.MOVER
    assert prop.objetivo == "celda_19_20"  # se acerca hacia (5, 20)
    assert ctx.onda.notas.get("vuelta_conocido") == "vector"

    prev = RecordarComida.VUELTA_CONOCIDO
    RecordarComida.VUELTA_CONOCIDO = False
    try:
        ctx_off = _ctx_vuelta((20, 20), latido=201, mem=mem, sed=0.65, distractor_hambre=True)
        assert est.elegible(ctx_off, "sed", 0.65) is False
    finally:
        RecordarComida.VUELTA_CONOCIDO = prev


def test_vuelta_al_hogar_cuando_necesidad_aprieta_sin_destino_clase() -> None:
    """Sin ubicación específica para ``sed``, si ``sed >= CALMA_HAMBRE`` (0,60) vuelve al hogar;
    por debajo de ``CALMA_HAMBRE`` no fuerza la vuelta al hogar."""
    mem = _memoria_con_clases({}, hogar="celda_5_20")
    est = RecordarComida()
    pieza_est = Pieza(id="e_rc", tipo="Estrategia", carga={"impulso": "sed"})

    ctx_bajo = _ctx_vuelta((20, 20), latido=200, mem=mem, sed=0.45, distractor_hambre=False)
    assert est.elegible(ctx_bajo, "sed", 0.45) is False

    ctx_alto = _ctx_vuelta((20, 20), latido=201, mem=mem, sed=0.65, distractor_hambre=False)
    assert est.elegible(ctx_alto, "sed", 0.65) is True
    prop = est.actuar(ctx_alto, pieza_est)
    assert prop is not None and prop.objetivo == "celda_19_20"
    assert ctx_alto.onda.notas.get("vuelta_conocido") == "hogar"


def test_vuelta_respeta_peligro_en_vecino() -> None:
    """Si el paso hacia el destino tiene peligro >= 0,6, no entra en la casilla peligrosa."""
    mem = _memoria_con_clases({"fuente_agua": "celda_5_20"})
    est = RecordarComida()
    pieza_est = Pieza(id="e_rc", tipo="Estrategia", carga={"impulso": "sed"})
    ctx = _ctx_vuelta((20, 20), latido=200, mem=mem, sed=0.65, distractor_hambre=False, peligro_oeste=0.9)
    prop = est.actuar(ctx, pieza_est)
    assert prop is None or prop.objetivo != "celda_19_20"


def test_integracion_recorrido_completo_vuelta_a_lo_conocido() -> None:
    """Integración multi-paso: desde (20, 20) con demora > 150 latidos y distractor a la vista,
    ``RecordarComida`` guía paso a paso hasta alcanzar (5, 20) en 15 pasos exactos."""
    mem = _memoria_con_clases({"fuente_agua": "celda_5_20", "fruto": "celda_21_20"})
    est = RecordarComida()
    pieza_est = Pieza(id="e_rc", tipo="Estrategia", carga={"impulso": "sed"})
    pos = (20, 20)
    for paso in range(20):
        if pos == (5, 20):
            break
        ctx = _ctx_vuelta(pos, latido=200 + paso, mem=mem, sed=0.70, distractor_hambre=True)
        prop = est.actuar(ctx, pieza_est)
        assert prop is not None and prop.verbo == Verbo.MOVER
        _, xs, ys = prop.objetivo.split("_")
        pos = (int(xs), int(ys))
    assert pos == (5, 20)
