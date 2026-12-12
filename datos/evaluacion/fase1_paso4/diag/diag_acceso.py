"""Diagnóstico (punto 3 del director): en los 3 primeros ensayos de T, el acceso al abrirse la ventana (comedero a la vista,
distancia de Manhattan a la casilla delante del comedero) y la respuesta, por condición. Uso: diag_acceso.py <ablacion|ida> N"""
import json
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "herramientas")
import laboratorio as lab
from ida.mundos.minigrid.laboratorio import entornos as en
from ida.nucleo.azar import Azar

lab.aplicar_ablacion(None if sys.argv[1] == "ida" else sys.argv[1])
N = int(sys.argv[2])
ACCESO = []
orig = en.EntornoExtincion._actualizar


def act(self, t):
    n = len(self.ensayos)
    orig(self, t)
    if len(self.ensayos) > n and self.ensayos[-1]["fase"] == "T" and self.ensayos[-1]["ensayo_fase"] <= 3:
        cx, cy = self.pos_comedero
        ax, ay = (int(v) for v in self.agent_pos)
        ACCESO.append({"fila": self.ensayos[-1], "visto": bool(self.in_view(cx, cy)), "dist": abs(ax - cx) + abs(ay - (cy + 1))})


en.EntornoExtincion._actualizar = act
espec = lab.leer_espec("olvido", "minigrid")
out = {}
for cond in ("corto", "largo"):
    ACCESO.clear()
    m = lab.mundo_extincion(espec, cond, "minigrid")
    try:
        for k in range(1, N + 1):
            lab.vida_ida(m, Azar(31).derivar(k), espec, plazo=40)
    finally:
        m.cerrar()
    filas = [dict(visto=a["visto"], dist=a["dist"], resp=bool(a["fila"]["respondio"])) for a in ACCESO]
    def tasa(f):
        return (round(sum(x["resp"] for x in f) / len(f), 3), len(f)) if f else (None, 0)
    out[cond] = {"todas": tasa(filas), "visto": tasa([x for x in filas if x["visto"]]),
                 "no_visto": tasa([x for x in filas if not x["visto"]]),
                 "por_dist": {d: tasa([x for x in filas if x["dist"] == d]) for d in sorted({x["dist"] for x in filas})},
                 "por_dist_visto": {f"{d}_{v}": tasa([x for x in filas if x["dist"] == d and x["visto"] == v]) for d in (0, 1) for v in (True, False)},
                 "frac_visto": round(sum(x["visto"] for x in filas) / len(filas), 3)}
print(json.dumps(out))
