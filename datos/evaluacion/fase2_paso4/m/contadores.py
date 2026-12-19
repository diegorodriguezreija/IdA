"""Contadores de solo lectura de la consolidación (fase 2, paso 4). Como los del paso 3 (``fase2_paso3/contadores.py``), pero
cada lectura se compara con la misma **sin los sucesos de más de 150 latidos**, que es lo que añade este paso:

- lugares, destino, cosa, recordadas, compite_nulo y umbral: latidos, con el significado del paso 3 (umbral debe ser 0);
- repasos; repasos sin calma, de algo no valioso o dormido, y latidos con más de uno (deben ser 0);
- repasos_fuera_de_E6: latidos con repaso en los que, al llegar S2 a la condición de E6, faltaba potencia o había recuerdos
  evocados (0: la condición del paso equivale a la de E6);
- espera_repaso: latidos desde cada suceso valioso hasta su primer repaso (p50, p90, y cuántos no llegan a tener ninguno);
- sucesos por resultado, los que salen y el máximo guardado.

Uso: contadores.py <salida.json> <herramienta>.py <argumentos>   (``IDA_RAIZ``: el árbol que se mide)"""
import atexit
import collections
import json
import os
import runpy
import sys

RAIZ = os.environ.get("IDA_RAIZ") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "herramientas")]
import ida.s1.comun as comun  # noqa: E402
from ida.core.memoria.memoria_episodica import MemoriaEpisodica  # noqa: E402
from ida.nucleo.memoria.episodios import VALIOSO, Episodios  # noqa: E402
from ida.s1.reaccionar.estrategias import alimentarse as mod_alimentarse  # noqa: E402
from ida.s1.sentir.valoracion import Valoracion  # noqa: E402
from ida.s2.sentir.recuerdo import Recuerdo  # noqa: E402

latidos, cuentas, apagado, esperas, ahora_es = collections.defaultdict(set), collections.Counter(), [False], [], [None]
vivas = {}                                # guarda cada memoria: sin esto Python reutiliza su id en la vida siguiente


def K(ctx):
    return vivas.setdefault(id(ctx.memoria), (len(vivas), ctx.memoria))[0], ctx.latido


def sin(f, *a):
    apagado[0] = True
    try:
        return f(*a)
    finally:
        apagado[0] = False


def comparado(nombre, f):
    def g(cls, ctx, *a):
        r = f(cls, ctx, *a)
        if not apagado[0] and r != sin(f, cls, ctx, *a):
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
_act, _repasar, _sale, _apr = Episodios.activaciones, Episodios.repasar, Episodios._sale, MemoriaEpisodica.aprender


def activaciones(self, relacion, vistas, ahora, deseada):
    if apagado[0]:
        todos = self.ultimo
        self.ultimo = {i: e for i, e in todos.items() if ahora - e.latido <= 150}
        try:
            return _act(self, relacion, vistas, ahora, deseada)
        finally:
            self.ultimo = todos
    r = _act(self, relacion, vistas, ahora, deseada)
    if any(e.resultado != VALIOSO and vistas.get(e.id) == e.clase and any(c == e.clase for c, _, _ in r.values()) for e in self.ultimo.values()):
        latidos["compite_nulo"].add(K(ahora_es[0]))
    return r


def repasar(self):
    e = _repasar(self)
    if e is not None:
        ctx = ahora_es[0]
        cuentas["repasos"] += 1
        cuentas["repasos_sin_calma"] += ctx.soma.afecto.name != "CALMA"
        cuentas["repasos_dormido"] += bool(ctx.soma.dormido)
        cuentas["repasos_de_no_valiosos"] += e.resultado != VALIOSO
        cuentas["latidos_con_mas_de_un_repaso"] += K(ctx) in latidos["con_repaso"]
        latidos["con_repaso"].add(K(ctx))
        if self.repasos[e.id] == 1:
            esperas.append(ctx.latido - e.latido)
    return e


def sale(self, e):
    cuentas["salen"] += 1
    _sale(self, e)


def aprender(self, ctx):
    s, ahora_es[0] = ctx.memoria.seccion("episodios"), ctx
    antes = s.sucesos[-1] if s.sucesos else None
    _apr(self, ctx)
    if s.sucesos and s.sucesos[-1] is not antes:
        cuentas["suceso_" + s.sucesos[-1].resultado] += 1
    cuentas["maximo_guardados"] = max(cuentas["maximo_guardados"], s.maximo)
    cuentas["latidos"] += 1
    cuentas["latidos_en_calma"] += ctx.soma.afecto.name == "CALMA"


Episodios.activaciones, Episodios.repasar, Episodios._sale, MemoriaEpisodica.aprender = activaciones, repasar, sale, aprender
_recuerdo, _reac = Recuerdo.activa, Valoracion.reactiva


def recuerdo(self, ctx):
    o = ctx.onda
    if K(ctx) in latidos["con_repaso"] and (o.ev("Recuerdo") or o.potencia_restante() < 0.5 * o.potencia_max):
        cuentas["repasos_fuera_de_E6"] += 1
    _recuerdo(self, ctx)


def reactiva(self, ctx):
    _reac(self, ctx)
    if "nutritivo" not in ctx.perfil.rasgos_declarados:
        for p in ctx.onda.ev("Exterocepcion").values():
            if p.rasgo("lugar") < 0.5 and p.rasgo("nutritivo") not in (0.0, self.VALOR_NUTRITIVO):
                latidos["umbral"].add(K(ctx))


Recuerdo.activa, Valoracion.reactiva = recuerdo, reactiva


@atexit.register
def volcar():
    e = sorted(esperas)
    r = {k: len(latidos[k]) for k in ("lugares", "destino", "cosa", "recordadas", "compite_nulo", "umbral")}
    r.update({k: 0 for k in ("repasos_sin_calma", "repasos_dormido", "repasos_de_no_valiosos", "latidos_con_mas_de_un_repaso", "repasos_fuera_de_E6")})
    r.update(cuentas, espera_repaso={"p50": e[len(e) // 2], "p90": e[int(.9 * len(e))]} if e else None,
             valiosos_sin_repaso=cuentas["suceso_" + VALIOSO] - len(e), argumentos=sys.argv[1:])
    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1)


SALIDA = sys.argv[1]
sys.argv = [os.path.join(RAIZ, "herramientas", sys.argv[2])] + sys.argv[3:]
runpy.run_path(sys.argv[0], run_name="__main__")
