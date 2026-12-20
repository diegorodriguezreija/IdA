"""El humo (PUERTAS 8.4, modificado el 17/12/2026). Uso (desde la raíz): python humo.py <carpeta_rama> <carpeta_main>"""
import glob
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "herramientas")]
from datos_json import leer_json  # noqa: E402

leer = lambda c, n: leer_json(glob.glob(os.path.join(c, n + ".json*"))[0])  # noqa: E731
R, M, para = sys.argv[1], sys.argv[2], []
for s in (31, 32, 33):
    r, m = leer(R, f"crafter_{s}"), leer(M, f"crafter_{s}")
    n = {x: {k: sum(k in e["logros"] for e in d["por_episodio"]) for k in d["tasas_logros"]} for x, d in (("r", r), ("m", m))}
    perdidos = [k for k, v in n["m"].items() if v >= 3 and n["r"][k] == 0]
    q = r["score"] / m["score"]
    if q < 0.8 or perdidos:
        para.append(f"crafter {s}")
    print(f"Crafter {s}: Score rama {r['score']}, main {m['score']}, razón {q:.3f}; logros perdidos {perdidos or 'ninguno'}; episodios "
          f"{r['episodios']}, {m['episodios']}; cortados {r['latidos_cortados']}, {m['latidos_cortados']}; ms por latido "
          f"{r['ms_por_latido']}, {m['ms_por_latido']}; pasos por episodio {r['pasos_entorno'] / r['episodios']:.0f}, {m['pasos_entorno'] / m['episodios']:.0f}")
for n in (1, 2, 3):
    for man in ("manual", "sinmanual"):
        r, m = leer(R, f"minigrid_n{n}_{man}"), leer(M, f"minigrid_n{n}_{man}")
        for a, b in zip(r["entornos"], m["entornos"], strict=True):
            assert a["entorno"] == b["entorno"]
            d = 100 * (a["exitos"] / a["episodios"] - b["exitos"] / b["episodios"])
            if d < -20:
                para.append(f"{a['entorno']} {man}")
            clave = lambda x: [{k: v for k, v in e.items() if not k.startswith(("t_", "ms_"))} for e in x["por_episodio"]]  # noqa: E731
            print(f"MiniGrid n{n} {man} {a['entorno']}: {a['exitos']} y {b['exitos']} de {a['episodios']} ({d:+.0f} pp); cortados "
                  f"{a['latidos_cortados']}, {b['latidos_cortados']}; episodios idénticos {clave(a) == clave(b)}")
print("HUMO:", "PARA en " + ", ".join(para) if para else "CUMPLE")
