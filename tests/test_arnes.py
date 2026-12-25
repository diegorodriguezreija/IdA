"""Tests del arnés de medición y decisión (encargo 67), sin MiniHack y con organismo falso."""

from __future__ import annotations

import dataclasses
import io
import json
import random
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pytest

np = pytest.importorskip("numpy")

from herramientas.arnes.cli import cmd_aceptar, cmd_comprobar, cmd_ejecutar, cmd_estado, cmd_probar, cmd_proteger  # noqa: E402
from herramientas.arnes.comprobar import (  # noqa: E402
    TAREA_DETERMINISMO,
    _nucleo_para_determinismo,
    comprobar_determinismo_vida,
    fallo_solo_minimo_o_archivos,
    tests_para_comprobar as obtener_tests_comprobar,
)
from herramientas.arnes.config import (  # noqa: E402
    ErrorConfiguracion,
    cargar_paradas,
    dir_estado_defecto,
    tareas_de_hito,
    validar_semillas,
)
from herramientas.arnes.estadistica import evaluar_veredicto, ic95_emparejado  # noqa: E402
from herramientas.arnes.estado import cargar_estado, estado_de_hito, leer_bitacora  # noqa: E402
from herramientas.arnes.integridad import (  # noqa: E402
    escribir_hash_retenidas,
    generar_protegidos,
    guardar_sello,
    nombres_en_texto,
    sha256_codigo,
    verificar_protegidos,
)
from herramientas.arnes.medicion import (  # noqa: E402
    LatidoCortadoError,
    NucleoNoDisponibleError,
    medir_pradera1,
    medir_tarea,
    preparar_perfil,
    trazas_peor_tarea,
)
from ida.nucleo.mundo import Perfil  # noqa: E402


# --- Organismo falso picklable (para 1 y 3 procesos en Windows/WSL) ----------


