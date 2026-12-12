"""Busca en las cabeceras de los JSON de datos/evaluacion las semillas dadas (top-level "semilla" o "semillas")."""
import gzip, json, os, sys
raiz, buscadas = sys.argv[1], {int(x) for x in sys.argv[2:]}
vistos, hallados = 0, []
for d, _, fs in os.walk(raiz):
    for f in fs:
        if not (f.endswith(".json") or f.endswith(".json.gz")):
            continue
        r = os.path.join(d, f)
        try:
            with open(r, "rb") as h:
                b = h.read()
            if b[:2] == b"\x1f\x8b":
                b = gzip.decompress(b)
            j = json.loads(b)
        except Exception:
            continue
        vistos += 1
        def mira(x, prof=0):
            if isinstance(x, dict):
                for k, v in x.items():
                    if k in ("semilla", "semillas", "semilla_base"):
                        vs = v if isinstance(v, list) else [v]
                        for s in vs:
                            if isinstance(s, int) and s in buscadas:
                                hallados.append((r, k, s))
                    if prof < 2 and k != "por_episodio":
                        mira(v, prof + 1)
            elif isinstance(x, list) and prof < 2:
                for v in x[:50]:
                    mira(v, prof + 1)
        mira(j)
print(f"ficheros leídos: {vistos}; apariciones: {len(hallados)}")
for h in hallados[:20]:
    print(h)
