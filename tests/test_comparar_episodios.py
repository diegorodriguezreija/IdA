"""``herramientas/comparar_episodios.py``: compara episodio a episodio dos JSON de ``evaluar_crafter.py`` por su firma
(pasos y logros), y descarta el último episodio de la medida si se cortó por el tope de pasos."""

import json
import os
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERRAMIENTA = os.path.join(RAIZ, "herramientas", "comparar_episodios.py")
sys.path.insert(0, RAIZ)

from herramientas.datos_json import leer_json  # noqa: E402


def _json(ruta, pasos, episodios):
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump({"commit": "abcdef0123", "pasos": pasos,
                   "por_episodio": [{"pasos": p, "logros": logros} for p, logros in episodios]}, f)
    return str(ruta)


def _salida(*args):
    return subprocess.run([sys.executable, HERRAMIENTA, *args], capture_output=True, text=True, check=True).stdout


def test_identicos_y_primer_distinto(tmp_path):
    ref = _json(tmp_path / "ref.json", 100, [(10, ["a"]), (20, ["b", "a"]), (30, [])])
    igual = _json(tmp_path / "igual.json", 100, [(10, ["a"]), (20, ["a", "b"]), (30, [])])
    distinto = _json(tmp_path / "distinto.json", 100, [(10, ["a"]), (21, ["a", "b"]), (30, [])])
    assert "idénticos: 3 de 3" in _salida(ref, igual) and "distinto (índice base 0): ninguno" in _salida(ref, igual)
    salida = _salida(ref, distinto, "--episodio", "1")
    assert "idénticos: 2 de 3" in salida and "distinto (índice base 0): 1" in salida
    assert "episodio 1 en medida: 21 pasos, 2 logros" in salida


def test_descarta_el_ultimo_episodio_cortado(tmp_path):
    ref = _json(tmp_path / "ref.json", 100, [(10, ["a"]), (20, ["b"]), (30, [])])
    corta = _json(tmp_path / "corta.json", 25, [(10, ["a"]), (20, ["b"]), (5, [])])
    assert "idénticos: 2 de 2" in _salida(ref, corta)


def _mg(ruta, filas, desde=1, semilla=81, entorno="MiniGrid-KeyCorridorS3R2-v0"):
    """Un JSON mínimo de evaluar_minigrid.py: ``filas`` es una lista de (éxito, pasos) desde el episodio ``desde``."""
    por_episodio = [{"episodio": desde + i, "semilla": 1000 + desde + i, "exito": e, "causa_fin": "objetivo" if e else "tiempo",
                     "pasos": p, "latidos": 2 * p, "pos_final": [1, 1], "latidos_cortados": 0, "mision_reconocida": True}
                    for i, (e, p) in enumerate(filas)]
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump({"commit": "abcdef0123", "semilla": semilla, "configuracion": "manual", "plazo_logico": 40.0,
                   "latidos_por_paso": 20, "herencia": False, "episodios": len(filas), "desde": desde,
                   "entornos": [{"entorno": entorno, "por_episodio": por_episodio}]}, f)
    return str(ruta)


def _ejecutar(*args):
    return subprocess.run([sys.executable, HERRAMIENTA, *args], capture_output=True, text=True)


def test_minigrid_une_si_el_solapamiento_es_identico(tmp_path):
    base = _mg(tmp_path / "base.json", [(True, 10), (False, 99), (True, 12)])
    cont = _mg(tmp_path / "cont.json", [(True, 12), (True, 7)], desde=3)      # el 3 se solapa
    salida = tmp_path / "unido.json"
    r = _ejecutar(base, cont, "--unir", str(salida))
    assert r.returncode == 0, r.stdout
    assert "idénticos 1 de 1 episodios comunes (3–3)" in r.stdout
    assert not salida.exists() and "unido.json.gz" in r.stdout          # política de datos: episodios en .json.gz
    unido = leer_json(str(salida) + ".gz")
    e = unido["entornos"][0]
    assert [f["episodio"] for f in e["por_episodio"]] == [1, 2, 3, 4]
    assert (e["exitos"], e["episodios"], unido["episodios"], unido["desde"]) == (3, 4, 4, 1)


def test_minigrid_no_une_si_difiere_o_hay_hueco(tmp_path):
    base = _mg(tmp_path / "base.json", [(True, 10), (False, 99), (True, 12)])
    distinta = _mg(tmp_path / "distinta.json", [(True, 13), (True, 7)], desde=3)
    hueco = _mg(tmp_path / "hueco.json", [(True, 7)], desde=5)
    otra_semilla = _mg(tmp_path / "otra.json", [(True, 7)], desde=4, semilla=82)
    for medida, motivo in ((distinta, "el episodio 3 difiere"), (hueco, "no van seguidos"), (otra_semilla, "«semilla»")):
        r = _ejecutar(base, medida, "--unir", str(tmp_path / "x.json"))
        assert r.returncode == 1 and motivo in r.stdout, r.stdout
    assert not (tmp_path / "x.json").exists() and not (tmp_path / "x.json.gz").exists()
