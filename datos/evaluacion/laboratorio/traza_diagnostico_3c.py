import collections, copy, json, sys
sys.path.insert(0, "F:/code/IdA"); sys.path.insert(0, "F:/code/IdA/herramientas")
import laboratorio as L
from ida.nucleo.azar import Azar
espec = L.leer_espec("extincion")
salida = {}
for nombre, cambios in {"base": {}, "nivel_30": {"nivel_inicial": 30.0, "racion": 0.8}}.items():
    e = copy.deepcopy(espec); e["mundo"]["config"].update(cambios)
    m = L.mundo_extincion(e, "normal")
    gan = collections.Counter(); cand = collections.Counter(); cortados = 0
    for k in range(1, 11):
        def al_latir(o, onda):
            a = onda.ef("Accion").get("Accion")
            if a is not None:
                c = a.carga
                est = str((c.get("origen") or {}).get("estrategia", "")) or ("motivo:" + str(c.get("motivo", "")).split(" ")[0])
                gan[(a.sistema, est.split("#")[0], getattr(c["verbo"], "value", str(c["verbo"])))] += 1
            for ev in onda.notas.get("evaluados") or []:
                cand[(ev["sistema"], ev["verbo"])] += 1
        fila, _, _ = L.vida_ida(m, Azar(31).derivar(k), e, plazo=40.0, al_latir=al_latir)
        cortados += fila["latidos_cortados"]
    m.cerrar()
    salida[nombre] = {"ganadores": [[*k, n] for k, n in gan.most_common(15)], "candidatos": [[*k, n] for k, n in cand.most_common(15)], "latidos_cortados": cortados}
json.dump(salida, open("F:/code/tmp/laboratorio/diagnostico_31_estrategias.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(salida, ensure_ascii=False, indent=1))
