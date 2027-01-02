"""Encargo 103, puertas B a G: ``probar_hipotesis`` («sin») contra lo mismo con ``proactiva_s3`` («con», D29). Las cuatro
mejoras de D24, encendidas en los dos grupos. Plazo lógico 40.

    python medir_103.py --puerta C --salida CARPETA_TEMPORAL [--procesos 3]
    python medir_103.py --puerta C --resumir CARPETA
    python medir_103.py --coste                       # latidos por segundo en la pradera, un solo proceso

Los dos grupos usan los mismos sorteos (mapa y azar de cada vida). Entre vidas de un linaje pasan las pistas y la sección
«valor_actos» (pesos y veces) y, en «con», además «efectos». Cada linaje se guarda al acabar: si se corta, se reanuda donde
estaba. Un latido cortado para la medición. MiniHack solo corre en Linux (WSL). Puertas y predicciones: PREDICCIONES.md."""

import argparse
import collections
import copy
import dataclasses
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from typing import Any, Dict, List, Optional, Tuple

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
D24 = ("volver_a_lo_visto", "buscar_siempre", "no_acostarse_con_necesidad", "formas_de_buscar")
PUZLES = ("DosLlaves", "LlaveInutil", "MetaALaVista", "DosPuertas", "PasoTapado")
ROOM_MONSTER, UNLOCK = "MiniHack-Room-Monster-15x15-v0", "MiniGrid-UnlockPickup-v0"
PUERTAS: Dict[str, Dict[str, Any]] = {     # «cuentan»: la primera y la última vida que cuentan
    **{f"B_{k}": {"mundo": f"herramientas.puzles:IdA-Puzle-{k}-v0", "semilla": 7140, "linajes": 16, "vidas": 20, "cuentan": (1, 10)} for k in PUZLES},
    "C": {"mundo": "crafter", "semilla": 7141, "linajes": 24, "vidas": 12, "cuentan": (7, 12)},
    "D": {"mundo": "pradera", "semilla": 7142, "linajes": 24, "vidas": 10, "cuentan": (6, 10)},
    "E": {"mundo": ROOM_MONSTER, "semilla": 7143, "linajes": 24, "vidas": 40, "cuentan": (1, 40)},
    "F": {"mundo": UNLOCK, "semilla": 7140, "linajes": 24, "vidas": 10, "cuentan": (2, 2), "falso_en": 1},
    "F_criado": {"mundo": UNLOCK, "semilla": 7140, "linajes": 24, "vidas": 20, "cuentan": (12, 12), "falso_en": 11},
    "F_final": {"mundo": UNLOCK, "semilla": 7140, "linajes": 24, "vidas": 14, "cuentan": (12, 12), "falso_en": 11, "al_final": True},
    "G": {"mundo": "dos_cajas", "semilla": 7147, "linajes": 40},
}
MENOS = {"C": {"vidas": 2, "cuentan": (1, 2)}, "D": {"vidas": 2, "cuentan": (1, 2)}, "E": {"linajes": 8, "vidas": 20, "cuentan": (1, 20)},
         "F": {"linajes": 24}, "F_criado": {"linajes": 24}, "F_final": {"linajes": 24}, "G": {"linajes": 12}}
PUERTAS.update({f"ensayo_{k}": {**v, "semilla": 31, "linajes": 3, **MENOS.get(k, {})} for k, v in list(PUERTAS.items())})     # de desarrollo
HEREDA = {"sin": ("pistas", "valor_actos", "valor_actos_veces"), "con": ("pistas", "valor_actos", "valor_actos_veces", "efectos")}
# F: «usar la caja sacia», falso, con 200 confirmaciones y las manos vacías
FALSO = ["usar", "caja", [], True, None, 200.0, [["alivia", "hambre", 200.0]], [["hambre", 200.0]]]
ESCUELA = ("E1",) * 8 + ("E2a", "E2b") * 6
CAMBIO = {"caja_roja": "caja_azul", "caja_azul": "caja_roja"}
PLAZO_LOGICO = 40.0
REMUESTREOS = 10000


