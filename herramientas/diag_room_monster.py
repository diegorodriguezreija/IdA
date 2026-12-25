"""Diagnóstico de fallos en Room-Monster-15x15: FWB vs. XB (semilla 43, linajes 1–24).

Ejecuta exactamente las mismas 100 vidas de los linajes 1–24 de ``FWB`` y ``XB`` con
semilla 43 en WSL, verifica identidad exacta contra
``datos/evaluacion/combinaciones/resultados_s43.jsonl`` y registra, solo mediante
observadores de lectura en las vidas 81–100 (sin tocar ``ida/`` ni el arnés):

1. Cómo acaba cada vida (meta, muerte, tiempo u otra).
2. En cada muerte: vitalidad y número de agentes cerca al empezar el último encuentro,
   los 5 últimos actos, si la salida estaba a la vista y a qué distancia, y si quien
   mata pertenece a una clase con ``dano > 0`` ya aprendido en ``Peligro`` o nueva.
3. En los encuentros que acaban bien: resolución (golpea, huye o llega a la salida) y
   pérdida de vitalidad.
4. Descomposición de la ventaja de FWB sobre XB (encuentros/vida, tasa de supervivencia
   por encuentro, pasos hasta la salida, bajas).
5. Vidas perdidas evitables (salida más cerca que el agente, o vitalidad de sobra).
"""

from __future__ import annotations

import argparse
import collections
import contextlib
import json
import statistics
import sys
import time
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Sequence, Tuple

from herramientas.arnes.medicion import (
    CONTRATO_ARNES,
    LatidoCortadoError,
    _ejecutar_vida_real,
    crear_mundo,
    ejecutar_linaje,
    preparar_perfil,
)
from herramientas.combinaciones import (
    CONDICIONES_CON_B,
    CONDICIONES_CON_W,
    CONDICIONES_CON_X,
    cargar_jsonls,
    con_combinacion,
)
from ida.core.actuar.tribunal_v2 import TribunalV2
from ida.nucleo.azar import Azar
from ida.s1.reaccionar.valor_presente import SECCION_PELIGRO

TAREA = "MiniHack-Room-Monster-15x15-v0"
SEMILLA_DIAG = 43
N_LINAJES_DIAG = 24
N_VIDAS_DIAG = 100
DECIDEN_DIAG = (81, 100)
INFORMA_DIAG = ((1, 20), (41, 60), (81, 100))
PLAZO_LOGICO = 40.0


def _cheb(a: Tuple[int, int], b: Tuple[int, int]) -> int:
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


def _manh(a: Tuple[int, int], b: Tuple[int, int]) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


