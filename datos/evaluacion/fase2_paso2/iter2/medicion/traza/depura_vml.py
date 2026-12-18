import os, sys
RAIZ = "F:/code/IdA"; sys.path.insert(0, RAIZ); sys.path.insert(0, RAIZ + "/herramientas")
import laboratorio as lab, laboratorio_rd as lrd
from ida.nucleo.azar import Azar
from ida.s1.comun import _al_alcance, _destino_comida, _yo
espec = lrd.leer_espec("minigrid"); m = lrd.crear_mundo(espec, "minigrid"); n = [0]
def al(o, onda):
    proto = lrd.protocolo_de(m, "minigrid")
    if proto.fila is None or proto.fila["previo"] or proto.fase != "respuesta" or n[0] > 3: return
    ctx = o._ctx; alc, _ = _al_alcance(ctx); dest = _destino_comida(ctx)
    if alc and dest is not None and dest.rasgo("nutritivo") > 0.6:
        c = alc[0]; print("claves", list(c.carga), "en ev", list(onda.ev("Exterocepcion")[c.id].carga) if c.id in onda.ev("Exterocepcion") else None, onda.ev("Exterocepcion").get(c.id, c).carga.get("datos")); aqui = _yo(ctx); pos = c.carga.get("datos", {}).get("pos")
        print("con_espacio", ctx.espacio.con_espacio, "aqui", aqui, "pos", pos, "d", ctx.espacio.distancia(aqui, tuple(pos)) if aqui is not None and pos else None,
              "alcance", ctx.perfil.escala.alcance_gradiente, "cerca", c.id, c.carga.get("rasgos"), "dest", dest.id, dest.carga.get("rasgos"),
              "ctx es o._ctx de este latido?", ctx.onda is onda)
        n[0] += 1
try:
    lab.vida_ida(m, Azar(32).derivar(1), espec, plazo=40, al_latir=al, linaje="MiniGrid")
finally:
    m.cerrar()
