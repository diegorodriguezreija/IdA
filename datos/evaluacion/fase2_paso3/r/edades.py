"""La edad de las recogidas de la muestra al abrirse la respuesta, en latidos, y el origen del tiempo (duración de cada
suceso según el valor de la clase X). Solo lee. Uso: python edades.py <fichero> [...]"""
import os
import statistics as st
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "herramientas"))
from datos_json import leer_json  # noqa: E402

edad, mayor, lat, n, valor = {}, {}, {"v < 0,5": [], "v >= 0,5": []}, {}, []
for r in sys.argv[1:]:
    for f in leer_json(r)["vidas_filas"]:
        for e in f["ensayos"]:
            if e["previo"]:
                continue
            c = (e["k"], e["d"], "+" if e["con_sucesos"] else "0")
            n.setdefault(c, []).append(e["anulado"])
            for s in e["sucesos"]:
                if s.get("valor_X") is not None:
                    lat["v < 0,5" if s["valor_X"] < 0.5 else "v >= 0,5"].append(s["latencia"] if s["comida"] else 34)
            if "latido_respuesta" in e:
                x = [e["latido_respuesta"] - y["latido"] for y in e["recogidas"]]
                edad.setdefault(c, []).extend(x); mayor.setdefault(c, []).append(max(x))
for c in sorted(n):
    if c not in edad:
        continue
    x, y = sorted(edad[c]), sorted(mayor[c])
    print(f"{c}: {len(n[c])} ensayos, anulados {st.mean(n[c]):.3f}; edad p10 {x[len(x) // 10]}, p50 {x[len(x) // 2]}, p90 "
          f"{x[int(.9 * len(x))]}, máx {x[-1]}; > 150: {st.mean(v > 150 for v in x):.3f} de las recogidas; la más antigua p50 "
          f"{y[len(y) // 2]}, > 150 en {st.mean(v > 150 for v in y):.3f}")
for k, v in lat.items():
    if v:
        print(f"sucesos con X {k}: {len(v)}, latencia media {st.mean(v):.1f} pasos")