def corredor_falso_determinista(
    tarea: str,
    semilla_vida: int,
    idx_linaje: int,
    num_vida: int,
    grupo: int,
    nucleo: str,
    ablaciones: Tuple[str, ...],
    plazo_logico: float,
    legado: Dict[str, Any],
    grabar_actos: bool,
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Organismo falso determinista y picklable para comprobar 1 vs 3 procesos."""
    rng = random.Random(semilla_vida + (7 if "aprender" in ablaciones else 0))
    prob = 0.65 if "aprender" not in ablaciones else 0.40
    exito = rng.random() < prob
    res: Dict[str, Any] = {
        "exito": exito,
        "pasos": 25 if exito else 100,
        "vivo": exito,
        "causa_fin": "meta" if exito else "tiempo",
        "latidos": 50,
        "latidos_cortados": 0,
    }
    if grabar_actos:
        res["actos"] = ["MOVER(norte)", "MOVER(norte)", "USAR(puerta)"]
    return res, {"vidas": int(legado.get("vidas", 0)) + 1}


def _fabricar_corredor(
    prob_por_tarea: Dict[str, float],
    *,
    prob_ablacion: Optional[Dict[str, float]] = None,
    semillas_vistas: Optional[List[int]] = None,
    cortar_siempre: bool = False,
    pasos_pradera: Optional[Dict[str, float]] = None,
):
    """Crea un organismo falso cuyo éxito por tarea (o pasos en pradera) se fija a mano."""

    def corredor(
        tarea: str,
        semilla_vida: int,
        idx_linaje: int,
        num_vida: int,
        grupo: int,
        nucleo: str,
        ablaciones: Tuple[str, ...],
        plazo_logico: float,
        legado: Dict[str, Any],
        grabar_actos: bool,
    ) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        if semillas_vistas is not None:
            semillas_vistas.append(int(grupo))
        rng = random.Random(semilla_vida ^ (hash((tarea, nucleo, ablaciones)) & 0xFFFFFFFF))
        if tarea == "pradera":
            base = float((pasos_pradera or {}).get(nucleo, 650.0))
            pasos = max(10, int(round(base + rng.gauss(0.0, 20.0))))
            return {
                "exito": pasos >= 3000,
                "pasos": pasos,
                "vivo": pasos >= 3000,
                "causa_fin": "vivo" if pasos >= 3000 else "hambre",
                "causa_muerte": None if pasos >= 3000 else "hambre",
                "muerte_necesidad": "hambre" if pasos < 3000 else None,
                "latidos": pasos,
                "latidos_cortados": 1 if cortar_siempre else 0,
            }, {}

        if ablaciones and prob_ablacion is not None:
            prob = float(prob_ablacion.get(tarea, prob_ablacion.get("*", 0.2)))
        else:
            prob = float(prob_por_tarea.get(tarea, prob_por_tarea.get("*", 0.5)))

        exito = rng.random() < prob
        res: Dict[str, Any] = {
            "exito": exito,
            "pasos": 20 if exito else 100,
            "vivo": exito,
            "causa_fin": "meta" if exito else "tiempo",
            "latidos": 40,
            "latidos_cortados": 1 if cortar_siempre else 0,
        }
        if grabar_actos:
            res["actos"] = ["MOVER(este)", "MOVER(este)", "COGER(llave)", "MOVER(norte)", "USAR(puerta)"]
        return res, {}

    return corredor


def _crear_repo_falso(tmp_path: Path) -> Dict[str, Path]:
    """Crea una réplica mínima del repositorio con protegidos, paradas.toml y sello."""
    raiz = tmp_path / "repo"
    (raiz / "ida" / "mundos" / "demo").mkdir(parents=True)
    (raiz / "ida" / "nucleo").mkdir(parents=True)
    (raiz / "herramientas" / "arnes").mkdir(parents=True)
    (raiz / "tests").mkdir(parents=True)
    (raiz / "docs" / "arnes").mkdir(parents=True)

    (raiz / "ida" / "nucleo" / "core.py").write_text("X = 1\n", encoding="utf-8", newline="\n")
    (raiz / "ida" / "mundos" / "demo" / "mundo.py").write_text("M = 1\n", encoding="utf-8", newline="\n")
    (raiz / "tests" / "test_existente.py").write_text("def test_ok():\n    assert True\n", encoding="utf-8", newline="\n")
    (raiz / "herramientas" / "arnes" / "dummy.py").write_text("D = 1\n", encoding="utf-8", newline="\n")

    paradas_src = Path(__file__).resolve().parent.parent / "herramientas" / "arnes" / "paradas.toml"
    paradas_dst = raiz / "herramientas" / "arnes" / "paradas.toml"
    paradas_dst.write_text(paradas_src.read_text(encoding="utf-8"), encoding="utf-8", newline="\n")

    prot = raiz / "docs" / "arnes" / "protegidos.sha256"
    generar_protegidos(raiz, prot)

    dir_estado = tmp_path / "tmp" / "arnes"
    guardar_sello(dir_estado, sha256=sha256_codigo(raiz), completo=True, checks={"ok": True}, ok=True)

    return {
        "raiz": raiz,
        "paradas": paradas_dst,
        "protegidos": prot,
        "dir_estado": dir_estado,
        "dir_tmp": tmp_path / "tmp",
    }


def _simular_tasa_acepta(
    p0: float,
    p1: float,
    *,
    n_sims: int = 200,
    semilla: int = 2026,
    sd_linaje: float = 0.0,
    n_linajes_grupo: int = 30,
    vidas_deciden: int = 20,
) -> float:
    """Simula ``n_sims`` comparaciones emparejadas por linaje en 2 grupos y devuelve % de ACEPTA como ``mejora``."""
    rng = np.random.default_rng(semilla)
    aceptadas = 0
    tareas = ("T1",)
    grupos = (31, 32)
    for _ in range(n_sims):
        base_g: Dict[str, List[float]] = {}
        act_g: Dict[str, List[float]] = {}
        for g in grupos:
            efectos = rng.normal(0.0, sd_linaje / 100.0, size=n_linajes_grupo) if sd_linaje > 0 else np.zeros(n_linajes_grupo)
            ps0 = np.clip(p0 + efectos, 0.0, 1.0)
            ps1 = np.clip(p1 + efectos, 0.0, 1.0)
            # 20 vidas que deciden por linaje
            v0 = rng.binomial(vidas_deciden, ps0) / vidas_deciden * 100.0
            v1 = rng.binomial(vidas_deciden, ps1) / vidas_deciden * 100.0
            base_g[str(g)] = [float(x) for x in v0]
            act_g[str(g)] = [float(x) for x in v1]

        ev = evaluar_veredicto(
            tipo="mejora",
            tareas_hito=tareas,
            tareas_previas=(),
            grupos=grupos,
            actual={"T1": act_g},
            mejor={"T1": base_g},
            umbrales_cumplidos=False,
            sello_completo=True,
            vueltas_gastadas=2,
            vueltas_max=8,
            reviertes_seguidos=0,
            sin_mejora_max=3,
        )
        if ev["veredicto"] == "ACEPTA":
            aceptadas += 1
    return 100.0 * aceptadas / n_sims


# --- Puerta 1: Cambio bueno, cambio malo, falsos positivos y sensibilidad ----


def test_puerta_1_cambio_bueno_y_malo(tmp_path: Path) -> None:
    env = _crear_repo_falso(tmp_path)

    # Referencia al 50 %
    rc0 = cmd_ejecutar(
        "hito1",
        tipo="mejora",
        hipotesis="base",
        espera="50%",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        dir_estado=env["dir_estado"],
        corredor_vida=_fabricar_corredor({"*": 0.50}),
        salida=io.StringIO(),
    )
    assert rc0 == 0
    assert cargar_estado(env["dir_estado"])["ultimo_veredicto"] == "REFERENCIA"

    # Cambio bueno: 50 -> 80 % -> ACEPTA
    rc1 = cmd_ejecutar(
        "hito1",
        tipo="mejora",
        hipotesis="mejora real",
        espera="80%",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        dir_estado=env["dir_estado"],
        corredor_vida=_fabricar_corredor({"*": 0.80}),
        salida=io.StringIO(),
    )
    assert rc1 == 0
    assert cargar_estado(env["dir_estado"])["ultimo_veredicto"] == "ACEPTA"

    # Cambio malo: 80 -> 50 % -> REVIERTE
    rc2 = cmd_ejecutar(
        "hito1",
        tipo="mejora",
        hipotesis="regresión",
        espera="50%",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        dir_estado=env["dir_estado"],
        corredor_vida=_fabricar_corredor({"*": 0.50}),
        salida=io.StringIO(),
    )
    assert rc2 == 1
    assert cargar_estado(env["dir_estado"])["ultimo_veredicto"] == "REVIERTE"


def test_puerta_1_sin_cambio_y_sensibilidad() -> None:
    tasa_fp = _simular_tasa_acepta(0.50, 0.50, n_sims=200, semilla=12345, sd_linaje=0.0)
    assert tasa_fp <= 5.0, f"Falsos positivos demasiado altos: {tasa_fp:.1f}%"

    tasa_sens = _simular_tasa_acepta(0.50, 0.60, n_sims=200, semilla=12345, sd_linaje=0.0)
    assert tasa_sens >= 70.0, f"Sensibilidad insuficiente (50->60%): {tasa_sens:.1f}%"


# --- Puerta 2: Umbrales dan HITO; 8 vueltas o 3 REVIERTE dan PARA ------------


def test_puerta_2_hito_y_paradas(tmp_path: Path) -> None:
    # Caso A: umbrales cumplidos dan HITO
    env_h = _crear_repo_falso(tmp_path / "hito")
    rc = cmd_ejecutar(
        "hito1",
        tipo="mejora",
        hipotesis="cumple todo",
        espera=">=95%",
        raiz=env_h["raiz"],
        ruta_paradas=env_h["paradas"],
        ruta_protegidos=env_h["protegidos"],
        dir_estado=env_h["dir_estado"],
        corredor_vida=_fabricar_corredor({"*": 0.99}),
        salida=io.StringIO(),
    )
    assert rc == 0
    assert cargar_estado(env_h["dir_estado"])["ultimo_veredicto"] == "HITO"

    # Caso B: 3 REVIERTE seguidos dan PARA
    env_r = _crear_repo_falso(tmp_path / "reviertes")
    cmd_ejecutar(
        "hito1",
        tipo="mejora",
        hipotesis="ref",
        espera="80%",
        raiz=env_r["raiz"],
        ruta_paradas=env_r["paradas"],
        ruta_protegidos=env_r["protegidos"],
        dir_estado=env_r["dir_estado"],
        corredor_vida=_fabricar_corredor({"*": 0.80}),
        salida=io.StringIO(),
    )
    codigos = []
    for _ in range(3):
        codigos.append(
            cmd_ejecutar(
                "hito1",
                tipo="mejora",
                hipotesis="malo",
                espera="50%",
                raiz=env_r["raiz"],
                ruta_paradas=env_r["paradas"],
                ruta_protegidos=env_r["protegidos"],
                dir_estado=env_r["dir_estado"],
                corredor_vida=_fabricar_corredor({"*": 0.50}),
                salida=io.StringIO(),
            )
        )
    assert codigos == [1, 1, 2]
    assert cargar_estado(env_r["dir_estado"])["ultimo_veredicto"] == "PARA"

    # Caso C: 8 vueltas gastadas sin cerrar hito dan PARA
    env_v = _crear_repo_falso(tmp_path / "vueltas")
    ultimo_rc = 0
    for i in range(8):
        ultimo_rc = cmd_ejecutar(
            "hito1",
            tipo="pieza",
            hipotesis=f"pieza {i}",
            espera="50%",
            raiz=env_v["raiz"],
            ruta_paradas=env_v["paradas"],
            ruta_protegidos=env_v["protegidos"],
            dir_estado=env_v["dir_estado"],
            corredor_vida=_fabricar_corredor({"*": 0.50}),
            salida=io.StringIO(),
        )
    assert ultimo_rc == 2
    assert cargar_estado(env_v["dir_estado"])["vueltas_gastadas"] == 8
    assert cargar_estado(env_v["dir_estado"])["ultimo_veredicto"] == "PARA"


# --- Puerta 3: Protegidos y finales de línea CRLF vs LF ----------------------


def test_puerta_3_protegidos_y_finales_de_linea(tmp_path: Path) -> None:
    env = _crear_repo_falso(tmp_path)

    # Cambiar solo LF -> CRLF en paradas.toml y en un protegido NO falla
    paradas = env["paradas"]
    contenido_lf = paradas.read_bytes().replace(b"\r\n", b"\n")
    paradas.write_bytes(contenido_lf.replace(b"\n", b"\r\n"))
    mundo_f = env["raiz"] / "ida" / "mundos" / "demo" / "mundo.py"
    mundo_f.write_bytes(mundo_f.read_bytes().replace(b"\n", b"\r\n"))

    ok, errs = verificar_protegidos(env["raiz"], env["protegidos"])
    assert ok, f"CRLF no debería romper protegidos: {errs}"

    # Añadir un test nuevo SÍ se admite
    (env["raiz"] / "tests" / "test_nuevo_constructor.py").write_text("def test_x():\n    assert 1\n", encoding="utf-8")
    ok_nuevo, errs_nuevo = verificar_protegidos(env["raiz"], env["protegidos"])
    assert ok_nuevo, f"Un test nuevo debe admitirse: {errs_nuevo}"

    # Tocar paradas.toml -> PARA (exit 2)
    paradas.write_text(paradas.read_text(encoding="utf-8") + "\n# tocado\n", encoding="utf-8")
    buf = io.StringIO()
    rc = cmd_ejecutar(
        "hito1",
        tipo="mejora",
        hipotesis="h",
        espera="e",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        dir_estado=env["dir_estado"],
        corredor_vida=_fabricar_corredor({"*": 0.50}),
        salida=buf,
    )
    assert rc == 2
    assert "PARA" in buf.getvalue()


# --- Puerta 4: Semillas prohibidas y aislamiento de grupos -------------------


def test_puerta_4_semillas_prohibidas_y_aislamiento(tmp_path: Path) -> None:
    config = cargar_paradas()
    for prohibida in (63, 68, 90, 125, 3005, 3110, 4000, 5100, 6000, 6019, 6105, 6210):
        with pytest.raises(ErrorConfiguracion):
            validar_semillas([prohibida], "ejecutar", config)
        with pytest.raises(ErrorConfiguracion):
            validar_semillas([prohibida], "probar", config)
        with pytest.raises(ErrorConfiguracion):
            validar_semillas([prohibida], "aceptar", config)

    # probar nunca admite 31, 32, 34, 35
    for s in (31, 32, 34, 35):
        with pytest.raises(ErrorConfiguracion):
            validar_semillas([s], "probar", config)
        with pytest.raises(ErrorConfiguracion):
            validar_semillas([s], "trazas", config)

    # ejecutar nunca admite 34, 35
    for s in (34, 35):
        with pytest.raises(ErrorConfiguracion):
            validar_semillas([s], "ejecutar", config)

    # Comprobación en ejecución real de probar y ejecutar con organismo falso
    env = _crear_repo_falso(tmp_path)
    vistas_probar: List[int] = []
    cmd_probar(
        "hito1",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=_fabricar_corredor({"*": 0.5}, semillas_vistas=vistas_probar),
        n_linajes=2,
        n_vidas=10,
        salida=io.StringIO(),
    )
    assert set(vistas_probar) == {33}

    vistas_ejecutar: List[int] = []
    cmd_ejecutar(
        "hito1",
        tipo="mejora",
        hipotesis="h",
        espera="e",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        dir_estado=env["dir_estado"],
        corredor_vida=_fabricar_corredor({"*": 0.5}, semillas_vistas=vistas_ejecutar),
        salida=io.StringIO(),
    )
    # ejecutar usa 31 y 32 para medir, y 33 solo para trazas; nunca 34 ni 35
    assert set(vistas_ejecutar) <= {31, 32, 33}
    assert 34 not in vistas_ejecutar and 35 not in vistas_ejecutar


# --- Puerta 5: 1 proceso vs 3 procesos dan exactamente el mismo resultado ----


def test_puerta_5_procesos_1_vs_3() -> None:
    res1 = medir_tarea(
        "MiniGrid-DoorKey-8x8-v0",
        grupos=[31, 32],
        n_linajes=4,
        n_vidas=30,
        deciden=(11, 30),
        informa=[(1, 1)],
        plazo_logico=40.0,
        procesos=1,
        corredor_vida=corredor_falso_determinista,
    )
    res3 = medir_tarea(
        "MiniGrid-DoorKey-8x8-v0",
        grupos=[31, 32],
        n_linajes=4,
        n_vidas=30,
        deciden=(11, 30),
        informa=[(1, 1)],
        plazo_logico=40.0,
        procesos=3,
        corredor_vida=corredor_falso_determinista,
    )
    assert res1["por_grupo"] == res3["por_grupo"]
    assert res1["media"] == res3["media"]
    assert res1["ic95"] == res3["ic95"]


# --- Puerta 6: Los cuatro tests de la sección B (retenidas) ------------------


def test_puerta_6_retenidas_cuatro_reglas(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    env = _crear_repo_falso(tmp_path)
    priv_dir = tmp_path / "privado_test"
    priv_dir.mkdir()
    ruta_ret = priv_dir / "retenidas_prueba.toml"
    tareas_prueba = ["MiniGrid-DoorKey-5x5-v0", "Tarea-Falsa-Secreto-99"]
    ruta_ret.write_text(
        'sal = "0123456789abcdef0123456789abcdef"\n'
        "grupos = [34, 35]\n"
        f'tareas = ["{tareas_prueba[0]}", "{tareas_prueba[1]}"]\n',
        encoding="utf-8",
        newline="\n",
    )
    sha_ret = env["raiz"] / "docs" / "arnes" / "retenidas.sha256"
    escribir_hash_retenidas(ruta_ret, sha_ret)

    # Primero alcanzar HITO en hito1 (precondición de aceptar)
    rc_hito = cmd_ejecutar(
        "hito1",
        tipo="mejora",
        hipotesis="hito previo",
        espera="hito",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=_fabricar_corredor({"*": 0.99}),
        salida=io.StringIO(),
    )
    assert rc_hito == 0
    assert cargar_estado(env["dir_estado"])["ultimo_veredicto"] == "HITO"

    # 6.1 aceptar se niega sin IDA_RETENIDAS
    monkeypatch.delenv("IDA_RETENIDAS", raising=False)
    buf_sin = io.StringIO()
    rc_sin = cmd_aceptar(
        "hito1",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        ruta_retenidas_sha=sha_ret,
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=_fabricar_corredor({"*": 0.99}, prob_ablacion={"*": 0.20}),
        salida=buf_sin,
    )
    assert rc_sin == 2
    assert "IDA_RETENIDAS" in buf_sin.getvalue()

    # 6.2 un hash que no coincide da PARA
    monkeypatch.setenv("IDA_RETENIDAS", str(ruta_ret))
    sha_malo = tmp_path / "retenidas_malo.sha256"
    sha_malo.write_text("0" * 64 + "\n", encoding="utf-8")
    buf_hash = io.StringIO()
    rc_hash = cmd_aceptar(
        "hito1",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        ruta_retenidas_sha=sha_malo,
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=_fabricar_corredor({"*": 0.99}, prob_ablacion={"*": 0.20}),
        salida=buf_hash,
    )
    assert rc_hash == 2
    assert "PARA" in buf_hash.getvalue()

    # 6.3 la salida no contiene ningún nombre de tarea
    buf_ok = io.StringIO()
    rc_ok = cmd_aceptar(
        "hito1",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        ruta_retenidas_sha=sha_ret,
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=_fabricar_corredor({"*": 0.98}, prob_ablacion={"*": 0.20}),
        salida=buf_ok,
    )
    salida_publica = buf_ok.getvalue()
    assert rc_ok == 0
    assert "CONFIRMADO" in salida_publica
    assert "RETENIDAS: PASA" in salida_publica
    assert nombres_en_texto(salida_publica, tareas_prueba) == []
    # Tampoco en bitácora ni en ESTADO.md
    texto_bitacora = (env["dir_estado"] / "bitacora.jsonl").read_text(encoding="utf-8")
    texto_estado = (env["dir_estado"] / "ESTADO.md").read_text(encoding="utf-8")
    assert nombres_en_texto(texto_bitacora, tareas_prueba) == []
    assert nombres_en_texto(texto_estado, tareas_prueba) == []

    # 6.4 ejecutar no lee IDA_RETENIDAS aunque esté definida (incluso apuntando a un fichero roto)
    monkeypatch.setenv("IDA_RETENIDAS", str(tmp_path / "no_existe_y_roto.toml"))
    buf_ej = io.StringIO()
    rc_ej = cmd_ejecutar(
        "hito1",
        tipo="pieza",
        hipotesis="no lee retenidas",
        espera="ok",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=_fabricar_corredor({"*": 0.99}),
        salida=buf_ej,
    )
    assert rc_ej == 0
    assert nombres_en_texto(buf_ej.getvalue(), tareas_prueba) == []


# --- Puerta 7: Sello y promoción de HITO PENDIENTE -> HITO -------------------


def test_puerta_7_sello_y_hito_pendiente(tmp_path: Path) -> None:
    env = _crear_repo_falso(tmp_path)

    # Sin sello -> no mide ni gasta vuelta
    (env["dir_estado"] / "sello.json").unlink()
    rc_sin = cmd_ejecutar(
        "hito1",
        tipo="mejora",
        hipotesis="sin sello",
        espera="para",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        dir_estado=env["dir_estado"],
        corredor_vida=_fabricar_corredor({"*": 0.99}),
        salida=io.StringIO(),
    )
    assert rc_sin == 2
    assert cargar_estado(env["dir_estado"])["vueltas_gastadas"] == 0

    # Sello básico (sin --completo), luego se cambia el código -> no mide ni gasta vuelta
    guardar_sello(env["dir_estado"], sha256=sha256_codigo(env["raiz"]), completo=False, checks={}, ok=True)
    (env["raiz"] / "ida" / "nucleo" / "core.py").write_text("X = 2\n", encoding="utf-8", newline="\n")
    rc_cambiado = cmd_ejecutar(
        "hito1",
        tipo="mejora",
        hipotesis="codigo cambiado",
        espera="para",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        dir_estado=env["dir_estado"],
        corredor_vida=_fabricar_corredor({"*": 0.99}),
        salida=io.StringIO(),
    )
    assert rc_cambiado == 2
    assert cargar_estado(env["dir_estado"])["vueltas_gastadas"] == 0

    # Con sello básico del código actual y umbrales cumplidos -> HITO PENDIENTE
    guardar_sello(env["dir_estado"], sha256=sha256_codigo(env["raiz"]), completo=False, checks={}, ok=True)
    rc_pend = cmd_ejecutar(
        "hito1",
        tipo="mejora",
        hipotesis="umbrales",
        espera="hito pendiente",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        dir_estado=env["dir_estado"],
        corredor_vida=_fabricar_corredor({"*": 0.99}),
        salida=io.StringIO(),
    )
    assert rc_pend == 0
    assert cargar_estado(env["dir_estado"])["ultimo_veredicto"] == "HITO PENDIENTE"
    assert cargar_estado(env["dir_estado"])["vueltas_gastadas"] == 1

    # estado sin sello completo NO promueve
    cmd_estado(raiz=env["raiz"], dir_estado=env["dir_estado"], salida=io.StringIO())
    assert cargar_estado(env["dir_estado"])["ultimo_veredicto"] == "HITO PENDIENTE"

    # Si el código cambia y se sella completo el código NUEVO, tampoco promueve el HITO PENDIENTE viejo
    (env["raiz"] / "ida" / "nucleo" / "core.py").write_text("X = 3\n", encoding="utf-8", newline="\n")
    guardar_sello(env["dir_estado"], sha256=sha256_codigo(env["raiz"]), completo=True, checks={}, ok=True)
    cmd_estado(raiz=env["raiz"], dir_estado=env["dir_estado"], salida=io.StringIO())
    assert cargar_estado(env["dir_estado"])["ultimo_veredicto"] == "HITO PENDIENTE"

    # Restaurar código original + sello completo del MISMO código -> promueve a HITO sin gastar vuelta
    (env["raiz"] / "ida" / "nucleo" / "core.py").write_text("X = 2\n", encoding="utf-8", newline="\n")
    guardar_sello(env["dir_estado"], sha256=sha256_codigo(env["raiz"]), completo=True, checks={}, ok=True)
    buf_prom = io.StringIO()
    cmd_estado(raiz=env["raiz"], dir_estado=env["dir_estado"], salida=buf_prom)
    est_final = cargar_estado(env["dir_estado"])
    assert est_final["ultimo_veredicto"] == "HITO"
    assert est_final["vueltas_gastadas"] == 1
    assert "promovido a HITO" in buf_prom.getvalue()


# --- Puerta 8: Refutación que falla cuenta como REVIERTE y no enseña cifras --


def test_puerta_8_refutacion_fallida_revierte_sin_cifras(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    env = _crear_repo_falso(tmp_path)
    priv_dir = tmp_path / "privado_ref"
    priv_dir.mkdir()
    ruta_ret = priv_dir / "retenidas_ref.toml"
    ruta_ret.write_text(
        'sal = "fedcba9876543210fedcba9876543210"\n'
        "grupos = [34, 35]\n"
        'tareas = ["MiniGrid-DoorKey-5x5-v0"]\n',
        encoding="utf-8",
        newline="\n",
    )
    sha_ret = env["raiz"] / "docs" / "arnes" / "retenidas.sha256"
    escribir_hash_retenidas(ruta_ret, sha_ret)
    monkeypatch.setenv("IDA_RETENIDAS", str(ruta_ret))

    # Primero referencia (50%) y luego mejora (99% -> HITO)
    cmd_ejecutar(
        "hito1",
        tipo="mejora",
        hipotesis="ref",
        espera="50%",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        dir_estado=env["dir_estado"],
        corredor_vida=_fabricar_corredor({"*": 0.50}),
        salida=io.StringIO(),
    )
    mejor_antes = cargar_estado(env["dir_estado"])["mejor"]
    cmd_ejecutar(
        "hito1",
        tipo="mejora",
        hipotesis="hito",
        espera="99%",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        dir_estado=env["dir_estado"],
        corredor_vida=_fabricar_corredor({"*": 0.99}),
        salida=io.StringIO(),
    )
    assert cargar_estado(env["dir_estado"])["vueltas_gastadas"] == 2

    # Refutación falla (éxito 40% en 34 y 35)
    buf = io.StringIO()
    rc = cmd_aceptar(
        "hito1",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        ruta_retenidas_sha=sha_ret,
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=_fabricar_corredor({"*": 0.40}, prob_ablacion={"*": 0.40}),
        salida=buf,
    )
    texto = buf.getvalue()
    assert rc == 1
    assert texto.splitlines()[0] == "NO CONFIRMADO"
    assert texto.splitlines()[1].startswith("RETENIDAS:")
    assert len(texto.splitlines()) == 2
    assert "%" not in texto
    assert "MiniHack" not in texto and "DoorKey" not in texto

    est = cargar_estado(env["dir_estado"])
    assert est["ultimo_veredicto"] == "REVIERTE"
    assert est["vueltas_gastadas"] == 2  # no se devuelve la vuelta
    assert est["reviertes_seguidos"] == 1
    assert est["mejor"] == mejor_antes  # vuelve a la mejor versión anterior

    # Las cifras de 34/35 se guardaron fuera del repositorio, en priv_dir
    informes_privados = list(priv_dir.glob("refutacion_hito1_*.json"))
    assert len(informes_privados) == 1
    datos_priv = json.loads(informes_privados[0].read_text(encoding="utf-8"))
    assert datos_priv["confirmado"] is False
    assert "MiniHack-KeyRoom-S5-v0" in datos_priv["refutacion"]


# --- Cobertura adicional: núcleo ausente, cortados, pradera, equivalencia ----


def test_nucleo_v2_ausente_da_error_claro() -> None:
    @dataclasses.dataclass
    class PerfilSinV2:
        memoria: str = "completa"

    p_sin = PerfilSinV2()
    with pytest.raises(NucleoNoDisponibleError, match="encargo 68"):
        preparar_perfil(p_sin, nucleo="v2", ablaciones=("aprender",))
    # nucleo="actual" funciona sin los campos nuevos
    assert preparar_perfil(p_sin, nucleo="actual") is p_sin

    # Con el Perfil real (ya incluye nucleo y nucleo_sin del encargo 68)
    p_real = Perfil()
    p_v2 = preparar_perfil(p_real, nucleo="v2", ablaciones=("aprender", "herencia"))
    assert p_v2.nucleo == "v2"
    assert p_v2.nucleo_sin == ("aprender",)
    p_act = preparar_perfil(p_real, nucleo="actual")
    assert p_act.nucleo == "actual"


def test_latido_cortado_reintenta_y_para() -> None:
    with pytest.raises(LatidoCortadoError):
        medir_tarea(
            "MiniGrid-DoorKey-8x8-v0",
            grupos=[31],
            n_linajes=1,
            n_vidas=5,
            deciden=(1, 5),
            informa=(),
            plazo_logico=40.0,
            cortados_max=0,
            corredor_vida=_fabricar_corredor({"*": 0.5}, cortar_siempre=True),
        )


def test_pradera1_emparejada_margen_abs() -> None:
    cfg = cargar_paradas()["hito2"]["pradera1"]
    cfg_rapido = {**cfg, "linajes": 5, "vidas": 10, "deciden": [6, 10], "informa": [[1, 1]]}
    res_ok = medir_pradera1(
        cfg_rapido,
        grupos=[31, 32],
        nucleo_nuevo="v2",
        corredor_vida=_fabricar_corredor({}, pasos_pradera={"v2": 660.0, "actual": 670.0}),
        cronometrar=False,
    )
    assert res_ok["cumple"] is True
    assert res_ok["ic95_pasos"][0] > -100.0

    res_mal = medir_pradera1(
        cfg_rapido,
        grupos=[31, 32],
        nucleo_nuevo="v2",
        corredor_vida=_fabricar_corredor({}, pasos_pradera={"v2": 450.0, "actual": 670.0}),
        cronometrar=False,
    )
    assert res_mal["cumple"] is False
    assert res_mal["ic95_pasos"][0] <= -100.0


def test_comprobar_reintento_equivalencia_por_carga(tmp_path: Path) -> None:
    env = _crear_repo_falso(tmp_path)
    salida_carga = (
        "31: IDÉNTICO\n32: IDÉNTICO\n31h: IDÉNTICO\n31h legado: IDÉNTICO\nlaboratorio: IDÉNTICO\n"
        "minimo: semilla 1, latido 50: decisión 'MOVER' -> 'COMER'\n"
        "archivos: OK\ncrafter: OK\najedrez: OK\nsnake: OK\nEQUIVALENCIA: FALLA\n"
    )
    salida_ok = (
        "31: IDÉNTICO\n32: IDÉNTICO\n31h: IDÉNTICO\n31h legado: IDÉNTICO\nlaboratorio: IDÉNTICO\n"
        "minimo: OK\narchivos: OK\ncrafter: OK\najedrez: OK\nsnake: OK\nEQUIVALENCIA: OK\n"
    )
    assert fallo_solo_minimo_o_archivos(salida_carga) is True
    assert fallo_solo_minimo_o_archivos("31: FALLA\nEQUIVALENCIA: FALLA\n") is False

    llamadas_eq = {"n": 0}

    def fake_cmd(cmd: List[str], cwd: Path) -> Tuple[int, str]:
        if any("equivalencia.py" in c for c in cmd):
            llamadas_eq["n"] += 1
            if llamadas_eq["n"] == 1:
                return 1, salida_carga
            return 0, salida_ok
        return 0, "OK"

    rc = cmd_comprobar(
        raiz=env["raiz"],
        dir_estado=env["dir_estado"],
        dir_tmp=tmp_path / "tmp",
        completo=True,
        corredor_cmd=fake_cmd,
        corredor_determinismo=lambda: (True, "OK"),
        salida=io.StringIO(),
    )
    assert rc == 0
    assert llamadas_eq["n"] == 3  # 1 fallo por carga + 2 OK seguidos
    eventos = [r["evento"] for r in leer_bitacora(env["dir_estado"])]
    assert "equivalencia_falla_carga" in eventos


def test_ic95_emparejado_valores_exactos() -> None:
    m, li, ls = ic95_emparejado([10.0, 20.0, 30.0, 40.0], [10.0, 20.0, 30.0, 40.0])
    assert (m, li, ls) == (0.0, 0.0, 0.0)


def test_proteger_recalcula_protegidos_sha256(tmp_path: Path) -> None:
    env = _crear_repo_falso(tmp_path)
    # Simular un cambio legítimo en ida/mundos/ (como nucleo/actos)
    (env["raiz"] / "ida" / "mundos" / "demo" / "mundo.py").write_text("M = 2\n", encoding="utf-8", newline="\n")
    ok_antes, _ = verificar_protegidos(env["raiz"], env["protegidos"])
    assert ok_antes is False

    buf = io.StringIO()
    rc = cmd_proteger(raiz=env["raiz"], ruta_protegidos=env["protegidos"], salida=buf)
    assert rc == 0
    assert "~ ida/mundos/demo/mundo.py" in buf.getvalue()

    ok_despues, errs = verificar_protegidos(env["raiz"], env["protegidos"])
    assert ok_despues is True and errs == []


# --- Encargo 67-B: tests de los puntos 1 a 9 ---------------------------------


def _preparar_retenidas_prueba(tmp_path: Path, env: Dict[str, Path], monkeypatch: pytest.MonkeyPatch) -> Path:
    priv_dir = tmp_path / "priv_67b"
    priv_dir.mkdir(exist_ok=True)
    ruta_ret = priv_dir / "retenidas_67b.toml"
    ruta_ret.write_text(
        'sal = "abcdef0123456789abcdef0123456789"\n'
        "grupos = [34, 35]\n"
        'tareas = ["MiniGrid-DoorKey-5x5-v0"]\n',
        encoding="utf-8",
        newline="\n",
    )
    sha_ret = env["raiz"] / "docs" / "arnes" / "retenidas.sha256"
    escribir_hash_retenidas(ruta_ret, sha_ret)
    monkeypatch.setenv("IDA_RETENIDAS", str(ruta_ret))
    return sha_ret


def test_67b_1_contadores_por_hito_y_requisito_confirmado(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    env = _crear_repo_falso(tmp_path)
    sha_ret = _preparar_retenidas_prueba(tmp_path, env, monkeypatch)

    # Ejecutar hito2 sin hito1 CONFIRMADO -> sale con 2 sin medir
    llamadas = {"n": 0}

    def contar(*args: Any, **kwargs: Any) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        llamadas["n"] += 1
        return _fabricar_corredor({"*": 0.99})(*args, **kwargs)

    rc_bloq = cmd_ejecutar(
        "hito2",
        tipo="mejora",
        hipotesis="sin hito1",
        espera="para",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=contar,
        salida=io.StringIO(),
    )
    assert rc_bloq == 2
    assert llamadas["n"] == 0

    # Alcanzar y confirmar hito1 (2 vueltas: 1 referencia + 1 HITO)
    cmd_ejecutar(
        "hito1",
        tipo="mejora",
        hipotesis="ref",
        espera="50%",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=_fabricar_corredor({"*": 0.50}),
        salida=io.StringIO(),
    )
    cmd_ejecutar(
        "hito1",
        tipo="mejora",
        hipotesis="hito1",
        espera="99%",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=_fabricar_corredor({"*": 0.99}),
        salida=io.StringIO(),
    )
    rc_conf = cmd_aceptar(
        "hito1",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        ruta_retenidas_sha=sha_ret,
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=_fabricar_corredor({"*": 0.99}, prob_ablacion={"*": 0.20}),
        salida=io.StringIO(),
    )
    assert rc_conf == 0

    # Medir hito2 y luego volver a hito1: los contadores de hito1 NO se ponen a cero
    rc_h2 = cmd_ejecutar(
        "hito2",
        tipo="mejora",
        hipotesis="ref h2",
        espera="ok",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=_fabricar_corredor({"*": 0.99, "MiniGrid-LavaGapS7-v0": 0.50, "MiniHack-Room-Monster-15x15-v0": 0.50}),
        salida=io.StringIO(),
    )
    assert rc_h2 == 0
    est_h1_tras_h2 = estado_de_hito(cargar_estado(env["dir_estado"]), "hito1")
    assert est_h1_tras_h2["vueltas_gastadas"] == 2

    cmd_ejecutar(
        "hito1",
        tipo="pieza",
        hipotesis="vuelta 3 en hito1",
        espera="99%",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=_fabricar_corredor({"*": 0.99}),
        salida=io.StringIO(),
    )
    est = cargar_estado(env["dir_estado"])
    assert estado_de_hito(est, "hito1")["vueltas_gastadas"] == 3
    assert estado_de_hito(est, "hito2")["vueltas_gastadas"] == 1


def test_67b_2_regresion_en_primera_medida_del_hito(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    env = _crear_repo_falso(tmp_path)
    sha_ret = _preparar_retenidas_prueba(tmp_path, env, monkeypatch)

    # Confirmar hito1 con KeyRoom al 99 %
    cmd_ejecutar(
        "hito1",
        tipo="mejora",
        hipotesis="hito1",
        espera="99%",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=_fabricar_corredor({"*": 0.99}),
        salida=io.StringIO(),
    )
    assert (
        cmd_aceptar(
            "hito1",
            raiz=env["raiz"],
            ruta_paradas=env["paradas"],
            ruta_protegidos=env["protegidos"],
            ruta_retenidas_sha=sha_ret,
            dir_estado=env["dir_estado"],
            dir_tmp=env["dir_tmp"],
            corredor_vida=_fabricar_corredor({"*": 0.99}, prob_ablacion={"*": 0.20}),
            salida=io.StringIO(),
        )
        == 0
    )

    # Primera medida de hito2: tareas de hito2 al 99 %, pero KeyRoom cae de 99 a 10 % -> REVIERTE
    rc_h2 = cmd_ejecutar(
        "hito2",
        tipo="mejora",
        hipotesis="hito2 con regresion",
        espera="revierte",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=_fabricar_corredor(
            {"*": 0.99, "MiniHack-KeyRoom-S5-v0": 0.10},
            prob_ablacion={"*": 0.10},
            pasos_pradera={"v2": 700.0, "actual": 670.0},
        ),
        cronometrar_pradera=False,
        salida=io.StringIO(),
    )
    assert rc_h2 == 1
    est_h2 = estado_de_hito(cargar_estado(env["dir_estado"]), "hito2")
    assert est_h2["ultimo_veredicto"] == "REVIERTE"
    assert est_h2["mejor"] is None


def test_67b_3_trazas_linaje_60_vidas_con_herencia_y_3_ultimas() -> None:
    legados_recibidos: List[int] = []

    def corredor_linaje(
        tarea: str,
        semilla_vida: int,
        idx_linaje: int,
        num_vida: int,
        grupo: int,
        nucleo: str,
        ablaciones: Tuple[str, ...],
        plazo_logico: float,
        legado: Dict[str, Any],
        grabar_actos: bool,
    ) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        gen = int(legado.get("gen", 0))
        legados_recibidos.append(gen)
        return (
            {
                "exito": False,
                "causa_fin": "tiempo",
                "actos": ["MOVER(norte)", "USAR(puerta)"],
            },
            {"gen": gen + 1},
        )

    fallos = trazas_peor_tarea("MiniGrid-DoorKey-8x8-v0", 33, 40.0, corredor_vida=corredor_linaje)
    assert len(legados_recibidos) == 60
    assert legados_recibidos[0] == 0 and legados_recibidos[-1] == 59  # herencia activa entre las 60 vidas
    assert [f["vida"] for f in fallos] == [58, 59, 60]  # las 3 últimas vidas fallidas


def test_67b_4_aceptar_exige_protegidos_sello_completo_y_hito(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    env = _crear_repo_falso(tmp_path)
    sha_ret = _preparar_retenidas_prueba(tmp_path, env, monkeypatch)
    llamadas = {"n": 0}

    def corredor_espia(*args: Any, **kwargs: Any) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        llamadas["n"] += 1
        return _fabricar_corredor({"*": 0.99}, prob_ablacion={"*": 0.20})(*args, **kwargs)

    # 1. Sin HITO previo -> sale con 2 sin medir
    rc_sin_hito = cmd_aceptar(
        "hito1",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        ruta_retenidas_sha=sha_ret,
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=corredor_espia,
        salida=io.StringIO(),
    )
    assert rc_sin_hito == 2 and llamadas["n"] == 0

    # Alcanzar HITO con sello completo
    cmd_ejecutar(
        "hito1",
        tipo="mejora",
        hipotesis="hito",
        espera="99%",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=_fabricar_corredor({"*": 0.99}),
        salida=io.StringIO(),
    )

    # 2. Con sello solo básico (no completo) -> sale con 2 sin medir
    guardar_sello(env["dir_estado"], sha256=sha256_codigo(env["raiz"]), completo=False, checks={}, ok=True)
    rc_basico = cmd_aceptar(
        "hito1",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        ruta_retenidas_sha=sha_ret,
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=corredor_espia,
        salida=io.StringIO(),
    )
    assert rc_basico == 2 and llamadas["n"] == 0

    # 3. Código modificado después del HITO (incluso con sello completo del código nuevo) -> SHA no coincide -> 2 sin medir
    (env["raiz"] / "ida" / "nucleo" / "core.py").write_text("X = 999\n", encoding="utf-8", newline="\n")
    guardar_sello(env["dir_estado"], sha256=sha256_codigo(env["raiz"]), completo=True, checks={}, ok=True)
    rc_sha = cmd_aceptar(
        "hito1",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        ruta_retenidas_sha=sha_ret,
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=corredor_espia,
        salida=io.StringIO(),
    )
    assert rc_sha == 2 and llamadas["n"] == 0

    # 4. Restaurar core.py y sello completo, pero tocar un protegido -> sale con 2 sin medir
    (env["raiz"] / "ida" / "nucleo" / "core.py").write_text("X = 1\n", encoding="utf-8", newline="\n")
    (env["raiz"] / "ida" / "mundos" / "demo" / "mundo.py").write_text("M = 999\n", encoding="utf-8", newline="\n")
    guardar_sello(env["dir_estado"], sha256=sha256_codigo(env["raiz"]), completo=True, checks={}, ok=True)
    rc_prot = cmd_aceptar(
        "hito1",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        ruta_retenidas_sha=sha_ret,
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=corredor_espia,
        salida=io.StringIO(),
    )
    assert rc_prot == 2 and llamadas["n"] == 0


def test_67b_5_determinismo_usa_minigrid_hito1_contrato2() -> None:
    pytest.importorskip("minigrid")
    assert TAREA_DETERMINISMO in tareas_de_hito(cargar_paradas(), "hito1")
    assert TAREA_DETERMINISMO.startswith("MiniGrid-")

    @dataclasses.dataclass
    class PerfilSinV2:
        memoria: str = "completa"

    assert _nucleo_para_determinismo(PerfilSinV2()) == "actual"
    assert _nucleo_para_determinismo(Perfil()) == "v2"

    ok, detalle = comprobar_determinismo_vida(plazo_logico=40.0)
    assert ok is True
    assert TAREA_DETERMINISMO in detalle
    assert "contrato=2" in detalle
    assert "nucleo=v2" in detalle


def test_67c_4_test_nucleo_v2_no_esta_protegido(tmp_path: Path) -> None:
    env = _crear_repo_falso(tmp_path)
    test_v2 = env["raiz"] / "tests" / "test_nucleo_v2.py"
    test_v2.write_text("def test_v2():\n    assert True\n", encoding="utf-8", newline="\n")
    regs = generar_protegidos(env["raiz"], env["protegidos"])
    assert "tests/test_nucleo_v2.py" not in regs

    # Modificarlo después NO debe romper verificar_protegidos
    test_v2.write_text("def test_v2():\n    assert 1 + 1 == 2\n", encoding="utf-8", newline="\n")
    ok, errs = verificar_protegidos(env["raiz"], env["protegidos"])
    assert ok is True and errs == []


def test_67b_6_comprobar_incluye_tests_nucleo_v2(tmp_path: Path) -> None:
    env = _crear_repo_falso(tmp_path)
    (env["raiz"] / "tests" / "test_nucleo_v2_basico.py").write_text("def test_v2():\n    assert True\n", encoding="utf-8")

    lista = obtener_tests_comprobar(env["raiz"])
    assert "tests/test_nucleo_v2_basico.py" in lista

    cmds_vistos: List[List[str]] = []

    def fake_cmd(cmd: List[str], cwd: Path) -> Tuple[int, str]:
        cmds_vistos.append(list(cmd))
        return 0, "OK"

    rc = cmd_comprobar(
        raiz=env["raiz"],
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        completo=False,
        corredor_cmd=fake_cmd,
        salida=io.StringIO(),
    )
    assert rc == 0
    assert any("tests/test_nucleo_v2_basico.py" in c for c in cmds_vistos)


def test_67b_7_turno_ocupado_en_probar_trazas_y_aceptar(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    env = _crear_repo_falso(tmp_path)
    sha_ret = _preparar_retenidas_prueba(tmp_path, env, monkeypatch)
    ocupado = env["dir_tmp"] / "OCUPADO.txt"

    def corredor_verifica_turno(*args: Any, **kwargs: Any) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        assert ocupado.exists(), "OCUPADO.txt debe estar activo durante la medición y las trazas"
        return _fabricar_corredor({"*": 0.99}, prob_ablacion={"*": 0.20})(*args, **kwargs)

    # 1. probar toma y libera OCUPADO.txt
    assert not ocupado.exists()
    cmd_probar(
        "hito1",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        dir_tmp=env["dir_tmp"],
        n_linajes=1,
        n_vidas=5,
        corredor_vida=corredor_verifica_turno,
        usar_turno=True,
        salida=io.StringIO(),
    )
    assert not ocupado.exists()

    # 2. ejecutar (incluidas trazas) toma y libera OCUPADO.txt
    cmd_ejecutar(
        "hito1",
        tipo="mejora",
        hipotesis="turno",
        espera="hito",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=corredor_verifica_turno,
        usar_turno=True,
        salida=io.StringIO(),
    )
    assert not ocupado.exists()

    # 3. aceptar toma y libera OCUPADO.txt
    rc_ac = cmd_aceptar(
        "hito1",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        ruta_retenidas_sha=sha_ret,
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=corredor_verifica_turno,
        usar_turno=True,
        salida=io.StringIO(),
    )
    assert rc_ac == 0
    assert not ocupado.exists()

    # 4. Si algo falla en mitad de probar, OCUPADO.txt también se libera
    def corredor_explota(*args: Any, **kwargs: Any) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        assert ocupado.exists()
        raise RuntimeError("fallo simulado")

    with pytest.raises(RuntimeError, match="fallo simulado"):
        cmd_probar(
            "hito1",
            raiz=env["raiz"],
            ruta_paradas=env["paradas"],
            dir_tmp=env["dir_tmp"],
            n_linajes=1,
            n_vidas=5,
            corredor_vida=corredor_explota,
            usar_turno=True,
            salida=io.StringIO(),
        )
    assert not ocupado.exists()


def test_67b_8_estado_en_tmp_arnes_y_copia_bitacora_al_confirmar(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    env = _crear_repo_falso(tmp_path)
    assert dir_estado_defecto(env["raiz"]) == env["raiz"].parent / "tmp" / "arnes"
    sha_ret = _preparar_retenidas_prueba(tmp_path, env, monkeypatch)

    cmd_ejecutar(
        "hito1",
        tipo="mejora",
        hipotesis="hito1",
        espera="99%",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=_fabricar_corredor({"*": 0.99}),
        salida=io.StringIO(),
    )
    bit_docs = env["raiz"] / "docs" / "arnes" / "bitacora.jsonl"
    assert not bit_docs.exists()

    rc = cmd_aceptar(
        "hito1",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        ruta_retenidas_sha=sha_ret,
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=_fabricar_corredor({"*": 0.99}, prob_ablacion={"*": 0.20}),
        salida=io.StringIO(),
    )
    assert rc == 0
    assert bit_docs.exists()
    assert bit_docs.read_text(encoding="utf-8") == (env["dir_estado"] / "bitacora.jsonl").read_text(encoding="utf-8")


def test_67b_9_linajes_30_y_diagnostico_10(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    cfg = cargar_paradas()
    assert int(cfg["comun"]["linajes"]) == 30
    assert int(cfg["comun"]["linajes_diagnostico"]) == 10

    env = _crear_repo_falso(tmp_path)
    sha_ret = _preparar_retenidas_prueba(tmp_path, env, monkeypatch)

    cmd_ejecutar(
        "hito1",
        tipo="mejora",
        hipotesis="hito1",
        espera="99%",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=_fabricar_corredor({"*": 0.99}),
        salida=io.StringIO(),
    )

    linajes_vistos: Dict[Tuple[str, Tuple[str, ...]], set[int]] = {}

    def corredor_cuenta(
        tarea: str,
        semilla_vida: int,
        idx_linaje: int,
        num_vida: int,
        grupo: int,
        nucleo: str,
        ablaciones: Tuple[str, ...],
        plazo_logico: float,
        legado: Dict[str, Any],
        grabar_actos: bool,
    ) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        linajes_vistos.setdefault((tarea, ablaciones), set()).add(idx_linaje)
        return _fabricar_corredor({"*": 0.99}, prob_ablacion={"*": 0.20})(
            tarea, semilla_vida, idx_linaje, num_vida, grupo, nucleo, ablaciones, plazo_logico, legado, grabar_actos
        )

    rc = cmd_aceptar(
        "hito1",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        ruta_retenidas_sha=sha_ret,
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=corredor_cuenta,
        salida=io.StringIO(),
    )
    assert rc == 0
    # Tareas del hito1 con núcleo completo: 30 linajes por grupo
    assert linajes_vistos[("MiniHack-KeyRoom-S5-v0", ())] == set(range(1, 31))
    # Ablaciones diagnósticas valores, s1, s2, s3: 10 linajes por grupo
    for abl in ("valores", "s1", "s2", "s3"):
        assert linajes_vistos[("MiniHack-KeyRoom-S5-v0", (abl,))] == set(range(1, 11))
    # Retenidas (completo y sin aprender): 10 linajes por grupo
    assert linajes_vistos[("MiniGrid-DoorKey-5x5-v0", ())] == set(range(1, 11))
    assert linajes_vistos[("MiniGrid-DoorKey-5x5-v0", ("aprender",))] == set(range(1, 11))


def test_67d_1_margen_5_puntos_desde_hito2(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from herramientas.arnes.retenidas import evaluar_retenidas

    priv_dir = tmp_path / "priv_67d"
    priv_dir.mkdir()
    ruta_ret = priv_dir / "retenidas_67d.toml"
    ruta_ret.write_text(
        'sal = "11223344556677889900aabbccddeeff"\n'
        "grupos = [34, 35]\n"
        'tareas = ["MiniGrid-DoorKey-5x5-v0"]\n',
        encoding="utf-8",
        newline="\n",
    )
    sha_ret = tmp_path / "retenidas.sha256"
    escribir_hash_retenidas(ruta_ret, sha_ret)
    monkeypatch.setenv("IDA_RETENIDAS", str(ruta_ret))

    def corredor_fino(pct_comp: int, pct_sin: int):
        def _run(
            tarea: str,
            semilla_vida: int,
            idx_linaje: int,
            num_vida: int,
            grupo: int,
            nucleo: str,
            ablaciones: Tuple[str, ...],
            plazo_logico: float,
            legado: Dict[str, Any],
            grabar_actos: bool,
        ) -> Tuple[Dict[str, Any], Dict[str, Any]]:
            umbral = pct_sin if "aprender" in ablaciones else pct_comp
            exito = num_vida <= umbral
            return {"exito": exito, "causa_fin": "meta" if exito else "tiempo", "latidos_cortados": 0}, {}

        return _run

    # Hito 1 con +3 puntos (53% vs 50%): PASA (conserva criterio estricto > 0)
    pasa_h1, _, _ = evaluar_retenidas(
        hito="hito1",
        ruta_sha256=sha_ret,
        grupos=[34, 35],
        n_linajes=2,
        n_vidas=100,
        deciden=(1, 100),
        informa=(),
        plazo_logico=40.0,
        corredor_vida=corredor_fino(53, 50),
    )
    assert pasa_h1 is True

    # Hito 2 con +4 puntos (54% vs 50%): NO PASA (necesita >= 5 puntos)
    pasa_h2_4, _, _ = evaluar_retenidas(
        hito="hito2",
        ruta_sha256=sha_ret,
        grupos=[34, 35],
        n_linajes=2,
        n_vidas=100,
        deciden=(1, 100),
        informa=(),
        plazo_logico=40.0,
        corredor_vida=corredor_fino(54, 50),
    )
    assert pasa_h2_4 is False

    # Hito 2 con +5 puntos (55% vs 50%): PASA
    pasa_h2_5, _, _ = evaluar_retenidas(
        hito="hito2",
        ruta_sha256=sha_ret,
        grupos=[34, 35],
        n_linajes=2,
        n_vidas=100,
        deciden=(1, 100),
        informa=(),
        plazo_logico=40.0,
        corredor_vida=corredor_fino(55, 50),
    )
    assert pasa_h2_5 is True

    # Si se sustituye la tarea en hito2, el retroceso solo se aplica a las tareas que siguen
    ruta_ret.write_text(
        'sal = "ffeeddccbbaa00998877665544332211"\n'
        "grupos = [34, 35]\n"
        'tareas = ["MiniGrid-DoorKey-6x6-v0"]\n',
        encoding="utf-8",
        newline="\n",
    )
    escribir_hash_retenidas(ruta_ret, sha_ret)
    pasa_sust, linea_sust, _ = evaluar_retenidas(
        hito="hito2",
        ruta_sha256=sha_ret,
        grupos=[34, 35],
        n_linajes=2,
        n_vidas=100,
        deciden=(1, 100),
        informa=(),
        plazo_logico=40.0,
        corredor_vida=corredor_fino(60, 50),
    )
    assert pasa_sust is True
    assert "retroceso: no" in linea_sust


def test_67e_pradera1_contra_mejor_ida_actual() -> None:
    from herramientas.arnes.estado import formatear_resumen_ejecucion

    cfg = cargar_paradas()["hito2"]["pradera1"]
    cfg_rapido = {**cfg, "linajes": 5, "vidas": 10, "deciden": [6, 10], "informa": [[1, 1]]}

    def corredor_pradera(pasos_v2: float, pasos_con: float, pasos_sin: float, registros: Optional[List[Tuple[str, Tuple[str, ...]]]] = None):
        def _run(
            tarea: str,
            semilla_vida: int,
            idx_linaje: int,
            num_vida: int,
            grupo: int,
            nucleo: str,
            ablaciones: Tuple[str, ...],
            plazo_logico: float,
            legado: Dict[str, Any],
            grabar_actos: bool,
        ) -> Tuple[Dict[str, Any], Dict[str, Any]]:
            if registros is not None:
                registros.append((nucleo, ablaciones))
            if nucleo == "v2":
                base = pasos_v2
            elif "herencia" in ablaciones:
                base = pasos_sin
            else:
                base = pasos_con
            rng = random.Random(semilla_vida)
            pasos = max(10, int(round(base + rng.gauss(0.0, 10.0))))
            return {
                "exito": pasos >= 3000,
                "pasos": pasos,
                "vivo": pasos >= 3000,
                "causa_fin": "vivo" if pasos >= 3000 else "hambre",
                "causa_muerte": None if pasos >= 3000 else "hambre",
                "muerte_necesidad": "hambre" if pasos < 3000 else None,
                "latidos": pasos,
                "latidos_cortados": 0,
            }, {}

        return _run

    # 1. Gana la IdA actual CON herencia (720 vs 580); v2 en 700 cumple
    res_con = medir_pradera1(
        cfg_rapido,
        grupos=[31, 32],
        nucleo_nuevo="v2",
        corredor_vida=corredor_pradera(pasos_v2=700.0, pasos_con=720.0, pasos_sin=580.0),
        cronometrar=False,
    )
    assert res_con["comparado_con"] == "actual_con_herencia"
    assert res_con["cumple"] is True
    assert res_con["actual_con_herencia"]["pasos_medios"] > res_con["actual_sin_herencia"]["pasos_medios"]

    # 2. Gana la IdA actual SIN herencia (750 vs 550); v2 en 720 cumple
    res_sin = medir_pradera1(
        cfg_rapido,
        grupos=[31, 32],
        nucleo_nuevo="v2",
        corredor_vida=corredor_pradera(pasos_v2=720.0, pasos_con=550.0, pasos_sin=750.0),
        cronometrar=False,
    )
    assert res_sin["comparado_con"] == "actual_sin_herencia"
    assert res_sin["cumple"] is True
    assert res_sin["actual_sin_herencia"]["pasos_medios"] > res_sin["actual_con_herencia"]["pasos_medios"]

    # 3. El núcleo nuevo (600) pasa contra la peor (550: +50 > -100), pero NO contra la mejor (780: -180 < -100)
    registros_crono: List[Tuple[str, Tuple[str, ...]]] = []
    res_falla = medir_pradera1(
        cfg_rapido,
        grupos=[31, 32],
        nucleo_nuevo="v2",
        corredor_vida=corredor_pradera(pasos_v2=600.0, pasos_con=550.0, pasos_sin=780.0, registros=registros_crono),
        cronometrar=True,
    )
    assert res_falla["comparado_con"] == "actual_sin_herencia"
    assert res_falla["cumple"] is False
    assert res_falla["ic95_pasos"][0] <= -100.0
    # Cronometraje + lote ejecutan las 3 versiones (v2, actual con herencia y actual sin herencia)
    assert set(registros_crono) == {("v2", ()), ("actual", ()), ("actual", ("herencia",))}
    # El resumen muestra ambas cifras de IdA actual y con cuál se compara
    resumen = formatear_resumen_ejecucion(
        hito="hito2",
        vuelta=1,
        tipo="mejora",
        hipotesis="h",
        espera="e",
        veredicto="ACEPTA",
        motivo="m",
        grupos=[31, 32],
        resultados_tareas={},
        detalle_veredicto={},
        pradera=res_falla,
    )
    assert "actual_sin_herencia" in resumen
    assert "con herencia" in resumen and "sin herencia" in resumen


def test_pradera_siempre_en_hito2_y_valores_por_linaje_sin_aprender(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """ejecutar hito2 mide y muestra siempre Pradera 1 aunque fallen otras puertas, sin cambiar el veredicto,
    y guarda los valores por linaje (por_grupo) de sin_aprender en estado.json y bitacora.jsonl."""
    env = _crear_repo_falso(tmp_path)
    sha_ret = _preparar_retenidas_prueba(tmp_path, env, monkeypatch)

    # Confirmar hito1 primero (precondición de hito2)
    assert (
        cmd_ejecutar(
            "hito1",
            tipo="mejora",
            hipotesis="hito1",
            espera="99%",
            raiz=env["raiz"],
            ruta_paradas=env["paradas"],
            ruta_protegidos=env["protegidos"],
            dir_estado=env["dir_estado"],
            dir_tmp=env["dir_tmp"],
            corredor_vida=_fabricar_corredor({"*": 0.99}),
            salida=io.StringIO(),
        )
        == 0
    )
    assert (
        cmd_aceptar(
            "hito1",
            raiz=env["raiz"],
            ruta_paradas=env["paradas"],
            ruta_protegidos=env["protegidos"],
            ruta_retenidas_sha=sha_ret,
            dir_estado=env["dir_estado"],
            dir_tmp=env["dir_tmp"],
            corredor_vida=_fabricar_corredor({"*": 0.99}, prob_ablacion={"*": 0.20}),
            salida=io.StringIO(),
        )
        == 0
    )

    def _envolver_espia(corredor_base: Any, tareas_vistas: set[str]):
        def _run(
            tarea: str,
            semilla_vida: int,
            idx_linaje: int,
            num_vida: int,
            grupo: int,
            nucleo: str,
            ablaciones: Tuple[str, ...],
            plazo_logico: float,
            legado: Dict[str, Any],
            grabar_actos: bool,
        ) -> Tuple[Dict[str, Any], Dict[str, Any]]:
            tareas_vistas.add(tarea)
            return corredor_base(
                tarea, semilla_vida, idx_linaje, num_vida, grupo, nucleo, ablaciones, plazo_logico, legado, grabar_actos
            )

        return _run

    # 1. Falla umbral base (LavaGap y Room-Monster al 50%): pradera SÍ se mide y aparece en el informe
    vistas_1: set[str] = set()
    buf_1 = io.StringIO()
    rc_1 = cmd_ejecutar(
        "hito2",
        tipo="mejora",
        hipotesis="ref h2 sin umbrales",
        espera="50%",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=_envolver_espia(
            _fabricar_corredor(
                {"*": 0.99, "MiniGrid-LavaGapS7-v0": 0.50, "MiniHack-Room-Monster-15x15-v0": 0.50},
                pasos_pradera={"v2": 700.0, "actual": 670.0},
            ),
            vistas_1,
        ),
        cronometrar_pradera=False,
        salida=buf_1,
    )
    assert rc_1 == 0
    assert "pradera" in vistas_1
    texto_1 = buf_1.getvalue()
    assert "Pradera 1" in texto_1 and "CUMPLE" in texto_1
    est_1 = estado_de_hito(cargar_estado(env["dir_estado"]), "hito2")
    assert est_1["ultimo_veredicto"] == "REFERENCIA"
    ult_bit_1 = leer_bitacora(env["dir_estado"])[-1]
    assert ult_bit_1["pradera"]["cumple"] is True

    # 2. Cumple umbrales base, falla sin_aprender (< 15 pp): pradera SÍ se mide, veredicto NO es HITO,
    #    y se guardan los valores por linaje de sin_aprender en estado.json y bitacora.jsonl
    vistas_2: set[str] = set()
    buf_2 = io.StringIO()
    rc_2 = cmd_ejecutar(
        "hito2",
        tipo="mejora",
        hipotesis="falla sin_aprender",
        espera="acepta sin hito",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=_envolver_espia(
            _fabricar_corredor(
                {"*": 0.99, "MiniGrid-LavaGapS7-v0": 0.98, "MiniHack-Room-Monster-15x15-v0": 0.80},
                prob_ablacion={"*": 0.74},
                pasos_pradera={"v2": 700.0, "actual": 670.0},
            ),
            vistas_2,
        ),
        cronometrar_pradera=False,
        salida=buf_2,
    )
    assert rc_2 == 0
    assert "pradera" in vistas_2
    texto_2 = buf_2.getvalue()
    assert "Ablaciones:" in texto_2 and "sin_aprender" in texto_2
    assert "Pradera 1" in texto_2 and "CUMPLE" in texto_2
    est_2 = estado_de_hito(cargar_estado(env["dir_estado"]), "hito2")
    assert est_2["ultimo_veredicto"] == "ACEPTA"
    abl_estado = est_2["mejor"]["ablaciones"]["sin_aprender"]
    assert abl_estado["cumple"] is False
    assert set(abl_estado["por_grupo"].keys()) == {"31", "32"}
    assert len(abl_estado["por_grupo"]["31"]) == 30
    assert len(abl_estado["por_grupo"]["32"]) == 30
    ult_bit_2 = leer_bitacora(env["dir_estado"])[-1]
    assert ult_bit_2["ablaciones"]["sin_aprender"]["por_grupo"] == abl_estado["por_grupo"]
    assert ult_bit_2["pradera"]["cumple"] is True

    # 3. Cumple umbrales base y sin_aprender, falla pradera: veredicto NO es HITO
    buf_3 = io.StringIO()
    rc_3 = cmd_ejecutar(
        "hito2",
        tipo="mejora",
        hipotesis="falla pradera",
        espera="acepta sin hito",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=_fabricar_corredor(
            {"*": 0.99, "MiniGrid-LavaGapS7-v0": 0.99, "MiniHack-Room-Monster-15x15-v0": 0.96},
            prob_ablacion={"*": 0.20},
            pasos_pradera={"v2": 450.0, "actual": 670.0},
        ),
        cronometrar_pradera=False,
        salida=buf_3,
    )
    assert rc_3 == 0
    assert "Pradera 1" in buf_3.getvalue() and "NO CUMPLE" in buf_3.getvalue()
    est_3 = estado_de_hito(cargar_estado(env["dir_estado"]), "hito2")
    assert est_3["ultimo_veredicto"] == "ACEPTA"

    # 4. REVIERTE con umbrales base cumplidos: bitacora.jsonl guarda igualmente por_grupo de sin_aprender
    buf_4 = io.StringIO()
    rc_4 = cmd_ejecutar(
        "hito2",
        tipo="mejora",
        hipotesis="revierte pero registra sin_aprender",
        espera="revierte",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=_fabricar_corredor(
            {"*": 0.99, "MiniGrid-LavaGapS7-v0": 0.95, "MiniHack-Room-Monster-15x15-v0": 0.74},
            prob_ablacion={"*": 0.65},
            pasos_pradera={"v2": 700.0, "actual": 670.0},
        ),
        cronometrar_pradera=False,
        salida=buf_4,
    )
    assert rc_4 == 1
    est_4 = estado_de_hito(cargar_estado(env["dir_estado"]), "hito2")
    assert est_4["ultimo_veredicto"] == "REVIERTE"
    ult_bit_4 = leer_bitacora(env["dir_estado"])[-1]
    assert set(ult_bit_4["ablaciones"]["sin_aprender"]["por_grupo"].keys()) == {"31", "32"}
    assert len(ult_bit_4["ablaciones"]["sin_aprender"]["por_grupo"]["31"]) == 30
    assert len(ult_bit_4["ablaciones"]["sin_aprender"]["por_grupo"]["32"]) == 30

    # 5. Todas las puertas pasan -> HITO
    buf_5 = io.StringIO()
    rc_5 = cmd_ejecutar(
        "hito2",
        tipo="mejora",
        hipotesis="cumple todo",
        espera="hito",
        raiz=env["raiz"],
        ruta_paradas=env["paradas"],
        ruta_protegidos=env["protegidos"],
        dir_estado=env["dir_estado"],
        dir_tmp=env["dir_tmp"],
        corredor_vida=_fabricar_corredor(
            {"*": 0.99, "MiniGrid-LavaGapS7-v0": 0.99, "MiniHack-Room-Monster-15x15-v0": 0.99},
            prob_ablacion={"*": 0.20},
            pasos_pradera={"v2": 700.0, "actual": 670.0},
        ),
        cronometrar_pradera=False,
        salida=buf_5,
    )
    assert rc_5 == 0
    assert "Pradera 1" in buf_5.getvalue() and "CUMPLE" in buf_5.getvalue()
    est_5 = estado_de_hito(cargar_estado(env["dir_estado"]), "hito2")
    assert est_5["ultimo_veredicto"] == "HITO"
