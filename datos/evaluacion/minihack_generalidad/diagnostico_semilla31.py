import sys, collections
sys.path.insert(0, "herramientas")
from evaluar_minigrid import _origen
from evaluar_minihack import EQUILIBRADO
from ida.core.latido import Organismo
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.sistemas import crear_sistemas
from ida.mundos.minihack import MundoMiniHack
def vida(t, manual, k):
    m = MundoMiniHack(entorno=t, manual=manual); az = Azar(31).derivar(k); m.reiniciar(az.semilla)
    mem = Memoria(m.perfil.memoria)
    if manual: mem.aplicar_manual(m.manual())
    org = Organismo(m, crear_sistemas(), Arquetipo(linaje="MiniHack", **EQUILIBRADO), mem, az, con_experiencia=True); org.ops_por_ms = 40
    orig = collections.Counter(); ult = collections.deque(maxlen=6)
    def an(o, onda):
        a = onda.ef("Accion").get("Accion")
        if a is None: return
        s = _origen(onda, a); orig[s] += 1; ult.append((m.t, s, str(a.carga.get("objetivo")), str(a.carga.get("motivo",""))[:70]))
    org.vivir(20 * 300 if "Room" in t else 20*200 if "Key" in t else 2000, al_latir=an)
    d = m.diagnostico()
    print(f"== {t[9:22]} manual={manual} ep{k}: {d['causa_fin'] or 'atasco'} pasos {d['pasos']} coger {d['coger']} aplicar {d['aplicar']} llave {d['primera_llave']} ataques {d['ataques']} daño {d['dano']}")
    print("   origen:", orig.most_common(6)); print("   últimas:", list(ult)[-4:])
    if not d['causa_fin']: print(m.vista())
    m.cerrar()
for k in (1,2,3,4):
    vida("MiniHack-Room-Monster-15x15-v0", True, k)
for k in (1,2,3):
    vida("MiniHack-KeyRoom-S5-v0", True, k); vida("MiniHack-KeyRoom-S5-v0", False, k)
vida("MiniHack-Memento-Short-F2-v0", False, 1)
