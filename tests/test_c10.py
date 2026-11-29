"""C10: la fuente de cada saber (manual, biblioteca, experiencia, herencia) y el hecho ``olvida`` en el registro del latido.

El observador solo lee: estos tests miran el registro. Archivos no tiene manual: el test le da uno con ``Mundo.manual``
(entra por ``Memoria.aplicar_manual`` al nacer, como el de Crafter). Con él, ``Estudio`` lee de verdad sus dos
hipótesis en una ``BibliotecaFija`` que solo sabe de una («afirma»): la otra recibe «no sabe» y sigue siendo del manual.
Una proposición de la experiencia leída en la biblioteca se simula con lo mismo que hace ``Estudio`` al terminar una
lectura (``RegistroLectura`` ``leido`` con su respuesta en ``Memoria.lecturas`` y ``Proposicion.aplicar_autoridad``).
"""

import json
import os
import re
from typing import Any, Dict, List, Optional

import pytest

from ida.bibliotecas.fija import BibliotecaFija
from ida.ejecutor import ejecutar
from ida.mundos import cargar
from ida.nucleo.biblioteca import EstadoLectura, RegistroLectura
from ida.nucleo.vocabulario import EstadoSaber
from ida.telemetria.analisis import clave_proposicion, series_de
from ida.telemetria.esquema import validar
from ida.telemetria.hechos import ORDEN_FUENTES
from ida.telemetria.servidor import WEB

MANUAL = {"hechos": [
    {"tipo": "proposicion", "sujeto": "manual_leido", "relacion": "NUTRITIVO", "veredicto": "afirma"},
    {"tipo": "proposicion", "sujeto": "manual_solo", "relacion": "NUTRITIVO", "veredicto": "afirma"},
]}
LATIDO_LECTURA = 60   # la lectura simulada (la real del manual termina antes)


def _leer(org: Any, p: Any, latido: int) -> None:
    """Lo que hace ``Estudio`` al terminar una lectura: la respuesta en el registro de lecturas y la autoridad."""
    clave = f"{p.sujeto}:{p.relacion.name}"
    org.memoria.lecturas.append(RegistroLectura(id=f"lec_test_{p.sujeto}", inicio=latido - 6, elementos=[(p.sujeto, p.relacion.name)],
                                                estado=EstadoLectura.LEIDO, respuesta={clave: {"veredicto": "afirma", "confianza": 0.9}}))
    p.aplicar_autoridad("afirma", 0.9, org.arquetipo.deferencia * 2.0, latido)


@pytest.fixture(scope="module")
def vida_archivos(tmp_path_factory) -> Dict[str, Any]:
    clase = cargar("archivos")
    original = clase.manual
    registros: List[Dict[str, Any]] = []
    leida: Dict[str, Any] = {}

    def al_latir(o: Any, onda: Any, r: Optional[Dict[str, Any]]) -> None:
        registros.append(r)
        if onda.ciclo == LATIDO_LECTURA:
            propia = next(p for p in sorted(o.memoria.saber.values(), key=lambda p: (p.sujeto, p.relacion.name))
                          if p.c_aut is None and not p.heredada and p.estado(onda.ciclo) == EstadoSaber.HIPOTESIS)
            _leer(o, propia, onda.ciclo)
            leida.update(sujeto=propia.sujeto, relacion=propia.relacion.name)

    clase.manual = lambda self: MANUAL
    try:
        ejecutar("archivos", latidos=80, semilla=1, consola=False, datos=str(tmp_path_factory.mktemp("c10") / "archivos"),
                 al_latir=al_latir, nivel="completo", plazo_logico=40, tabula_rasa=True,
                 biblioteca=BibliotecaFija({("manual_leido", "NUTRITIVO"): ("afirma", 0.9)}))
    finally:
        clase.manual = original
    return {"registros": registros, "leida": leida}


def _saber(r: Dict[str, Any], sujeto: str, relacion: str = "NUTRITIVO") -> Dict[str, Any]:
    return next(s for s in r["saber"] if s["sujeto"] == sujeto and s["relacion"] == relacion)


def test_cada_saber_lleva_su_fuente_y_todas(vida_archivos):
    for r in vida_archivos["registros"]:
        assert validar(r) == [], validar(r)[:3]
        for s in r["saber"]:
            assert s["fuentes"] and s["fuente"] == s["fuentes"][0]
            assert list(s["fuentes"]) == [f for f in ORDEN_FUENTES if f in s["fuentes"]]   # en el orden de la regla


def test_la_biblioteca_se_distingue_del_manual(vida_archivos):
    regs, leida = vida_archivos["registros"], vida_archivos["leida"]
    primero, ultimo = regs[0], regs[-1]
    for sujeto in ("manual_leido", "manual_solo"):                 # al nacer, las dos son del manual
        assert _saber(primero, sujeto)["fuentes"] == ["manual"] and _saber(primero, sujeto)["autoridad"] is True
    # la lectura real: Estudio lee las dos; la biblioteca afirma una y no sabe de la otra
    cambio = next(r for r in regs if _saber(r, "manual_leido")["fuente"] == "biblioteca")
    assert cambio["latido"] < LATIDO_LECTURA
    assert _saber(ultimo, "manual_solo")["fuente"] == "manual"     # «no sabe» no es testimonio
    leido = _saber(ultimo, "manual_leido")
    assert leido["fuente"] == "biblioteca" and leido["fuentes"] == ["biblioteca", "manual"]
    # la simulada, sobre una proposición de la experiencia
    antes = regs[LATIDO_LECTURA - 1]                                # el registro del latido de la lectura (antes de ella)
    assert _saber(antes, leida["sujeto"], leida["relacion"])["fuentes"] == ["experiencia"]
    propia = _saber(ultimo, leida["sujeto"], leida["relacion"])
    assert propia["fuente"] == "biblioteca" and propia["fuentes"] == ["biblioteca", "experiencia"]
    assert propia["autoridad"] is True                              # «autoridad» sigue como antes
    assert ultimo["resumen_saber"]["fuentes"]["biblioteca"] == 2
    assert ultimo["resumen_saber"]["fuentes"]["manual"] == 1


