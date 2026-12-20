"""Contador del giro entre dos lugares (F2-19; DISENO.md, §4). Ejecuta una herramienta y solo lee: envuelve métodos en este
proceso sin cambiar lo que devuelven. Sirve igual para ``main`` y para la rama. Cuenta:

- **respuestas que giran** (``laboratorio_rd.py``): agotan la ventana y, tras la última elección, en más de la mitad de los
  latidos el objetivo es el de dos antes y distinto del anterior, sin avanzar en ninguno de los dos;
- **rachas** (en cualquier mundo): cuatro o más latidos seguidos de MOVER en la misma casilla con objetivos A, B, A, B, por
  estrategia y según compitan o no los recuerdos (``Valoracion._fuentes``);
- **la condición del giro:** latidos en que la regla vieja y la nueva, calculadas aquí, eligen distinto;
- ``regla_distinta_de_la_esperada``: latidos en que el árbol no da ni lo que dice la regla vieja ni la nueva (debe ser 0);
- **la traza** de cada vida (verbo y objetivo por latido), para buscar el primer latido distinto (``identidad_giro.py``).

Uso: medir.py <salida.json> <herramienta>.py <argumentos>   (``IDA_RAIZ``: el árbol que se mide)"""
import atexit
import collections
import gzip
import inspect
import json
import os
import runpy
import sys

RAIZ = os.environ.get("IDA_RAIZ") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "herramientas")]
from ida.core.memoria.memoria_episodica import MemoriaEpisodica  # noqa: E402
from ida.nucleo.vocabulario import Verbo  # noqa: E402
from ida.s1.reaccionar.estrategias.alimentarse import Alimentarse  # noqa: E402
from ida.s1.sentir.valoracion import Valoracion, _pos  # noqa: E402

SALIDA = sys.argv[1]
NUEVA = "ocupadas" in inspect.getsource(Valoracion.orden_lugares)
cuentas, rachas = collections.Counter(), collections.Counter()
vidas, por_memoria, respuestas, modo = [], {}, [], [None]


def vida(ctx):
    """El registro de la vida; guarda la memoria, porque Python reutiliza su ``id`` (F2-21)."""
    v = por_memoria.get(id(ctx.memoria))
    if v is None or v["latido"] > ctx.latido:
        v = {"memoria": ctx.memoria, "latido": 0, "traza": [], "condicion": set(), "compiten": set(), "aqui": None, "racha": [], "t0": ctx.latido}
        por_memoria[id(ctx.memoria)] = v
        vidas.append(v)
    return v


_orden, _lejos, _aprender = Valoracion.orden_lugares.__func__, Alimentarse._vale_mas_lejos, MemoriaEpisodica.aprender


def regla(cls, ctx, lugares, nueva):
    """El orden de los lugares con la regla vieja o la nueva, escrito aparte del código que se mide."""
    fuentes = cls._fuentes(ctx)
    if fuentes is None:
        return {p.id: p.rasgo("nutritivo") for p in lugares}
    yo = ctx.onda.ev("Propiocepcion").get("yo")
    aqui = ctx.espacio.posicion(yo.carga.get("ubicacion")) if yo is not None else None
    dist, alcance, r = ctx.espacio.distancia, ctx.perfil.escala.alcance_gradiente, {}
    vistas = {_pos(o) for o in ctx.onda.ev("Exterocepcion").values() if o.rasgo("lugar") < 0.5}
    for p in lugares:
        c = _pos(p)
        if aqui is None or c is None:
            r[p.id] = p.rasgo("nutritivo")
            continue
        suyas = [(q, v) for q, v in fuentes if q == c]
        if nueva and suyas and c not in vistas:
            valores = [v * (1.0 - dist(aqui, q) / alcance) for q, v in suyas]
        else:
            valores = [v * (1.0 - (dist(aqui, q) if nueva and q == c else dist(c, q)) / alcance)
                       for q, v in fuentes if dist(c, q) < dist(aqui, q)]
        r[p.id] = max([0.0, *valores])
    return r


def orden_lugares(cls, ctx, lugares):
    if modo[0] is not None:
        return regla(cls, ctx, lugares, modo[0])
    r = _orden(cls, ctx, lugares)
    v, vieja, nueva = vida(ctx), regla(cls, ctx, lugares, False), regla(cls, ctx, lugares, True)
    cuentas["regla_distinta_de_la_esperada"] += any(abs(r[i] - x) > 1e-12 for i, x in (nueva if NUEVA else vieja).items())
    if cls._fuentes(ctx) is not None:
        v["compiten"].add(ctx.latido)

    def mejores(o):
        claves = {p.id: o[p.id] - 1.5 * p.rasgo("peligro") for p in lugares}
        return {i for i, x in claves.items() if x == max(claves.values())}
    if mejores(vieja) != mejores(nueva):
        v["condicion"].add(ctx.latido)
    return r


def vale_mas_lejos(self, ctx, cerca):
    r = _lejos(self, ctx, cerca)
    try:
        modo[0] = False
        vieja = _lejos(self, ctx, cerca)
        modo[0] = True
        nueva = _lejos(self, ctx, cerca)
    finally:
        modo[0] = None
    if vieja != nueva:
        vida(ctx)["condicion"].add(ctx.latido)
    return r