def grupos(puerta: str) -> Tuple[str, ...]:
    return ("limpio", "falso") if "F" in puerta else ("sin", "con")      # en F, los dos con la Proactiva


def _mundo(nombre: str) -> Any:
    if nombre == "crafter":
        from ida.mundos.crafter import MundoCrafter
        return MundoCrafter(vista="oficial", longitud=10000)
    if nombre == "pradera":
        from ida.mundos.pradera import MundoPradera
        return MundoPradera(manual=True)
    if nombre.startswith("MiniHack"):
        from ida.mundos.minihack import MundoMiniHack
        return MundoMiniHack(entorno=nombre, manual=False, contrato=2)
    from ida.mundos.minigrid import MundoMiniGrid
    return MundoMiniGrid(entorno=nombre, contrato=2)


def _encender(mundo: Any, grupo: str) -> None:
    mundo.perfil = dataclasses.replace(mundo.perfil, **dict.fromkeys(D24, True), probar_hipotesis=True, proactiva_s3=grupo != "sin")


def vida(mundo: Any, semilla_mundo: int, azar: Any, legado: Dict[str, Any], grupo: str, tope: int) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Una vida: lo que se registra y el legado que deja."""
    from ida.core.latido import Organismo
    from ida.nucleo.linaje import Arquetipo
    from ida.nucleo.memoria import Memoria
    from ida.sistemas import crear_sistemas

    mundo.reiniciar(semilla_mundo)
    memoria = Memoria(mundo.perfil.memoria)
    if mundo.nombre in ("crafter", "pradera"):
        memoria.aplicar_manual(mundo.manual())
    if legado:
        memoria.heredar(copy.deepcopy(legado))
    org = Organismo(mundo, crear_sistemas(mundo.perfil), Arquetipo(), memoria, azar)
    org.ops_por_ms = PLAZO_LOGICO
    n: collections.Counter[str] = collections.Counter(dict.fromkeys(("latidos", "s3_decide", "planes", "experimentos", "sigue_el_plan"), 0))
    potencia = [0.0, 0.0]

    def contar(_o: Any, onda: Any) -> None:
        accion, plan = onda.reactiva.ef.get("Accion", {}).get("Accion"), onda.ef("Plan").get("plan")
        decide = accion is not None and accion.carga.get("motivo") == "hipotesis"
        n["latidos"] += 1
        n["s3_decide"] += decide
        potencia[0] += onda.potencia_consumida
        potencia[1] += onda.amplitud_consumida
        if plan is not None:
            n["planes" if plan.carga["necesidad"] else "experimentos"] += 1
            n["sigue_el_plan"] += decide and (accion.carga.get("origen") or {}).get("acto") == plan.carga["acto"]

    t = time.perf_counter()
    org.vivir(tope, contar)
    segundos = time.perf_counter() - t
    if org.contadores["guillotinas"]:
        raise RuntimeError(f"PARA: latidos cortados en {mundo.nombre} {grupo}")
    fila = {"cortados": 0, **n, "segundos": round(segundos, 3), "potencia": round(potencia[0], 2), "amplitud": round(potencia[1], 1),
            "contextos": memoria.seccion("efectos").contextos() if memoria.tiene_seccion("efectos") else 0}   # type: ignore[attr-defined]
    guarda = HEREDA["sin" if grupo == "sin" else "con"]
    return fila, {k: v for k, v in json.loads(json.dumps(memoria.legado(org.ciclo))).items() if k in guarda}


def _preparar() -> None:
    sys.path.insert(0, RAIZ)
    import ida
    if os.path.realpath(os.path.dirname(os.path.dirname(os.path.abspath(ida.__file__)))) != os.path.realpath(RAIZ):
        raise RuntimeError(f"PARA: ida se importa de {ida.__file__}, no de {RAIZ}")


def linaje_cajas(puerta: str, grupo: str, i: int) -> Dict[str, Any]:
    """G: la escuela y, con ese mismo legado, dos exámenes por separado, uno con hambre y otro con sed. En «con», además los
    mismos dos exámenes con los efectos de las dos cajas intercambiados."""
    from herramientas.dos_cajas import MundoDosCajas
    from ida.nucleo.azar import Azar
    base, legado, vidas = Azar(PUERTAS[puerta]["semilla"]).derivar(i), {}, []
    for g, tipo in enumerate(ESCUELA, 1):
        mundo: Any = MundoDosCajas(tipo, i - 1)
        _encender(mundo, grupo)
        azar = base.derivar(g)
        fila, legado = vida(mundo, azar.semilla % (2**31 - 1), azar, legado, grupo, 20 * mundo.max_pasos)
        vidas.append({"vida": g, "examen": None, **mundo.diagnostico(), **fila})
    par = 2 * (base.derivar(len(ESCUELA) + 1).semilla % 2**30)        # dos semillas seguidas: una con hambre y otra con sed
    for examen in ("normal", "intercambiado") if grupo == "con" else ("normal",):
        suyo = copy.deepcopy(legado)
        if examen == "intercambiado":
            for f in suyo.get("efectos", []):
                f[1] = CAMBIO.get(f[1], f[1])
        for k in (0, 1):
            mundo = MundoDosCajas("EXAMEN", i - 1)
            _encender(mundo, grupo)
            fila, _ = vida(mundo, par + k, base.derivar(len(ESCUELA) + 1 + k), suyo, grupo, 20 * mundo.max_pasos)
            vidas.append({"vida": len(ESCUELA) + 1 + k, "examen": examen, **mundo.diagnostico(), **fila})
    return {"puerta": puerta, "grupo": grupo, "linaje": i, "vidas": vidas}


def linaje(arg: Tuple[str, str, int]) -> Dict[str, Any]:
    puerta, grupo, i = arg
    _preparar()
    from ida.nucleo.azar import Azar

    cfg = PUERTAS[puerta]
    if cfg["mundo"] == "dos_cajas":
        return linaje_cajas(puerta, grupo, i)
    nombre = cfg["mundo"]
    mundo = _mundo(nombre)
    _encender(mundo, grupo)
    legado: Dict[str, Any] = {}
    vidas: List[Dict[str, Any]] = []
    for g in range(1, cfg["vidas"] + 1):
        azar = Azar(cfg["semilla"]).derivar(i).derivar(g)
        semilla = azar.semilla % (2**31 - 1)
        if grupo == "falso" and g == cfg["falso_en"]:
            # Sustituye a lo que supiera de ese acto en ese contexto. Va el primero, para que gane los empates con el efecto
            # verdadero; en F_final va el último y los pierde
            demas = [f for f in legado.get("efectos", []) if f[:5] != FALSO[:5]]
            falso = [copy.deepcopy(FALSO)]
            legado["efectos"] = demas + falso if cfg.get("al_final") else falso + demas
        mundo.reiniciar(semilla)
        tarea = nombre not in ("crafter", "pradera")
        tope = 20 * int(mundo.diagnostico().get("max_pasos") or 3000) if tarea else 60000 if nombre == "pradera" else 10000
        fila, legado = vida(mundo, semilla, azar, legado, grupo, tope)
        fin = mundo.diagnostico() if nombre != "crafter" else {}
        vidas.append({
            "vida": g, **fila, "pasos": int(fin.get("pasos", 0)) if tarea else int(mundo.t),
            "exito": bool(fin.get("exito")) and bool(mundo.terminado()),
            "logros": sorted(mundo.logros()) if nombre == "crafter" else [],
            "causa": str(fin.get("causa_muerte")) if nombre == "pradera" else str(fin.get("causa_fin") or ""),
            "mordiscos": int(fin.get("mordiscos_recibidos", 0)),
        })
    return {"puerta": puerta, "grupo": grupo, "linaje": i, "vidas": vidas}


def medir(puerta: str, salida: str, procesos: int) -> None:
    cfg = PUERTAS[puerta]
    os.makedirs(salida, exist_ok=True)
    git = ["git", "-c", "safe.directory=*"]
    if os.path.isfile(os.path.join(RAIZ, ".git")) and os.name != "nt":     # worktree de Windows visto desde WSL
        git = ["git.exe"]
    commit, sucio = (subprocess.run([*git, *a], cwd=RAIZ, capture_output=True, text=True, check=True).stdout.strip()
                     for a in (["rev-parse", "HEAD"], ["status", "--porcelain", "--", "ida", "herramientas"]))
    if sucio and not puerta.startswith("ensayo"):
        sys.exit("PARA: ida/ o herramientas/ tienen cambios sin confirmar")
    faltan = [(puerta, g, i) for i in range(1, cfg["linajes"] + 1) for g in grupos(puerta)
              if not os.path.exists(os.path.join(salida, f"{puerta}_{g}_{i:02d}.json"))]
    t = time.time()
    with ProcessPoolExecutor(max_workers=procesos) as pool:
        for k, f in enumerate(as_completed([pool.submit(linaje, a) for a in faltan]), 1):
            r = {**f.result(), "commit": commit}
            with open(os.path.join(salida, f"{puerta}_{r['grupo']}_{r['linaje']:02d}.json"), "w", encoding="utf-8") as fh:
                json.dump(r, fh, ensure_ascii=False)
            print(f"{puerta} {k}/{len(faltan)} {r['grupo']} linaje {r['linaje']} ({time.time() - t:.0f} s)", flush=True)


def score(vidas: List[Dict[str, Any]]) -> float:
    """La Score de Crafter (Hafner, 2021): media geométrica de los porcentajes de éxito de los 22 logros, en %."""
    import numpy as np
    n = collections.Counter(x for v in vidas for x in v["logros"])
    tasas = [100.0 * k / len(vidas) for k in n.values()] + [0.0] * (22 - len(n))
    return float(np.exp(np.mean(np.log1p(tasas))) - 1.0)


def _ic(x: Any) -> List[float]:
    import numpy as np
    return [round(float(q), 2) for q in np.percentile(x, [2.5, 97.5])]


def _muestras(n: int) -> Any:
    import numpy as np
    return np.random.default_rng(0).integers(0, n, (REMUESTREOS, n))    # por linaje


def consumo(vidas: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Velocidad, atención y cuánto interviene S3, por latido y por vida."""
    lat, total = sum(v["latidos"] for v in vidas), len(vidas)
    return {"latidos_s": round(lat / sum(v["segundos"] for v in vidas), 1), "potencia_latido": round(sum(v["potencia"] for v in vidas) / lat, 3),
            "amplitud_latido": round(sum(v["amplitud"] for v in vidas) / lat, 2),
            **{f"{k}_por_vida": round(sum(v[k] for v in vidas) / total, 1) for k in ("latidos", "s3_decide", "planes", "experimentos", "sigue_el_plan")},
            "s3_decide_%": round(100 * sum(v["s3_decide"] for v in vidas) / lat, 2),
            "contextos_por_vida": [round(sum(v["contextos"] for v in vidas if v["vida"] == g) / max(1, sum(v["vida"] == g for v in vidas)), 1)
                                   for g in sorted({v["vida"] for v in vidas})]}


