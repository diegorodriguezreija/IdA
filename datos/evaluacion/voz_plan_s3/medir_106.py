"""Encargo 106, puertas B a F: la voz del plan de S3 (D29). Usa el medidor del 103 (``proactiva_s3/medir_103.py``) para vivir las
vidas; aquí solo cambian los grupos, las semillas y los resúmenes. Plazo lógico 40.

    python medir_106.py --puerta C --salida CARPETA_TEMPORAL [--procesos 3]
    python medir_106.py --puerta C --resumir CARPETA

Grupos: «regla», la Proactiva con la regla; «sin_regla», lo mismo con la regla neutralizada desde aquí (``_solo_prueba`` siempre
False); «sin_proactiva», ``proactiva_s3`` apagado. «literal», solo en los ensayos: S1 no calla al plan siempre que no crea
nutritiva la clase de su propuesta, lleve o no la marca. Cada linaje se guarda al acabar: si se corta, se reanuda donde estaba.
Un latido cortado para la medición. MiniHack solo corre en Linux (WSL). Puertas y predicciones: PREDICCIONES.md."""

import argparse
import collections
import copy
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from typing import Any, Dict, List, Optional, Tuple

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "proactiva_s3"))
import medir_103 as m  # noqa: E402

RAIZ = m.RAIZ
REGLA = ("sin_regla", "regla")
PUERTAS: Dict[str, Dict[str, Any]] = {     # «cuentan»: la primera y la última vida que cuentan
    "B": {"mundo": "dos_cajas", "semilla": 7151, "linajes": 40, "grupos": REGLA},
    "C": {"mundo": "pradera", "semilla": 7152, "linajes": 24, "vidas": 10, "cuentan": (6, 10), "grupos": REGLA},
    "D1": {"mundo": "crafter", "semilla": 7153, "linajes": 24, "vidas": 12, "cuentan": (1, 12), "grupos": ("sin_proactiva", "regla")},
    "D2": {"mundo": "crafter", "semilla": 7154, "linajes": 24, "vidas": 12, "cuentan": (1, 12), "grupos": ("sin_proactiva", "regla")},
    "E": {"mundo": m.ROOM_MONSTER, "semilla": 7155, "linajes": 24, "vidas": 40, "cuentan": (1, 40), "grupos": REGLA},
    # F: latidos de vidas sin la regla, con la semilla de desarrollo: comprueba el código, no estima nada
    "F_pradera": {"mundo": "pradera", "semilla": 31, "linajes": 6, "vidas": 3, "cuentan": (1, 3), "grupos": ("sin_regla",)},
    "F_crafter": {"mundo": "crafter", "semilla": 31, "linajes": 6, "vidas": 3, "cuentan": (1, 3), "grupos": ("sin_regla",)},
    "F_monster": {"mundo": m.ROOM_MONSTER, "semilla": 31, "linajes": 6, "vidas": 20, "cuentan": (1, 20), "grupos": ("sin_regla",)},
    "F_cajas": {"mundo": "dos_cajas", "semilla": 31, "linajes": 20, "grupos": ("sin_regla",)},
}
MENOS = {"B": {"linajes": 12, "grupos": (*REGLA, "literal")}, "C": {"linajes": 4, "vidas": 2, "cuentan": (1, 2), "grupos": (*REGLA, "literal")},
         "D1": {"linajes": 4, "vidas": 2, "cuentan": (1, 2)}, "E": {"linajes": 8, "vidas": 20, "cuentan": (1, 20)}}
PUERTAS.update({f"ensayo_{k}": {**PUERTAS[k], "semilla": 31, **v} for k, v in MENOS.items()})     # de desarrollo
m.PUERTAS.update(PUERTAS)     # para que el medidor del 103 viva estas vidas

# De este proceso: lo que se cuenta en la vida en curso
_CUENTA: collections.Counter = collections.Counter()
_ORIGINAL: Dict[str, Any] = {}


def _literal(ctx: Any, c: Any) -> bool:
    from ida.s3.actuar.hipotesis import SEGURIDAD, Hipotesis, _estrategia
    if c.sistema != "S1":
        return bool(_ORIGINAL["solo_prueba"](ctx, c))
    return bool(_estrategia(c)) and c.carga["origen"].get("impulso") != SEGURIDAD and not Hipotesis._cree_que_alimenta(ctx, c)


