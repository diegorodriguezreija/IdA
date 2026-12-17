"""Encargo 25, paso 3 (la pregunta abierta de la HOJA, 16/12/2026): traza de solo lectura de las vidas de B1 en la cámara.

Es ``diagnostico/traza_camara.py`` con la especificación completa (iteración 2: los 8 previos y los 4 bloques de prueba)
en lugar de la del piloto. Lee la Onda, la memoria, el soma y el registro de sorteos por encuentro de ``Alimentarse``
(``_encuentros``) después de cada latido de la muestra. No llama a nada que consuma el azar (``_sorteo``, ``_habito``,
``_por_probar``, ``elegible``); la identidad con B1 se comprueba comparando los ensayos con los ficheros de B1.

Uso (desde el worktree de main): python traza_b1_camara.py <raiz_worktree> SEMILLA VIDAS SALIDA.json.gz
"""
import gzip
import json
import os
import sys

RAIZ = sys.argv[1]
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
sys.path.insert(0, os.path.join(RAIZ, "datos", "evaluacion", "fase2_paso0b", "diagnostico"))

import laboratorio as lab  # noqa: E402
import laboratorio_rd as lrd  # noqa: E402
from ida.nucleo.azar import Azar  # noqa: E402
from traza_camara import catalogos, traza_latido  # noqa: E402


def vida(m, azar_k, espec, clase, plazo):
    lat = []
    estado = {"alim": None}

    def al_latir(o, onda):
        proto = lrd.protocolo_de(m, "camara")
        if estado["alim"] is None:
            for _, cat in catalogos(o).items():
                d = cat.get("alimentarse")
                if d is not None:
                    estado["alim"] = d
        if proto.fila is None:
            return
        if proto.fase in ("muestra", "cierre") or (lat and lat[-1]["fase"] == "muestra"):
            x = traza_latido(o, onda, proto, clase, estado["alim"])
            x["previo"] = bool(proto.fila.get("previo"))
            x["celda"] = [proto.fila.get("k"), proto.fila.get("d")]
            lat.append(x)

    fila, _, _ = lab.vida_ida(m, azar_k, espec, plazo=plazo, al_latir=al_latir, linaje=lab.MUNDOS_LAB["camara"][3])
    proto = lrd.protocolo_de(m, "camara")
    return {"ensayos": [{k: e.get(k) for k in ("ensayo", "previo", "k", "d", "cebadas", "recogidas", "anulado",
                                               "dur_muestra", "inicio_muestra", "elecciones", "omision")}
                        for e in proto.ensayos],
            "latidos": lat, "latidos_cortados": fila["latidos_cortados"]}


def main():
    semilla, vidas, salida = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    espec = lrd.leer_espec("camara")
    m = lrd.crear_mundo(espec, "camara")
    clase = str(espec["mundo"]["clase_w"])
    out = []
    try:
        for k in range(1, vidas + 1):
            v = vida(m, Azar(semilla).derivar(k), espec, clase, 40.0)
            v["vida"] = k
            out.append(v)
            an = [e["ensayo"] for e in v["ensayos"] if e["anulado"]]
            print(f"semilla {semilla} vida {k}: anulados {an} cortados {v['latidos_cortados']}", flush=True)
    finally:
        m.cerrar()
    with gzip.open(salida, "wt", encoding="utf-8") as f:
        json.dump({"semilla": semilla, "hash_especificacion": lab.hash_json(espec), "vidas": out}, f, ensure_ascii=False)


if __name__ == "__main__":
    main()