@contextlib.contextmanager
def con_observador_diagnostico(mundo: Any, estado: Dict[str, Any]) -> Iterator[None]:
    """Observador de solo lectura sobre ``TribunalV2.reactiva`` y ``mundo.ejecutar_primitivas``.

    No altera ningún cálculo, azar, pieza ni paso del entorno: las vidas salen idénticas.
    """
    from ida.mundos.minihack.adaptador import CRIATURAS

    orig_reactiva = TribunalV2.reactiva
    orig_ejecutar = mundo.ejecutar_primitivas

    def reactiva_obs(self: TribunalV2, ctx: Any) -> None:
        orig_reactiva(self, ctx)
        if not estado.get("activo", False):
            return
        estado["ultimo_acto"] = str(ctx.onda.notas.get("elegido") or "")
        if ctx.memoria.tiene_seccion(SECCION_PELIGRO):
            pel = ctx.memoria.seccion(SECCION_PELIGRO)
            estado["ultimo_dano"] = {str(k): float(v) for k, v in getattr(pel, "dano", {}).items()}
        else:
            estado["ultimo_dano"] = {}

    def _leer_pantalla() -> Tuple[List[Tuple[Tuple[int, int], str, str]], List[Tuple[int, int]]]:
        if getattr(mundo, "fin", False):
            return [], []
        pant = mundo._pantalla()
        criaturas: List[Tuple[Tuple[int, int], str, str]] = []
        escaleras: List[Tuple[int, int]] = []
        for pos, (cls, datos) in pant.items():
            if cls in CRIATURAS:
                criaturas.append((pos, str(cls), str((datos or {}).get("especie", ""))))
            elif cls == "escalera":
                escaleras.append(pos)
        return criaturas, escaleras

    def ejecutar_obs(primitivas: List[str]) -> Any:
        if not estado.get("activo", False):
            return orig_ejecutar(primitivas)

        yo_antes = mundo._pos()
        vit_antes = float(mundo._vitales()["vitalidad"])
        hp_antes = int(mundo._bl("NLE_BL_HP")) if not mundo.fin else 0
        hpmax = max(1, int(mundo._bl("NLE_BL_HPMAX"))) if not mundo.fin else 1
        ataques_antes = int(mundo.hitos.get("ataques", 0))
        dano_hp_antes = float(mundo.hitos.get("dano", 0.0))
        paso_antes = int(mundo.t)
        criaturas, escaleras = _leer_pantalla()

        cerca = [c for c in criaturas if _cheb(yo_antes, c[0]) <= 2]
        adj8 = [c for c in criaturas if _cheb(yo_antes, c[0]) <= 1]
        adj4 = [c for c in criaturas if _manh(yo_antes, c[0]) == 1]
        adj_diag = [c for c in adj8 if _manh(yo_antes, c[0]) == 2]

        salida_vista = len(escaleras) > 0
        dist_sal_m: Optional[int] = min(_manh(yo_antes, e) for e in escaleras) if escaleras else None
        dist_sal_c: Optional[int] = min(_cheb(yo_antes, e) for e in escaleras) if escaleras else None
        dist_ag_m: Optional[int] = min(_manh(yo_antes, c[0]) for c in criaturas) if criaturas else None
        dist_ag_c: Optional[int] = min(_cheb(yo_antes, c[0]) for c in criaturas) if criaturas else None

        sal_mas_cerca_ahora = bool(
            salida_vista and dist_sal_m is not None and dist_ag_m is not None and dist_sal_m < dist_ag_m
        )
        if sal_mas_cerca_ahora:
            estado["salida_mas_cerca_en_vida"] = True
        if salida_vista:
            estado["salida_vista_en_vida"] = True

        def _abrir_encuentro() -> Dict[str, Any]:
            return {
                "paso_inicio": paso_antes,
                "vit_inicio": round(vit_antes, 2),
                "hp_inicio": hp_antes,
                "hpmax": hpmax,
                "n_cerca_inicio": len(cerca),
                "n_adj8_inicio": len(adj8),
                "n_adj4_inicio": len(adj4),
                "n_diag_inicio": len(adj_diag),
                "salida_vista_inicio": salida_vista,
                "dist_salida_manh_inicio": dist_sal_m,
                "dist_salida_cheb_inicio": dist_sal_c,
                "dist_agente_manh_inicio": dist_ag_m,
                "dist_agente_cheb_inicio": dist_ag_c,
                "salida_mas_cerca_inicio": sal_mas_cerca_ahora,
                "salida_mas_cerca_en_encuentro": sal_mas_cerca_ahora,
                "golpes": 0,
                "bajas": 0,
                "dano_hp": 0.0,
                "latidos": 0,
                "latidos_solo_diag": 0,
                "actos": [],
                "clases_cerca": {c[1] for c in cerca},
                "especies_cerca": {c[2] for c in cerca if c[2]},
            }

        enc: Optional[Dict[str, Any]] = estado.get("encuentro_activo")
        if enc is None and len(cerca) >= 1:
            enc = _abrir_encuentro()
            estado["encuentro_activo"] = enc

        acto = str(estado.get("ultimo_acto") or "")
        ef = orig_ejecutar(primitivas)

        estado["actos_vida"].append(acto)
        delta_ataques = int(mundo.hitos.get("ataques", 0)) - ataques_antes
        delta_dano_hp = float(mundo.hitos.get("dano", 0.0)) - dano_hp_antes
        vit_despues = float(mundo._vitales()["vitalidad"])

        if not mundo.fin:
            yo_desp = mundo._pos()
            criat_desp, _ = _leer_pantalla()
            cerca_desp = [c for c in criat_desp if _cheb(yo_desp, c[0]) <= 2]
            baja_paso = max(0, len(criaturas) - len(criat_desp))
        else:
            cerca_desp = []
            msg_fin = str(mundo._mensaje())
            baja_paso = 1 if ("kill" in msg_fin.lower() or "destroy" in msg_fin.lower()) else 0

        if enc is None and (delta_ataques > 0 or delta_dano_hp > 0 or mundo.causa_fin == "muerte"):
            enc = _abrir_encuentro()
            estado["encuentro_activo"] = enc

        if enc is not None:
            enc["golpes"] += delta_ataques
            enc["bajas"] += baja_paso
            enc["dano_hp"] += delta_dano_hp
            enc["latidos"] += 1
            if len(adj8) > 0 and len(adj4) == 0:
                enc["latidos_solo_diag"] += 1
            enc["actos"].append(acto)
            enc["clases_cerca"].update(c[1] for c in cerca)
            enc["especies_cerca"].update(c[2] for c in cerca if c[2])
            if sal_mas_cerca_ahora:
                enc["salida_mas_cerca_en_encuentro"] = True

            if mundo.fin:
                enc["vit_fin"] = round(vit_despues, 2)
                enc["perdida_vit"] = round(max(0.0, enc["vit_inicio"] - vit_despues), 2)
                enc["paso_fin"] = int(mundo.t)
                enc["clases_cerca"] = sorted(enc["clases_cerca"])
                enc["especies_cerca"] = sorted(enc["especies_cerca"])
                if mundo.causa_fin == "meta":
                    enc["resultado"] = "llega_a_la_salida"
                elif mundo.causa_fin == "muerte":
                    enc["resultado"] = "muerte"
                    dano_pel: Dict[str, float] = dict(estado.get("ultimo_dano") or {})
                    fuente = adj8 if adj8 else cerca
                    clases_as = sorted({c[1] for c in fuente})
                    especies_as = sorted({c[2] for c in fuente if c[2]})
                    dano_as = {cls: round(float(dano_pel.get(cls, 0.0)), 4) for cls in clases_as}
                    estado["muerte_info"] = {
                        "vit_inicio_ultimo": enc["vit_inicio"],
                        "hp_inicio_ultimo": enc["hp_inicio"],
                        "hpmax": enc["hpmax"],
                        "n_cerca_inicio_ultimo": enc["n_cerca_inicio"],
                        "n_adj8_inicio_ultimo": enc["n_adj8_inicio"],
                        "n_adj4_inicio_ultimo": enc["n_adj4_inicio"],
                        "n_diag_inicio_ultimo": enc["n_diag_inicio"],
                        "latidos_ultimo": enc["latidos"],
                        "latidos_solo_diag_ultimo": enc["latidos_solo_diag"],
                        "golpes_ultimo": enc["golpes"],
                        "bajas_ultimo": enc["bajas"],
                        "ultimos_5_actos": list(estado["actos_vida"][-5:]),
                        "salida_vista_inicio": enc["salida_vista_inicio"],
                        "dist_salida_manh_inicio": enc["dist_salida_manh_inicio"],
                        "dist_agente_manh_inicio": enc["dist_agente_manh_inicio"],
                        "salida_mas_cerca_inicio": enc["salida_mas_cerca_inicio"],
                        "salida_mas_cerca_en_encuentro": enc["salida_mas_cerca_en_encuentro"],
                        "salida_vista_muerte": salida_vista,
                        "dist_salida_manh_muerte": dist_sal_m,
                        "asesino_clases": clases_as,
                        "asesino_especies": especies_as,
                        "asesino_dano_peligro": dano_as,
                        "asesino_dano_aprendido": bool(any(v > 0.0 for v in dano_as.values())),
                        "mensaje_muerte": str(mundo._mensaje()),
                    }
                else:
                    enc["resultado"] = f"fin_{mundo.causa_fin}"
                estado["encuentros"].append(enc)
                estado["encuentro_activo"] = None
            elif len(cerca_desp) == 0:
                enc["vit_fin"] = round(vit_despues, 2)
                enc["perdida_vit"] = round(max(0.0, enc["vit_inicio"] - vit_despues), 2)
                enc["paso_fin"] = int(mundo.t)
                enc["clases_cerca"] = sorted(enc["clases_cerca"])
                enc["especies_cerca"] = sorted(enc["especies_cerca"])
                enc["resultado"] = "golpea" if enc["golpes"] > 0 else "huye"
                enc["mato"] = enc["bajas"] > 0
                estado["encuentros"].append(enc)
                estado["encuentro_activo"] = None

        return ef

    TribunalV2.reactiva = reactiva_obs  # type: ignore[method-assign]
    mundo.ejecutar_primitivas = ejecutar_obs
    try:
        yield
    finally:
        TribunalV2.reactiva = orig_reactiva  # type: ignore[method-assign]
        mundo.ejecutar_primitivas = orig_ejecutar


