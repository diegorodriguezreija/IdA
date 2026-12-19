"""Potencia de (b) en las largas (paso 4 − paso 3, sobre 1,25) según el número de vidas, con 10 réplicas de ``sim_p4.py``.
Uso: python potencia_b.py <carpeta con ep_2_p3.json y ep_2_p4.json> <vidas> [...]"""
import json
import os
import statistics as st
import sys

from scipy.stats import wilcoxon

a, b = (json.load(open(os.path.join(sys.argv[1], f"ep_2_{x}.json"), encoding="utf-8")) for x in ("p4", "p3"))
cel = [k for k in a[0][0]["KR"] if float(k.split(",")[1]) > 100 and int(k.split(",")[2]) > 0]
for n in map(int, sys.argv[2:]):
    ds = [[st.mean(x["KR"][c] - y["KR"][c] for c in cel) for x, y in zip(p[:n], q[:n]) if None not in [z["KR"][c] for z in (x, y) for c in cel]]
          for p, q in zip(a, b)]
    ok = sum(st.mean(d) > 1.25 and wilcoxon([x - 1.25 for x in d]).pvalue < 0.01 for d in ds)
    print(f"{n} vidas: {st.mean(map(st.mean, ds)):+.3f} [{min(map(st.mean, ds)):+.3f}; {max(map(st.mean, ds)):+.3f}], pasa {ok}/10")