def _leer(puerta: str, carpeta: str) -> Dict[str, List[Dict[str, Any]]]:
    r: Dict[str, List[Dict[str, Any]]] = {}
    for g in grupos(puerta):
        r[g] = []
        for i in range(1, PUERTAS[puerta]["linajes"] + 1):
            with open(os.path.join(carpeta, f"{puerta}_{g}_{i:02d}.json"), encoding="utf-8") as f:
                r[g].append(json.load(f))
    return r


def resumir_cajas(r: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
    import numpy as np

    def examen(grupo: str, cual: str) -> Dict[str, Any]:
        filas = [[v for v in x["vidas"] if v["examen"] == cual] for x in r[grupo]]
        abre = np.array([sum(v["primera"] is not None for v in f) for f in filas])
        bien = np.array([sum(bool(v["acierto"]) for v in f) for f in filas])
        m = _muestras(len(filas))
        razon = bien[m].sum(1) / np.maximum(1, abre[m].sum(1))
        return {"examenes": 2 * len(filas), "abren": int(abre.sum()), "aciertan": int(bien.sum()),
                "acierto_%_de_los_que_abren": round(100 * float(bien.sum() / max(1, abre.sum())), 1), "ic95": _ic(100 * razon),
                "acierto_%_de_todos": round(100 * float(bien.sum()) / (2 * len(filas)), 1),
                "saciados": sum(v["saciado"] for f in filas for v in f),
                **{f"por_{n}": [sum(bool(v["acierto"]) for f in filas for v in f if v["necesidad"] == n),
                                sum(v["primera"] is not None for f in filas for v in f if v["necesidad"] == n)] for n in ("hambre", "sed")}}

    res: Dict[str, Any] = {"con": examen("con", "normal"), "sin": examen("sin", "normal"), "intercambiado": examen("con", "intercambiado")}
    c = res["con"]
    res["pasa"] = bool(c["acierto_%_de_los_que_abren"] >= 75 and c["ic95"][0] > 50 and res["intercambiado"]["acierto_%_de_los_que_abren"] < 25)
    return res


def resumir(puerta: str, carpeta: str) -> Dict[str, Any]:
    import numpy as np
    cfg, r = PUERTAS[puerta], _leer(puerta, carpeta)
    gs, letra = grupos(puerta), puerta.replace("ensayo_", "")[0]
    todas = {g: [v for x in r[g] for v in x["vidas"]] for g in gs}
    res: Dict[str, Any] = {"puerta": puerta, **cfg, "commits": sorted({x["commit"] for g in gs for x in r[g]}),
                           "latidos_cortados": sum(v["cortados"] for g in gs for v in todas[g]),
                           "consumo": {g: consumo(todas[g]) for g in gs}}
    if letra == "G":
        return {**res, **resumir_cajas(r)}
    a, b = gs
    m = _muestras(cfg["linajes"])

    def tramo(desde: int, hasta: int) -> Dict[str, Any]:
        """La medida principal en esas vidas: éxito en % o pasos; media de linajes, pareada."""
        y = {g: np.array([np.mean([100.0 * v["exito"] if letra in "BEF" else v["pasos"] for v in x["vidas"] if desde <= v["vida"] <= hasta])
                          for x in r[g]]) for g in gs}
        dif = y[b] - y[a]
        return {"medida": "exito_%" if letra in "BEF" else "pasos", "vidas": [desde, hasta], **{g: round(float(y[g].mean()), 1) for g in gs},
                **{f"ic95_{g}": _ic(y[g][m].mean(1)) for g in gs}, "dif": round(float(dif.mean()), 1), "ic95_dif": _ic(dif[m].mean(1)),
                "linajes_que_mejoran": int((dif > 0).sum())}

    desde, hasta = cfg["cuentan"]
    p = tramo(desde, hasta)
    res["principal"] = p
    if letra == "B":
        res["resto"] = tramo(11, 20)
        res["pasa"] = bool(p["dif"] >= 30 and p["ic95_dif"][0] > 0)
    elif letra == "D":
        res["pasa"] = bool(p["dif"] >= -100)
        for g in gs:
            vs = [[v for v in x["vidas"] if desde <= v["vida"] <= hasta] for x in r[g]]
            planas = [v for x in vs for v in x]
            res[f"causas_{g}"] = dict(collections.Counter(v["causa"] for v in planas).most_common())
            res[f"mordiscos_{g}"] = sum(v["mordiscos"] for v in planas)
            res[f"por_1000_pasos_{g}"] = {k: round(1000 * n / sum(v["pasos"] for v in planas), 2) for k, n in
                                          (("lobo", sum(v["causa"] == "lobo" for v in planas)), ("mordiscos", res[f"mordiscos_{g}"]))}
        for k, f in (("muertes_por_lobo", lambda v: float(v["causa"] == "lobo")), ("mordiscos", lambda v: float(v["mordiscos"]))):
            d = np.array([np.mean([f(v) for v in x["vidas"] if desde <= v["vida"] <= hasta]) for x in r[b]]) - np.array(
                [np.mean([f(v) for v in x["vidas"] if desde <= v["vida"] <= hasta]) for x in r[a]])
            res[f"dif_{k}_por_vida"] = {"dif": round(float(d.mean()), 3), "ic95": [round(float(q), 3) for q in np.percentile(d[m].mean(1), [2.5, 97.5])]}
    elif letra == "E":
        if cfg["vidas"] == 40:
            res["vidas_21_40"] = tramo(21, 40)
        res["pasa"] = bool(p["dif"] >= -5)
    elif letra == "F":
        res["por_vida"] = {g: [round(100 * float(np.mean([v["exito"] for v in todas[g] if v["vida"] == k])), 1)
                               for k in range(1, cfg["vidas"] + 1)] for g in gs}
        res["pasa"] = bool(p["falso"] >= 90)
    elif letra == "C":
        cuentan = {g: [[v for v in x["vidas"] if desde <= v["vida"] <= hasta] for x in r[g]] for g in gs}
        s = {g: score([v for x in cuentan[g] for v in x]) for g in gs}
        bo = {g: np.array([score([v for k in fila for v in cuentan[g][k]]) for fila in m[:4000]]) for g in gs}
        res.update(score={g: round(s[g], 2) for g in gs}, ic95_score={g: _ic(bo[g]) for g in gs}, dif_score=round(s[b] - s[a], 2),
                   ic95_dif_score=_ic(bo[b] - bo[a]), pasa=bool(s[b] - s[a] >= -1.0),
                   logros={g: dict(collections.Counter(x for w in cuentan[g] for v in w for x in v["logros"]).most_common()) for g in gs})
    return res


def coste() -> Dict[str, Any]:
    """Latidos por segundo en la pradera (semilla 31, 4 linajes, una vida de 1500 latidos como mucho), alternando los grupos."""
    _preparar()
    from ida.nucleo.azar import Azar
    total: Dict[str, List[Dict[str, Any]]] = {"sin": [], "con": []}
    for i in range(0, 5):                                   # el linaje 0 calienta y no cuenta
        for g in ("sin", "con") if i % 2 else ("con", "sin"):
            mundo = _mundo("pradera")
            _encender(mundo, g)
            azar = Azar(31).derivar(i).derivar(1)
            fila, _ = vida(mundo, azar.semilla % (2**31 - 1), azar, {}, g, 1500)
            if i:
                total[g].append({"vida": i, **fila})
    return {g: consumo(v) for g, v in total.items()}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--puerta", choices=sorted(PUERTAS))
    ap.add_argument("--salida")
    ap.add_argument("--resumir")
    ap.add_argument("--procesos", type=int, default=3)
    ap.add_argument("--coste", action="store_true")
    a: Any = ap.parse_args()
    if a.coste:
        print(json.dumps(coste(), ensure_ascii=False, indent=1))
    elif not a.puerta:
        ap.error("falta --puerta")
    else:
        if a.salida:
            medir(a.puerta, a.salida, a.procesos)
        donde: Optional[str] = a.resumir or a.salida
        if donde:
            print(json.dumps(resumir(a.puerta, donde), ensure_ascii=False, indent=1))