def _diagnosticar_linaje(
    idx: int,
    semilla: int,
    ablaciones: Tuple[str, ...],
    contador_w: Dict[str, int],
    contador_b: Dict[str, int],
    vidas_81_100: List[Dict[str, Any]],
) -> Tuple[Dict[str, Any], int]:
    mundo = crear_mundo(TAREA, contrato=CONTRATO_ARNES)
    mundo.perfil = preparar_perfil(mundo.perfil, nucleo="v2", ablaciones=ablaciones)
    estado: Dict[str, Any] = {
        "activo": False,
        "ultimo_acto": "",
        "ultimo_dano": {},
        "actos_vida": [],
        "encuentro_activo": None,
        "encuentros": [],
        "muerte_info": None,
        "salida_vista_en_vida": False,
        "salida_mas_cerca_en_vida": False,
    }
    disparos_linaje = 0

    def corredor(
        _tarea: str,
        semilla_vida: int,
        _idx: int,
        g: int,
        _base: int,
        _nucleo: str,
        _abl: Tuple[str, ...],
        plazo: float,
        legado: Dict[str, Any],
        grabar_actos: bool,
    ) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        nonlocal disparos_linaje
        contador_w["td_llamadas"] = 0
        contador_w["td_con_traza_previa"] = 0
        contador_w["cortes"] = 0
        contador_w["cortes_efectivos"] = 0
        contador_b["disparos"] = 0
        contador_b["latidos_con_disparo"] = 0

        en_ventana = DECIDEN_DIAG[0] <= g <= DECIDEN_DIAG[1]
        estado["activo"] = en_ventana
        estado["ultimo_acto"] = ""
        estado["ultimo_dano"] = {}
        estado["actos_vida"] = []
        estado["encuentro_activo"] = None
        estado["encuentros"] = []
        estado["muerte_info"] = None
        estado["salida_vista_en_vida"] = False
        estado["salida_mas_cerca_en_vida"] = False

        res, nuevo_legado = _ejecutar_vida_real(
            mundo, Azar(semilla_vida), legado, True, plazo, grabar_actos=grabar_actos
        )
        disparos_linaje += int(contador_b["disparos"])
        estado["activo"] = False

        if en_ventana:
            if estado["encuentro_activo"] is not None:
                enc_p = estado["encuentro_activo"]
                enc_p["clases_cerca"] = sorted(enc_p["clases_cerca"])
                enc_p["especies_cerca"] = sorted(enc_p["especies_cerca"])
                enc_p["vit_fin"] = round(float(mundo._vitales()["vitalidad"]), 2)
                enc_p["perdida_vit"] = round(max(0.0, enc_p["vit_inicio"] - enc_p["vit_fin"]), 2)
                enc_p["paso_fin"] = int(mundo.t)
                enc_p["resultado"] = f"fin_{res['causa_fin']}"
                estado["encuentros"].append(enc_p)
                estado["encuentro_activo"] = None

            diag_m = mundo.diagnostico()
            vidas_81_100.append(
                {
                    "linaje": idx,
                    "vida": g,
                    "exito": bool(res["exito"]),
                    "causa_fin": str(res["causa_fin"]),
                    "pasos": int(res["pasos"]),
                    "latidos": int(res["latidos"]),
                    "ataques": int(diag_m.get("ataques", 0)),
                    "dano_total_hp": float(diag_m.get("dano", 0.0)),
                    "vit_fin": round(float(mundo._vitales()["vitalidad"]), 2),
                    "salida_vista_en_vida": bool(estado["salida_vista_en_vida"]),
                    "salida_mas_cerca_en_vida": bool(estado["salida_mas_cerca_en_vida"]),
                    "n_encuentros": len(estado["encuentros"]),
                    "encuentros": list(estado["encuentros"]),
                    "muerte_info": estado["muerte_info"],
                    "ultimos_5_actos": list(estado["actos_vida"][-5:]),
                }
            )
        return res, nuevo_legado

    try:
        with con_observador_diagnostico(mundo, estado):
            fila = ejecutar_linaje(
                TAREA,
                semilla,
                idx,
                N_VIDAS_DIAG,
                DECIDEN_DIAG,
                INFORMA_DIAG,
                PLAZO_LOGICO,
                nucleo="v2",
                ablaciones=ablaciones,
                corredor_vida=corredor,
                metrica="exito",
            )
    finally:
        mundo.cerrar()
    return fila, disparos_linaje


