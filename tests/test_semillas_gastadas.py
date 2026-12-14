"""Las herramientas de medición rechazan las semillas de validación ya gastadas (``docs/PUERTAS_CONDUCTA.md``,
apartado 5) salvo con ``--semilla-gastada``: MiniGrid 41, 42, 51 y 52; Crafter 41 y 42. Las reservadas siguen como
estaban (MiniGrid 3000–3009 se rechazan siempre; Crafter no rechaza ninguna).

Las evaluaciones no se ejecutan: ``evaluar_entorno`` y ``evaluar`` se sustituyen por una función que anota la llamada.
"""

import os
import sys
from typing import Any, Dict, List

import pytest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))

from herramientas import evaluar_minigrid as evm  # noqa: E402


@pytest.fixture
def minigrid_sin_medir(monkeypatch: pytest.MonkeyPatch) -> List[int]:
    llamadas: List[int] = []

    def falsa(entorno: str, episodios: int, semilla: int, *args: Any, **kwargs: Any) -> Dict[str, Any]:
        llamadas.append(semilla)
        return {}

    monkeypatch.setattr(evm, "evaluar_entorno", falsa)
    monkeypatch.setattr(evm, "imprimir", lambda res: None)
    return llamadas


def test_gastadas_de_minigrid() -> None:
    assert evm.GASTADAS == (41, 42, 51, 52)


@pytest.mark.parametrize("semilla", [41, 42, 51, 52])
def test_minigrid_rechaza_gastadas(semilla: int, minigrid_sin_medir: List[int], capsys: Any) -> None:
    with pytest.raises(SystemExit) as e:
        evm.main(["--semilla", str(semilla), "--episodios", "1", "--quiet"])
    assert e.value.code == 2
    err = capsys.readouterr().err
    assert "gastada" in err and "PUERTAS_CONDUCTA.md" in err
    assert minigrid_sin_medir == []


@pytest.mark.parametrize("semilla", [41, 52])
def test_minigrid_admite_gastadas_con_la_opcion(semilla: int, minigrid_sin_medir: List[int]) -> None:
    assert evm.main(["--semilla", str(semilla), "--episodios", "1", "--quiet", "--entorno", "MiniGrid-Empty-5x5-v0",
                     "--semilla-gastada"]) == 0
    assert minigrid_sin_medir == [semilla]


@pytest.mark.parametrize("semilla", [31, 32, 43, 44, 53, 81])
def test_minigrid_no_rechaza_las_demas(semilla: int, minigrid_sin_medir: List[int]) -> None:
    assert evm.main(["--semilla", str(semilla), "--episodios", "1", "--quiet", "--entorno",
                     "MiniGrid-Empty-5x5-v0"]) == 0
    assert minigrid_sin_medir == [semilla]


def test_minigrid_reservadas_siguen_rechazadas_con_la_opcion(minigrid_sin_medir: List[int]) -> None:
    with pytest.raises(SystemExit) as e:
        evm.main(["--semilla", "3000", "--episodios", "1", "--quiet", "--semilla-gastada"])
    assert e.value.code == 2
    assert minigrid_sin_medir == []


@pytest.mark.parametrize("semilla", [3000, 3005, 3009])
@pytest.mark.parametrize("extra", [[], ["--semilla-gastada"], ["--semilla-reservada", "g5"], ["--semilla-reservada", "linaje"]])
def test_minigrid_g5_gastadas_rechazadas_con_cualquier_bandera(
    semilla: int, extra: List[str], minigrid_sin_medir: List[int]
) -> None:
    with pytest.raises(SystemExit) as e:
        evm.main(["--semilla", str(semilla), "--episodios", "1", "--quiet", "--entorno", "MiniGrid-Empty-5x5-v0", *extra])
    assert e.value.code == 2
    assert minigrid_sin_medir == []


@pytest.mark.parametrize("semilla", [3100, 3105, 3109])
@pytest.mark.parametrize("extra", [[], ["--semilla-gastada"], ["--semilla-reservada", "g5"]])
def test_minigrid_linaje_rechazada_sin_bandera_o_con_g5(
    semilla: int, extra: List[str], minigrid_sin_medir: List[int]
) -> None:
    with pytest.raises(SystemExit) as e:
        evm.main(["--semilla", str(semilla), "--episodios", "1", "--quiet", "--entorno", "MiniGrid-Empty-5x5-v0", *extra])
    assert e.value.code == 2
    assert minigrid_sin_medir == []


@pytest.mark.parametrize("semilla", [3100, 3109])
def test_minigrid_linaje_admitida_con_su_bandera(semilla: int, minigrid_sin_medir: List[int]) -> None:
    assert evm.main(["--semilla", str(semilla), "--episodios", "1", "--quiet", "--entorno", "MiniGrid-Empty-5x5-v0",
                     "--semilla-reservada", "linaje"]) == 0
    assert minigrid_sin_medir == [semilla]


