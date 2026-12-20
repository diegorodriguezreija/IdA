"""Contadores de solo lectura de la memoria episódica (fase 2, paso 3, punto 5). Envuelve métodos en este proceso, sin
cambiar lo que devuelven, y ejecuta una herramienta. Cada lectura se compara con la misma sin los episodios:

- lugares: latidos en que los episodios cambian el valor con que compiten los lugares (``Valoracion.orden_lugares``);
- destino: latidos en que cambian el lugar elegido (``_destino_comida``);
- cosa: latidos en que cambian el valor de una cosa (``Valoracion.orden_cosa``);
- recordadas: latidos en que añaden o cambian algo que no se ve (``Valoracion.recordadas``);
- compite_nulo: latidos en que un suceso no valioso compite con uno valioso de su clase;
- umbral: latidos en que cambia el ``nutritivo`` de alguna cosa (debe ser 0);
- sucesos por resultado, caducados, y el máximo de sucesos guardados.

Uso (desde la raíz): contadores.py <salida.json> herramientas/<herramienta>.py <argumentos>
"""
import atexit
import collections
import json
import os
import runpy
import sys

RAIZ = os.environ.get("IDA_RAIZ") or os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, RAIZ)
import ida.s1.comun as comun  # noqa: E402
from ida.core.memoria.memoria_episodica import MemoriaEpisodica  # noqa: E402
from ida.nucleo.memoria.episodios import VALIOSO, Episodios  # noqa: E402
from ida.s1.reaccionar.estrategias import alimentarse as mod_alimentarse  # noqa: E402
from ida.s1.sentir.valoracion import Valoracion  # noqa: E402

latidos, cuentas, maximo, apagado = collections.defaultdict(set), collections.Counter(), [0], [False]
vivas = {}                                # guarda cada memoria: sin esto Python reutiliza su id en la vida siguiente (F2-21)


def vida(x):
    return vivas.setdefault(id(x), (len(vivas), x))[0]


K = lambda ctx: (vida(ctx.memoria), ctx.latido)  # noqa: E731
_epis = Valoracion._episodicas.__func__
Valoracion._episodicas = classmethod(lambda cls, ctx: {} if apagado[0] else _epis(cls, ctx))


def sin(f, *a):
    apagado[0] = True
    try:
        return f(*a)
    finally:
        apagado[0] = False


def comparado(nombre, f, igual=lambda a, b: a == b):
    def g(cls, ctx, *a):
        r = f(cls, ctx, *a)
        if not apagado[0] and not igual(r, sin(f, cls, ctx, *a)):
            latidos[nombre].add(K(ctx))
        return r
    return classmethod(g)


for metodo, nombre in (("orden_lugares", "lugares"), ("orden_cosa", "cosa"), ("recordadas", "recordadas")):
    setattr(Valoracion, metodo, comparado(nombre, getattr(Valoracion, metodo).__func__))
_dest = comun._destino_comida


def destino(ctx):
    r = _dest(ctx)
    if not apagado[0]:
        s = sin(_dest, ctx)
        if (r and r.id) != (s and s.id):
            latidos["destino"].add(K(ctx))
    return r


comun._destino_comida = mod_alimentarse._destino_comida = destino
_act = Episodios.activaciones


def activaciones(self, relacion, vistas, ahora, deseada):
    r = _act(self, relacion, vistas, ahora, deseada)
    for e in self.ultimo.values():
        if e.resultado != VALIOSO and vistas.get(e.id) == e.clase and any(c == e.clase for c, _, _ in r.values()):
            latidos["compite_nulo"].add((vida(self), ahora))
    return r


Episodios.activaciones = activaciones
_apr, _sale = MemoriaEpisodica.aprender, Episodios._sale


def aprender(self, ctx):
    s = ctx.memoria.seccion("episodios")
    antes = s.sucesos[-1] if s.sucesos else None
    _apr(self, ctx)
    if s.sucesos and s.sucesos[-1] is not antes:
        cuentas["suceso_" + s.sucesos[-1].resultado] += 1
    maximo[0] = max(maximo[0], len(s.sucesos))
    cuentas["latidos"] += 1


def sale(self):
    cuentas["caducados_o_desplazados"] += 1
    _sale(self)


MemoriaEpisodica.aprender, Episodios._sale = aprender, sale
_reac = Valoracion.reactiva


def reactiva(self, ctx):
    _reac(self, ctx)
    if "nutritivo" not in ctx.perfil.rasgos_declarados:
        for p in ctx.onda.ev("Exterocepcion").values():
            if p.rasgo("lugar") < 0.5 and p.rasgo("nutritivo") not in (0.0, self.VALOR_NUTRITIVO):
                latidos["umbral"].add(K(ctx))


Valoracion.reactiva = reactiva


@atexit.register
def volcar():
    r = {k: len(latidos[k]) for k in ("lugares", "destino", "cosa", "recordadas", "compite_nulo", "umbral")}
    r.update(cuentas, maximo_guardados=maximo[0], argumentos=sys.argv[1:])
    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1)
    print("[contadores]", json.dumps(r, ensure_ascii=False), file=sys.stderr)


SALIDA, herramienta = sys.argv[1], os.path.join(RAIZ, sys.argv[2])
sys.argv = [herramienta] + sys.argv[3:]
sys.path.insert(0, os.path.dirname(herramienta))
runpy.run_path(herramienta, run_name="__main__")