def _clase(c: Any, urgentes: Any) -> str:
    """Qué es lo que ha ganado hoy. Las cuatro primeras son urgencias; la marca no las quita de la lista."""
    from ida.s3.actuar.hipotesis import NO_SABEN, SEGURIDAD, _estrategia
    from ida.nucleo.vocabulario import Verbo
    origen = c.carga.get("origen") or {}
    impulso, nombre, sistema = origen.get("impulso", ""), _estrategia(c), c.carga["sistema"]     # la decisión dice de quién es
    if impulso == SEGURIDAD or not nombre:
        return "urgencia: seguridad, reflejo o Core"
    if c.carga["verbo"] == Verbo.DORMIR or impulso == "cansancio":
        return "urgencia: sueño"
    if sistema == "S1" and not origen.get("prueba") and nombre not in NO_SABEN:
        return "urgencia: S1 hacia lo que cree que sacia"
    if sistema != "S1" and impulso in urgentes and nombre not in NO_SABEN:
        return "urgencia: S2 o S3 con déficit de 0,35 o más"
    return "otra: una prueba marcada" if origen.get("prueba") else "otra"


def _preparar(grupo: str) -> None:
    """Pone o quita la regla en este proceso y mira cada decisión de ``Hipotesis``."""
    m._preparar()
    from ida.s3.actuar.hipotesis import NO_SABEN, Hipotesis, _estrategia
    H: Any = Hipotesis
    if not _ORIGINAL:
        _ORIGINAL.update(solo_prueba=H._solo_prueba, decide=H._decide, vida=m.vida)

    regla = {"sin_regla": lambda _ctx, _c: False, "literal": _literal}.get(grupo, _ORIGINAL["solo_prueba"])
    H._solo_prueba = staticmethod(regla)
    pendiente: Dict[str, Any] = {}

    def _con(hip: Any, ctx: Any, cands: List[Any], mejor: float, f: Any) -> bool:
        otra = copy.copy(hip)            # el estado de la cadena son números sueltos
        H._solo_prueba = staticmethod(f)
        try:
            return bool(_ORIGINAL["decide"](otra, ctx, cands, mejor))
        finally:
            H._solo_prueba = staticmethod(regla)

    def decide(self: Any, ctx: Any, cands: List[Any], mejor: float) -> bool:
        cadena = self.activa_desde is not None
        if grupo == "sin_regla":
            con = {n: _con(self, ctx, cands, mejor, f) for n, f in (("regla", _ORIGINAL["solo_prueba"]), ("literal", _literal))}
        r = bool(_ORIGINAL["decide"](self, ctx, cands, mejor))
        if grupo == "sin_regla" and not r:
            pendiente.update(con=con, urgentes=self._urgentes(ctx), ctx=ctx)
        if r and not cadena and not self._metas_pendientes(ctx) and any(_estrategia(c) not in NO_SABEN for c in cands):
            _CUENTA["habla"] += 1        # sin la regla habría callado
        return r

    def vida(*a: Any) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        _CUENTA.clear()
        fila, legado = _ORIGINAL["vida"](*a)
        f = {k[2:]: n for k, n in sorted(_CUENTA.items()) if k.startswith("F:")}
        return {**fila, "habla": _CUENTA["habla"], **({"F": f} if grupo == "sin_regla" else {})}, legado

    H._decide = decide
    m.vida = vida
    if grupo == "sin_regla":             # F: quién ganó en el Tribunal, y si con la regla habría decidido S3
        from ida.core.actuar.tribunal import Tribunal
        if "tribunal" not in _ORIGINAL:
            _ORIGINAL["tribunal"] = Tribunal.reactiva

        def reactiva(self: Any, ctx: Any) -> None:
            _ORIGINAL["tribunal"](self, ctx)
            if not pendiente:
                return
            con, urgentes = pendiente["con"], pendiente["urgentes"]
            pendiente.clear()
            d = ctx.extra["decision"]
            clase = _clase(d, urgentes) if (d.carga.get("origen") or ctx.onda.acc("Accion")) else "otra"
            _CUENTA[f"F:{clase}|latidos"] += 1
            for n, r in con.items():
                _CUENTA[f"F:{clase}|cambia con {n}"] += r

        Tribunal.reactiva = reactiva  # type: ignore[method-assign]
    elif "tribunal" in _ORIGINAL:
        from ida.core.actuar.tribunal import Tribunal
        Tribunal.reactiva = _ORIGINAL["tribunal"]  # type: ignore[method-assign]


def linaje(arg: Tuple[str, str, int]) -> Dict[str, Any]:
    puerta, grupo, i = arg
    _preparar(grupo)
    r = m.linaje((puerta, "sin" if grupo == "sin_proactiva" else "con", i))
    return {**r, "grupo": grupo}


