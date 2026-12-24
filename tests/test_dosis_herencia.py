"""Tests de herramientas/dosis_herencia.py (encargo 73, con añadidos de A2)."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple, cast

import pytest

from herramientas.arnes.medicion import CONTRATO_ARNES, _ejecutar_vida_real, crear_mundo, preparar_perfil
from herramientas.dosis_herencia import (
    CLAVE_VECES_LEGADO,
    cargar_jsonl,
    con_condicion,
    con_observador_empuje,
    ejecutar_condicion,
    es_hundido,
    escribir_jsonl,
    fijar_dosis_c2_a_ciegas,
)
from ida.core.actuar.tribunal_v2 import TribunalV2
from ida.core.memoria.valor_actos import PesosActos, ValorActos
from ida.nucleo.azar import Azar
from ida.s2.reaccionar.valor_llevado import ValorLlevado


def _correr_vida_actos(
    tarea: str,
    semilla: int,
    *,
    condicion: str | None = None,
    legado: Dict[str, Any] | None = None,
    con_herencia: bool = True,
    longitud_pradera: int | None = None,
    curiosidad_c2: float | None = None,
    observar_empuje: bool = False,
) -> Tuple[List[str], Dict[str, Any], Dict[str, Any], Dict[str, Any]]:
    acum: Dict[str, Any] = {"suma": 0.0, "n": 0}

    def _hacer() -> Tuple[List[str], Dict[str, Any], Dict[str, Any], Dict[str, Any]]:
        mundo = crear_mundo(tarea, contrato=CONTRATO_ARNES)
        if tarea == "pradera" and longitud_pradera is not None:
            mundo.longitud = longitud_pradera
        abl: Tuple[str, ...] = () if con_herencia else ("herencia",)
        mundo.perfil = preparar_perfil(mundo.perfil, nucleo="v2", ablaciones=abl)
        try:
            res, nuevo_legado = _ejecutar_vida_real(
                mundo,
                Azar(semilla),
                legado or {},
                con_herencia,
                plazo_logico=40.0,
                grabar_actos=True,
            )
            return list(res["actos"]), res, nuevo_legado, {"suma": acum["suma"], "n": acum["n"]}
        finally:
            mundo.cerrar()

    if condicion is None and not observar_empuje:
        return _hacer()
    if condicion is None and observar_empuje:
        with con_observador_empuje(acum):
            return _hacer()
    assert condicion is not None
    if observar_empuje:
        with con_condicion(condicion, curiosidad_c2=curiosidad_c2), con_observador_empuje(acum):
            return _hacer()
    with con_condicion(condicion, curiosidad_c2=curiosidad_c2):
        return _hacer()


# ---------------------------------------------------------------------------
# 1. Con R (y observador de empuje), la vida sale idéntica acto a acto al núcleo puro
# ---------------------------------------------------------------------------
def test_referencia_identica_acto_a_acto_minigrid() -> None:
    actos_puro, res_puro, leg_puro, _ = _correr_vida_actos("MiniGrid-DoorKey-8x8-v0", 390001, condicion=None)
    actos_r, res_r, leg_r, emp = _correr_vida_actos(
        "MiniGrid-DoorKey-8x8-v0", 390001, condicion="R", observar_empuje=True
    )
    assert len(actos_puro) > 0
    assert actos_r == actos_puro
    assert res_r["exito"] == res_puro["exito"]
    assert res_r["pasos"] == res_puro["pasos"]
    assert leg_r == leg_puro
    assert emp["n"] > 0
    assert emp["suma"] > 0.0


def test_referencia_identica_acto_a_acto_pradera() -> None:
    actos_puro, res_puro, leg_puro, _ = _correr_vida_actos(
        "pradera", 390001, condicion=None, longitud_pradera=120
    )
    actos_r, res_r, leg_r, emp = _correr_vida_actos(
        "pradera", 390001, condicion="R", longitud_pradera=120, observar_empuje=True
    )
    assert len(actos_puro) > 0
    assert actos_r == actos_puro
    assert res_r["pasos"] == res_puro["pasos"]
    assert leg_r == leg_puro
    assert emp["n"] > 0
    assert emp["suma"] > 0.0


@pytest.mark.skipif(sys.platform == "win32", reason="MiniHack solo corre en Linux/WSL")
def test_referencia_identica_acto_a_acto_minihack() -> None:
    actos_puro, res_puro, leg_puro, _ = _correr_vida_actos("MiniHack-KeyRoom-S5-v0", 390001, condicion=None)
    actos_r, res_r, leg_r, emp = _correr_vida_actos(
        "MiniHack-KeyRoom-S5-v0", 390001, condicion="R", observar_empuje=True
    )
    assert len(actos_puro) > 0
    assert actos_r == actos_puro
    assert res_r["exito"] == res_puro["exito"]
    assert res_r["pasos"] == res_puro["pasos"]
    assert leg_r == leg_puro
    assert emp["n"] > 0


# ---------------------------------------------------------------------------
# 2. Condiciones C y C2: solo cambian CURIOSIDAD y se restauran al salir
# ---------------------------------------------------------------------------
def test_condiciones_c_y_c2_solo_cambian_curiosidad_y_restauran() -> None:
    orig_curiosidad = ValorLlevado.CURIOSIDAD
    orig_cansancio = ValorLlevado.CANSANCIO
    orig_legado = PesosActos.legado
    orig_td = ValorActos._td
    orig_nov = ValorLlevado.novedad
    orig_trib = TribunalV2.reactiva

    with con_condicion("C"):
        assert ValorLlevado.CURIOSIDAD == pytest.approx(0.25)
        assert ValorLlevado.CANSANCIO == orig_cansancio
        assert PesosActos.legado is orig_legado
        assert ValorActos._td is orig_td
    assert ValorLlevado.CURIOSIDAD == orig_curiosidad

    with con_condicion("C2", curiosidad_c2=0.137):
        assert ValorLlevado.CURIOSIDAD == pytest.approx(0.137)
        assert ValorLlevado.CANSANCIO == orig_cansancio
        assert PesosActos.legado is orig_legado
        assert ValorActos._td is orig_td
    assert ValorLlevado.CURIOSIDAD == orig_curiosidad
    assert ValorLlevado.novedad is orig_nov
    assert TribunalV2.reactiva is orig_trib

    with pytest.raises(ValueError):
        with con_condicion("C2"):
            pass


def test_fijar_dosis_c2_a_ciegas(tmp_path: Path) -> None:
    ruta_jsonl = tmp_path / "res.jsonl"
    ruta_c2 = tmp_path / "dosis_c2.json"
    escribir_jsonl(
        ruta_jsonl,
        {
            "tarea_clave": "pradera",
            "condicion": "R",
            "media": 600.0,
            "empuje_novedad": {"media_cuentan": 0.10, "elecciones_cuentan": 1000},
        },
    )
    escribir_jsonl(
        ruta_jsonl,
        {
            "tarea_clave": "pradera",
            "condicion": "F",
            "media": 999.0,
            "empuje_novedad": {"media_cuentan": 0.03, "elecciones_cuentan": 1000},
        },
    )
    entrada = fijar_dosis_c2_a_ciegas(ruta_jsonl, ruta_c2, "pradera")
    assert entrada["proporcion"] == pytest.approx(0.3)
    assert entrada["curiosidad_c2"] == pytest.approx(0.15)
    assert "media" not in entrada
    guardado = json.loads(ruta_c2.read_text(encoding="utf-8"))
    assert guardado["pradera"]["curiosidad_c2"] == pytest.approx(0.15)


# ---------------------------------------------------------------------------
# 3. Condición F: hereda y acumula las veces de PesosActos, sin tocar nada más
# ---------------------------------------------------------------------------
def test_condicion_f_hereda_y_acumula_veces_y_restaura() -> None:
    orig_legado = PesosActos.legado
    orig_heredar = PesosActos.heredar
    orig_curiosidad = ValorLlevado.CURIOSIDAD
    orig_td = ValorActos._td

    with con_condicion("F"):
        assert ValorLlevado.CURIOSIDAD == orig_curiosidad
        assert ValorActos._td is orig_td

        padre = PesosActos()
        padre.pesos["ir:llave|sesgo"] = 0.4
        padre.contar("ir:llave", ("junto:puerta",))
        padre.contar("ir:llave", ("junto:puerta",))
        padre.contar("recorrer", ())

        leg1 = padre.legado(ahora=10)
        assert CLAVE_VECES_LEGADO in leg1
        leg1_json = json.loads(json.dumps(leg1))

        hijo = PesosActos()
        hijo.heredar(leg1_json, tasa=1.0)
        assert hijo.pesos == padre.pesos
        assert hijo.novedad("ir:llave", ("junto:puerta",)) == 2
        assert hijo.novedad("recorrer", ()) == 1
        assert hijo.novedad("esperar", ()) == 0

        hijo.contar("ir:llave", ("junto:puerta",))
        assert hijo.novedad("ir:llave", ("junto:puerta",)) == 3

        leg2 = hijo.legado(ahora=20)
        nieto = PesosActos()
        nieto.heredar(leg2, tasa=1.0)
        assert nieto.novedad("ir:llave", ("junto:puerta",)) == 3
        assert nieto.novedad("recorrer", ()) == 1

    assert PesosActos.legado is orig_legado
    assert PesosActos.heredar is orig_heredar


def test_condicion_f_vida1_identica_a_r_y_vida2_recibe_veces() -> None:
    actos_r1, _, leg_r1, _ = _correr_vida_actos("MiniGrid-DoorKey-8x8-v0", 390001, condicion="R")
    actos_f1, _, leg_f1, _ = _correr_vida_actos("MiniGrid-DoorKey-8x8-v0", 390001, condicion="F")

    assert actos_f1 == actos_r1
    assert CLAVE_VECES_LEGADO not in leg_r1
    assert CLAVE_VECES_LEGADO in leg_f1
    assert len(leg_f1[CLAVE_VECES_LEGADO]) > 0
    assert leg_f1.get("valor_actos") == leg_r1.get("valor_actos")


# ---------------------------------------------------------------------------
# 4. Condición W: borra la traza anterior solo si el acto elegido no era de mayor Q
#    y cuenta la frecuencia de corte
# ---------------------------------------------------------------------------
class _PiezaFalsa:
    def __init__(self, carga: Dict[str, Any]) -> None:
        self.carga = carga


class _OndaFalsa:
    def __init__(self, rep: _PiezaFalsa, accion_ei: Any = None, accion_ef: Any = None) -> None:
        self._ev: Dict[str, Dict[str, Any]] = {"Repertorio": {"repertorio": rep}, "Interocepcion": {}}
        self._ei: Dict[str, Dict[str, Any]] = {"Accion": {"Accion": accion_ei}} if accion_ei else {}
        self._ef: Dict[str, Dict[str, Any]] = {"Accion": {"Accion": accion_ef}} if accion_ef else {}
        self.notas: Dict[str, Any] = {}

    def ev(self, canal: str) -> Dict[str, Any]:
        return self._ev.get(canal, {})

    def ei(self, canal: str) -> Dict[str, Any]:
        return self._ei.get(canal, {})

    def ef(self, canal: str) -> Dict[str, Any]:
        return self._ef.get(canal, {})


class _MemoriaFalsa:
    def __init__(self, sec: PesosActos) -> None:
        self._sec = sec

    def tiene_seccion(self, nombre: str) -> bool:
        return nombre == "valor_actos"

    def seccion_propia(self, nombre: str, _autor: str) -> PesosActos:
        assert nombre == "valor_actos"
        return self._sec


class _SomaFalso:
    def __init__(self) -> None:
        self.dormido = False
        self.esta_vivo = True
        self.errores: List[float] = []

    def error_prediccion(self, e: float) -> None:
        self.errores.append(e)


class _PerfilFalso:
    necesidades: Tuple[Any, ...] = ()
    nucleo_sin: Tuple[str, ...] = ()


class _CtxFalso:
    def __init__(self, onda: _OndaFalsa, memoria: _MemoriaFalsa, soma: _SomaFalso) -> None:
        self.onda = onda
        self.memoria = memoria
        self.soma = soma
        self.perfil = _PerfilFalso()


def test_condicion_w_corta_traza_solo_cuando_no_es_max_q_y_cuenta_cortes() -> None:
    orig_td = ValorActos._td
    orig_aprender = ValorActos.aprender
    orig_aprender_ultimo = ValorActos.aprender_ultimo
    orig_curiosidad = ValorLlevado.CURIOSIDAD
    orig_legado = PesosActos.legado

    def _rep(rasgos: List[str], firma: Any) -> _PiezaFalsa:
        return _PiezaFalsa(
            {
                "rasgos": rasgos,
                "firma": firma,
                "actos": [{"clave": "a_bueno"}, {"clave": "a_malo"}],
            }
        )

    def _acc(acto: str) -> _PiezaFalsa:
        return _PiezaFalsa({"origen": {"acto": acto}, "primitivas": ["move_up"]})

    contador: Dict[str, int] = {}
    with con_condicion("W", contador_watkins=contador):
        assert ValorLlevado.CURIOSIDAD == orig_curiosidad
        assert PesosActos.legado is orig_legado

        # Caso 1: el acto elegido ES el de mayor Q -> se conserva la traza anterior (0 cortes)
        sec_g = PesosActos()
        sec_g.pesos["a_bueno|sesgo"] = 0.5
        sec_g.pesos["a_malo|sesgo"] = 0.1
        sec_g.pesos["previo|sesgo"] = 0.0
        sec_g.traza["previo|sesgo"] = 0.6
        va = ValorActos()
        mem_g = _MemoriaFalsa(sec_g)
        soma_g = _SomaFalso()

        va.aprender(cast(Any, _CtxFalso(_OndaFalsa(_rep(["sesgo"], [0, 0])), mem_g, soma_g)))
        va.aprender(cast(Any, _CtxFalso(_OndaFalsa(_rep(["sesgo"], [1, 0]), accion_ei=_acc("a_bueno")), mem_g, soma_g)))
        assert "previo|sesgo" in sec_g.traza
        assert sec_g.pesos["previo|sesgo"] != 0.0
        assert "a_bueno|sesgo" in sec_g.traza
        assert contador.get("td_llamadas", 0) == 1
        assert contador.get("cortes", 0) == 0

        # Caso 2: el acto elegido NO es el de mayor Q -> se borra la traza anterior (1 corte)
        sec_e = PesosActos()
        sec_e.pesos["a_bueno|sesgo"] = 0.5
        sec_e.pesos["a_malo|sesgo"] = 0.1
        sec_e.pesos["previo|sesgo"] = 0.0
        sec_e.traza["previo|sesgo"] = 0.6
        mem_e = _MemoriaFalsa(sec_e)
        soma_e = _SomaFalso()

        va.aprender(cast(Any, _CtxFalso(_OndaFalsa(_rep(["sesgo"], [0, 0])), mem_e, soma_e)))
        va.aprender(cast(Any, _CtxFalso(_OndaFalsa(_rep(["sesgo"], [1, 0]), accion_ei=_acc("a_malo")), mem_e, soma_e)))
        assert "previo|sesgo" not in sec_e.traza
        assert sec_e.pesos["previo|sesgo"] == 0.0
        assert "a_malo|sesgo" in sec_e.traza
        assert sec_e.pesos["a_malo|sesgo"] != 0.1
        assert contador.get("td_llamadas", 0) == 2
        assert contador.get("cortes", 0) == 1
        assert contador.get("cortes_efectivos", 0) == 1

        # Caso 3: empate en el máximo Q -> no corta
        sec_emp = PesosActos()
        sec_emp.pesos["a_bueno|sesgo"] = 0.5
        sec_emp.pesos["a_malo|sesgo"] = 0.5
        sec_emp.pesos["previo|sesgo"] = 0.0
        sec_emp.traza["previo|sesgo"] = 0.6
        mem_emp = _MemoriaFalsa(sec_emp)
        soma_emp = _SomaFalso()

        va.aprender(cast(Any, _CtxFalso(_OndaFalsa(_rep(["sesgo"], [0, 0])), mem_emp, soma_emp)))
        va.aprender(cast(Any, _CtxFalso(_OndaFalsa(_rep(["sesgo"], [1, 0]), accion_ei=_acc("a_malo")), mem_emp, soma_emp)))
        assert "previo|sesgo" in sec_emp.traza
        assert sec_emp.pesos["previo|sesgo"] != 0.0
        assert contador.get("cortes", 0) == 1

        # Caso 4: aprender_ultimo con acto no máximo también corta
        sec_ult = PesosActos()
        sec_ult.pesos["a_bueno|sesgo"] = 0.5
        sec_ult.pesos["a_malo|sesgo"] = 0.1
        sec_ult.pesos["previo|sesgo"] = 0.0
        sec_ult.traza["previo|sesgo"] = 0.6
        mem_ult = _MemoriaFalsa(sec_ult)
        soma_ult = _SomaFalso()
        soma_ult.esta_vivo = False

        va.aprender(cast(Any, _CtxFalso(_OndaFalsa(_rep(["sesgo"], [0, 0])), mem_ult, soma_ult)))
        va.aprender_ultimo(
            cast(Any, _CtxFalso(_OndaFalsa(_rep(["sesgo"], [0, 0]), accion_ef=_acc("a_malo")), mem_ult, soma_ult))
        )
        assert "previo|sesgo" not in sec_ult.traza
        assert sec_ult.pesos["previo|sesgo"] == 0.0
        assert sec_ult.pesos["a_malo|sesgo"] != 0.1
        assert contador.get("cortes", 0) == 2

    assert ValorActos._td is orig_td
    assert ValorActos.aprender is orig_aprender
    assert ValorActos.aprender_ultimo is orig_aprender_ultimo


# ---------------------------------------------------------------------------
# 5. Condición N: sin herencia (vida 1 idéntica a R, sin legado entre vidas)
# ---------------------------------------------------------------------------
def test_condicion_n_sin_herencia() -> None:
    actos_r1, _, _, _ = _correr_vida_actos("MiniGrid-DoorKey-8x8-v0", 390001, condicion="R", con_herencia=True)
    actos_n1, _, leg_n1, _ = _correr_vida_actos("MiniGrid-DoorKey-8x8-v0", 390001, condicion="N", con_herencia=False)
    assert actos_n1 == actos_r1
    assert leg_n1 == {}


# ---------------------------------------------------------------------------
# 6. Métricas de Pradera 1 (beben, hundidos, empuje), W y reanudación JSONL
# ---------------------------------------------------------------------------
def test_hundidos_y_jsonl_reanudacion(tmp_path: Path) -> None:
    assert es_hundido(25.0, "exito") is True
    assert es_hundido(25.1, "exito") is False
    assert es_hundido(399.9, "pasos") is True
    assert es_hundido(400.0, "pasos") is False

    ruta = tmp_path / "res.jsonl"
    reg = {"tarea_clave": "pradera", "condicion": "R", "media": 500.0, "_privado": 1}
    escribir_jsonl(ruta, reg)
    cargados = cargar_jsonl(ruta)
    assert ("pradera", "R") in cargados
    assert "_privado" not in cargados[("pradera", "R")]


def test_ejecutar_condicion_pradera_registra_bebida_y_empuje() -> None:
    res = ejecutar_condicion(
        "pradera",
        "R",
        base_semilla=39,
        n_linajes=1,
        n_vidas=2,
        deciden=(1, 2),
        ventanas_cuentan=((1, 2),),
        informa=((1, 2),),
        metrica="pasos",
        procesos=1,
    )
    assert res["latidos_cortados"] == 0
    assert "fraccion_beben" in res
    assert 0.0 <= float(res["fraccion_beben"]) <= 1.0
    assert res["n_vidas_deciden"] == 2
    assert res["empuje_novedad"]["elecciones_cuentan"] > 0
    assert res["empuje_novedad"]["media_cuentan"] > 0.0


def test_ejecutar_condicion_w_registra_cortes() -> None:
    res = ejecutar_condicion(
        "MiniGrid-DoorKey-8x8-v0",
        "W",
        base_semilla=39,
        n_linajes=1,
        n_vidas=3,
        deciden=(1, 3),
        ventanas_cuentan=((1, 3),),
        informa=((1, 3),),
        metrica="exito",
        procesos=1,
    )
    assert res["latidos_cortados"] == 0
    assert res["watkins_cortes"]["cuentan"]["td_llamadas"] > 0
    assert 0.0 <= float(res["watkins_cortes"]["cuentan"]["tasa_cortes"]) <= 1.0
