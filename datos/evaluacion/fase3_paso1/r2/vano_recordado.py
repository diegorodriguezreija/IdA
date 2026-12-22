"""R2 (encargo 44, cola de reserva): reproduce el entorno de la pradera con las primitivas guardadas en el registro
del cierre de la fase 2 y parte las visitas en vano en recordadas y no recordadas (DISENO, A.3).

La reproducción se comprueba en cada paso (posición y paso iguales a los del registro) y al final (visitas en vano,
bayas y vueltas a lo recordado iguales a las guardadas).

Uso: vano_recordado.py <datos/evaluacion/fase2_cierre/datos/pradera> <salida.json> [uno]
      vano_recordado.py resumen <datos/evaluacion/fase2_cierre/datos/pradera> <salida.json> <resumen.json>
"""
import gzip
import json
import os
import random
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..")))
from ida.mundos.pradera import MundoPradera  # noqa: E402


def rehacer(vida):
    m = MundoPradera(lobos=3, reposicion=60, longitud=3000, manual=True)
    m.reiniciar(vida["sem_vida"])
    e = m.env
    prev = malas = filas = 0
    for f in vida["registro"]:
        paso, prims, pos = f[0], f[11], f[3]
        d = paso - prev
        if d > 0:
            filas += 1
            if len(prims) != d:
                malas += 1
            for p in prims[:d]:
                e.step(p)
            if list(e.pos) != list(pos) or e.paso != paso:
                return {"ok": False, "en": paso, "pos": [list(e.pos), pos], "malas": malas}
            prev = paso
    r = e.registro
    return {"ok": True, "malas": malas, "filas": filas,
            "vacio": r["interacciones_arbusto_vacio"], "vacio_guardado": vida["interacciones_arbusto_vacio"],
            "recordado": r.get("interacciones_arbusto_vacio_recordado"),
            "no_recordado": r.get("interacciones_arbusto_vacio_no_recordado"),
            "vueltas": r["vueltas_a_lo_recordado"], "vueltas_guardado": vida["vueltas_a_lo_recordado"],
            "bayas": r["bayas_comidas"], "bayas_guardado": vida["bayas_comidas"]}


def rehacer_todas() -> None:
    base = sys.argv[1]
    out = {}
    for conf in ("rama", "ablacion"):
        for s in range(6000, 6010):
            v = json.load(gzip.open(os.path.join(base, conf, f"pradera_{s}.json.gz"), "rt"))
            for vida in v["vidas"]:
                out[f"{conf}/{vida['sem_vida']}"] = rehacer(vida)
            if len(sys.argv) > 3 and sys.argv[3] == "uno":
                break
        if len(sys.argv) > 3 and sys.argv[3] == "uno":
            break
    json.dump(out, open(sys.argv[2], "w"), indent=0)
    ok = [x for x in out.values() if x["ok"]]
    print("vidas", len(out), "reproducidas", len(ok), "malas", sum(x["malas"] for x in ok))
    print("vacio coincide", sum(x["vacio"] == x["vacio_guardado"] for x in ok),
          "bayas coinciden", sum(x["bayas"] == x["bayas_guardado"] for x in ok),
          "vueltas coinciden", sum(x["vueltas"] == x["vueltas_guardado"] for x in ok))


def resumen(base, r2):
    out = json.load(open(r2))
    pd = {}
    for conf in ("rama", "ablacion"):
        for s in range(6000, 6010):
            v = json.load(gzip.open(os.path.join(base, conf, f"pradera_{s}.json.gz"), "rt"))
            for vida in v["vidas"]:
                pd[f"{conf}/{vida['sem_vida']}"] = vida["pasos_despierta"]
    res = {}
    for conf in ("rama", "ablacion"):
        xs = [x for k, x in out.items() if k.startswith(conf)]
        tv, tr = sum(x["vacio"] for x in xs), sum(x["recordado"] for x in xs)
        res[conf] = {"vidas": len(xs), "vacio": tv, "recordado": tr, "no_recordado": tv - tr,
                     "proporcion_recordado": round(tr / tv, 4) if tv else None,
                     "vidas_con_vacio": sum(x["vacio"] > 0 for x in xs)}
    # rama − ablación por vida, por 100 pasos despierta, bootstrap estratificado por semilla (10 000, semilla 42)
    for medida in ("recordado", "no_recordado"):
        por_sem = {}
        for s in range(6000, 6010):
            ds = []
            for k in range(30):
                sv = s * 1000 + k
                a, b = out[f"rama/{sv}"], out[f"ablacion/{sv}"]
                va = a["recordado"] if medida == "recordado" else a["vacio"] - a["recordado"]
                vb = b["recordado"] if medida == "recordado" else b["vacio"] - b["recordado"]
                ra = 100 * va / pd[f"rama/{sv}"] if pd[f"rama/{sv}"] else 0.0
                rb = 100 * vb / pd[f"ablacion/{sv}"] if pd[f"ablacion/{sv}"] else 0.0
                ds.append(ra - rb)
            por_sem[s] = ds
        todas = [d for ds in por_sem.values() for d in ds]
        rnd = random.Random(42)
        bs = []
        for _ in range(10000):
            m = [rnd.choice(ds) for ds in por_sem.values() for _ in ds]
            bs.append(sum(m) / len(m))
        bs.sort()
        res[f"rama_menos_ablacion_{medida}_por100"] = {"media": round(sum(todas) / len(todas), 5),
                                                       "ic95": [round(bs[249], 5), round(bs[9749], 5)],
                                                       "pares_distintos": sum(d != 0 for d in todas)}
    return res


if __name__ == "__main__":
    if sys.argv[1] == "resumen":
        r = resumen(sys.argv[2], sys.argv[3])
        json.dump(r, open(sys.argv[4], "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print(json.dumps(r, indent=1, ensure_ascii=False))
    else:
        rehacer_todas()
