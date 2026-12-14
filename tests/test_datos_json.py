"""Política de datos (6/12/2026, ``herramientas/datos_json.py``): los JSON de episodios se escriben en ``.json.gz`` con gzip
reproducible y las herramientas leen ``.json`` y ``.json.gz`` igual."""

import gzip
import json
import os
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from herramientas import datos_json  # noqa: E402
from herramientas.datos_json import (  # noqa: E402
    escribir_episodios,
    leer_json,
    lineas,
    nombre_base,
    ruta_episodios,
    ruta_existente,
)

DATOS = {"semilla": 31, "por_episodio": [{"episodio": 1, "exito": True, "causa": "meta"}], "texto": "camión"}


def test_escribe_json_gz_reproducible(tmp_path):
    ruta = str(tmp_path / "a.json")
    real = escribir_episodios(ruta, DATOS, ensure_ascii=False, indent=1)
    assert real == ruta + ".gz" and os.path.exists(real) and not os.path.exists(ruta)
    with open(real, "rb") as f:
        crudo = f.read()
    assert crudo[:2] == b"\x1f\x8b"
    assert crudo[4:8] == b"\x00\x00\x00\x00"                          # mtime 0 en la cabecera gzip
    with gzip.open(real, "rt", encoding="utf-8") as f:
        assert json.load(f) == DATOS
    otra = str(tmp_path / "b" / "a.json")                             # crea la carpeta; mismo contenido, mismos bytes
    with open(escribir_episodios(otra, DATOS, ensure_ascii=False, indent=1), "rb") as f:
        assert f.read() == crudo


def test_ruta_ya_comprimida_o_de_otra_extension(tmp_path):
    assert ruta_episodios("x.json") == "x.json.gz"
    assert ruta_episodios("x.json.gz") == "x.json.gz"
    assert ruta_episodios("x.jsonl") == "x.jsonl"
    real = escribir_episodios(str(tmp_path / "c.json.gz"), DATOS)
    assert real.endswith("c.json.gz") and leer_json(real) == DATOS


def test_lee_los_dos_formatos_y_la_ruta_sin_gz(tmp_path):
    plano = tmp_path / "plano.json"
    plano.write_text(json.dumps(DATOS, ensure_ascii=False), encoding="utf-8")
    comprimido = escribir_episodios(str(tmp_path / "comprimido.json"), DATOS)
    assert leer_json(str(plano)) == leer_json(comprimido) == DATOS
    assert leer_json(str(tmp_path / "comprimido.json")) == DATOS        # la ruta de siempre encuentra el .gz
    assert ruta_existente(str(tmp_path / "comprimido.json")) == comprimido
    assert ruta_existente(str(plano)) == str(plano)
    disfrazado = tmp_path / "disfrazado.json"                         # gzip con extensión .json: por los bytes
    with open(comprimido, "rb") as f:
        disfrazado.write_bytes(f.read())
    assert leer_json(str(disfrazado)) == DATOS


def test_con_json_y_json_gz_se_lee_el_mas_reciente(tmp_path):
    """Si conviven un ``.json`` viejo y el ``.json.gz`` que escribe la herramienta, se lee el más reciente, no siempre el
    ``.json`` (el caso de regenerar las referencias de equivalencia sobre las de siempre)."""
    ruta = str(tmp_path / "base.json")
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump({"version": "vieja"}, f)
    real = escribir_episodios(ruta, {"version": "nueva"}, aviso=False)
    os.utime(ruta, (1_000_000, 1_000_000))
    os.utime(real, (2_000_000, 2_000_000))
    assert ruta_existente(ruta) == real
    assert leer_json(ruta) == {"version": "nueva"}
    os.utime(ruta, (3_000_000, 3_000_000))                            # el .json reescrito después: manda el .json
    assert ruta_existente(ruta) == ruta
    assert leer_json(ruta) == {"version": "vieja"}
    os.utime(ruta, (2_000_000, 2_000_000))                            # misma fecha: el .gz, lo que escriben las herramientas
    assert ruta_existente(ruta) == real


def test_jsonl_comprimido_y_nombre_base(tmp_path):
    ruta = tmp_path / "p.jsonl.gz"
    with gzip.open(ruta, "wt", encoding="utf-8") as f:
        f.write('{"pasos": 3}\n{"pasos": 4}\n')
    assert [json.loads(x) for x in lineas(str(ruta))] == [{"pasos": 3}, {"pasos": 4}]
    assert [nombre_base(r) for r in ("d/x.json", "d/x.json.gz", "x.jsonl", "x.jsonl.gz")] == ["x", "x", "x", "x"]


def test_avisa_si_queda_un_json_viejo_sin_comprimir(tmp_path, capsys):
    viejo = tmp_path / "v.json"
    viejo.write_text("{}", encoding="utf-8")
    escribir_episodios(str(viejo), DATOS)
    assert "ya existe" in capsys.readouterr().out
    assert viejo.read_text(encoding="utf-8") == "{}"                  # no se toca lo que ya existe


def test_las_herramientas_que_leen_aceptan_los_dos_formatos(tmp_path):
    """Lectores de las herramientas: resumen_evaluacion, resumen_minigrid y comparar_episodios con .json y .json.gz."""
    from herramientas.resumen_evaluacion import cargar_evaluacion
    from herramientas.resumen_minigrid import leer

    crafter = {"semilla_base": 31, "contabilidad": "entorno", "pasos_entorno": 10, "tasas_logros": {},
               "por_episodio": [{"pasos": 10, "logros": ["collect_wood"]}]}
    plano = tmp_path / "c.json"
    plano.write_text(json.dumps(crafter), encoding="utf-8")
    gz = escribir_episodios(str(tmp_path / "d.json"), crafter)
    assert cargar_evaluacion(str(plano)) == cargar_evaluacion(gz) == crafter

    parcial = tmp_path / "p.jsonl.gz"
    with gzip.open(parcial, "wt", encoding="utf-8") as f:
        f.write(json.dumps({"semilla_base": 31, "pasos": 10, "logros": []}) + "\n")
    assert cargar_evaluacion(str(parcial))["pasos_entorno"] == 10

    mg = {"semilla": 31, "configuracion": "manual", "entornos": []}
    plano_mg = tmp_path / "m.json"
    plano_mg.write_text(json.dumps(mg), encoding="utf-8")
    gz_mg = escribir_episodios(str(tmp_path / "n.json"), mg)
    assert [d["semilla"] for d in leer([str(plano_mg), gz_mg])] == [31, 31]

    herramienta = os.path.join(RAIZ, "herramientas", "comparar_episodios.py")
    r = subprocess.run([sys.executable, herramienta, str(plano), gz], capture_output=True, text=True, check=True)
    assert "idénticos: 1 de 1" in r.stdout


def test_el_modulo_no_depende_de_ida():
    """``datos_json`` solo usa la biblioteca estándar: las herramientas que miden otra raíz lo importan sin cruzar árboles."""
    with open(datos_json.__file__, encoding="utf-8") as f:
        fuente = f.read()
    assert "import ida" not in fuente and "from ida" not in fuente
