"""Diagnóstico (no se publica como cifra): posición y rumbo del agente al abrirse cada ventana de T, sin R10."""
import sys, json, statistics as st
sys.path.insert(0, ".")
sys.path.insert(0, "herramientas")
import laboratorio as lab
from ida.mundos.minigrid.laboratorio import entornos as en
from ida.nucleo.azar import Azar
lab.aplicar_ablacion(sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] != "ida" else None)
REG = []
orig = en.EntornoExtincion._actualizar
def act(self, t):
    n = len(self.ensayos)
    orig(self, t)
    if len(self.ensayos) > n and self.ensayos[-1]["fase"] == "T" and self.ensayos[-1]["ensayo_fase"] == 1:
        REG.append((tuple(int(x) for x in self.agent_pos), int(self.agent_dir)))
en.EntornoExtincion._actualizar = act
espec = lab.leer_espec("olvido", "minigrid")
N = int(sys.argv[2])
out = {}
for cond in ("corto", "largo"):
    REG.clear(); resp = []
    m = lab.mundo_extincion(espec, cond, "minigrid")
    try:
        for k in range(1, N + 1):
            fila, _, _ = lab.vida_ida(m, Azar(31).derivar(k), espec, plazo=40)
            e = [x for x in m.diagnostico()["ensayos"] if x["fase"] == "T"][:3]
            resp.append(sum(x["respondio"] for x in e) / 3)
    finally:
        m.cerrar()
    pos = {}
    for r in REG: pos[str(r)] = pos.get(str(r), 0) + 1
    out[cond] = {"T3": round(st.mean(resp), 3), "inicio_T": sorted(pos.items(), key=lambda x: -x[1])}
print(json.dumps(out))
