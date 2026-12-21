"""Análisis de datos ya guardados (cierre de la fase 2) para la parte A.0 de fase 3, paso 2.

No ejecuta ninguna vida de IdA ni pytest: solo lee los ficheros de
``datos/evaluacion/fase2_cierre/datos/`` (versión ``rama``, que es ``main`` 61ee4699).
"""

from __future__ import annotations

import collections
import gzip
import json
import math
import pathlib
import statistics
import sys
from typing import Any, Dict, List


RAIZ = pathlib.Path(__file__).resolve().parents[3]
DATOS_CIERRE = RAIZ / "datos" / "evaluacion" / "fase2_cierre" / "datos"


def _cargar(ruta: pathlib.Path) -> Any:
    if ruta.suffix == ".gz":
        with gzip.open(ruta, "rt", encoding="utf-8") as f:
            return json.load(f)
    return json.loads(ruta.read_text(encoding="utf-8"))


def _daylight_crafter(step: int) -> float:
    """Fórmula exacta de ``crafter.env.Env._update_time``."""
    progress = (step / 300.0) % 1.0 + 0.3
    return 1.0 - abs(math.cos(math.pi * progress)) ** 3


def _es_crepusculo_pradera(paso: int) -> bool:
    """Fórmula exacta de ``ida/mundos/pradera/entorno.py:206-208``."""
    pd = paso % 300
    return pd >= 285 or pd <= 14 or (165 <= pd <= 194)


def analizar_crafter() -> Dict[str, Any]:
    carpeta = DATOS_CIERRE / "crafter" / "rama"
    causas: collections.Counter[str] = collections.Counter()
    creidas: collections.Counter[str] = collections.Counter()
    total_ep = 0
    zombi_pasos: List[int] = []
    zombi_noche_03 = 0
    zombi_noche_05 = 0
    zombi_sin_espada = 0
    zombi_con_espada = 0
    zombi_con_piedra = 0
    zombi_con_mesa = 0
    zombi_primer_ciclo = 0
    esqueleto_flecha_noche_03 = 0
    esqueleto_flecha_total = 0

    for f in sorted(carpeta.glob("crafter_rama_*.json.gz")):
        d = _cargar(f)
        for k, v in d["causas_muerte"].items():
            causas[k] += int(v)
        for k, v in d["causas_creidas"].items():
            creidas[k] += int(v)
        for ep in d["por_episodio"]:
            total_ep += 1
            causa = ep.get("causa_muerte")
            pasos_ent = int(ep["pasos_entorno"])
            dl = _daylight_crafter(pasos_ent)
            ls = set(ep.get("logros", []))
            if causa == "zombi":
                zombi_pasos.append(pasos_ent)
                if dl < 0.3:
                    zombi_noche_03 += 1
                if dl < 0.5:
                    zombi_noche_05 += 1
                if pasos_ent < 300:
                    zombi_primer_ciclo += 1
                if {"make_wood_sword", "make_stone_sword", "make_iron_sword"} & ls:
                    zombi_con_espada += 1
                else:
                    zombi_sin_espada += 1
                if "place_stone" in ls:
                    zombi_con_piedra += 1
                if "place_table" in ls:
                    zombi_con_mesa += 1
            elif causa in ("flecha", "esqueleto"):
                esqueleto_flecha_total += 1
                if dl < 0.3:
                    esqueleto_flecha_noche_03 += 1

    n_z = len(zombi_pasos)
    return {
        "episodios": total_ep,
        "causas_muerte": dict(causas.most_common()),
        "causas_muerte_pct": {k: round(100.0 * v / total_ep, 2) for k, v in causas.most_common()},
        "causas_creidas": dict(creidas.most_common()),
        "zombi": {
            "total": n_z,
            "pct_total": round(100.0 * n_z / total_ep, 2),
            "mediana_pasos_entorno": statistics.median(zombi_pasos) if n_z else None,
            "media_pasos_entorno": round(statistics.mean(zombi_pasos), 1) if n_z else None,
            "de_noche_daylight_lt_0_3": zombi_noche_03,
            "pct_de_noche_daylight_lt_0_3": round(100.0 * zombi_noche_03 / n_z, 2) if n_z else 0.0,
            "penumbra_o_noche_daylight_lt_0_5": zombi_noche_05,
            "pct_daylight_lt_0_5": round(100.0 * zombi_noche_05 / n_z, 2) if n_z else 0.0,
            "primer_ciclo_lt_300": zombi_primer_ciclo,
            "sin_espada": zombi_sin_espada,
            "con_espada": zombi_con_espada,
            "con_place_stone": zombi_con_piedra,
            "con_place_table": zombi_con_mesa,
            "nota_sueno_y_refugio": (
                "Los JSON guardados del cierre (crafter_rama_*.json.gz y vidas_*.json) "
                "no registran si el agente estaba durmiendo ni la distancia a un refugio en el "
                "paso de la muerte; daylight se calcula de forma exacta a partir de pasos_entorno."
            ),
        },
        "flecha_y_esqueleto": {
            "total": esqueleto_flecha_total,
            "de_noche_daylight_lt_0_3": esqueleto_flecha_noche_03,
            "pct_de_noche": (
                round(100.0 * esqueleto_flecha_noche_03 / esqueleto_flecha_total, 2)
                if esqueleto_flecha_total
                else 0.0
            ),
        },
    }


