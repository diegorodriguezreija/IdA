import sys,dataclasses,time; sys.path.insert(0,sys.argv[1])
from collections import Counter
from multiprocessing import Pool
from ida.mundos import cargar
from ida.core.latido import Organismo
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.sistemas import crear_sistemas
K=("place_table","make_wood_pickaxe","make_wood_sword","wake_up","defeat_zombie","collect_wood")
from ida.core.actuar.tribunal_v2 import TribunalV2 as T
import os
def lin(a):
    v,l=a; T.TEMPERATURA=0.003 if v=='calma' else 0.03; os.environ['MIEDO']='A' if v=='calma' else ''; m=cargar("crafter")(); m.perfil=dataclasses.replace(m.perfil,nucleo="v2",nucleo_sin={"hoy":(),"calma":(),"propia":("familiaridad",),"sin aprender":("aprender",)}[v]); A={}; P=[]
    for g in range(1,41):
        a=Azar(7069).derivar(l).derivar(g); m.reiniciar(a.semilla%(2**31-1)); me=Memoria(m.perfil.memoria); A and me.heredar(A,m.perfil.mecanismos.tasa_herencia)
        O=Organismo(m,crear_sistemas(m.perfil),Arquetipo(),me,a); O.ops_por_ms=40.; n=O.vivir(1000); A=me.legado(O.ciclo); P.append((n,m.logros()))
    return P
if __name__=="__main__":
    with Pool(2) as p:
        for v in ("hoy","calma"):
            t=time.time(); R=p.map(lin,[(v,l) for l in range(1,11)],chunksize=1)
            f=lambda a,b:(round(sum(x[0] for r in R for x in r[a:b])/(10*(b-a))),{k:round(100*sum(k in x[1] for r in R for x in r[a:b])/(10*(b-a))) for k in K},round(sum(len(x[1]) for r in R for x in r[a:b])/(10*(b-a)),2))
            print(v,'latidos por linaje 21-40',[round(sum(x[0] for x in r[20:])/20) for r in R],"| 1-10:",f(0,10),"| 21-40:",f(20,40),f"{time.time()-t:.0f}s",flush=True)
