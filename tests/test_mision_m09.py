"""G5, regla 4.3 (``docs/historico/PROTOCOLO_G5.md``, 1.2): los marcadores ``{...}`` de las plantillas de misión, generalizados para
``M09`` (LockedRoom: ``{lockedroom_color}``, ``{keyroom_color}`` y ``{door_color}``). Cambio para una tarea no trabajada:
se prueba sin ejecutar LockedRoom (ni ``gymnasium.make`` ni ``reset``), con la cadena de misión tomada del código de
``minigrid`` (``LockedRoomEnv._gen_mission`` y la cadena que fija ``LockedRoomEnv._gen_grid``)."""

import ast
import inspect
import itertools
import re
import textwrap
from typing import Any, Dict, List

import pytest

pytest.importorskip("minigrid")

from minigrid.core.constants import COLOR_NAMES  # noqa: E402
from minigrid.envs.lockedroom import LockedRoomEnv  # noqa: E402

from ida.mundos.minigrid import adaptador  # noqa: E402

ESPERADO = (("COMER", "meta", None), "M09")


def _cadena_de_gen_grid() -> str:
    """La plantilla «%s» con la que ``LockedRoomEnv._gen_grid`` escribe ``self.mission`` (leída del código, sin ejecutarlo)."""
    arbol = ast.parse(textwrap.dedent(inspect.getsource(LockedRoomEnv._gen_grid)))
    for nodo in ast.walk(arbol):
        if (isinstance(nodo, ast.Assign) and any(isinstance(t, ast.Attribute) and t.attr == "mission" for t in nodo.targets)
                and isinstance(nodo.value, ast.BinOp) and isinstance(nodo.value.left, ast.Constant)):
            return str(nodo.value.left.value)
    raise AssertionError("no se encontró la misión en LockedRoomEnv._gen_grid")


def test_los_colores_de_minigrid_son_los_del_adaptador() -> None:
    assert set(COLOR_NAMES) == set(adaptador.COLORES)


@pytest.mark.parametrize("colores", list(itertools.product(COLOR_NAMES, repeat=3)))
def test_m09_casa_con_gen_mission(colores: Any) -> None:
    mision = LockedRoomEnv._gen_mission(*colores)
    assert adaptador.objetivo_de_mision(mision, adaptador.cargar_manual()) == ESPERADO


@pytest.mark.parametrize("cerrada, de_la_llave", [("red", "blue"), ("grey", "yellow"), ("purple", "green")])
def test_m09_casa_con_la_mision_de_gen_grid(cerrada: str, de_la_llave: str) -> None:
    """La cadena real del episodio: ``_gen_grid`` repite el color de la habitación cerrada como color de la puerta."""
    mision = _cadena_de_gen_grid() % (cerrada, de_la_llave, cerrada)
    assert adaptador.objetivo_de_mision(mision, adaptador.cargar_manual()) == ESPERADO


@pytest.mark.parametrize("mision", [
    "get the pink key from the red room, unlock the red door and go to the goal",
    "get the red key from the red room, unlock the red door and go to the goal now",
    "get the red key from the room, unlock the red door and go to the goal",
])
def test_m09_sin_lenguaje_libre(mision: str) -> None:
    assert adaptador.objetivo_de_mision(mision, adaptador.cargar_manual()) is None


def test_marcador_sin_palabras_declaradas() -> None:
    manual = {"hechos": [{"id": "X", "tipo": "mision", "plantilla": "go to the {size} room", "verbo": "COMER",
                          "objetivo": "meta"}]}
    with pytest.raises(ValueError):
        adaptador.plantillas(manual)


def test_marcador_repetido_pide_la_misma_palabra() -> None:
    manual = {"hechos": [{"id": "X", "tipo": "mision", "plantilla": "the {color} key opens the {color} door",
                          "verbo": "USAR", "objetivo": "puerta_con_llave"}]}
    assert adaptador.objetivo_de_mision("the red key opens the red door", manual) is not None
    assert adaptador.objetivo_de_mision("the red key opens the blue door", manual) is None


def _plantillas_antes(manual: Dict[str, Any]) -> List[str]:
    """La construcción anterior a la regla 4.3 (solo ``{color}`` y ``{obj_type}``), para las plantillas que no llevan otros."""
    salida = []
    for h in manual["hechos"]:
        if h.get("tipo") != "mision":
            continue
        patron = re.escape(str(h["plantilla"]))
        patron = patron.replace(re.escape("{color}"), "(?P<color>" + "|".join(adaptador.COLORES) + ")")
        patron = patron.replace(re.escape("{obj_type}"), "(?P<obj_type>" + "|".join(adaptador.TIPOS_MISION) + ")")
        salida.append("^" + patron + "$")
    return salida


def test_las_demas_plantillas_no_cambian() -> None:
    """Fuera de M09, la expresión de cada plantilla es la misma que antes del cambio."""
    manual = adaptador.cargar_manual()
    ahora = {h["id"]: p.pattern for p, h in adaptador.plantillas(manual)}
    antes = dict(zip([h["id"] for h in manual["hechos"] if h.get("tipo") == "mision"], _plantillas_antes(manual), strict=True))
    assert set(ahora) == set(antes)
    for hid in ahora:
        if hid != "M09":
            assert ahora[hid] == antes[hid], hid
