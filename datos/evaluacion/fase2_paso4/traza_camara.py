"""Qué pasa en los ensayos de la cámara que acaban en error (paso 4, B.4b). Solo lee. Uso: python traza_camara.py <semilla> <vidas>"""
import collections
import os
import sys

RAIZ = os.environ.get("IDA_RAIZ") or os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "herramientas")]
import laboratorio as lab  # noqa: E402
import laboratorio_rd as lrd  # noqa: E402
from ida.core.memoria.memoria_episodica import MemoriaEpisodica  # noqa: E402

todo, _apr, _vida = [], MemoriaEpisodica.aprender, lab.vida_ida


def aprender(self, ctx):
    s = ctx.memoria.seccion("episodios")
    antes = s.sucesos[-1] if s.sucesos else None
    _apr(self, ctx)
    if s.sucesos and s.sucesos[-1] is not antes:
        e = s.sucesos[-1]
        todo[-1]["mem"].append((e.latido, e.id, e.resultado))


def vida_ida(m, a, espec, *x, **kw):
    todo.append({"mem": [], "lat": []})
    previo = kw.get("al_latir")

    def al_latir(o, onda):
        p = lrd.protocolo_de(m, "camara")
        acc = onda.ef("Accion").get("Accion")
        c = acc.carga if acc is not None else {}
        todo[-1]["lat"].append((int(onda.ciclo), p.pasos, p.fase, p.fila["ensayo"] if p.fila else None, getattr(c.get("verbo"), "name", None),
                                c.get("objetivo"), lrd.ganadora(onda)[0], round(p.nivel, 2)))
        if previo:
            previo(o, onda)
    kw["al_latir"] = al_latir
    return _vida(m, a, espec, *x, **kw)


MemoriaEpisodica.aprender, lab.vida_ida = aprender, vida_ida
filas = lrd.ejecutar(lrd.leer_espec("camara"), "camara", "ida", int(sys.argv[1]), int(sys.argv[2]), 40.0, quiet=True)
n, est = 0, collections.Counter()
for f, t in zip(filas, todo, strict=True):
    for e in f["ensayos"]:
        if e["previo"] or e["anulado"] or not e["m"]:
            continue
        est[e["k"], e["R"] == e["k"], "estrategia de la 1.ª elección"] += 1
        if e["R"] < e["k"] and n < 6:
            n += 1
            print(f"\nvida {f['vida']} ensayo {e['ensayo']} k={e['k']} d={e['d']} cebadas {e['cebadas']} previas {e['previas']} recogidas "
                  f"{[(r['pos'], r['t']) for r in e['recogidas']]} elecciones {[(x['pos'], x['acierto'], x['t']) for x in e['elecciones']]}")
            ls = [x for x in t["lat"] if x[3] == e["ensayo"]]
            for x in ls:
                print("  ", x)
            print("   almacén:", [x for x in t["mem"] if ls[0][0] - 40 <= x[0] <= ls[-1][0] + 1])
print(est)