def analizar_minigrid() -> Dict[str, Any]:
    carpeta = DATOS_CIERRE / "minigrid" / "rama"
    tareas = [
        "BlockedUnlockPickup",
        "UnlockPickup",
        "ObstructedMaze-1Dl",
        "KeyCorridorS3R2",
        "KeyCorridorS3R3",
    ]
    res: Dict[str, Any] = {}
    for tarea in tareas:
        eps: List[Dict[str, Any]] = []
        for f in sorted(carpeta.glob(f"{tarea}_*.json.gz")):
            d = _cargar(f)
            eps.extend(d["entornos"][0]["por_episodio"])
        n = len(eps)
        ok = sum(1 for e in eps if e["exito"])
        fallos = [e for e in eps if not e["exito"]]
        sin_llave = sum(1 for e in fallos if e["primera_llave"] is None)
        con_llave_sin_puerta = sum(
            1 for e in fallos if e["primera_llave"] is not None and e["puerta_abierta"] is None
        )
        con_puerta_sin_objetivo = sum(1 for e in fallos if e["puerta_abierta"] is not None)
        soltar_cero = sum(1 for e in fallos if e.get("soltar", 0) == 0)
        llevado = collections.Counter(e.get("llevado_al_final") for e in fallos)
        acciones_tot: collections.Counter[str] = collections.Counter()
        for e in fallos:
            for ak, av in (e.get("acciones") or {}).items():
                acciones_tot[ak] += int(av)
        res[tarea] = {
            "episodios": n,
            "exitos": ok,
            "tasa_exito_pct": round(100.0 * ok / n, 2) if n else 0.0,
            "fallos": len(fallos),
            "atasco_sin_llave": sin_llave,
            "atasco_con_llave_sin_puerta": con_llave_sin_puerta,
            "atasco_con_puerta_sin_objetivo": con_puerta_sin_objetivo,
            "fallos_con_soltar_0": soltar_cero,
            "llevado_al_final_fallos": dict(llevado.most_common(6)),
            "acciones_top_fallos": dict(acciones_tot.most_common(6)),
        }
    return res


def analizar_ajedrez() -> Dict[str, Any]:
    ruta = DATOS_CIERRE / "regresion" / "rama" / "vidas_regresion_latidos.json"
    d = _cargar(ruta)
    partidas = {}
    for k in ("ajedrez:1", "ajedrez:2", "ajedrez:3"):
        v = d[k]
        partidas[k] = {
            "latidos": len(v["latidos"]),
            "puntuacion": v["puntuacion"],
        }
    return {
        "fuente": "datos/evaluacion/fase2_cierre/datos/regresion/rama/vidas_regresion_latidos.json",
        "partidas": partidas,
        "nota": (
            "No hay datos guardados de ajedrez frente a un rival no aleatorio o en partidas largas (F2-12, piloto pendiente). "
            "Solo existen estas 3 vidas cortas de la regresión de invariancia frente a RivalLocal(dificultad=2) "
            "(ida/mundos/ajedrez/__init__.py:111, 121): 2 victorias (ajedrez:1 en 65 jugadas, ajedrez:3 en 64) "
            "y 1 derrota (ajedrez:2 en 36 jugadas, material 5,0 frente a 11,3)."
        ),
    }


