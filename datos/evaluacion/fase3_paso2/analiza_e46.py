"""Resumen y estadística del encargo 46: techos frente a IdA main, sintéticos y FourRooms 65-66."""

from __future__ import annotations

import collections
import gzip
import json
import math
import pathlib
import statistics
import sys
from typing import Any, Dict, List, Tuple


def _cargar(ruta: pathlib.Path) -> Any:
    if ruta.suffix == ".gz":
        with gzip.open(ruta, "rt", encoding="utf-8") as f:
            return json.load(f)
    return json.loads(ruta.read_text(encoding="utf-8"))


def _wilson(k: int, n: int, z: float = 1.959963984540054) -> Tuple[float, float]:
    if n <= 0:
        return 0.0, 0.0
    p = k / n
    denom = 1.0 + z * z / n
    centro = (p + z * z / (2.0 * n)) / denom
    margen = (z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n)) / denom
    return max(0.0, centro - margen), min(1.0, centro + margen)


def _ic95_diff_pareada(a: List[bool], b: List[bool]) -> Dict[str, Any]:
    """Diferencia de proporciones pareadas (a - b) con IC 95 % de Newcombe (1998b, método 10)."""
    assert len(a) == len(b)
    n = len(a)
    n11 = sum(1 for x, y in zip(a, b, strict=True) if x and y)
    n10 = sum(1 for x, y in zip(a, b, strict=True) if x and not y)
    n01 = sum(1 for x, y in zip(a, b, strict=True) if not x and y)
    n00 = n - n11 - n10 - n01
    p1 = (n11 + n10) / n
    p2 = (n11 + n01) / n
    diff = p1 - p2
    l1, u1 = _wilson(n11 + n10, n)
    l2, u2 = _wilson(n11 + n01, n)
    # Correlación phi de las discordancias (Newcombe método 10)
    num = n11 * n00 - n10 * n01
    den = math.sqrt((n11 + n10) * (n01 + n00) * (n11 + n01) * (n10 + n00))
    phi = (num / den) if den > 0 else 0.0
    lo = diff - math.sqrt(max(0.0, (p1 - l1) ** 2 - 2.0 * phi * (p1 - l1) * (u2 - p2) + (u2 - p2) ** 2))
    hi = diff + math.sqrt(max(0.0, (u1 - p1) ** 2 - 2.0 * phi * (u1 - p1) * (p2 - l2) + (p2 - l2) ** 2))
    return {
        "n": n,
        "rama_exitos": n11 + n10,
        "main_exitos": n11 + n01,
        "rama_pct": round(100.0 * p1, 2),
        "main_pct": round(100.0 * p2, 2),
        "diff_pp": round(100.0 * diff, 2),
        "ic95_pp": [round(100.0 * lo, 2), round(100.0 * hi, 2)],
        "discordantes": {"solo_rama": n10, "solo_main": n01},
    }


def _score_crafter_logros(episodios: List[Dict[str, Any]]) -> float:
    if not episodios:
        return 0.0
    todos = sorted({l for ep in episodios for l in ep.get("logros", [])})
    tasas = [100.0 * sum(1 for ep in episodios if l in ep.get("logros", [])) / len(episodios) for l in todos]
    tasas_22 = tasas + [0.0] * max(0, 22 - len(tasas))
    return round(math.exp(sum(math.log(1.0 + t) for t in tasas_22) / 22.0) - 1.0, 2)


