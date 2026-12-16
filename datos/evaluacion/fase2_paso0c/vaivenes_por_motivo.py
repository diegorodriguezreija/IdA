"""Fase 2, paso 0c (información del INFORME, §4): los vaivenes de toda la vida en Dynamic-Obstacles-8x8, por el par de
motivos de los dos latidos (giro solo deshecho en el latido siguiente en la misma casilla, definición de 0b). Solo
lectura, el mismo bucle que ``traza_minigrid.py`` (manual, Equilibrado, plazo lógico 40). Uso:

    vaivenes_por_motivo.py ARBOL SEMILLA EPISODIOS
"""
import sys, collections
RAIZ = sys.argv[1]; sys.path.insert(0, RAIZ); sys.path.insert(0, RAIZ + "/herramientas")
from ida.core.latido import Organismo
from ida.mundos.minigrid import MundoMiniGrid
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.sistemas import crear_sistemas
from laboratorio import EQUILIBRADO
m = MundoMiniGrid(entorno="MiniGrid-Dynamic-Obstacles-8x8-v0"); base = Azar(int(sys.argv[2]))
pares = collections.Counter(); destinos = collections.Counter(); sin_accion = 0; total = 0
for k in range(int(sys.argv[3])):
    az = base.derivar(k + 1); m.reiniciar(az.semilla)
    mem = Memoria(m.perfil.memoria); mem.aplicar_manual(m.manual())
    org = Organismo(m, crear_sistemas(), Arquetipo(linaje="MiniGrid", **EQUILIBRADO), mem, az, con_experiencia=True)
    org.ops_por_ms = 40.0
    lat = []
    def al(o, onda, lat=lat):
        a = onda.ef("Accion").get("Accion"); env = m._base
        lat.append((tuple(env.agent_pos), (a.carga.get("motivo") or "").split(" (")[0] if a else None,
                    list(a.carga.get("primitivas") or []) if a else [], a.carga.get("objetivo") if a else None))
    org.vivir(20 * int(m.diagnostico()["max_pasos"]), al_latir=al)
    for x, y in zip(lat, lat[1:]):
        total += 1
        if x[0] == y[0] and len(x[2]) == 1 and len(y[2]) == 1 and {x[2][0], y[2][0]} == {"left", "right"}:
            pares[(x[1], y[1])] += 1
            destinos["mismo motivo" if x[1] == y[1] else "motivos distintos"] += 1
    sin_accion += sum(1 for l in lat if not l[2])
m.cerrar()
print("vaivenes por par de motivos:", pares.most_common(8)); print(dict(destinos)); print("latidos sin primitivas:", sin_accion, "de", total)
