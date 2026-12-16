import sys
sys.path.insert(0,"F:/code/tmp/fase2_paso0b/wt_diag"); sys.path.insert(0,"F:/code/tmp/fase2_paso0b/wt_diag/herramientas")
import laboratorio as lab, laboratorio_rd as lrd
from ida.nucleo.azar import Azar
espec=lrd.espec_piloto(lrd.leer_espec("minigrid"),20.0)
m=lrd.crear_mundo(espec,"minigrid")
for s,k in ((31,1),(31,3),(32,2)):
    est={"prev":None,"hecho":False}
    def al(o,onda,est=est):
        sec=o.memoria.seccion("cuadricula")
        a=onda.ef("Accion").get("Accion")
        cas=dict(sec.casillas)
        if sec.dinamico and not est["hecho"]:
            est["hecho"]=True
            prev_cas,prev_acc=est["prev"]
            cambio={p:(prev_cas.get(p),c) for p,c in cas.items() if prev_cas.get(p) not in (None,c)}
            print(s,k,"latido previo:",prev_acc,"| este latido:",(a.carga["verbo"].value,a.carga.get("clase"),a.carga.get("primitivas")) if a else None,"| casillas que cambian (marco propio):",cambio, "| W presentes:",m._base.w_presentes(),"pos real",tuple(m._base.agent_pos))
        est["prev"]=(cas,(a.carga["verbo"].value,a.carga.get("clase"),a.carga.get("primitivas")) if a else None)
    lab.vida_ida(m,Azar(s).derivar(k),espec,plazo=40.0,al_latir=al,linaje=lab.MUNDOS_LAB["minigrid"][3])
m.cerrar()
