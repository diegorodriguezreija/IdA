"""Diagnóstico del paso 0b (parte 1, H1): traza latido a latido de las vidas del piloto en la cámara.

Solo lectura: lee la Onda, la memoria, el soma y el registro de sorteos por encuentro de ``Alimentarse``
(``_encuentros``) después de cada latido. No llama a ningún método que consuma el azar (``_sorteo``, ``_habito``,
``_por_probar``, ``elegible``), así que la vida es la misma que sin traza; se comprueba comparando los ensayos con los
ficheros del piloto (``encaje/piloto``).

Uso: traza_camara.py NIVEL SEMILLA VIDAS SALIDA.json.gz
"""

import gzip
import json
import os
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))

import laboratorio as lab  # noqa: E402
import laboratorio_rd as lrd  # noqa: E402
from ida.nucleo.azar import Azar  # noqa: E402
from ida.nucleo.vocabulario import Relacion, Verbo  # noqa: E402
from ida.s1.comun import _rechazado  # noqa: E402
from ida.sistemas.piezas import al_alcance, objetos  # noqa: E402


def catalogos(org):
    """nombre de sistema -> catálogo, de los componentes Estrategia montados."""
    salida = {}
    for c in org.montados():
        cat = getattr(c, "catalogo", None)
        if cat is not None and type(c).__name__ == "Estrategia":
            salida[c.sistema] = cat
    return salida


def traza_latido(org, onda, proto, clase, alim):
    ctx = org._ctx
    mem = ctx.memoria
    t = ctx.latido
    p = mem.proposicion(clase, Relacion.NUTRITIVO)
    reg = mem.registros.get((Verbo.COMER, clase))
    enc = alim.__dict__.get("_encuentros", {})
    enc_hoy = {"|".join(map(str, k)): v[1] for k, v in enc.items() if v[0] == t}
    ws = [o for o in objetos(ctx) if o.clase == clase]
    nombre, verbo = lrd.ganadora(onda)
    impulsos = {n: [round(float(i.carga["intensidad"]), 3), round(float(i.carga["objetivo"]), 3)]
                for n, i in onda.ef("Impulso").items()}
    estrategias = [[e.sistema, e.carga["nombre"], str(e.carga.get("paso"))] for e in onda.estrategias.values()]
    notas = {k: v for k, v in onda.notas.items() if k.startswith("estrategias_")}
    return {
        "latido": t, "paso": proto.pasos, "fase": proto.fase, "ensayo": proto.fila["ensayo"] if proto.fila else None,
        "hambre": round(ctx.soma.hambre(), 3), "alimentacion": round(ctx.soma.alimentacion, 3),
        "impulsos": impulsos, "estrategias": estrategias,
        "notas_estrategias": {k: {"activas": v.get("activas"), "abandonos": v.get("abandonos")} for k, v in notas.items()},
        "W_vista": [[o.id, round(o.rasgo("nutritivo"), 3), al_alcance(o), _rechazado(ctx, o)] for o in ws],
        "conf_nutritivo": round(p.confianza_en(t), 4) if p is not None else None,
        "estado_nutritivo": p.estado(t).name if p is not None else None,
        "valor_accion_comer": round(mem.valor_accion(Verbo.COMER, clase, t), 4),
        "valor_guardado": round(reg.valor, 4) if reg is not None else None,
        "inhibicion": round(reg.inhibicion, 4) if reg is not None else None,
        "refuerzos": reg.refuerzos if reg is not None else 0,
        "intentos": reg.intentos if reg is not None else 0,
        "probada": mem.probada(clase, Relacion.NUTRITIVO),
        "recuerdo_probada": round(mem.recuerdo_probada(clase, Relacion.NUTRITIVO, t), 4),
        "sorteos_del_latido": enc_hoy,
        "ganadora": nombre, "primitiva": verbo,
        "evaluados": [[e["motivo"], e["total"]] for e in onda.notas.get("evaluados", [])][:4],
    }


def vida(m, azar_k, espec, clase, plazo):
    lat = []
    estado = {"alim": None}

    def al_latir(o, onda):
        proto = lrd.protocolo_de(m, "camara")
        if estado["alim"] is None:
            for nombre_s, cat in catalogos(o).items():
                d = cat.get("alimentarse")
                if d is not None:
                    estado["alim"] = d
                    estado["catalogos"] = {s: [x.nombre for x in c.todas() if x.sirve("hambre", "nutritivo")]
                                           for s, c in catalogos(o).items()}
        if proto.fila is None:
            return
        if proto.fase in ("muestra", "cierre") or (lat and lat[-1]["fase"] == "muestra"):
            lat.append(traza_latido(o, onda, proto, clase, estado["alim"]))

    fila, org, _ = lab.vida_ida(m, azar_k, espec, plazo=plazo, al_latir=al_latir, linaje=lab.MUNDOS_LAB["camara"][3])
    proto = lrd.protocolo_de(m, "camara")
    return {"ensayos": [{k: e[k] for k in ("ensayo", "previo", "cebadas", "recogidas", "anulado", "dur_muestra",
                                           "inicio_muestra")} for e in proto.ensayos],
            "latidos": lat, "catalogos_hambre": estado.get("catalogos"), "latidos_cortados": fila["latidos_cortados"]}


def main():
    nivel, semilla, vidas, salida = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    espec = lrd.espec_piloto(lrd.leer_espec("camara"), nivel)
    m = lrd.crear_mundo(espec, "camara")
    clase = str(espec["mundo"]["clase_w"])
    out = []
    try:
        for k in range(1, vidas + 1):
            azar_k = Azar(semilla).derivar(k)
            v = vida(m, azar_k, espec, clase, 40.0)
            v["vida"] = k
            out.append(v)
            an = [e["ensayo"] for e in v["ensayos"] if e["anulado"]]
            print(f"nivel {nivel} semilla {semilla} vida {k}: anulados {an} cortados {v['latidos_cortados']}", flush=True)
    finally:
        m.cerrar()
    with gzip.open(salida, "wt", encoding="utf-8") as f:
        json.dump({"nivel": nivel, "semilla": semilla, "vidas": out}, f, ensure_ascii=False)


if __name__ == "__main__":
    main()