def resumir_todo(carpeta: pathlib.Path) -> Dict[str, Any]:
    # 1. Crafter
    ct = _cargar(carpeta / "crafter_techos.json")
    ida_c_eps: List[Dict[str, Any]] = []
    ida_c_cortados = 0
    ida_c_causas: collections.Counter[str] = collections.Counter()
    for sem in (31, 32, 33):
        d = _cargar(carpeta / f"ida_crafter_{sem}.json.gz")
        ida_c_cortados += int(d.get("latidos_cortados", 0))
        ida_c_eps.extend(d.get("por_episodio", []))
        for k, v in (d.get("causas_muerte") or {}).items():
            ida_c_causas[k] += int(v)
    ida_c_vidas = [int(ep["pasos_entorno"]) for ep in ida_c_eps]
    crafter = {
        "techo1_logros": {
            "episodios": ct["techo1_logros"]["episodios"],
            "vida_media": ct["techo1_logros"]["vida_media"],
            "vida_mediana": ct["techo1_logros"]["vida_mediana"],
            "score_pct": ct["techo1_logros"]["score_pct"],
            "causas_muerte": ct["techo1_logros"]["causas_muerte"],
        },
        "techo2_noche": {
            "episodios": ct["techo2_noche"]["episodios"],
            "vida_media": ct["techo2_noche"]["vida_media"],
            "vida_mediana": ct["techo2_noche"]["vida_mediana"],
            "score_pct": ct["techo2_noche"]["score_pct"],
            "causas_muerte": ct["techo2_noche"]["causas_muerte"],
        },
        "ida_main": {
            "episodios": len(ida_c_eps),
            "vida_media": round(statistics.mean(ida_c_vidas), 1) if ida_c_vidas else 0.0,
            "vida_mediana": statistics.median(ida_c_vidas) if ida_c_vidas else 0.0,
            "score_pct": _score_crafter_logros(ida_c_eps),
            "causas_muerte": dict(ida_c_causas.most_common()),
            "cortados": ida_c_cortados,
        },
    }

    # 2. Ajedrez
    at = _cargar(carpeta / "ajedrez_techo.json")
    ia = _cargar(carpeta / "ida_ajedrez.json")

    def _puntos_ajedrez(r: Dict[str, int]) -> float:
        tot = sum(r.values())
        if not tot:
            return 0.0
        pts = r.get("VICTORIA", 0) + 0.5 * r.get("TABLAS", 0)
        return round(100.0 * pts / tot, 2)

    ajedrez = {
        "techo_1ply": {
            "resultados": at["resultados"],
            "puntos_pct": _puntos_ajedrez(at["resultados"]),
            "jugadas_medias": at["jugadas_medias"],
        },
        "ida_main": {
            "resultados": ia["resultados"],
            "puntos_pct": _puntos_ajedrez(ia["resultados"]),
            "jugadas_medias": ia["jugadas_medias"],
            "cortados": ia["cortados"],
        },
    }

    # 3. MiniGrid
    mt = _cargar(carpeta / "minigrid_techo.json")
    ida_mg: Dict[str, List[Dict[str, Any]]] = collections.defaultdict(list)
    ida_mg_cortados = 0
    for sem in (31, 32):
        d = _cargar(carpeta / f"ida_minigrid_{sem}.json.gz")
        for ent in d["entornos"]:
            ida_mg_cortados += int(ent.get("latidos_cortados", 0))
            ida_mg[ent["entorno"]].extend(ent["por_episodio"])
    minigrid: Dict[str, Any] = {"cortados_ida": ida_mg_cortados}
    for tarea in ("MiniGrid-BlockedUnlockPickup-v0", "MiniGrid-UnlockPickup-v0", "MiniGrid-ObstructedMaze-1Dl-v0"):
        eps_i = ida_mg[tarea]
        ok_i = sum(1 for e in eps_i if e["exito"])
        pasos_i = [int(e["pasos"]) for e in eps_i]
        minigrid[tarea] = {
            "techo": {
                "exitos": mt[tarea]["exitos"],
                "episodios": mt[tarea]["episodios"],
                "tasa_pct": mt[tarea]["tasa_exito_pct"],
                "pasos_medios": mt[tarea]["pasos_medios"],
            },
            "ida_main": {
                "exitos": ok_i,
                "episodios": len(eps_i),
                "tasa_pct": round(100.0 * ok_i / len(eps_i), 2) if eps_i else 0.0,
                "pasos_medios": round(statistics.mean(pasos_i), 1) if pasos_i else 0.0,
            },
        }

    # 4. Sintéticos
    sint = _cargar(carpeta / "sinteticos_f1.json")

    # 5. FourRooms 65-66
    fr_dir = carpeta / "fourrooms"
    fourrooms: Dict[str, Any] = {}
    for cond, etiqueta in (("cm", "con_manual"), ("sm", "sin_manual")):
        a_ok: List[bool] = []
        b_ok: List[bool] = []
        cort_a = 0
        cort_b = 0
        for sem in (65, 66):
            da = _cargar(fr_dir / f"buscar_{cond}_{sem}.json.gz")["entornos"][0]
            db = _cargar(fr_dir / f"main_{cond}_{sem}.json.gz")["entornos"][0]
            cort_a += int(da.get("latidos_cortados", 0))
            cort_b += int(db.get("latidos_cortados", 0))
            a_ok.extend(bool(e["exito"]) for e in da["por_episodio"])
            b_ok.extend(bool(e["exito"]) for e in db["por_episodio"])
        fourrooms[etiqueta] = {
            **_ic95_diff_pareada(a_ok, b_ok),
            "cortados_rama": cort_a,
            "cortados_main": cort_b,
        }

    return {
        "crafter": crafter,
        "ajedrez": ajedrez,
        "minigrid": minigrid,
        "sinteticos": sint,
        "fourrooms_65_66": fourrooms,
    }


def main(argv: List[str] | None = None) -> int:
    carpeta = pathlib.Path(argv[0]) if argv else pathlib.Path("C:/Users/aline/Documents/diego/IdA/tmp/medicion_e46")
    salida = pathlib.Path(__file__).resolve().parent / "resultados_e46.json"
    res = resumir_todo(carpeta)
    salida.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
