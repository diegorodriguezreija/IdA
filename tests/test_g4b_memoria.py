"""Tests de G4b (memoria de trabajo / igualación demorada a la muestra):
- Plantilla M10 en minigrid_manual.json y carga de Meta.emparejar en Requisitos;
- PerseguirMetas._resolver_emparejar inhibe acercarse al par de elección sin muestra y navega al objetivo coincidente
  evitando el distractor cuando hay coincidencia;
- Prueba de humo: MemoryS7 con manual resuelve los episodios en semilla 31.
"""

from types import SimpleNamespace
from typing import Any, Dict, Iterable, Tuple

from ida.cuerpos.cuadricula import Cuadricula
from ida.cuerpos.cuadricula.memoria import MapaCuadricula
from ida.mundos.minigrid.adaptador import MundoMiniGrid, cargar_manual, objetivo_de_mision
from ida.nucleo.azar import Azar
from ida.core.latido import Organismo
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.nucleo.onda import Onda
from ida.nucleo.pieza import Pieza
from ida.nucleo.vocabulario import Verbo
from ida.s3.interpretar.requisito import Requisitos
from ida.s3.reaccionar.estrategias.perseguir_metas import PerseguirMetas
from ida.sistemas import crear_sistemas


def test_mision_memoria_en_manual_y_requisitos() -> None:
    manual = cargar_manual()
    res = objetivo_de_mision("go to the matching object at the end of the hallway", manual)
    assert res is not None
    (verbo, objetivo, color), plantilla_id = res
    assert plantilla_id == "M10"
    assert verbo == Verbo.MOVER.name
    assert objetivo == "igual"
    assert color is None

    req = Requisitos()
    req.aplicar_manual({
        "inventario": ["llave", "bola"],
        "hechos": [{"id": "M10@ep.1", "tipo": "meta", "verbo": "MOVER", "objetivo": "igual",
                    "necesidad": "hambre", "emparejar": True}],
    })
    meta = req.metas[(Verbo.MOVER, "igual")]
    assert meta.emparejar is True
    assert meta.necesidad == "hambre"


def _ctx_emparejar(aqui: Tuple[int, int], casillas: Dict[Tuple[int, int], str],
                   vecinos_lugar: Iterable[Tuple[int, int]]) -> Any:
    mapa = MapaCuadricula()
    mapa.casillas = dict(casillas)
    mapa.paso_libre["vacio"] = 10
    mapa.paso_bloqueado["pared"] = 10
    mapa.pisadas.add("vacio")
    req = Requisitos()
    req.aplicar_manual({
        "inventario": ["llave", "bola"],
        "hechos": [{"id": "M10@ep.1", "tipo": "meta", "verbo": "MOVER", "objetivo": "igual",
                    "necesidad": "hambre", "emparejar": True}],
    })
    cuerpo = Cuadricula()
    onda = Onda(1, 50, 100.0)
    onda.percibir("Propiocepcion", Pieza(id="yo", tipo="Propiocepcion",
                                         carga={"ubicacion": f"celda_{aqui[0]}_{aqui[1]}"}))
    for pos in vecinos_lugar:
        onda.percibir("Exterocepcion", Pieza(
            id=f"celda_{pos[0]}_{pos[1]}", tipo="Exterocepcion",
            carga={"clase": "suelo", "rasgos": {"lugar": 1.0, "novedad": 1.0}, "datos": {"pos": pos}},
        ))
    secciones = {"cuadricula": mapa, "requisitos": req}
    mem = SimpleNamespace(
        tiene_seccion=lambda n: n in secciones,
        seccion=lambda n: secciones[n],
        peligrosa=lambda c: False,
    )
    return SimpleNamespace(
        onda=onda,
        cuerpo=cuerpo,
        espacio=cuerpo,
        memoria=mem,
        con_experiencia=True,
        ubicacion=lambda: f"celda_{aqui[0]}_{aqui[1]}",
    )


def test_emparejar_inhibe_eleccion_sin_muestra_y_elige_coincidencia() -> None:
    est = PerseguirMetas()
    # Bifurcación en (5,3) con llave en (5,1) y bola en (5,5); sin muestra aún; pasillo no visto al oeste de (4,3)
    casillas = {
        (4, 3): "vacio", (5, 3): "vacio", (5, 2): "vacio", (5, 4): "vacio",
        (5, 1): "llave", (5, 5): "bola",
        (4, 2): "pared", (4, 4): "pared", (6, 3): "pared",
    }
    ctx_sin = _ctx_emparejar((5, 3), casillas, ((4, 3), (5, 2), (5, 4)))
    paso_sin = est._resolver_emparejar(ctx_sin)
    assert paso_sin is not None
    # No entra en (5,2) ni (5,4) (contiguas al par de elección): retrocede hacia (4,3) a buscar la muestra
    assert paso_sin.objetivo == "celda_4_3"

    # Ahora la muestra (llave) ya se vio en (1,2): debe ir hacia (5,2) (contigua a la llave de elección, no a la bola)
    casillas_con = {**casillas, (1, 2): "llave"}
    ctx_con = _ctx_emparejar((5, 3), casillas_con, ((4, 3), (5, 2), (5, 4)))
    paso_con = est._resolver_emparejar(ctx_con)
    assert paso_con is not None
    assert paso_con.objetivo == "celda_5_2"


def test_humo_memory_s7_con_manual() -> None:
    for k in range(5):
        m = MundoMiniGrid(entorno="MiniGrid-MemoryS7-v0")
        m.reiniciar(31 + k)
        memoria = Memoria(m.perfil.memoria)
        memoria.aplicar_manual(m.manual())
        org = Organismo(m, crear_sistemas(), Arquetipo(linaje="MiniGrid"), memoria, Azar(31 + k), con_experiencia=True)
        org.ops_por_ms = 40.0
        org.vivir(500)
        assert m.diagnostico()["causa_fin"] == "objetivo"
        m.cerrar()