def cierra(v):
    """Acaba una racha: cuenta la que tiene 4 latidos o más."""
    if len(v["racha"]) >= 4:
        est, compite = collections.Counter(x[1] for x in v["racha"]).most_common(1)[0][0], any(x[2] for x in v["racha"])
        clave = f"{est}, {'con' if compite else 'sin'} recuerdos que compiten"
        rachas[clave] += 1
        rachas[clave + " (latidos)"] += len(v["racha"])
        rachas[clave + " (la mayor)"] = max(rachas[clave + " (la mayor)"], len(v["racha"]))
    v["racha"] = []


def aprender(self, ctx):
    """En cada latido: la acción del anterior y si movió al cuerpo."""
    _aprender(self, ctx)
    v = vida(ctx)
    previa, yo = ctx.onda.ei("Accion").get("Accion"), ctx.onda.ev("Propiocepcion").get("yo")
    c, aqui = previa.carga if previa is not None else {}, yo.carga.get("ubicacion") if yo is not None else None
    verbo, objetivo = getattr(c.get("verbo"), "name", None), c.get("objetivo")
    v["traza"].append(f"{verbo} {objetivo}")
    quieto, v["aqui"] = aqui is not None and aqui == v["aqui"], aqui
    origen = str((c.get("origen") or {}).get("estrategia", "")).split(":")
    if quieto and c.get("verbo") == Verbo.MOVER and objetivo:
        x, r = (objetivo, origen[1] if len(origen) > 1 else origen[0], ctx.latido - 1 in v["compiten"]), v["racha"]
        if r and (r[-1][0] == objetivo or len(r) > 1 and r[-2][0] != objetivo):
            ultimo = r[-1]
            cierra(v)
            v["racha"] = [ultimo] if ultimo[0] != objetivo else []
        v["racha"].append(x)
    else:
        cierra(v)
    v["latido"] = ctx.latido
    cuentas["latidos"] += 1


Valoracion.orden_lugares, Alimentarse._vale_mas_lejos, MemoriaEpisodica.aprender = classmethod(orden_lugares), vale_mas_lejos, aprender

if sys.argv[2] == "laboratorio_rd.py":
    import laboratorio as lab  # noqa: E402
    import laboratorio_rd as lrd  # noqa: E402
    _vida_ida, mundo = lab.vida_ida, sys.argv[sys.argv.index("--mundo") + 1]

    def vida_ida(m, a, espec, *x, **kw):
        reg, previo = [], kw.get("al_latir")

        def al_latir(o, onda):
            p, acc = lrd.protocolo_de(m, mundo), onda.ef("Accion").get("Accion")
            c = acc.carga if acc is not None else {}
            reg.append((p.fila["ensayo"] if p.fila else None, p.pasos, c.get("verbo") == Verbo.MOVER and "forward" not in (c.get("primitivas") or ()),
                        c.get("objetivo")))
            if previo:
                previo(o, onda)
        kw["al_latir"] = al_latir
        r = _vida_ida(m, a, espec, *x, **kw)
        n = {"vida": len(respuestas) + 1, "validas": 0, "censuradas": 0, "giran": []}
        for e in lrd.protocolo_de(m, mundo).ensayos:
            if e["previo"] or e["anulado"] or not e["m"]:
                continue
            n["validas"] += 1
            if not e["censurada"]:
                continue
            n["censuradas"] += 1
            desde = e["elecciones"][-1]["t"] + 1 if e["elecciones"] else e["inicio_respuesta"]
            tr = [z for z in reg if z[0] == e["ensayo"] and z[1] > desde]
            alt = sum(tr[i][2] and tr[i - 1][2] and tr[i][3] == tr[i - 2][3] != tr[i - 1][3] for i in range(2, len(tr)))
            if alt > len(tr) / 2:
                n["giran"].append({"ensayo": e["ensayo"], "k": e["k"], "d": e["d"], "con_sucesos": e.get("con_sucesos"), "R": e["R"],
                                   "elecciones": len(e["elecciones"]), "latidos": len(tr), "alternan": alt})
        respuestas.append(n)
        return r
    lab.vida_ida = vida_ida


@atexit.register
def volcar():
    for v in vidas:
        cierra(v)
    r = {"arbol": RAIZ, "regla": "nueva" if NUEVA else "vieja", "argumentos": sys.argv, "vidas": len(vidas), **cuentas,
         "regla_distinta_de_la_esperada": cuentas["regla_distinta_de_la_esperada"],
         "latidos_con_la_condicion": sum(len(v["condicion"]) for v in vidas), "latidos_que_compiten": sum(len(v["compiten"]) for v in vidas),
         "rachas": dict(sorted(rachas.items()))}
    if respuestas:
        r.update(respuestas={q: sum(n[q] for n in respuestas) for q in ("validas", "censuradas")}, vidas_respuestas=respuestas)
        r["respuestas"]["giran"] = sum(len(n["giran"]) for n in respuestas)
    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1)
    with gzip.open(SALIDA[:-5] + ".traza.json.gz", "wt", encoding="utf-8") as f:
        json.dump([{"t0": v["t0"], "traza": v["traza"], "condicion": sorted(v["condicion"])} for v in vidas], f)


sys.argv = [os.path.join(RAIZ, "herramientas", sys.argv[2])] + sys.argv[3:]
runpy.run_path(sys.argv[0], run_name="__main__")
