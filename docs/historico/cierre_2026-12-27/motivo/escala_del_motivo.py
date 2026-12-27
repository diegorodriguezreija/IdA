import sys,os; os.chdir('/home/claude/hmot'); sys.path[:0]=['/home/claude/hmot']
import dataclasses,collections,numpy as np
from concurrent.futures import ProcessPoolExecutor
from ida.core.latido import Organismo
from ida.core.memoria.valor_actos import ValorActos as V
from ida.mundos.crafter import MundoCrafter
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.sistemas import crear_sistemas
P=[]; _t=V._td
def td(self,ctx,sec,acto,ras,r,sig,cortar=False):
    q=ctx.onda.notas.get("motivo"); P.append((acto,r,(q or {}).get("extra",0.0),tuple(ras))); return _t(self,ctx,sec,acto,ras,r,sig,cortar)
V._td=td
def lin(a):
    (regla,esc),l=a; V.MOTIVO=regla; V.ESCALA_MOTIVO=esc; m=MundoCrafter(vista="oficial",longitud=10000); m.perfil=dataclasses.replace(m.perfil,nucleo="v2",nucleo_sin=("familiaridad",))
    b,leg=Azar(7041).derivar(l),{}; C=collections.Counter(); D=[];M=[];W=[]
    for g in range(1,31):
        az=b.derivar(g); m.reiniciar(az.semilla%(2**31-1)); mem=Memoria(m.perfil.memoria)
        if leg: mem.heredar(leg,m.perfil.mecanismos.tasa_herencia)
        o=Organismo(m,crear_sistemas(m.perfil),Arquetipo(),mem,az); o.ops_por_ms=40.; P.clear(); ant=[None]
        A=[]
        def ver(_,w):
            r=w.ev("Repertorio").get("repertorio"); e=w.notas.get("elegido")
            if r is not None and e and g>15:
                ra=r.carga["rasgos"]; sed=[x for x in ra if x.startswith("siento:")]
                C["|".join(sorted(sed))]+=1
                if "siento:sed" in ra or "siento:bebida" in ra:
                    k="junto" if any(x in("junto:agua","junto:water") for x in ra) else "veo" if any(x in("veo:agua","veo:water") for x in ra) else "no"
                    C["SED",k]+=1; C["SED",k,"agua" if e.split(":")[-1] in("agua","water") else "otro"]+=1; 
                    if k!="no": C["ACT",e]+=1
        n=o.vivir(1000,ver); leg=mem.legado(o.ciclo)
        if g>15:
            L=m.logros(); C['vidas']+=1; C['mesa']+='place_table' in L; C['bebe']+='collect_drink' in L; C['latidos']+=n; C['logros']+=len(L); C['espada']+='make_wood_sword' in L; C['duerme']+='wake_up' in L
            D+= [r for a,r,x,_ in P if a.split(":")[-1] in("agua","water") and r>0.02 and not x]; M+=[x for *_,x,_ in P if x>0]
    W=[abs(v) for v in leg["valor_actos"].values()]
    return C,D,M,max(W)
if __name__=="__main__":
    with ProcessPoolExecutor(2) as p:
        for regla in(("",1.),("necesidad",1.),("necesidad",.2)):
            R=list(p.map(lin,[(regla,l) for l in range(1,9)])); C=sum((r[0] for r in R),collections.Counter()); D=sum((r[1] for r in R),[]); M=sum((r[2] for r in R),[])
            print("== motivo",regla); v=C["vidas"]; print({k:round(C[k]/v,2) for k in("mesa","espada","bebe","duerme","logros","latidos")}); print("beber paga: n",len(D),"mediana",np.round(np.median(D) if D else 0,3)); print("motivo paga: n",len(M),"mediana",np.round(np.median(M) if M else 0,3),"max",max(M or [0]))
            print("peso mayor",round(np.mean([r[3] for r in R]),3)); print({str(k):v for k,v in C.items() if isinstance(k,tuple) and k[0]=="SED"}); print([ (k[1],v) for k,v in C.most_common() if isinstance(k,tuple) and k[0]=="ACT"][:10]); print([(k,v) for k,v in C.most_common() if isinstance(k,str)][:8],flush=True)
