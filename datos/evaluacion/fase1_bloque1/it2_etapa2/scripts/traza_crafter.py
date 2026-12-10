"""Etapa 2 (diagnóstico): un episodio de Crafter como en evaluar_crafter (semilla Azar(31).derivar(ep), sin herencia,
Equilibrado, vista oficial, manual estricto, plazo lógico 40). Resume las pruebas del primer contacto y el hambre.
Uso: traza_crafter.py RAIZ EPISODIO"""
import json, sys
from collections import Counter
raiz, ep = sys.argv[1], int(sys.argv[2])
sys.path.insert(0, raiz); sys.path.insert(0, raiz + "/herramientas")
from ida.nucleo.azar import Azar
from ida.core.latido import Organismo
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.sistemas import crear_sistemas
from ida.mundos import cargar
import evaluar_crafter as ev
C = cargar("crafter")
m = C(vista="oficial", longitud=10000, manual="estricto")
azar_g = Azar(31).derivar(ep)
mem = Memoria(m.perfil.memoria); mem.aplicar_manual(m.manual())
m.reiniciar(azar_g.semilla, longitud=10000)
org = Organismo(m, crear_sistemas(), Arquetipo(linaje="Crafter", **ev.PERFILES["Equilibrado"]), mem, azar_g, con_experiencia=True)
org.ops_por_ms = 40
probes, origenes, hambre_bajo = [], Counter(), []
def anotar(o, onda):
    a = onda.reactiva.ef.get("Accion", {}).get("Accion")
    if a is None: return
    c = a.carga; mot = str(c.get("motivo", ""))
    est_id = (c.get("origen") or {}).get("estrategia", "")
    est = onda.estrategias.get(est_id) if est_id else None
    nombre = est.carga.get("nombre") if est is not None else str(est_id).split(":")[0]
    v = getattr(c.get("verbo"), "value", c.get("verbo"))
    origenes[f"{nombre} · {v}"] += 1
    if mot.startswith("probar "):
        probes.append((o.ciclo, c.get("clase"), round(o.soma.alimentacion, 1)))
    if o.soma.alimentacion < 30:
        hambre_bajo.append((o.ciclo, f"{nombre} · {v}", c.get("clase"), mot[:60]))
org.vivir(10000, al_latir=anotar)
print(json.dumps({"episodio": ep, "pasos": int(m.t), "vivo": org.soma.esta_vivo, "causa": org.causa_muerte,
                  "probes": probes, "clases_probadas": Counter(p[1] for p in probes), "origenes": origenes.most_common(12),
                  "con_hambre_por_estrategia": Counter(h[1] for h in hambre_bajo).most_common(8),
                  "con_hambre_ultimos": hambre_bajo[-12:],
                  "nutritivo": [p.texto(org.ciclo) for p in mem.saber.values() if p.relacion.name == "NUTRITIVO"]}, ensure_ascii=False, default=str))
