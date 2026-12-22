import sys
sys.path.insert(0, "herramientas")
from evaluar_minigrid import _origen
from evaluar_minihack import EQUILIBRADO
from ida.core.latido import Organismo
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.sistemas import crear_sistemas
from ida.mundos.minihack import MundoMiniHack
m = MundoMiniHack(entorno="MiniHack-KeyRoom-S5-v0", manual=True); az = Azar(31).derivar(1); m.reiniciar(az.semilla)
print(m.vista())
orig = m.ejecutar_primitivas
def envuelta(prims):
    ef = orig(prims); print("   prims", prims, "pos", m._pos(), "orient", m.orientacion, "inv", m._inventario(), "juicio-medidas delante", ef.medidas["delante_antes"], ef.medidas["delante_despues"]); return ef
m.ejecutar_primitivas = envuelta
mem = Memoria(m.perfil.memoria); mem.aplicar_manual(m.manual())
org = Organismo(m, crear_sistemas(), Arquetipo(linaje="MiniHack", **EQUILIBRADO), mem, az, con_experiencia=True); org.ops_por_ms = 40
def an(o, onda):
    a = onda.ef("Accion").get("Accion")
    if a is not None and a.carga.get("verbo").value in ("COGER", "USAR"):
        print(o.ciclo, "t", m.t, _origen(onda, a), a.carga.get("objetivo"), "pos", m._pos(), str(a.carga.get("motivo"))[:80])
org.vivir(1500, al_latir=an)
