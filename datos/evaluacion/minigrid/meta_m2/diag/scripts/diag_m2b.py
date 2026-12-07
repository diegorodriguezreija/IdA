"""Diagnóstico de M2 (fuera del repositorio). Reproduce evaluar_minigrid.evaluar_entorno del árbol --raiz y, tras cada
latido, anota (solo lectura): paso del entorno, acción y su origen, si M6c dio tarea en marcha, el agotamiento de las
estrategias perseguir_metas por impulso, las propuestas de perseguir_metas (impulso, verbo, clase, motivo), la prueba de
juego en curso, el inventario y las clases localizadas (con al menos una casilla en el mapa del cuerpo, «cuadricula»).

Uso: python diag_m2.py --raiz ARBOL --entorno E --semilla S --episodios N [--ablacion 50] --salida X.json.gz
"""
import argparse
import gzip
import json
import os
import sys

ap = argparse.ArgumentParser()
ap.add_argument("--raiz", required=True)
ap.add_argument("--entorno", required=True)
ap.add_argument("--semilla", type=int, required=True)
ap.add_argument("--episodios", type=int, default=200)
ap.add_argument("--ablacion", default=None)
ap.add_argument("--salida", required=True)
args = ap.parse_args()
sys.path.insert(0, os.path.abspath(args.raiz))
sys.path.insert(0, os.path.join(os.path.abspath(args.raiz), "herramientas"))

import herramientas.evaluar_minigrid as em  # noqa: E402
from ida.s3.reaccionar.estrategias.perseguir_metas import PerseguirMetas  # noqa: E402

INTERES = ("llave", "bola", "caja", "puerta_con_llave", "puerta", "meta")
EPIS: list = []
ACTUAL: dict = {"impulso": "", "props": [], "pm": None}

_orig_decidir = PerseguirMetas.decidir
_orig_elegible = PerseguirMetas.elegible


def elegible(self, ctx, impulso, intensidad):
    ACTUAL["ctx"] = ctx
    return _orig_elegible(self, ctx, impulso, intensidad)


def frontera_alcanzable(ctx):
    """Pasos por casillas conocidas transitables hasta una casilla con un vecino nunca visto (None si no hay)."""
    from ida.cuerpos.cuadricula.mapa import _pos_propia, VECINAS
    if not ctx.memoria.tiene_seccion("cuadricula"):
        return None
    mem = ctx.memoria.seccion("cuadricula")
    aqui = _pos_propia(ctx)
    if aqui is None or not mem.casillas:
        return None
    def fr(p):
        return any((p[0] + dx, p[1] + dy) not in mem.casillas for dx, dy in VECINAS)
    if fr(aqui):
        return 0
    vistos, borde, d = {aqui}, [aqui], 0
    while borde:
        d += 1
        sig = []
        for x, y in borde:
            for dx, dy in VECINAS:
                v = (x + dx, y + dy)
                if v in vistos:
                    continue
                vistos.add(v)
                c = mem.casillas.get(v)
                if mem.transitable(c) is not True or ctx.memoria.peligrosa(str(c)):
                    continue
                if fr(v):
                    return d
                sig.append(v)
        borde = sig
    return None
_orig_proponer = PerseguirMetas.proponer


def decidir(self, ctx, estrategia=None):
    ACTUAL["pm"] = self
    ACTUAL["impulso"] = str(estrategia.carga.get("impulso", "")) if estrategia is not None else ""
    return _orig_decidir(self, ctx, estrategia)


def proponer(self, ctx, verbo, objetivo, arousal, confianza, motivo, clase="", **datos):
    ACTUAL["props"].append([ACTUAL["impulso"], getattr(verbo, "value", str(verbo)), clase, round(float(arousal), 3), motivo])
    return _orig_proponer(self, ctx, verbo, objetivo, arousal, confianza, motivo, clase, **datos)


PerseguirMetas.decidir = decidir
PerseguirMetas.elegible = elegible
PerseguirMetas.proponer = proponer

_Org = em.Organismo


class Org(_Org):
    def vivir(self, max_latidos, al_latir=None):
        filas: list = []
        EPIS.append(filas)

        def hook(o, onda):
            if al_latir:
                al_latir(o, onda)
            m = o.mundo
            acc = onda.ef("Accion").get("Accion")
            origen = em._origen(onda, acc) if acc is not None else ""
            mem = o.memoria.seccion("cuadricula") if o.memoria.tiene_seccion("cuadricula") else None
            casillas = set(mem.casillas.values()) if mem is not None else set()
            pm = ACTUAL["pm"]
            tarea = None
            prueba = None
            if pm is not None:
                tl = pm._tarea_latido
                tarea = tl[1] if tl is not None and tl[0] == o.ciclo else None
                prueba = list(map(str, pm._prueba)) if pm._prueba is not None else None
            agot = {str(p.carga.get("impulso")): round(float(p.carga.get("agotamiento", 0.0)), 3)
                    for p in onda.estrategias.values() if p.carga.get("nombre") == "perseguir_metas"}
            yo = onda.ev("Propiocepcion").get("yo")
            inv = {str(k): v for k, v in ((yo.carga.get("inventario") or {}) if yo is not None else {}).items()}
            cx = ACTUAL.get("ctx")
            fa = frontera_alcanzable(cx) if cx is not None and cx.latido == o.ciclo else "?"
            filas.append({"fa": fa, "l": o.ciclo, "t": m.t, "o": origen,
                          "mot": str(acc.carga.get("motivo", ""))[:120] if acc is not None else "",
                          "tarea": tarea, "agot": agot, "props": ACTUAL["props"], "prueba": prueba,
                          "loc": sorted(c for c in casillas if c in INTERES), "inv": inv})
            ACTUAL["props"] = []

        ACTUAL["props"] = []
        ACTUAL["pm"] = None
        return super().vivir(max_latidos, al_latir=hook)


em.Organismo = Org
manual = None
if args.ablacion:
    from ida.mundos.minigrid.adaptador import cargar_manual
    manual, _ = em.manual_ablacion(cargar_manual(), args.ablacion)
res = em.evaluar_entorno(args.entorno, args.episodios, args.semilla, plazo_logico=40.0, constantes=False, quiet=True,
                         manual=manual)
salida = {"raiz": args.raiz, "entorno": args.entorno, "semilla": args.semilla, "ablacion": args.ablacion,
          "latidos_cortados": res["latidos_cortados"], "exitos": res["exitos"],
          "episodios": [{**{k: f.get(k) for k in ("episodio", "exito", "pasos", "causa_fin", "primera_llave",
                                                    "puerta_abierta", "latidos", "latidos_cortados")},
                         "traza": EPIS[i]} for i, f in enumerate(res["por_episodio"])]}
with gzip.open(args.salida, "wt", encoding="utf-8") as fh:
    json.dump(salida, fh, ensure_ascii=False, default=str)
print(args.entorno, args.semilla, "exitos", res["exitos"], "/", res["episodios"], "cortados", res["latidos_cortados"])
