"""Diagnóstico: cuántas veces actúan los arreglos 1 y 2 (árbol en PYTHONPATH). Uso: diag86.py MUNDO LINAJES VIDAS"""
import sys, dataclasses
from ida.core.latido import Organismo
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.sistemas import crear_sistemas
from ida.s1.reaccionar import valor_presente as vp
mundo_n, nl, nv = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
if mundo_n == "pradera":
    from ida.mundos.pradera import MundoPradera; m = MundoPradera(manual=False); tope = 60000
else:
    from ida.mundos.minimo import MundoMinimo; m = MundoMinimo(); tope = 1000
m.perfil = dataclasses.replace(m.perfil, nucleo="v2", nucleo_sin=())
c = {"aprender_dormida": 0, "aprender_dormida_con_rep": 0, "dano_dormida": 0, "dano_dormida_con_cerca": 0,
     "latidos": 0, "despierta_en_dormir": 0, "despierta_y_vuelve_a_dormir": 0}
orig = vp.ValorPresente.aprender
def espia(self, ctx):
    sec = self._peligro(ctx)
    if ctx.soma.dormido:
        c["aprender_dormida"] += 1
        rep = ctx.onda.ev("Repertorio").get("repertorio"); vit = self._vitalidad(ctx)
        if rep is not None and vit is not None and sec is not None:
            c["aprender_dormida_con_rep"] += 1
            if sec.previo is not None and vit < sec.previo[0]:
                c["dano_dormida"] += 1
                if sec.previo[3]:
                    c["dano_dormida_con_cerca"] += 1
    return orig(self, ctx)
vp.ValorPresente.aprender = espia
az = Azar(7060)
for l in range(1, nl + 1):
    leg = {}
    for g in range(1, nv + 1):
        a = az.derivar(10000 * l + g); m.reiniciar(a.semilla)
        mem = Memoria(m.perfil.memoria)
        if leg: mem.heredar(leg, m.perfil.mecanismos.tasa_herencia)
        o = Organismo(m, crear_sistemas(m.perfil), Arquetipo(linaje="D", apertura=.5, responsabilidad=.5, neuroticismo=.5, extraversion=.5, umbral_miedo=.6), mem, a)
        o.ops_por_ms = 40.0
        def al(org, onda):
            c["latidos"] += 1
            if onda.notas.get("despierta"):
                c["despierta_en_dormir"] += 1
                if org.soma.dormido: c["despierta_y_vuelve_a_dormir"] += 1
        o.vivir(tope, al_latir=al)
        leg = mem.legado(o.ciclo)
print(mundo_n, c)
