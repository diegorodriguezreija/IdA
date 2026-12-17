import sys
sys.path.insert(0,"F:/code/tmp/fase2_paso0b/wt_diag")
from ida.mundos import cargar
from ida.nucleo.azar import Azar
m=cargar("crafter")(vista="oficial",longitud=300,manual="estricto")
m.reiniciar(Azar(31).derivar(1).semilla,longitud=300)
w=m.env._world
for y in range(42,52):
    print(y, "".join({"water":"~","grass":".","sand":":","tree":"T","stone":"#","path":"_"}.get(w[(x,y)][0],"?") for x in range(27,40)))
print("x de 27 a 39; jugador oscila entre (32,47) y (33,47)")