def diagnosticar_condicion(
    condicion: str,
    referencia_s43: Dict[str, Any],
    *,
    semilla: int = SEMILLA_DIAG,
    n_linajes: int = N_LINAJES_DIAG,
) -> Dict[str, Any]:
    """Corre los linajes 1..24 de ``condicion``, comprueba identidad contra ``referencia_s43`` y recoge el diagnóstico."""
    ref_detalles = {int(f["linaje"]): f for f in referencia_s43["linajes_detalle"]}
    ablaciones: Tuple[str, ...] = ("aprender",) if condicion in CONDICIONES_CON_X else ()

    contador_w: Dict[str, int] = {"td_llamadas": 0, "td_con_traza_previa": 0, "cortes": 0, "cortes_efectivos": 0}
    contador_b: Dict[str, int] = {"disparos": 0, "latidos_con_disparo": 0}

    vidas_81_100: List[Dict[str, Any]] = []
    t0 = time.perf_counter()

    with con_combinacion(
        condicion,
        contador_watkins=contador_w if condicion in CONDICIONES_CON_W else None,
        contador_b=contador_b if condicion in CONDICIONES_CON_B else None,
    ):
        for idx in range(1, n_linajes + 1):
            fila, disparos_linaje = _diagnosticar_linaje(
                idx, semilla, ablaciones, contador_w, contador_b, vidas_81_100
            )

            if int(fila["latidos_cortados"]) > 0:
                raise LatidoCortadoError(
                    f"Latidos cortados en diagnóstico {condicion} linaje {idx}: {fila['latidos_cortados']}"
                )

            # Comprobación estricta de identidad frente a resultados_s43.jsonl
            ref = ref_detalles[idx]
            if (
                abs(float(fila["media_deciden"]) - float(ref["media_deciden"])) > 1e-9
                or fila["ventanas"] != ref["ventanas"]
                or int(fila["latidos"]) != int(ref["latidos"])
                or int(disparos_linaje) != int(ref["disparos_b"]["todas"]["disparos_totales"])
            ):
                raise AssertionError(
                    f"Discrepancia en {condicion} linaje {idx}: "
                    f"media {fila['media_deciden']} vs {ref['media_deciden']}, "
                    f"ventanas {fila['ventanas']} vs {ref['ventanas']}, "
                    f"latidos {fila['latidos']} vs {ref['latidos']}, "
                    f"disparos_b {disparos_linaje} vs {ref['disparos_b']['todas']['disparos_totales']}"
                )

    dt = time.perf_counter() - t0
    return {
        "condicion": condicion,
        "semilla": semilla,
        "linajes": [1, n_linajes],
        "vidas_analizadas": len(vidas_81_100),
        "identidad_verificada": True,
        "latidos_cortados": 0,
        "t_segundos": round(dt, 2),
        "resumen": resumir_diagnostico(vidas_81_100),
        "vidas": vidas_81_100,
    }


