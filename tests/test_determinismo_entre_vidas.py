"""Determinismo entre vidas del mismo proceso (encargo 31): tras una vida con otra semilla, dos vidas seguidas con la misma
semilla dan la misma trayectoria. Con plazo lógico (O11) y sin latidos cortados: con el plazo de reloj, la guillotina
corta latidos según la carga de la máquina, y en un latido cortado no se actúa."""

import hashlib
import importlib.util
from typing import Any, Dict, List, Optional, Tuple

import pytest

from ida.ejecutor import ejecutar

PLAZO_LOGICO = 40   # operaciones por ms, el de los demás tests con plazo lógico (tests/test_escena_*.py)

MUNDOS: List[Tuple[str, int, Optional[Dict[str, Any]]]] = [
    ("minimo", 150, None),
    ("snake", 150, {"simulado": True}),
    ("crafter", 60, None),
]


def _vida(mundo: str, semilla: int, latidos: int, opciones: Optional[Dict[str, Any]], datos: str) -> Tuple[str, List[int]]:
    """La huella de la trayectoria (latido, verbo, objetivo, puntuación) y los latidos cortados por la guillotina."""
    traza: List[Tuple[Any, ...]] = []
    cortados: List[int] = []

    def anotar(o: Any, onda: Any, reg: Any) -> None:
        accion = onda.reactiva.ef.get("Accion", {}).get("Accion")
        verbo = accion.carga["verbo"].value if accion else ""
        objetivo = accion.carga.get("objetivo", "") if accion else ""
        traza.append((onda.ciclo, verbo, repr(objetivo), o.mundo.puntuacion()))
        if onda.guillotina:
            cortados.append(onda.ciclo)

    ejecutar(mundo, latidos=latidos, semilla=semilla, generaciones=1, tabula_rasa=True, consola=False, datos=datos,
             opciones_mundo=opciones, plazo_logico=PLAZO_LOGICO, al_latir=anotar)
    assert traza
    return hashlib.sha256(repr(traza).encode()).hexdigest(), cortados


@pytest.mark.parametrize("mundo,latidos,opciones", MUNDOS, ids=[m for m, _, _ in MUNDOS])
def test_dos_vidas_seguidas_con_la_misma_semilla_dan_la_misma_trayectoria(mundo, latidos, opciones, tmp_path):
    if mundo == "crafter" and importlib.util.find_spec("crafter") is None:
        pytest.skip("crafter no está instalado")
    _vida(mundo, 2, latidos, opciones, str(tmp_path / "otra"))
    h1, c1 = _vida(mundo, 1, latidos, opciones, str(tmp_path / "a"))
    h2, c2 = _vida(mundo, 1, latidos, opciones, str(tmp_path / "b"))
    assert c1 == c2 == []
    assert h1 == h2
