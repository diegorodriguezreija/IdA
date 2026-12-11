import sys, os
sys.path.insert(0, os.getcwd()); sys.path.insert(0, os.path.join(os.getcwd(), "herramientas"))
import evaluar_minigrid as em
from ida.nucleo.memoria import proposiciones as P, Memoria
if "acum" in sys.argv[3:]: P.Proposicion.PREVIO_SIN_ACUMULAR = False
_h = Memoria.heredar
def heredar(self, legado, tasa=1.0):
    n = _h(self, legado, tasa)
    p = self.saber.get(("meta", P.Relacion.NUTRITIVO)); l = self.saber.get(("lava", P.Relacion.PELIGROSO))
    print("meta NUTRITIVO conf %.3f w_her %.3f | lava PELIGROSO conf %.3f" % (p.confianza if p else -1, p.w_her if p else -1, l.confianza if l else -1))
    return n
Memoria.heredar = heredar
from ida.mundos.minigrid.adaptador import cargar_manual
manual, _ = em.manual_ablacion(cargar_manual(), "falso")
em.evaluar_entorno("MiniGrid-LavaGapS7-v0", int(sys.argv[2]), int(sys.argv[1]), plazo_logico=40, quiet=True, manual=manual, herencia=True)
