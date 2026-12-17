"""Diagnóstico del paso 0b (parte 1, 1b): traza de la extinción con elección de la cámara (paso 0d, condición
«normal»), para comparar la transición de probar a comer con la del aparato de la respuesta demorada.

Solo lectura, como ``traza_camara.py``: no consume el azar. Se comprueba que los ensayos son los de
``laboratorio.ejecutar_extincion`` (las mismas vidas: misma derivación de la semilla y misma combinación).

Uso: traza_eleccion_camara.py SEMILLA VIDAS SALIDA.json.gz
"""

import gzip
import json
import os
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import laboratorio as lab  # noqa: E402
from ida.nucleo.azar import Azar  # noqa: E402
from ida.nucleo.vocabulario import Relacion, Verbo  # noqa: E402
from ida.sistemas.piezas import objetos  # noqa: E402
from traza_camara import catalogos  # noqa: E402
import laboratorio_rd as lrd  # noqa: E402


def estado_clase(mem, clase, t):
    p = mem.proposicion(clase, Relacion.NUTRITIVO)
    reg = mem.registros.get((Verbo.COMER, clase))
    return {"conf": round(p.confianza_en(t), 4) if p is not None else None,
            "valor": round(mem.valor_accion(Verbo.COMER, clase, t), 4),
            "refuerzos": reg.refuerzos if reg is not None else 0, "intentos": reg.intentos if reg is not None else 0,
            "probada": mem.probada(clase, Relacion.NUTRITIVO)}


def main():
    semilla, vidas, salida = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    espec = lab.leer_espec("extincion", "camara", eleccion=True)
    m = lab.mundo_extincion(espec, "normal", "camara")
    out = []
    try:
        for k in range(1, vidas + 1):
            azar_k = Azar(semilla).derivar(k)
            m.fijar_combinacion(lab.combinacion_eleccion(semilla, k))
            lat = []
            est = {"alim": None}

            def al_latir(o, onda, lat=lat, est=est):
                if est["alim"] is None:
                    for cat in catalogos(o).values():
                        if cat.get("alimentarse") is not None:
                            est["alim"] = cat.get("alimentarse")
                ctx = o._ctx
                caja = m.caja
                vis = [x for x in objetos(ctx) if x.clase in caja.clases_eleccion]
                if not vis:
                    return
                t = ctx.latido
                enc = est["alim"].__dict__.get("_encuentros", {})
                nombre, verbo = lrd.ganadora(onda)
                a = onda.ef("Accion").get("Accion")
                lat.append({
                    "latido": t, "paso": caja.pasos, "ensayo": len(caja.ensayos),
                    "hambre": round(ctx.soma.hambre(), 3), "alimentacion": round(ctx.soma.alimentacion, 3),
                    "vista": [[x.id, x.clase, round(x.rasgo("nutritivo"), 3)] for x in vis],
                    "activo": caja.clase_activo, "inerte": caja.clase_inerte,
                    "est_activo": estado_clase(ctx.memoria, caja.clase_activo, t),
                    "est_inerte": estado_clase(ctx.memoria, caja.clase_inerte, t),
                    "sorteos_del_latido": {"|".join(map(str, kk)): v[1] for kk, v in enc.items() if v[0] == t},
                    "ganadora": nombre, "primitiva": verbo,
                    "objetivo_accion": a.carga.get("clase") if a is not None else None,
                    "motivo": a.carga.get("motivo") if a is not None else None,
                    "estrategias": [[e.sistema, e.carga["nombre"], str(e.carga.get("paso"))] for e in onda.estrategias.values()],
                })

            fila, _, _ = lab.vida_ida(m, azar_k, espec, plazo=40.0, al_latir=al_latir, linaje=lab.MUNDOS_LAB["camara"][3])
            d = m.diagnostico()
            out.append({"vida": k, "ensayos": d["ensayos"], "clase_activo": d["clase_activo"], "latidos": lat,
                        "latidos_cortados": fila["latidos_cortados"]})
            resp = "".join("A" if e["objeto"] == "activo" else ("I" if e["objeto"] == "inerte" else "0") for e in d["ensayos"])
            print(f"semilla {semilla} vida {k}: {resp} cortados {fila['latidos_cortados']}", flush=True)
    finally:
        m.cerrar()
    with gzip.open(salida, "wt", encoding="utf-8") as f:
        json.dump({"semilla": semilla, "vidas": out}, f, ensure_ascii=False)


if __name__ == "__main__":
    main()