def resumir_diagnostico(vidas: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    n = len(vidas)
    causas = collections.Counter(str(v["causa_fin"]) for v in vidas)
    metas = [v for v in vidas if v["causa_fin"] == "meta"]
    muertes = [v for v in vidas if v["causa_fin"] == "muerte"]
    tiempos = [v for v in vidas if v["causa_fin"] == "tiempo"]
    perdidas = [v for v in vidas if not v["exito"]]

    # Todos los encuentros
    encuentros_todos = [e for v in vidas for e in v["encuentros"]]
    enc_bien = [e for e in encuentros_todos if e["resultado"] in ("golpea", "huye", "llega_a_la_salida")]
    enc_muerte = [e for e in encuentros_todos if e["resultado"] == "muerte"]

    res_bien = collections.Counter(e["resultado"] for e in enc_bien)
    golpea_mato = sum(1 for e in enc_bien if e["resultado"] == "golpea" and e.get("mato"))
    golpea_sin_matar = sum(1 for e in enc_bien if e["resultado"] == "golpea" and not e.get("mato"))

    def _stats(xs: Sequence[float]) -> Dict[str, float]:
        if not xs:
            return {"media": 0.0, "mediana": 0.0, "min": 0.0, "max": 0.0}
        return {
            "media": round(sum(xs) / len(xs), 2),
            "mediana": round(float(statistics.median(xs)), 2),
            "min": round(min(xs), 2),
            "max": round(max(xs), 2),
        }

    # Muertes (pregunta 2)
    m_infos = [v["muerte_info"] for v in muertes if v.get("muerte_info") is not None]
    ult_actos_frec = collections.Counter(a for m in m_infos for a in m["ultimos_5_actos"])
    ultimo_acto_final = collections.Counter(m["ultimos_5_actos"][-1] for m in m_infos if m["ultimos_5_actos"])
    secuencias_5 = collections.Counter(tuple(m["ultimos_5_actos"]) for m in m_infos)
    especies_asesinas = collections.Counter(esp for m in m_infos for esp in m["asesino_especies"])
    clases_asesinas = collections.Counter(cls for m in m_infos for cls in m["asesino_clases"])

    sal_vista_ini = [m for m in m_infos if m["salida_vista_inicio"]]
    sal_vista_fin = [m for m in m_infos if m["salida_vista_muerte"]]

    # Evitabilidad en vidas perdidas (pregunta 5)
    ev_sal_inicio = 0
    ev_sal_encuentro = 0
    ev_sal_vida = 0
    ev_vit80_uno = 0
    ev_vit80_cualq = 0
    ev_vit50_uno = 0
    ev_tiempo_vit50 = 0
    ev_union_estricto = 0   # salida más cerca al empezar último encuentro OR (vit>=80 y 1 agente) OR tiempo con vit>=50
    ev_union_amplio = 0     # salida más cerca en el encuentro OR vit>=80 cualquiera OR tiempo con vit>=50

    for v in perdidas:
        if v["salida_mas_cerca_en_vida"]:
            ev_sal_vida += 1
        m = v.get("muerte_info")
        es_sal_ini = bool(m and m["salida_mas_cerca_inicio"])
        es_sal_enc = bool(m and m["salida_mas_cerca_en_encuentro"])
        es_v80_1 = bool(m and m["vit_inicio_ultimo"] >= 80.0 and m["n_cerca_inicio_ultimo"] == 1)
        es_v80 = bool(m and m["vit_inicio_ultimo"] >= 80.0)
        es_v50_1 = bool(m and m["vit_inicio_ultimo"] >= 50.0 and m["n_cerca_inicio_ultimo"] == 1)
        es_t_v50 = bool(v["causa_fin"] == "tiempo" and v["vit_fin"] >= 50.0)
        if es_sal_ini:
            ev_sal_inicio += 1
        if es_sal_enc:
            ev_sal_encuentro += 1
        if es_v80_1:
            ev_vit80_uno += 1
        if es_v80:
            ev_vit80_cualq += 1
        if es_v50_1:
            ev_vit50_uno += 1
        if es_t_v50:
            ev_tiempo_vit50 += 1
        if es_sal_ini or es_v80_1 or es_t_v50:
            ev_union_estricto += 1
        if es_sal_enc or es_v80 or es_t_v50:
            ev_union_amplio += 1

    return {
        "n_vidas": n,
        "exito_pct": round(100.0 * len(metas) / n, 2) if n else 0.0,
        "causas_fin": dict(causas),
        "pasos_todas": _stats([float(v["pasos"]) for v in vidas]),
        "pasos_meta": _stats([float(v["pasos"]) for v in metas]),
        "pasos_muerte": _stats([float(v["pasos"]) for v in muertes]),
        "encuentros": {
            "total": len(encuentros_todos),
            "por_vida": round(len(encuentros_todos) / n, 3) if n else 0.0,
            "por_vida_meta": round(sum(v["n_encuentros"] for v in metas) / len(metas), 3) if metas else 0.0,
            "vidas_sin_encuentros": sum(1 for v in vidas if v["n_encuentros"] == 0),
            "total_bien": len(enc_bien),
            "total_muerte": len(enc_muerte),
            "tasa_supervivencia_encuentro_pct": round(100.0 * len(enc_bien) / len(encuentros_todos), 2)
            if encuentros_todos
            else 0.0,
            "resolucion_bien": {
                "golpea": res_bien["golpea"],
                "golpea_mato": golpea_mato,
                "golpea_sin_matar": golpea_sin_matar,
                "huye": res_bien["huye"],
                "llega_a_la_salida": res_bien["llega_a_la_salida"],
            },
            "perdida_vit_bien": _stats([float(e["perdida_vit"]) for e in enc_bien]),
            "perdida_vit_por_tipo": {
                tipo: _stats([float(e["perdida_vit"]) for e in enc_bien if e["resultado"] == tipo])
                for tipo in ("golpea", "huye", "llega_a_la_salida")
            },
            "bajas_totales": sum(int(e["bajas"]) for e in encuentros_todos),
            "golpes_totales": sum(int(e["golpes"]) for e in encuentros_todos),
        },
        "muertes": {
            "n": len(muertes),
            "con_info": len(m_infos),
            "vit_inicio": _stats([float(m["vit_inicio_ultimo"]) for m in m_infos]),
            "vit_inicio_ge_80": sum(1 for m in m_infos if m["vit_inicio_ultimo"] >= 80.0),
            "vit_inicio_50_79": sum(1 for m in m_infos if 50.0 <= m["vit_inicio_ultimo"] < 80.0),
            "vit_inicio_lt_50": sum(1 for m in m_infos if m["vit_inicio_ultimo"] < 50.0),
            "n_cerca_inicio": _stats([float(m["n_cerca_inicio_ultimo"]) for m in m_infos]),
            "cerca_dist": dict(collections.Counter(int(m["n_cerca_inicio_ultimo"]) for m in m_infos)),
            "latidos_ultimo": _stats([float(m["latidos_ultimo"]) for m in m_infos]),
            "golpes_ultimo_cero": sum(1 for m in m_infos if m["golpes_ultimo"] == 0),
            "con_latido_solo_diag": sum(1 for m in m_infos if m["latidos_solo_diag_ultimo"] > 0),
            "salida_vista_inicio": len(sal_vista_ini),
            "dist_salida_inicio": _stats([float(m["dist_salida_manh_inicio"]) for m in sal_vista_ini if m["dist_salida_manh_inicio"] is not None]),
            "salida_vista_muerte": len(sal_vista_fin),
            "dist_salida_muerte": _stats([float(m["dist_salida_manh_muerte"]) for m in sal_vista_fin if m["dist_salida_manh_muerte"] is not None]),
            "asesino_dano_aprendido": sum(1 for m in m_infos if m["asesino_dano_aprendido"]),
            "asesino_clase_nueva": sum(1 for m in m_infos if not m["asesino_dano_aprendido"]),
            "clases_asesinas": dict(clases_asesinas),
            "top_especies_asesinas": especies_asesinas.most_common(10),
            "top_actos_en_ultimos_5": ult_actos_frec.most_common(10),
            "top_ultimo_acto": ultimo_acto_final.most_common(8),
            "top_secuencias_5": [[list(k), c] for k, c in secuencias_5.most_common(8)],
        },
        "tiempos": {
            "n": len(tiempos),
            "vit_fin": _stats([float(v["vit_fin"]) for v in tiempos]),
            "salida_vista": sum(1 for v in tiempos if v["salida_vista_en_vida"]),
        },
        "evitables": {
            "total_perdidas": len(perdidas),
            "salida_mas_cerca_inicio_ultimo": ev_sal_inicio,
            "salida_mas_cerca_en_encuentro": ev_sal_encuentro,
            "salida_mas_cerca_en_vida": ev_sal_vida,
            "vit_ge_80_y_1_agente": ev_vit80_uno,
            "vit_ge_80_cualquier_agentes": ev_vit80_cualq,
            "vit_ge_50_y_1_agente": ev_vit50_uno,
            "tiempo_vit_ge_50": ev_tiempo_vit50,
            "union_estricto_sal_ini_o_vit80_1ag_o_tiempo": ev_union_estricto,
            "union_amplio_sal_enc_o_vit80_o_tiempo": ev_union_amplio,
        },
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Diagnóstico Room-Monster FWB vs XB (semilla 43, linajes 1–24).")
    raiz = Path(__file__).resolve().parent.parent
    parser.add_argument(
        "--ref",
        type=Path,
        default=raiz / "datos" / "evaluacion" / "combinaciones" / "resultados_s43.jsonl",
        help="JSONL de semilla 43 contra el que se verifica identidad exacta.",
    )
    parser.add_argument(
        "--salida",
        type=Path,
        default=raiz.parent / "tmp" / "diag_rm_s43" / "diagnostico_s43_1_24.json",
        help="JSON de salida con resumen y detalle.",
    )
    args = parser.parse_args(argv)

    refs = cargar_jsonls([args.ref])
    salida: Dict[str, Any] = {"semilla": SEMILLA_DIAG, "linajes": [1, N_LINAJES_DIAG], "condiciones": {}}
    for cond in ("FWB", "XB"):
        print(f"[DIAG] Room-Monster-15x15 / {cond} (s={SEMILLA_DIAG}, linajes 1–{N_LINAJES_DIAG}, 100 vidas)", flush=True)
        res = diagnosticar_condicion(cond, refs[("room_monster", cond)])
        salida["condiciones"][cond] = res
        r = res["resumen"]
        print(
            f"  -> IDENTICO confirmado ({cond}): exito={r['exito_pct']}% causas={r['causas_fin']} "
            f"enc={r['encuentros']['total']} ({r['encuentros']['por_vida']}/vida) "
            f"sup_enc={r['encuentros']['tasa_supervivencia_encuentro_pct']}% t={res['t_segundos']}s",
            flush=True,
        )

    args.salida.parent.mkdir(parents=True, exist_ok=True)
    # Guardar versión ligera (sin lista masiva de 960 vidas) y completa
    resumen_ligero = {
        "semilla": salida["semilla"],
        "linajes": salida["linajes"],
        "condiciones": {
            c: {k: v for k, v in d.items() if k != "vidas"} for c, d in salida["condiciones"].items()
        },
    }
    args.salida.write_text(json.dumps(salida, ensure_ascii=False), encoding="utf-8")
    ruta_resumen = args.salida.with_name("diagnostico_resumen.json")
    ruta_resumen.write_text(json.dumps(resumen_ligero, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[OK] Escrito {args.salida} y {ruta_resumen}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
