import sys
sys.path.insert(0,"F:/code/tmp/fase2_paso0b/wt_diag"); sys.path.insert(0,"F:/code/tmp/fase2_paso0b/wt_diag/herramientas")
import laboratorio as lab, laboratorio_rd as lrd
from ida.nucleo.azar import Azar
espec=lrd.espec_piloto(lrd.leer_espec("minigrid"),20.0)
m=lrd.crear_mundo(espec,"minigrid")
for s in (31,32):
  for k in (1,2,3):
    est={"primero":None,"muestras":[]}
    def al(o,onda,est=est):
        sec=o.memoria.seccion("cuadricula")
        p=m._base.protocolo
        if sec.dinamico and est["primero"] is None: est["primero"]=(p.pasos,p.fase,p.fila["ensayo"] if p.fila else None)
        if p.fase=="muestra" and p.fila and (not est["muestras"] or est["muestras"][-1][0]!=p.fila["ensayo"]):
            est["muestras"].append((p.fila["ensayo"],bool(sec.dinamico)))
    lab.vida_ida(m,Azar(s).derivar(k),espec,plazo=40.0,al_latir=al,linaje=lab.MUNDOS_LAB["minigrid"][3])
    print(s,k,"dinamico desde (paso, fase, ensayo):",est["primero"],"| al abrir cada muestra:",est["muestras"])
m.cerrar()
