"""Resumen agregado de una evaluación multi-semilla M7 de Crafter (10 semillas × 100 000 pasos).

Calcula sobre todos los episodios juntos:
- Crafter Score global (tasa de éxito de cada uno de los 22 logros sobre el total de episodios;
  media geométrica de ``ln(1 + tasa)``), ± desviación típica de las Scores por semilla (formato del ranking),
  e IC 95 % por bootstrap estratificado por semilla.
- Reward: media por episodio sobre todos los episodios, ± desviación típica de las medias por semilla.
- Tasas de los 22 logros, episodios totales y por semilla, longitud media por episodio (pasos del entorno y latidos),
  causas de muerte (diagnóstico del mundo), latidos cortados y media de las constantes de O22 (informativas).

Uso:
    python herramientas/resumen_m7.py datos/evaluacion/m7_100*.json
    python herramientas/resumen_m7.py datos/evaluacion/f1c_31.json datos/evaluacion/f1c_32.json
"""

import argparse
import json
import math
import os
import random
import statistics
import sys
from typing import Any, Dict, List, Optional, Sequence, Tuple

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from ida.telemetria.constantes import CLAVES as CLAVES_CONSTANTES  # noqa: E402
from ida.telemetria.constantes import resumir as resumir_constantes  # noqa: E402
sys.path.append(os.path.dirname(os.path.abspath(__file__)))   # datos_json (política de datos), junto a esta herramienta
from datos_json import leer_json  # noqa: E402


def _score(tasas: Sequence[float]) -> float:
    """Crafter Score oficial (Hafner, 2021) a partir de las tasas en %."""
    return math.exp(sum(math.log(1.0 + max(0.0, t)) for t in tasas) / len(tasas)) - 1.0 if tasas else 0.0


def _percentiles(valores: Sequence[float], alpha: float = 0.05) -> Tuple[float, float]:
    v = sorted(valores)
    n = len(v)
    return v[int((alpha / 2.0) * n)], v[min(n - 1, int((1.0 - alpha / 2.0) * n))]


def _bootstrap_estratificado_score(
    datos: Sequence[Dict[str, Any]],
    logros: Sequence[str],
    n_boot: int = 2000,
    semilla: int = 42,
) -> Tuple[float, float]:
    """IC 95 % de la Crafter Score por bootstrap estratificado por semilla."""
    estratos: List[Tuple[int, int]] = []
    eps: List[set] = []
    for d in datos:
        pe = d["por_episodio"]
        estratos.append((len(eps), len(pe)))
        eps.extend(set(ep["logros"]) for ep in pe)
    if not eps:
        return (0.0, 0.0)
    matriz = [[1 if lg in ep else 0 for ep in eps] for lg in logros]
    rnd = random.Random(semilla)
    boot: List[float] = []
    for _ in range(n_boot):
        idx = [desde + rnd.randrange(n) for desde, n in estratos for _ in range(n)]
        tasas = [100.0 * sum(fila[i] for i in idx) / len(idx) for fila in matriz]
        boot.append(_score(tasas))
    return _percentiles(boot, 0.05)


