"""Fase 3, paso 1 (encargo 44, D.4): qué cara propone con peligro presente (>= 0,3). Uso: peligro_por_cara.py <sin|con> <sem_vida>..."""
import os
import sys
AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.abspath(os.path.join(AQUI, "..", "..", "..")))
sys.path.insert(0, AQUI)
import ablacion  # noqa: E402
import ida_pradera  # noqa: E402
orig = ablacion.contar_caras
def cc(onda, caras):
    for c in onda.notas.get("caras", []):
        if c["peligro"] >= 0.3:
            print("PELIGRO", c)
    orig(onda, caras)
ida_pradera.contar_caras = cc
ablacion.aplicar("ninguna")
for sv in map(int, sys.argv[2:]):
    r = ida_pradera.vida(sv, sys.argv[1] == "con")
    print(sv, r["caras"], r["pasos"])
