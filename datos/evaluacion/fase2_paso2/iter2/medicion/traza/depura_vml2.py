import sys
RAIZ = "F:/code/IdA"; sys.path.insert(0, RAIZ); sys.path.insert(0, RAIZ + "/herramientas")
import collections, laboratorio as lab, laboratorio_rd as lrd
from ida.nucleo.azar import Azar
from ida.s1.comun import _al_alcance
from ida.s1.reaccionar.estrategias.alimentarse import Alimentarse
espec = lrd.leer_espec("minigrid"); m = lrd.crear_mundo(espec, "minigrid"); c = collections.Counter()
def al(o, onda):
    proto = lrd.protocolo_de(m, "minigrid")
    if proto.fila is None or proto.fila["previo"] or proto.fase != "respuesta": return
    alc, _ = _al_alcance(o._ctx)
    if alc: c[Alimentarse()._vale_mas_lejos(o._ctx, alc[0])] += 1
try:
    lab.vida_ida(m, Azar(32).derivar(1), espec, plazo=40, al_latir=al, linaje="MiniGrid")
finally:
    m.cerrar()
print("vale más lejos (latidos de la respuesta con algo al alcance):", dict(c))