@pytest.mark.parametrize("semilla", [3110, 3115, 3119])
@pytest.mark.parametrize("extra", [[], ["--semilla-gastada"], ["--semilla-reservada", "linaje"]])
def test_minigrid_linaje_3110_rechazada_sin_su_bandera(
    semilla: int, extra: List[str], minigrid_sin_medir: List[int]
) -> None:
    """Paso 5b, tarea 4a: el bloque 3110–3119 solo se abre con ``--semilla-reservada linaje_3110``."""
    with pytest.raises(SystemExit) as e:
        evm.main(["--semilla", str(semilla), "--episodios", "1", "--quiet", "--entorno", "MiniGrid-Empty-5x5-v0", *extra])
    assert e.value.code == 2
    assert minigrid_sin_medir == []


def test_minigrid_linaje_3110_no_abre_otras_semillas(minigrid_sin_medir: List[int]) -> None:
    for semilla in (3100, 3120, 31):
        with pytest.raises(SystemExit) as e:
            evm.main(["--semilla", str(semilla), "--episodios", "1", "--quiet", "--entorno", "MiniGrid-Empty-5x5-v0",
                      "--semilla-reservada", "linaje_3110"])
        assert e.value.code == 2
    assert minigrid_sin_medir == []


def test_minigrid_lavacrossings9n2_rechazada_como_reservada(minigrid_sin_medir: List[int], capsys: Any) -> None:
    with pytest.raises(SystemExit) as e:
        evm.main(["--semilla", "31", "--episodios", "1", "--quiet", "--entorno", "MiniGrid-LavaCrossingS9N2-v0"])
    assert e.value.code == 2
    assert "reservadas" in capsys.readouterr().err
    assert minigrid_sin_medir == []


def test_minigrid_ayuda_remite_a_las_puertas(capsys: Any) -> None:
    with pytest.raises(SystemExit):
        evm.main(["--help"])
    salida = " ".join(capsys.readouterr().out.split())
    assert "--semilla-gastada" in salida and "PUERTAS_CONDUCTA.md, apartado 5" in salida


# ---------------------------------------------------------------- Crafter


@pytest.fixture
def crafter_sin_medir(monkeypatch: pytest.MonkeyPatch) -> Any:
    pytest.importorskip("crafter")
    import evaluar_crafter as evc
    llamadas: List[int] = []

    def falsa(**kw: Any) -> Dict[str, Any]:
        llamadas.append(kw["semilla_base"])
        return {}

    monkeypatch.setattr(evc, "evaluar", falsa)
    monkeypatch.setattr(evc, "imprimir_informe", lambda res: None)
    return evc, llamadas


def test_gastadas_de_crafter(crafter_sin_medir: Any) -> None:
    evc, _ = crafter_sin_medir
    assert evc.GASTADAS == (41, 42)


@pytest.mark.parametrize("semilla", [41, 42])
def test_crafter_rechaza_gastadas(semilla: int, crafter_sin_medir: Any, capsys: Any) -> None:
    evc, llamadas = crafter_sin_medir
    with pytest.raises(SystemExit) as e:
        evc.main(["--semilla", str(semilla), "--pasos", "10", "--quiet"])
    assert e.value.code == 2
    err = capsys.readouterr().err
    assert "gastada" in err and "PUERTAS_CONDUCTA.md" in err
    assert llamadas == []


def test_crafter_rechaza_gastadas_tambien_al_verificar_determinismo(crafter_sin_medir: Any) -> None:
    evc, _ = crafter_sin_medir
    with pytest.raises(SystemExit) as e:
        evc.main(["--semilla", "41", "--verificar-determinismo", "10"])
    assert e.value.code == 2


@pytest.mark.parametrize("semilla", [41, 42])
def test_crafter_admite_gastadas_con_la_opcion(semilla: int, crafter_sin_medir: Any) -> None:
    evc, llamadas = crafter_sin_medir
    assert evc.main(["--semilla", str(semilla), "--pasos", "10", "--quiet", "--semilla-gastada"]) == 0
    assert llamadas == [semilla]


@pytest.mark.parametrize("semilla", [31, 32, 33, 61, 67, 1000, 2000, 2009])
def test_crafter_no_rechaza_las_demas(semilla: int, crafter_sin_medir: Any) -> None:
    """Las reservadas de Crafter (1000–1009 y 2000–2009) siguen como estaban: la herramienta no las rechaza."""
    evc, llamadas = crafter_sin_medir
    assert evc.main(["--semilla", str(semilla), "--pasos", "10", "--quiet"]) == 0
    assert llamadas == [semilla]


def test_crafter_ayuda_remite_a_las_puertas(crafter_sin_medir: Any, capsys: Any) -> None:
    evc, _ = crafter_sin_medir
    with pytest.raises(SystemExit):
        evc.main(["--help"])
    salida = " ".join(capsys.readouterr().out.split())
    assert "--semilla-gastada" in salida and "PUERTAS_CONDUCTA.md, apartado 5" in salida
