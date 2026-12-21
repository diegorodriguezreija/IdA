"""D.5: MiniGrid, rama frente a main (humo de los niveles 1-3 y las 5 tareas del panel, semillas 31 y 32)."""
import glob
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "herramientas"))
from datos_json import leer_json  # noqa: E402

R, M = sys.argv[1], sys.argv[2]
leer = lambda c, n: leer_json(glob.glob(os.path.join(c, n + ".json*"))[0])  # noqa: E731
nombres = [f"minigrid_n{n}_{man}" for n in (1, 2, 3) for man in ("manual", "sinmanual")]
nombres += [f"panel_{t}" for t in ("KeyCorridorS3R2", "KeyCorridorS3R3", "BlockedUnlockPickup", "UnlockPickup", "ObstructedMaze-1Dl")]
peor, mas5 = [], []
for nom in nombres:
    tot = {}
    for s in (31, 32):
        r, m = leer(R, f"{nom}_{s}"), leer(M, f"{nom}_{s}")
        for a, b in zip(r["entornos"], m["entornos"], strict=True):
            assert a["entorno"] == b["entorno"]
            clave = lambda x: [{k: v for k, v in e.items() if not k.startswith(("t_", "ms_"))} for e in x["por_episodio"]]  # noqa: E731
            t = tot.setdefault(a["entorno"], [0, 0, 0, 0, 0, True])
            t[0] += a["exitos"]; t[1] += b["exitos"]; t[2] += a["episodios"]  # noqa: E702
            t[3] += a["latidos_cortados"]; t[4] += b["latidos_cortados"]; t[5] = t[5] and clave(a) == clave(b)  # noqa: E702
    for ent, (er, em, n, cr, cm, ident) in tot.items():
        d = 100 * (er - em) / n
        man = "sin manual" if "sinmanual" in nom else "con manual"
        if d < -5:
            mas5.append(f"{ent} ({man}) {d:+.1f}")
        print(f"| {nom.split('_')[0]} | {ent} | {man} | {er}/{n} | {em}/{n} | {d:+.1f} | {cr}, {cm} | {'sí' if ident else 'no'} |")
print("Bajan más de 5 puntos:", mas5 or "ninguna")