def resumir_m7(datos: Sequence[Dict[str, Any]], n_boot: int = 2000, semilla_boot: int = 42) -> Dict[str, Any]:
    """Agrega los resultados de N ficheros JSON de ``evaluar_crafter.py`` (una semilla por fichero)."""
    if not datos:
        raise ValueError("Se necesita al menos un fichero JSON")

    for i, d in enumerate(datos):
        if "por_episodio" not in d:
            raise ValueError(f"El fichero #{i + 1} (semilla {d.get('semilla_base')}) no contiene 'por_episodio'")

    logros = sorted({lg for d in datos for lg in d["tasas_logros"]})
    todos_eps: List[Dict[str, Any]] = [ep for d in datos for ep in d["por_episodio"]]
    n_ep = len(todos_eps)
    if n_ep == 0:
        raise ValueError("No hay episodios en los ficheros proporcionados")

    # Tasas de los 22 logros y Score con TODOS los episodios juntos
    tasas_logros: Dict[str, float] = {}
    for lg in logros:
        exitos = sum(1 for ep in todos_eps if lg in ep["logros"])
        tasas_logros[lg] = round((exitos / n_ep) * 100.0, 2)
    score_global = _score([100.0 * sum(1 for ep in todos_eps if lg in ep["logros"]) / n_ep for lg in logros])
    ci_inf, ci_sup = _bootstrap_estratificado_score(datos, logros, n_boot=n_boot, semilla=semilla_boot)

    # Desviación típica de las Scores por semilla (formato del ranking)
    scores_semilla = [float(d["score"]) for d in datos]
    score_std_semillas = statistics.stdev(scores_semilla) if len(scores_semilla) > 1 else 0.0

    # Reward: media por episodio (todos juntos) ± desviación típica de las medias por semilla
    recompensas_eps = [float(ep["recompensa"]) for ep in todos_eps if "recompensa" in ep]
    reward_media: Optional[float] = None
    reward_std_semillas: Optional[float] = None
    medias_semilla_rec: List[float] = []
    if len(recompensas_eps) == n_ep:
        reward_media = statistics.mean(recompensas_eps)
        for d in datos:
            recs_d = [float(ep["recompensa"]) for ep in d["por_episodio"]]
            medias_semilla_rec.append(statistics.mean(recs_d))
        reward_std_semillas = statistics.stdev(medias_semilla_rec) if len(medias_semilla_rec) > 1 else 0.0

    # Longitud media, pasos, latidos, cortados y causas de muerte
    pasos_entorno_total = sum(int(ep.get("pasos_entorno", ep["pasos"])) for ep in todos_eps)
    latidos_total = sum(int(ep.get("latidos", ep["pasos"])) for ep in todos_eps)
    longitud_media_pasos = pasos_entorno_total / n_ep
    longitud_media_latidos = latidos_total / n_ep
    latidos_cortados_total = sum(int(d.get("latidos_cortados", 0)) for d in datos)

    causas_muerte: Dict[str, int] = {}
    for ep in todos_eps:
        c = ep.get("causa_muerte")
        clave = c if c is not None else ("cortado por presupuesto" if ep.get("vivo") else "desconocida")
        causas_muerte[clave] = causas_muerte.get(clave, 0) + 1

    # Constantes de O22 (media por episodio sobre todos los episodios con dato)
    eps_constantes = [ep["constantes"] for ep in todos_eps if "constantes" in ep]
    constantes_resumen = resumir_constantes(eps_constantes) if eps_constantes else {}

    por_semilla = []
    for i, d in enumerate(datos):
        fila_s: Dict[str, Any] = {
            "semilla_base": d.get("semilla_base"),
            "episodios": len(d["por_episodio"]),
            "score": float(d["score"]),
            "latidos_cortados": int(d.get("latidos_cortados", 0)),
        }
        if medias_semilla_rec:
            fila_s["recompensa_media"] = round(medias_semilla_rec[i], 4)
        por_semilla.append(fila_s)

    return {
        "n_semillas": len(datos),
        "semillas": [d.get("semilla_base") for d in datos],
        "episodios": n_ep,
        "pasos_entorno": pasos_entorno_total,
        "latidos": latidos_total,
        "longitud_media_pasos": round(longitud_media_pasos, 2),
        "longitud_media_latidos": round(longitud_media_latidos, 2),
        "latidos_cortados": latidos_cortados_total,
        "score": round(score_global, 2),
        "score_std_semillas": round(score_std_semillas, 2),
        "score_ci_95": [round(ci_inf, 2), round(ci_sup, 2)],
        "recompensa_media": round(reward_media, 4) if reward_media is not None else None,
        "recompensa_std_semillas": round(reward_std_semillas, 4) if reward_std_semillas is not None else None,
        "tasas_logros": tasas_logros,
        "causas_muerte": dict(sorted(causas_muerte.items(), key=lambda x: (-x[1], x[0]))),
        "constantes": constantes_resumen,
        "por_semilla": por_semilla,
    }


