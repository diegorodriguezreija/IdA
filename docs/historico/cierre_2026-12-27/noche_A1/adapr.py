import sys,os,json; os.chdir('/home/claude/hrumbo'); sys.path[:0]=['/home/claude/hrumbo','/tmp']
import medir_80 as Q, numpy as np, collections
from concurrent.futures import ProcessPoolExecutor
Q.BASE=int(sys.argv[1]); N=int(sys.argv[2]); Q.VIDAS=int(sys.argv[3]); W=sys.argv[4].split(','); 
Q.COND.update(rumbo={}, base=dict(sin=("rumbo",)), rumbo_sin_aprender=dict(sin=("aprender",)), rumbo_azar=dict(sin=Q.AZAR,exp=False,her=False))
from ida.core.actuar.tribunal_v2 import TribunalV2 as T
from ida.s2.reaccionar.valor_llevado import ValorLlevado as V
from ida.core.memoria.valor_actos import ValorActos as A_
T.TEMPERATURA=float(os.environ.get("TEMPE",0.03)); V.CURIOSIDAD=float(os.environ.get("CURI",0.5)); A_.ALFA=float(os.environ.get("ALFA",0.15)); A_.GAMMA=float(os.environ.get("GAM",0.97))

from ida.core.memoria.valor_actos import ValorActos as A_
S={"e":0.043}
_td=A_._td
def td(self,*a,**k):
    e=_td(self,*a,**k); S["e"]+=(abs(e)-S["e"])*0.001; T.TEMPERATURA=max(0.002,min(0.03,0.7*S["e"])); return e
A_._td=td
_L=Q.linaje
def linaje(a):
    S['e']=0.043; T.TEMPERATURA=0.03; return _L(a)
Q.linaje=linaje; linaje.__module__='__main__'
F=os.environ.get("FIJA")
if F:
    F=F.split(",")
    def fija(self,ctx,_o=T.reactiva):
        rep=ctx.onda.ev("Repertorio").get("repertorio")
        if rep is not None and not ctx.soma.dormido and self._ineludible(ctx) is None:
            for f in F:
                for a in rep.carga["actos"]:
                    if a["clave"]==f and not (f=="mover:menos:peligro" and "veo:lobo" not in rep.carga["rasgos"]):
                        ctx.onda.notas["elegido"]=f; return self._decidir(ctx,a["verbo"],a["objetivo"],a.get("clase",""),f,{}, {"acto":f},0.0)
        return _o(self,ctx)
    T.reactiva=fija
if __name__=="__main__":
    with ProcessPoolExecutor(2) as p:
        for w in W:
            k="puntos" if w=="snake" else "latidos"; D={}
            for c in sys.argv[5].split(','):
                R=list(p.map(Q.linaje,[(w,c,l) for l in range(1,N+1)])); h=Q.VIDAS*2//3
                X=np.array([[v[k] for v in r["vidas"]] for r in R],float); D[c]=X[:,h:].mean(1)
                A=collections.Counter(); C=collections.Counter()
                for r in R:
                    for v in r["vidas"][h:]: A.update(v["actos"]); C[str(v["causa"])]+=1
                n=sum(A.values()); g=max(1,Q.VIDAS//6)
                print(w,c,k,"final",round(D[c].mean(),2),"tramos",[float(X[:,i:i+g].mean().round(1)) for i in range(0,Q.VIDAS,g)],dict(C),"cortados",sum(v["cortados"] for r in R for v in r["vidas"]))
                print("   ",{a:round(100*m/n,1) for a,m in A.most_common(12)},flush=True)
                if len(D)>1:
                    b=list(D)[0]; d=D[c]-D[b]; rng=np.random.default_rng(0); print("    -",b,round(d.mean(),2),np.percentile([rng.choice(d,N).mean() for _ in range(4000)],[2.5,97.5]).round(2),flush=True)
