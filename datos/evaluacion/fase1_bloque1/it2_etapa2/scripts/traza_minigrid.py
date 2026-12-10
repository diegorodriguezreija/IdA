"""Etapa 2 (diagnóstico, solo lectura): traza por latido de un episodio de MiniGrid, con la semilla del evaluador
(Azar(semilla).derivar(k)). Uso: traza_minigrid.py RAIZ ENTORNO EPISODIO [--sin-manual] [--sin-primer-contacto] [--desde N]"""
import json, sys
raiz, entorno, ep = sys.argv[1], sys.argv[2], int(sys.argv[3])
sys.path.insert(0, raiz); sys.path.insert(0, raiz + "/herramientas")
from ida.nucleo.azar import Azar
from ida.core.latido import Organismo
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.sistemas import crear_sistemas
from ida.mundos.minigrid import MundoMiniGrid
from ida.nucleo.vocabulario import Relacion
import evaluar_minigrid as ev
if "--sin-primer-contacto" in sys.argv:
    from ida.s1.reaccionar.estrategias.alimentarse import Alimentarse
    Alimentarse.PRIMER_CONTACTO = False
m = MundoMiniGrid(entorno=entorno)
azar_k = Azar(31).derivar(ep)
m.reiniciar(azar_k.semilla)
_prims = []
_orig = m.ejecutar_primitivas
def _ejec(ps):
    antes = m.diagnostico()["pasos"]
    ef = _orig(ps)
    _prims.append({"prims": list(ps), "pasos": (antes, m.diagnostico()["pasos"]), "juicio": getattr(ef, "juicio", None)})
    return ef
m.ejecutar_primitivas = _ejec
mem = Memoria(m.perfil.memoria)
if "--sin-manual" not in sys.argv:
    mem.aplicar_manual(m.manual())
org = Organismo(m, crear_sistemas(), Arquetipo(linaje="MiniGrid", **ev.EQUILIBRADO), mem, azar_k, con_experiencia=True)
org.ops_por_ms = 40
filas = []
def anotar(o, onda):
    acc = onda.ef("Accion").get("Accion")
    c = acc.carga if acc is not None else {}
    ali = [p.carga.get("paso") for p in onda.estrategias.values() if p.carga.get("nombre") == "alimentarse"]
    objetos = {p.id: (p.carga.get("clase"), round(p.rasgo("proximidad"), 2), round(p.rasgo("agente"), 2), round(p.rasgo("nutritivo"), 2))
               for p in onda.ev("Objeto").values()} if hasattr(onda, "ev") else {}
    ej = onda.reactiva.ef.get("Ejecucion", {}) if hasattr(onda.reactiva, "ef") else {}
    d = m.diagnostico()
    filas.append({"latido": o.ciclo, "paso": d["pasos"], "pos": d["pos"], "origen": ev._origen(onda, acc) if acc is not None else "",
                  "verbo": getattr(c.get("verbo"), "value", c.get("verbo")), "sobre": c.get("objetivo") or c.get("sujeto"), "clase": c.get("clase"),
                  "motivo": c.get("motivo"), "alimentarse": ali, "alimentacion": round(o.soma.alimentacion, 1),
                  "objetos": objetos, "ejecutado": _prims[-1] if _prims else None})
    _prims.clear()
org.vivir(ev.LATIDOS_POR_PASO * int(m.diagnostico()["max_pasos"]), al_latir=anotar)
d = m.diagnostico()
print(json.dumps({"entorno": entorno, "episodio": ep, "causa": d["causa_fin"], "pasos": d["pasos"], "exito": d["exito"],
                  "saber": [p.texto(org.ciclo) for p in mem.saber.values() if p.relacion == Relacion.NUTRITIVO],
                  "filas": filas}, ensure_ascii=False, default=str))
m.cerrar()
