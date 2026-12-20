"""Diagnóstico del paso 4 (solo lee): en las respuestas que agotan la ventana, qué hace IdA tras la última elección y con qué
valores decide. Reproduce vidas ya medidas. Uso: vaiven.py <semilla> <vidas> <vida con detalle> <ensayo con detalle>  (IDA_RAIZ)"""
import os
import sys
from collections import Counter

RAIZ = os.environ["IDA_RAIZ"]
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "herramientas")]
import laboratorio as lab  # noqa: E402
import laboratorio_rd as lrd  # noqa: E402
from ida.s1.sentir.valoracion import Valoracion  # noqa: E402

sem, nv, dv, de = map(int, sys.argv[1:])
vidas, _vida = [], lab.vida_ida
val = {}
_ol, _oc = Valoracion.orden_lugares.__func__, Valoracion.orden_cosa.__func__


def ol(cls, ctx, lugares):
    r = _ol(cls, ctx, lugares)
    val.setdefault("lugares", {}).update(r); val["fuentes"] = cls._fuentes(ctx)
    return r


def oc(cls, ctx, o):
    r = _oc(cls, ctx, o)
    val.setdefault("cosas", {})[o.id] = r
    return r


Valoracion.orden_lugares, Valoracion.orden_cosa = classmethod(ol), classmethod(oc)


def vida_ida(m, a, espec, *x, **kw):
    reg, n, previo = [], len(vidas) + 1, kw.get("al_latir")
    vidas.append(reg)

    def al_latir(o, onda):
        p = lrd.protocolo_de(m, "minigrid")
        acc = onda.ef("Accion").get("Accion")
        c = acc.carga if acc is not None else {}
        ens = p.fila["ensayo"] if p.fila else None
        reg.append((ens, p.pasos, getattr(c.get("verbo"), "name", None), c.get("objetivo"), tuple(c.get("primitivas") or ())))
        if n == dv and ens == de and str(p.fase).startswith("resp"):
            print(int(onda.ciclo), p.pasos, reg[-1][2:], lrd.ganadora(onda)[0])
            print("   lugares", {k: round(v, 3) for k, v in sorted(val.get("lugares", {}).items(), key=lambda t: -t[1])[:5]},
                  "cosas", {k: round(v, 3) for k, v in val.get("cosas", {}).items() if k.startswith("caja")})
            print("   fuentes", [(q, round(v, 3)) for q, v in val.get("fuentes") or []],
                  "a la vista", [y.id for y in onda.ev("Exterocepcion").values() if y.carga.get("clase") == "caja"])
        val.clear()
        if previo:
            previo(o, onda)
    kw["al_latir"] = al_latir
    return _vida(m, a, espec, *x, **kw)


lab.vida_ida = vida_ida
filas = lrd.ejecutar(lrd.leer_espec("minigrid", lrd.PRUEBA_CONSOLIDACION), "minigrid", "ida", sem, nv, 40.0, quiet=True)
tot = Counter()
for f, reg in zip(filas, vidas, strict=True):
    for e in f["ensayos"]:
        if not e.get("censurada"):
            continue
        tr = [r for r in reg if r[0] == e["ensayo"] and r[1] > e["elecciones"][-1]["t"] + 1]
        alt = sum(tr[i][3] == tr[i - 2][3] != tr[i - 1][3] for i in range(2, len(tr)))
        giro = sum("forward" not in r[4] and r[2] == "MOVER" for r in tr)
        tot["ensayos"] += 1; tot["oscila en más de la mitad"] += alt > len(tr) / 2
        print(f"vida {f['vida']} ensayo {e['ensayo']} k={e['k']} d={e['d']} R={e['R']}: {len(tr)} latidos tras la última elección, {alt} en vaivén, "
              f"{giro} giros sin avanzar; objetivos {Counter(r[3] for r in tr).most_common(3)}")
print(dict(tot))