def test_las_series_toman_la_fuente_del_registro(vida_archivos):
    series = series_de(vida_archivos["registros"])
    p = next(x for x in series["saber"] if x.get("sujeto") == "manual_leido")
    assert p["fuente"] == "biblioteca" and p["fuentes"] == ["biblioteca", "manual"]
    assert p["historia"][0][4] == "manual" and p["historia"][-1][4] == "biblioteca"


# --- olvida -----------------------------------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def vida_minimo(tmp_path_factory) -> List[Dict[str, Any]]:
    registros: List[Dict[str, Any]] = []
    ejecutar("minimo", latidos=600, semilla=1, consola=False, datos=str(tmp_path_factory.mktemp("c10") / "minimo"),
             al_latir=lambda o, onda, r: registros.append(r), nivel="completo", plazo_logico=40, tabula_rasa=True)
    return registros


def test_un_sueno_emite_olvida_y_lo_olvidado_ya_no_esta(vida_minimo):
    regs = vida_minimo
    assert any(h["tipo"] == "duerme" for r in regs for h in r["hechos"])
    olvidos = [(i, h) for i, r in enumerate(regs) for h in r["hechos"] if h["tipo"] == "olvida"]
    assert olvidos
    props = 0
    for i, h in olvidos:
        assert validar(regs[i]) == []
        assert any(x["tipo"] == "duerme" for x in regs[i]["hechos"])            # hoy solo se olvida al dormir
        assert h["saberes"] or h["aristas"] > 0
        ahora = {(s["sujeto"], s["relacion"]) for s in regs[i]["saber"]}       # completo: el saber entero
        antes = {(s["sujeto"], s["relacion"]): s for s in regs[i - 1]["saber"]}
        for s in h["saberes"]:
            assert s["saber"] in ("proposicion", "requisito", "recuerdo") and s["fuente"] in ORDEN_FUENTES
            if s["saber"] == "proposicion":
                props += 1
                clave = (s["clase"], s["relacion"])
                assert clave not in ahora and clave in antes
                assert s["estado"] == antes[clave]["estado"] and s["fuente"] == antes[clave]["fuente"]
    assert props >= 1


def test_la_linea_de_tiempo_marca_lo_olvidado(vida_minimo):
    series = series_de(vida_minimo)
    i, h = next((i, h) for i, r in enumerate(vida_minimo) for h in r["hechos"]
                if h["tipo"] == "olvida" and any(s["saber"] == "proposicion" for s in h["saberes"]))
    s = next(s for s in h["saberes"] if s["saber"] == "proposicion")
    p = next(x for x in series["saber"] if x["clave"] == clave_proposicion(s["clase"], s["relacion"]))
    assert any(e["tipo"] == "olvida" and e["n"] == i for e in p["eventos"])
    assert any(paso[0] == i and paso[2] == "olvidada" for paso in p["historia"])
    assert any(x["tipo"] == "olvida" for x in series["hechos"])


def test_olvida_no_depende_del_nivel(tmp_path):
    """El hecho se deduce igual con el registro cognitivo (el saber trae solo 20) y con el completo."""
    por_nivel = {}
    for nivel in ("vital", "cognitivo"):
        regs: List[Dict[str, Any]] = []
        ejecutar("minimo", latidos=600, semilla=1, consola=False, datos=str(tmp_path / nivel), nivel=nivel, plazo_logico=40,
                 al_latir=lambda o, onda, r, regs=regs: regs.append(r), tabula_rasa=True)
        por_nivel[nivel] = [(r["latido"], h) for r in regs for h in r["hechos"] if h["tipo"] == "olvida"]
    assert por_nivel["vital"] and por_nivel["vital"] == por_nivel["cognitivo"]


# --- plantillas -------------------------------------------------------------------------------------------------------
PLANTILLAS_OLVIDA = ["hecho.olvida", "hecho.olvida_requisito", "hecho.olvida_recuerdo", "hecho.olvida_mas",
                     "hecho.olvida_caminos", "hecho.olvida_y_caminos", "epi.evento.olvida", "epi.resumen_olvida"]


def _textos(idioma: str) -> Dict[str, str]:
    with open(os.path.join(WEB, "i18n", f"{idioma}.json"), encoding="utf-8") as f:
        return json.load(f)


def test_plantillas_de_olvida_en_los_dos_idiomas():
    es, en = _textos("es"), _textos("en")
    for clave in PLANTILLAS_OLVIDA:
        assert clave in es and clave in en, clave
        assert set(re.findall(r"\{(\w+)\}", es[clave])) == set(re.findall(r"\{(\w+)\}", en[clave])), clave
        assert set(re.findall(r"\{(\w+)\|", es[clave])) == set(re.findall(r"\{(\w+)\|", en[clave])), clave   # plurales
    with open(os.path.join(WEB, "frases.js"), encoding="utf-8") as f:
        frases = f.read()
    for clave in PLANTILLAS_OLVIDA[:6]:                          # la frase del diario las usa todas
        assert f"'{clave}'" in frases, clave
