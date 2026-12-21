"""Análisis de solo lectura de datos guardados para la parte A.0 (diseño de exploración, fase 3).

No ejecuta ninguna vida de IdA ni tests: solo lee ficheros ya guardados en el repositorio y en las
ramas ``origin/conducta/buscar`` y ``origin/diseno/fase3-paso2``.
"""

from __future__ import annotations

import gzip
import json
import statistics
import subprocess
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional


RAIZ = Path(__file__).resolve().parents[3]


def _mediana(xs: List[float]) -> Optional[float]:
    return round(float(statistics.median(xs)), 2) if xs else None


def _media(xs: List[float]) -> Optional[float]:
    return round(float(statistics.mean(xs)), 2) if xs else None


def _git_bytes(spec: str) -> bytes:
    return subprocess.check_output(["git", "show", spec], cwd=RAIZ)


def _analizar_minigrid_episodios(episodios: List[Dict[str, Any]]) -> Dict[str, Any]:
    total = len(episodios)
    exitos = [e for e in episodios if e.get("exito")]
    fallos = [e for e in episodios if not e.get("exito")]
    fallos_sin_llave = [e for e in fallos if e.get("primera_llave") is None]
    fallos_con_llave = [e for e in fallos if e.get("primera_llave") is not None]

    def _bloque(lista: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not lista:
            return {"n": 0}
        pasos = [float(e.get("pasos", 0)) for e in lista]
        vis = [float(e.get("casillas_visitadas", 0)) for e in lista]
        ult60 = [float(e.get("casillas_ultimas_60", 0)) for e in lista]
        rep = [float(e.get("pasos", 0)) / max(1.0, float(e.get("casillas_visitadas", 0))) for e in lista]
        latidos = [float(e.get("latidos", 0)) for e in lista]
        con_puerta = sum(1 for e in lista if e.get("puerta_abierta") is not None)
        paso_puerta = [float(e["puerta_abierta"]) for e in lista if e.get("puerta_abierta") is not None]
        acciones: Counter[str] = Counter()
        for e in lista:
            for k, v in (e.get("acciones") or {}).items():
                acciones[k] += int(v)
        tot_acc = sum(acciones.values()) or 1
        top_acc = {k: {"n": v, "pct": round(100.0 * v / tot_acc, 1)} for k, v in acciones.most_common(8)}
        return {
            "n": len(lista),
            "pasos_mediana": _mediana(pasos),
            "pasos_media": _media(pasos),
            "casillas_visitadas_mediana": _mediana(vis),
            "casillas_visitadas_media": _media(vis),
            "casillas_visitadas_min_max": [int(min(vis)), int(max(vis))],
            "casillas_ultimas_60_mediana": _mediana(ult60),
            "repeticion_pasos_por_casilla_mediana": _mediana(rep),
            "repeticion_pasos_por_casilla_media": _media(rep),
            "latidos_mediana": _mediana(latidos),
            "abren_alguna_puerta": con_puerta,
            "pct_abren_puerta": round(100.0 * con_puerta / len(lista), 1),
            "paso_primera_puerta_mediana": _mediana(paso_puerta),
            "acciones_top": top_acc,
        }

    return {
        "episodios": total,
        "exitos": len(exitos),
        "tasa_exito_pct": round(100.0 * len(exitos) / max(1, total), 2),
        "fallos": len(fallos),
        "fallos_antes_llave": len(fallos_sin_llave),
        "fallos_tras_llave": len(fallos_con_llave),
        "todos": _bloque(episodios),
        "en_exitos": _bloque(exitos),
        "en_fallos_antes_llave": _bloque(fallos_sin_llave),
        "en_fallos_tras_llave": _bloque(fallos_con_llave),
    }


def analizar_keycorridor() -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    base = RAIZ / "datos" / "evaluacion" / "fase2_panel" / "datos"
    for tarea in ("s3r2", "s3r3"):
        eps: List[Dict[str, Any]] = []
        ficheros: List[str] = []
        for sem in (31, 32):
            p = base / f"{tarea}_main_{sem}.json.gz"
            if p.exists():
                ficheros.append(str(p.relative_to(RAIZ)))
                with gzip.open(p, "rt", encoding="utf-8") as f:
                    d = json.load(f)
                eps.extend(d["entornos"][0]["por_episodio"])
        out[f"fase2_panel_{tarea}_main"] = {"ficheros": ficheros, **_analizar_minigrid_episodios(eps)}

    # También cierre de fase 2 si existe KeyCorridor allí
    cierre_mg = RAIZ / "datos" / "evaluacion" / "fase2_cierre" / "datos" / "minigrid" / "rama"
    if cierre_mg.exists():
        por_entorno: Dict[str, List[Dict[str, Any]]] = {}
        for p in sorted(cierre_mg.glob("*.json.gz")):
            with gzip.open(p, "rt", encoding="utf-8") as f:
                d = json.load(f)
            for ent in d.get("entornos", []):
                nom = str(ent.get("entorno", ""))
                if "KeyCorridor" in nom:
                    por_entorno.setdefault(nom, []).extend(ent.get("por_episodio", []))
        for nom, eps in por_entorno.items():
            out[f"fase2_cierre_{nom}"] = _analizar_minigrid_episodios(eps)
    return out


def _analizar_vidas_pradera_a1(vidas: List[Dict[str, Any]]) -> Dict[str, Any]:
    sin_agua = [v for v in vidas if not v.get("vio_agua")]
    con_agua = [v for v in vidas if v.get("vio_agua")]

    def _bloque(lista: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not lista:
            return {"n": 0}
        pasos = [float(v.get("pasos", 0)) for v in lista]
        cas = [float(v.get("casillas_distintas", 0)) for v in lista]
        disp = [float(v.get("desplazamiento_max", 0)) for v in lista]
        dist_ini = [float(v.get("dist_agua_inicial", 0)) for v in lista]
        rep = [float(v.get("pasos", 0)) / max(1.0, float(v.get("casillas_distintas", 0))) for v in lista]
        acc: Counter[str] = Counter()
        gan: Counter[str] = Counter()
        causas: Counter[str] = Counter()
        for v in lista:
            causas[str(v.get("causa_muerte"))] += 1
            for k, val in (v.get("acciones_total") or {}).items():
                acc[k] += int(val)
            for k, val in (v.get("ganadoras") or {}).items():
                gan[k] += int(val)
        tot_a = sum(acc.values()) or 1
        tot_g = sum(gan.values()) or 1
        return {
            "n": len(lista),
            "pasos_mediana": _mediana(pasos),
            "casillas_distintas_mediana": _mediana(cas),
            "casillas_distintas_media": _media(cas),
            "desplazamiento_max_mediana": _mediana(disp),
            "dist_agua_inicial_mediana": _mediana(dist_ini),
            "repeticion_pasos_por_casilla_mediana": _mediana(rep),
            "causas_muerte": dict(causas.most_common()),
            "acciones_pct": {k: round(100.0 * val / tot_a, 1) for k, val in acc.most_common()},
            "ganadoras_pct": {k: round(100.0 * val / tot_g, 1) for k, val in gan.most_common(8)},
        }

    return {
        "total_vidas": len(vidas),
        "nunca_ven_agua": len(sin_agua),
        "pct_nunca_ven_agua": round(100.0 * len(sin_agua) / max(1, len(vidas)), 1),
        "en_nunca_ven_agua": _bloque(sin_agua),
        "en_ven_agua": _bloque(con_agua),
    }


def analizar_pradera() -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for nombre in ("ida_sin", "ida_con", "buscador"):
        spec = f"origin/conducta/buscar:datos/evaluacion/fase3_paso1/a1/{nombre}.json"
        d = json.loads(_git_bytes(spec))
        out[f"encargo44_a1_{nombre}"] = _analizar_vidas_pradera_a1(d["vidas"])

    # También cierre fase 2 pradera (pradera_600*.json.gz) si tiene campos de trayectoria
    cierre_pr = RAIZ / "datos" / "evaluacion" / "fase2_cierre" / "datos" / "pradera" / "rama"
    if cierre_pr.exists():
        vidas_cierre: List[Dict[str, Any]] = []
        for p in sorted(cierre_pr.glob("pradera_600*.json.gz")):
            with gzip.open(p, "rt", encoding="utf-8") as f:
                d = json.load(f)
            vidas_cierre.extend(d.get("vidas", []))
        if vidas_cierre:
            sin_trago = [v for v in vidas_cierre if int(v.get("tragos_bebidos", 0)) == 0]
            con_trago = [v for v in vidas_cierre if int(v.get("tragos_bebidos", 0)) > 0]
            out["fase2_cierre_pradera_rama"] = {
                "total_vidas": len(vidas_cierre),
                "sin_trago": len(sin_trago),
                "pct_sin_trago": round(100.0 * len(sin_trago) / len(vidas_cierre), 1),
                "pasos_mediana_sin_trago": _mediana([float(v.get("pasos", 0)) for v in sin_trago]),
                "pasos_mediana_con_trago": _mediana([float(v.get("pasos", 0)) for v in con_trago]),
            }
    return out


def analizar_fourrooms() -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for cond in ("cm", "sm"):
        datos_ver: Dict[str, List[Dict[str, Any]]] = {"main": [], "buscar": []}
        for ver in ("main", "buscar"):
            for sem in (65, 66):
                spec = f"origin/diseno/fase3-paso2:datos/evaluacion/fase3_paso2/resultados/fourrooms/{ver}_{cond}_{sem}.json.gz"
                d = json.loads(gzip.decompress(_git_bytes(spec)).decode("utf-8"))
                datos_ver[ver].extend(d["entornos"][0]["por_episodio"])

        # Emparejamiento episodio a episodio
        ganados_por_buscar: List[Dict[str, Any]] = []
        perdidos_por_buscar: List[Dict[str, Any]] = []
        ambos_fallo_main: List[Dict[str, Any]] = []
        ambos_fallo_buscar: List[Dict[str, Any]] = []
        for em, eb in zip(datos_ver["main"], datos_ver["buscar"], strict=True):
            if not em["exito"] and eb["exito"]:
                ganados_por_buscar.append({"main": em, "buscar": eb})
            elif em["exito"] and not eb["exito"]:
                perdidos_por_buscar.append({"main": em, "buscar": eb})
            elif not em["exito"] and not eb["exito"]:
                ambos_fallo_main.append(em)
                ambos_fallo_buscar.append(eb)

        out[cond] = {
            "main": _analizar_minigrid_episodios(datos_ver["main"]),
            "buscar": _analizar_minigrid_episodios(datos_ver["buscar"]),
            "pareado": {
                "n_pares": len(datos_ver["main"]),
                "ganados_por_buscar": len(ganados_por_buscar),
                "perdidos_por_buscar": len(perdidos_por_buscar),
                "diferencia_pp": round(100.0 * (len(ganados_por_buscar) - len(perdidos_por_buscar)) / max(1, len(datos_ver["main"])), 2),
                "en_ganados_casillas_main_mediana": _mediana([float(x["main"]["casillas_visitadas"]) for x in ganados_por_buscar]),
                "en_ganados_casillas_buscar_mediana": _mediana([float(x["buscar"]["casillas_visitadas"]) for x in ganados_por_buscar]),
                "en_ganados_pasos_buscar_mediana": _mediana([float(x["buscar"]["pasos"]) for x in ganados_por_buscar]),
                "en_ambos_fallo_casillas_main_mediana": _mediana([float(x["casillas_visitadas"]) for x in ambos_fallo_main]),
                "en_ambos_fallo_casillas_buscar_mediana": _mediana([float(x["casillas_visitadas"]) for x in ambos_fallo_buscar]),
            },
        }
    return out


def main() -> None:
    resultado = {
        "keycorridor": analizar_keycorridor(),
        "pradera": analizar_pradera(),
        "fourrooms": analizar_fourrooms(),
    }
    destino = Path(__file__).resolve().parent / "resultados_a0.json"
    destino.write_text(json.dumps(resultado, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Guardado en {destino}")
    print(json.dumps(resultado, indent=2, ensure_ascii=False)[:4500])


if __name__ == "__main__":
    main()