def medir(puerta: str, salida: str, procesos: int) -> None:
    cfg = PUERTAS[puerta]
    os.makedirs(salida, exist_ok=True)
    git = ["git", "-c", "safe.directory=*"] if os.name == "nt" else ["git.exe"]     # worktree de Windows visto desde WSL
    commit, sucio = (subprocess.run([*git, *a], cwd=RAIZ, capture_output=True, text=True, check=True).stdout.strip()
                     for a in (["rev-parse", "HEAD"], ["status", "--porcelain", "--", "ida", "herramientas", "datos/evaluacion/voz_plan_s3/medir_106.py"]))
    if sucio and not puerta.startswith("ensayo"):
        sys.exit("PARA: el código tiene cambios sin confirmar")
    faltan = [(puerta, g, i) for i in range(1, cfg["linajes"] + 1) for g in cfg["grupos"]
              if not os.path.exists(os.path.join(salida, f"{puerta}_{g}_{i:02d}.json"))]
    t = time.time()
    with ProcessPoolExecutor(max_workers=procesos) as pool:
        for k, f in enumerate(as_completed([pool.submit(linaje, a) for a in faltan]), 1):
            r = {**f.result(), "commit": commit}
            with open(os.path.join(salida, f"{puerta}_{r['grupo']}_{r['linaje']:02d}.json"), "w", encoding="utf-8") as fh:
                json.dump(r, fh, ensure_ascii=False)
            print(f"{puerta} {k}/{len(faltan)} {r['grupo']} linaje {r['linaje']} ({time.time() - t:.0f} s)", flush=True)


def _leer(puerta: str, carpeta: str) -> Dict[str, List[Dict[str, Any]]]:
    r: Dict[str, List[Dict[str, Any]]] = {}
    for g in PUERTAS[puerta]["grupos"]:
        r[g] = []
        for i in range(1, PUERTAS[puerta]["linajes"] + 1):
            with open(os.path.join(carpeta, f"{puerta}_{g}_{i:02d}.json"), encoding="utf-8") as f:
                r[g].append(json.load(f))
    return r


def _pareada(a: Any, b: Any, decimales: int = 1) -> Dict[str, Any]:
    """Media por linaje de «b − a», con el IC del 95 % por remuestreo de linajes."""
    import numpy as np
    dif = np.array(b, dtype=float) - np.array(a, dtype=float)
    medias = dif[m._muestras(len(dif))].mean(1)
    return {"antes": round(float(np.mean(a)), decimales), "despues": round(float(np.mean(b)), decimales),
            "dif": round(float(dif.mean()), decimales), "ic95": [round(float(q), decimales) for q in np.percentile(medias, [2.5, 97.5])],
            "linajes_que_suben": int((dif > 0).sum()), "linajes_que_bajan": int((dif < 0).sum())}


def _latidos_f(filas: List[Dict[str, Any]]) -> Dict[str, Dict[str, int]]:
    t: collections.Counter = collections.Counter()
    for v in filas:
        t.update(v.get("F", {}))
    res: Dict[str, Dict[str, int]] = {}
    for k, n in sorted(t.items()):
        clase, que = k.split("|")
        res.setdefault(clase, {})[que] = n
    return res


