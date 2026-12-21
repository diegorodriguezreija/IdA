"""El arnés de equivalencia cubre la memoria episódica (F2-16): la base es una vida de IdA del laboratorio con la
especificación actual, y la comparación ve un cambio en una elección y no los metadatos."""

import copy
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))

import equivalencia as eq  # noqa: E402
import laboratorio as lab  # noqa: E402
import laboratorio_rd as lrd  # noqa: E402
from datos_json import leer_json  # noqa: E402


def test_la_vida_del_laboratorio_entra_en_el_arnes() -> None:
    base = leer_json(os.path.join(eq.DIR_DATOS, eq.BASE_LAB))
    assert base["hash_especificacion"] == lab.hash_json(lrd.leer_espec("minigrid", eq.PRUEBA_LAB))
    assert (base["agente"], base["semilla"], base["vidas"]) == ("ida", eq.SEMILLA_LAB, 1) and base["arbol_limpio"]
    fila = base["vidas_filas"][0]
    assert fila["latidos_cortados"] == 0
    con = [e for e in fila["ensayos"] if not e["previo"] and e["con_sucesos"] and e["d"] < 100 and e["elecciones"]]
    assert sum(e["elecciones"][0]["acierto"] for e in con) >= 6      # al azar serían menos de 3 de 8: decide la memoria


def test_la_comparacion_ve_una_eleccion_y_no_los_metadatos() -> None:
    base = leer_json(os.path.join(eq.DIR_DATOS, eq.BASE_LAB))
    otra = copy.deepcopy(base)
    otra["fecha"], otra["commit"], otra["vidas_filas"][0]["t_segundos"] = "otra", "otro", -1.0
    assert eq.comparar_estructuras(base, otra) == []
    e = next(e for e in otra["vidas_filas"][0]["ensayos"] if e["elecciones"])
    e["elecciones"][0]["pos"] += 1
    assert len(eq.comparar_estructuras(base, otra)) == 1
