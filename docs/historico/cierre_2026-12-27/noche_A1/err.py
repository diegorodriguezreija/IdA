import sys; sys.path.insert(0,'/tmp')
exec(open('/tmp/conf.py').read().split('if __name__')[0])
from ida.core.memoria.valor_actos import ValorActos as A_
import medir_80 as Q
E_=[]; H_=[]
_o=A_._td
def td(self,ctx,sec,acto,rasgos,r,sig,cortar=False):
    e=_o(self,ctx,sec,acto,rasgos,r,sig,cortar); E_.append(abs(e)); return e
A_._td=td; _r=T.reactiva
def rea(self,ctx):
    _r(self,ctx); v=ctx.onda.notas.get("valoraciones")
    rep=ctx.onda.ev("Repertorio").get("repertorio")
    if v and rep is not None and ctx.memoria.tiene_seccion("valor_actos"):
        sec=ctx.memoria.seccion_propia("valor_actos","ValorActos"); q=sorted((sec.q(a["clave"],rep.carga["rasgos"]) for a in rep.carga["actos"]),reverse=True)
        if len(q)>1: H_.append(q[0]-q[1])
T.reactiva=rea
def uno(a):
    w,l=a; E_.clear(); H_.clear()
    if w in("snake","minimo"):
        Q.BASE=7066; Q.VIDAS=25; T.TEMPERATURA=0.03; os.environ['MIEDO']=''; Q.linaje((w,"ida",l))
    else: lin((w,(0.03,0.5,0),l,25,7066))
    n=len(E_)//2; m=len(H_)//2
    return np.mean(E_[n:]),np.median(E_[n:]),np.sqrt(np.mean(np.square(E_[n:]))),np.median(H_[m:]) if H_ else 0,np.mean(H_[m:]) if H_ else 0
if __name__=="__main__":
    with Pool(2) as p:
        for w in ("snake","minimo","MiniGrid-KeyCorridorS4R3-v0","MiniHack-Room-Monster-15x15-v0","pradera"):
            print(w,"|e| media, mediana, rms, hueco Q mediana, media:",np.mean(p.map(uno,[(w,l) for l in range(1,7)],chunksize=1),axis=0).round(4),flush=True)
