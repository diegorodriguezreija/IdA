import sys,dataclasses,time,os; os.chdir('/home/claude/hrumbo'); sys.path.insert(0,'/home/claude/hrumbo')
from multiprocessing import Pool
from collections import Counter
import numpy as np
from ida.nucleo.azar import Azar
from examen.comun import POR_CLAVE
import examen.medir as M
from herramientas.arnes.medicion import crear_mundo, preparar_perfil
from ida.core.actuar.tribunal_v2 import TribunalV2 as T
from ida.s2.reaccionar.valor_llevado import ValorLlevado as V

from ida.core.memoria.valor_actos import ValorActos as A_
S={"e":0.043}
_td=A_._td
def td(self,*a,**k):
    e=_td(self,*a,**k); S["e"]+=(abs(e)-S["e"])*0.001; T.TEMPERATURA=max(0.002,min(0.03,0.7*S["e"])); return e
A_._td=td
def lin(a):
    S['e']=0.043
    t,(te,cu,mi),l,G,B0=a; os.environ['MIEDO']='A' if mi else ''; T.TEMPERATURA=te; V.CURIOSIDAD=cu
    m=crear_mundo(t,contrato=2); m.perfil=preparar_perfil(m.perfil,nucleo="v2",ablaciones=()); B=Azar(B0); A={}; P=[]; C=Counter()
    for g in range(1,G+1):
        x,A=M._ejecutar_vida_ida(m,POR_CLAVE["ida_sin_manual"],B.derivar(10000*l+g),A,40.); P.append(x["pasos"] if t=="pradera" else 100.*x["exito"])
        if t=="pradera" and g>G//2: C[m.env.causa_muerte or "viva"]+=1
    C['T_x1e4']=round(1e4*T.TEMPERATURA); m.cerrar(); return P,C
if __name__=="__main__":
    B0=int(sys.argv[1]); VS=[tuple(map(float,v.split(":"))) for v in sys.argv[3].split(",")]
    rng=np.random.default_rng(0); ic=lambda d:[round(float(q),1) for q in np.percentile([rng.choice(d,len(d)).mean() for _ in range(4000)],[2.5,97.5])]
    with Pool(2) as p:
        for s in sys.argv[2].split(","):
            t,n,G=s.split(":"); n=int(n);G=int(G); F={}
            for v in VS:
                t0=time.time(); R=p.map(lin,[(t,v,l,G,B0) for l in range(1,n+1)],chunksize=1); X=np.array([r[0] for r in R],float); F[v]=X[:,G//2:].mean(1); d=F[v]-F[VS[0]]
                C=sum((r[1] for r in R),Counter()); print(f"{t:30} T{v[0]} C{v[1]} M{v[2]} decenas",[round(float(X[:,i:i+10].mean())) for i in range(0,G,10)],f"final {F[v].mean():.1f} -hoy {d.mean():.1f} {ic(d)}",dict(C) if C else "",f"{time.time()-t0:.0f}s",flush=True)
    print("FIN")
