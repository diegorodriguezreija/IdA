"""Fase 2, paso 2 (encargo 27, cambio c del director): cómo se asigna el id de una pieza, comprobado ejecutando. Solo
lectura (no consume azar ni escribe en el organismo).

Uso (desde la raíz del repositorio):
    .venv/Scripts/python.exe datos/evaluacion/fase2_paso2/c/traza_ids.py {minigrid|camara} <semilla> <vidas> <salida.json>
    .venv/Scripts/python.exe datos/evaluacion/fase2_paso2/c/traza_ids.py crafter <semilla> <pasos> <salida.json>

- minigrid / camara (la respuesta demorada, ``laboratorio_rd.ejecutar``): en cada latido en que el aparato registra una
  recogida o una elección nueva, se toma el id del objetivo de la Acción de ese latido (un COMER) y la posición física
  que registra el aparato. La W conserva el id si, en cada vida, cada posición tiene un solo id y cada id una sola
  posición, también entre la muestra (donde la W se retira) y la respuesta (donde reaparece). Se cuentan además los ids
  distintos de la clase W a la vista en el primer latido de cada respuesta.
- crafter (``evaluar_crafter.py``): por cada id de pieza ``Objeto`` vista, las clases con que se ha visto; y los COMER
  con éxito (id y clase).
"""
import json
import os
import sys
from collections import defaultdict

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))

MUNDO, SEMILLA, N, SALIDA = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]


def accion(onda):  # type: ignore[no-untyped-def]
    a = onda.ef("Accion").get("Accion")
    if a is None:
        return None
    c = a.carga
    return {"verbo": str(getattr(c.get("verbo"), "value", c.get("verbo"))), "objetivo": str(c.get("objetivo", "")),
            "clase": str(c.get("clase", "")), "exito": c.get("exito")}


if MUNDO in ("minigrid", "camara"):
    import laboratorio as lab
    import laboratorio_rd as lrd

    ref = {}
    _crear = lrd.crear_mundo

    def crear(espec, mundo):  # type: ignore[no-untyped-def]
        ref["m"] = _crear(espec, mundo)
        return ref["m"]

    vidas = []
    _vida = lab.vida_ida

    def vida(m, azar_k, espec, *a, **kw):  # type: ignore[no-untyped-def]
        previo = kw.get("al_latir")
        reg = {"pares": [], "ids_respuesta": [], "visto": set()}

        def al_latir(o, onda):  # type: ignore[no-untyped-def]
            if previo is not None:
                previo(o, onda)
            proto = lrd.protocolo_de(ref["m"], MUNDO)
            fila = proto.fila
            if fila is None:
                return
            clave = (fila["ensayo"], proto.fase)
            if proto.fase == "respuesta" and clave not in reg["visto"]:
                reg["visto"].add(clave)
                ids = sorted(p.id for p in onda.ev("Objeto").values() if p.clase == espec["mundo"]["clase_w"])
                reg["ids_respuesta"].append(len(ids))
            eventos = [("muestra", e) for e in fila.get("recogidas", [])] + [("respuesta", e) for e in fila.get("elecciones", [])]
            n = reg.setdefault("n", {})
            prev = n.get(fila["ensayo"], 0)
            if len(eventos) > prev:
                ac = accion(onda)
                for fase, e in eventos[prev:]:
                    reg["pares"].append({"ensayo": fila["ensayo"], "fase": fase, "pos": e["pos"],
                                         "id": ac["objetivo"] if ac else None, "verbo": ac["verbo"] if ac else None})
                n[fila["ensayo"]] = len(eventos)

        kw["al_latir"] = al_latir
        res = _vida(m, azar_k, espec, *a, **kw)
        pos_ids, id_pos = defaultdict(set), defaultdict(set)
        for p in reg["pares"]:
            pos_ids[p["pos"]].add(p["id"]); id_pos[p["id"]].add(p["pos"])
        vidas.append({"eventos": len(reg["pares"]), "verbos": sorted({p["verbo"] for p in reg["pares"]}),
                      "pos_con_un_id": all(len(v) == 1 for v in pos_ids.values()),
                      "id_con_una_pos": all(len(v) == 1 for v in id_pos.values()),
                      "pos_ids": {str(k): sorted(map(str, v)) for k, v in sorted(pos_ids.items())},
                      "ids_W_al_abrir_respuesta": sorted(set(reg["ids_respuesta"])),
                      "reaparecen_con_el_mismo_id": sum(1 for p in reg["pares"] if p["fase"] == "respuesta"
                                                        and any(q["fase"] == "muestra" and q["id"] == p["id"]
                                                                and q["ensayo"] < p["ensayo"] for q in reg["pares"]))})
        return res

    lrd.crear_mundo = crear
    lab.vida_ida = vida
    filas = lrd.ejecutar(lrd.leer_espec(MUNDO), MUNDO, "ida", SEMILLA, N, 40.0, quiet=True)
    salida = {"mundo": MUNDO, "semilla": SEMILLA, "vidas": vidas,
              "cortados": sum(int(f.get("latidos_cortados", 0)) for f in filas),
              "conserva": all(v["pos_con_un_id"] and v["id_con_una_pos"] for v in vidas)}
    resumen = {"conserva": salida["conserva"], "eventos": sum(v["eventos"] for v in vidas),
               "reaparecen_con_el_mismo_id": sum(v["reaparecen_con_el_mismo_id"] for v in vidas),
               "ids_W_al_abrir_respuesta": sorted({x for v in vidas for x in v["ids_W_al_abrir_respuesta"]}),
               "ejemplo": vidas[0]["pos_ids"], "cortados": salida["cortados"]}
else:
    from ida.core.latido import Organismo
    import evaluar_crafter as ec

    clases = defaultdict(set)
    comidas = defaultdict(int)
    _vivir = Organismo.vivir

    def vivir(self, *a, **kw):  # type: ignore[no-untyped-def]
        previo = kw.get("al_latir")

        def al_latir(o, onda):  # type: ignore[no-untyped-def]
            if previo is not None:
                previo(o, onda)
            for p in onda.ev("Objeto").values():
                clases[p.id].add(p.clase)
            ac = accion(onda)
            if ac and ac["verbo"] == "COMER" and ac["exito"]:
                comidas[(ac["objetivo"], ac["clase"])] += 1

        kw["al_latir"] = al_latir
        return _vivir(self, *a, **kw)

    Organismo.vivir = vivir
    ec.main(["--pasos", str(N), "--semilla", str(SEMILLA), "--vista", "oficial", "--sin-herencia", "--manual", "estricto",
             "--perfil", "Equilibrado", "--plazo-logico", "40", "--quiet",
             "--salida", os.path.join(os.path.dirname(os.path.abspath(SALIDA)), "crafter_traza_ids_eval.json")])
    varias = {k: sorted(v) for k, v in clases.items() if len(v) > 1}
    salida = {"mundo": "crafter", "semilla": SEMILLA, "pasos": N, "ids": len(clases), "ids_con_varias_clases": varias,
              "comidas_con_exito": [[i, c, n] for (i, c), n in sorted(comidas.items())]}
    resumen = {"ids": len(clases), "ids_con_varias_clases": len(varias), "ejemplos_varias": dict(list(varias.items())[:6]),
               "comidas_con_exito": salida["comidas_con_exito"][:12]}
with open(SALIDA, "w", encoding="utf-8") as fh:
    json.dump(salida, fh, ensure_ascii=False, indent=1, default=str)
print(json.dumps(resumen, ensure_ascii=False, default=str))