def resumir(puerta: str, carpeta: str) -> Dict[str, Any]:
    import numpy as np
    base, cfg = puerta.replace("ensayo_", ""), PUERTAS[puerta]
    r = _leer(puerta, carpeta)
    gs = cfg["grupos"]
    todas = {g: [v for x in r[g] for v in x["vidas"]] for g in gs}
    res: Dict[str, Any] = {"puerta": puerta, **cfg, "commits": sorted({x["commit"] for g in gs for x in r[g]}),
                           "latidos_cortados": sum(v["cortados"] for g in gs for v in todas[g]),
                           "consumo": {g: {**m.consumo(todas[g]), "habla_por_vida": round(sum(v["habla"] for v in todas[g]) / len(todas[g]), 2)} for g in gs}}
    if "sin_regla" in gs:
        res["F"] = _latidos_f(todas["sin_regla"])
        res["F_cambian_urgencias"] = sum(d["cambia con regla"] for k, d in res["F"].items() if k.startswith("urgencia"))
    if base[0] == "F":
        res["pasa"] = res["F_cambian_urgencias"] == 0
        return res
    a, b = gs[:2]
    if base == "B":
        def bien(g: str, cual: str) -> List[float]:
            return [100.0 * sum(bool(v["acierto"]) for v in x["vidas"] if v["examen"] == cual) / 2 for x in r[g]]
        for g in gs:
            for cual in ("normal", "intercambiado"):
                filas = [v for v in todas[g] if v["examen"] == cual]
                y = np.array(bien(g, cual))
                res[f"{cual}_{g}"] = {"aciertan": sum(bool(v["acierto"]) for v in filas), "abren": sum(v["primera"] is not None for v in filas),
                                      "examenes": len(filas), "%": round(float(y.mean()), 1), "ic95": m._ic(y[m._muestras(len(y))].mean(1)),
                                      "saciados": sum(v["saciado"] for v in filas),
                                      **{n: [sum(bool(v["acierto"]) for v in filas if v["necesidad"] == n), sum(v["necesidad"] == n for v in filas)]
                                         for n in ("hambre", "sed")}}
        res["principal"] = _pareada(bien(a, "normal"), bien(b, "normal"))
        res["pasa"] = bool(res["principal"]["despues"] >= 90 and res["principal"]["dif"] >= 0)
        return res
    desde, hasta = cfg["cuentan"]
    cuentan = {g: [[v for v in x["vidas"] if desde <= v["vida"] <= hasta] for x in r[g]] for g in gs}

    def media(g: str, f: Any) -> List[float]:
        return [float(np.mean([f(v) for v in vs])) for vs in cuentan[g]]

    if base == "C":
        res["principal"] = _pareada(media(a, lambda v: v["pasos"]), media(b, lambda v: v["pasos"]))
        res["pasa"] = bool(res["principal"]["dif"] >= -100)
        for k, f in (("muertes_por_lobo", lambda v: v["causa"] == "lobo"), ("mordiscos", lambda v: v["mordiscos"])):
            res[f"{k}_por_vida"] = _pareada(media(a, f), media(b, f), 3)
        for g in gs:
            planas = [v for vs in cuentan[g] for v in vs]
            res[f"totales_{g}"] = {"vidas": len(planas), "pasos": sum(v["pasos"] for v in planas), "mordiscos": sum(v["mordiscos"] for v in planas),
                                   "causas": dict(collections.Counter(v["causa"] for v in planas).most_common())}
    elif base == "E":
        res["principal"] = _pareada(media(a, lambda v: 100.0 * v["exito"]), media(b, lambda v: 100.0 * v["exito"]))
        res["pasa"] = bool(res["principal"]["dif"] >= -5)
    else:
        res.update(score(cuentan, a, b))
    return res


def score(cuentan: Dict[str, List[List[Dict[str, Any]]]], a: str, b: str) -> Dict[str, Any]:
    """La Score de las vidas de todos los linajes juntas, y el IC de la diferencia remuestreando linajes."""
    s = {g: m.score([v for vs in cuentan[g] for v in vs]) for g in (a, b)}
    filas = m._muestras(len(cuentan[a]))[:4000]
    bo = {g: [m.score([v for k in fila for v in cuentan[g][k]]) for fila in filas] for g in (a, b)}
    dif = [y - x for x, y in zip(bo[a], bo[b], strict=True)]
    return {"score": {g: round(s[g], 2) for g in s}, "ic95_score": {g: m._ic(bo[g]) for g in s}, "dif": round(s[b] - s[a], 2), "ic95": m._ic(dif),
            "logros": {g: dict(collections.Counter(x for vs in cuentan[g] for v in vs for x in v["logros"]).most_common()) for g in s},
            "pasa": bool(s[b] - s[a] >= -1.0)}


def resumir_d(carpeta: str) -> Dict[str, Any]:
    """La puerta D: las dos semillas juntas, 48 linajes. ``carpeta`` contiene D1 y D2."""
    partes = {p: resumir(p, os.path.join(carpeta, p)) for p in ("D1", "D2")}
    juntos: Dict[str, List[List[Dict[str, Any]]]] = {"sin_proactiva": [], "regla": []}
    for p in partes:
        for g, xs in _leer(p, os.path.join(carpeta, p)).items():
            juntos[g] += [x["vidas"] for x in xs]
    tramos = {f"vidas_{d}_{h}": {k: v for k, v in score({g: [[v for v in vs if d <= v["vida"] <= h] for vs in xs] for g, xs in juntos.items()},
                                                       "sin_proactiva", "regla").items() if k != "logros" and k != "pasa"} for d, h in ((1, 6), (7, 12))}
    return {"puerta": "D", "latidos_cortados": sum(x["latidos_cortados"] for x in partes.values()), **score(juntos, "sin_proactiva", "regla"),
            "como_dato": tramos, "por_semilla": partes}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--puerta", choices=[*sorted(PUERTAS), "D"], required=True)
    ap.add_argument("--salida")
    ap.add_argument("--resumir")
    ap.add_argument("--procesos", type=int, default=3)
    a: Any = ap.parse_args()
    if a.salida:
        medir(a.puerta, a.salida, a.procesos)
    donde: Optional[str] = a.resumir or a.salida
    if donde:
        print(json.dumps(resumir_d(donde) if a.puerta == "D" else resumir(a.puerta, donde), ensure_ascii=False, indent=1))