def imprimir_resumen_m7(res: Dict[str, Any]) -> None:
    print("\n" + "=" * 70)
    print(f" RESUMEN M7 CRAFTER · IdA ({res['n_semillas']} semillas: {res['semillas']})")
    print("=" * 70)
    print(f"Episodios totales : {res['episodios']}  ({res['pasos_entorno']:,} pasos del entorno, {res['latidos']:,} latidos)")
    print(f"Longitud media    : {res['longitud_media_pasos']:.2f} pasos/ep ({res['longitud_media_latidos']:.2f} latidos/ep)")
    print(f"Latidos cortados  : {res['latidos_cortados']}")
    print("-" * 70)
    print(f"Score (todos ep.) : {res['score']:.2f} % ± {res['score_std_semillas']:.2f} %  (std semillas)")
    print(f"IC 95 % (boot)    : [{res['score_ci_95'][0]:.2f}, {res['score_ci_95'][1]:.2f}] %")
    if res["recompensa_media"] is not None:
        print(f"Reward            : {res['recompensa_media']:.4f} ± {res['recompensa_std_semillas']:.4f}  (std semillas)")
    else:
        print("Reward            : sin datos (JSON anteriores a Reward)")
    print("-" * 70)
    print("Por semilla:")
    for s in res["por_semilla"]:
        rec_txt = f" · Reward {s['recompensa_media']:.4f}" if "recompensa_media" in s else ""
        print(f"  Semilla {str(s['semilla_base']):>5}: Score {s['score']:5.2f} %{rec_txt} · {s['episodios']:3d} ep · cortados {s['latidos_cortados']}")
    print("-" * 70)
    print("Tasa de éxito por logro (22 oficiales, todos los episodios):")
    for logro, tasa in sorted(res["tasas_logros"].items(), key=lambda x: (-x[1], x[0])):
        barra = "█" * int(tasa // 5)
        print(f"  {logro:<22} {tasa:6.2f} %  {barra}")
    print("-" * 70)
    print("Causas de muerte / finalización (diagnóstico del mundo):")
    for causa, n in res["causas_muerte"].items():
        pct = (n / res["episodios"]) * 100.0
        print(f"  {causa:<25} {n:5d} episodios ({pct:5.1f} %)")
    if res.get("constantes"):
        print("-" * 70)
        print("Constantes por sistema (O22, informativas; media por episodio):")
        for clave in CLAVES_CONSTANTES:
            c = res["constantes"].get(clave)
            if not c or c["media"] is None:
                print(f"  {clave:<28} sin datos")
            else:
                print(f"  {clave:<28} {c['media']:9.3f}  [{c['ic_95'][0]:.3f}, {c['ic_95'][1]:.3f}]  {c['unidad']} (n = {c['n']})")
    print("=" * 70 + "\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("ficheros", nargs="+", help="Ficheros JSON generados por evaluar_crafter.py")
    parser.add_argument("--boot", type=int, default=2000, help="Réplicas del bootstrap estratificado (defecto 2000)")
    parser.add_argument("--semilla-boot", type=int, default=42, help="Semilla del bootstrap")
    parser.add_argument("--json", type=str, default=None, help="Ruta opcional para guardar el resumen en JSON")
    args = parser.parse_args()

    datos: List[Dict[str, Any]] = []
    for ruta in args.ficheros:
        datos.append(leer_json(ruta))

    res = resumir_m7(datos, n_boot=args.boot, semilla_boot=args.semilla_boot)
    imprimir_resumen_m7(res)
    if args.json:
        os.makedirs(os.path.dirname(os.path.abspath(args.json)), exist_ok=True)
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(res, f, indent=2, ensure_ascii=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