def analizar_pradera() -> Dict[str, Any]:
    carpeta = DATOS_CIERRE / "pradera" / "rama"
    vidas: List[Dict[str, Any]] = []
    for f in sorted(carpeta.glob("pradera_*.json.gz")):
        vidas.extend(_cargar(f)["vidas"])
    n = len(vidas)
    causas = collections.Counter(v["causa_muerte"] for v in vidas)

    lobos = [v for v in vidas if v["causa_muerte"] == "lobo"]
    lobo_crepusculo = 0
    lobo_noche = 0
    lobo_dia = 0
    lobo_agua_vista = 0
    lobo_dormida = 0
    lobo_crep_y_agua = 0
    for v in lobos:
        reg = v["registro"]
        if not reg:
            continue
        ult = reg[-1]
        paso = int(ult[0])
        dormida = bool(ult[8])
        agua_vista = bool(ult[9])
        if _es_crepusculo_pradera(paso):
            lobo_crepusculo += 1
            if agua_vista:
                lobo_crep_y_agua += 1
        elif (paso % 300) >= 180:
            lobo_noche += 1
        else:
            lobo_dia += 1
        if agua_vista:
            lobo_agua_vista += 1
        if dormida:
            lobo_dormida += 1

    nec_res: Dict[str, Any] = {}
    for nec, idx in (("sed", 5), ("hambre", 4)):
        nv = [v for v in vidas if v["causa_muerte"] == nec]
        nunca = sum(
            1 for v in nv if (v.get("muerte_necesidad") or {}).get("pasos_desde_ultimo") == "nunca"
        )
        ya_sat = len(nv) - nunca
        lat_en_limite = []
        frac_esperar_limite = []
        frac_dormir_limite = []
        for v in nv:
            reg = v["registro"]
            lim = [r for r in reg if int(r[idx]) <= 2]
            if lim:
                lat_en_limite.append(len(lim))
                frac_esperar_limite.append(sum(1 for r in lim if r[1] == "ESPERAR") / len(lim))
                frac_dormir_limite.append(
                    sum(1 for r in lim if r[1] == "DORMIR" or bool(r[8])) / len(lim)
                )
        nec_res[nec] = {
            "total": len(nv),
            "pct_total": round(100.0 * len(nv) / n, 2) if n else 0.0,
            "nunca_satisfizo": nunca,
            "ya_habia_satisfecho": ya_sat,
            "media_latidos_con_nivel_le_2": round(statistics.mean(lat_en_limite), 1)
            if lat_en_limite
            else 0.0,
            "pct_esperar_con_nivel_le_2": round(100.0 * statistics.mean(frac_esperar_limite), 1)
            if frac_esperar_limite
            else 0.0,
            "pct_dormir_con_nivel_le_2": round(100.0 * statistics.mean(frac_dormir_limite), 1)
            if frac_dormir_limite
            else 0.0,
        }

    return {
        "vidas": n,
        "causas_muerte": dict(causas),
        "lobo": {
            "total": len(lobos),
            "pct_total": round(100.0 * len(lobos) / n, 2) if n else 0.0,
            "en_crepusculo": lobo_crepusculo,
            "de_noche_sin_crepusculo": lobo_noche,
            "de_dia_sin_crepusculo": lobo_dia,
            "con_agua_a_la_vista": lobo_agua_vista,
            "crepusculo_y_agua_a_la_vista": lobo_crep_y_agua,
            "dormida_al_morir": lobo_dormida,
        },
        "necesidades": nec_res,
    }


def main() -> int:
    resultado = {
        "crafter": analizar_crafter(),
        "minigrid": analizar_minigrid(),
        "ajedrez": analizar_ajedrez(),
        "pradera": analizar_pradera(),
    }
    salida = pathlib.Path(__file__).resolve().parent / "resultados_a0.json"
    salida.write_text(json.dumps(resultado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
