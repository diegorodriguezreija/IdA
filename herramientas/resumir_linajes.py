"""Resume linajes de evaluar_minigrid.py --herencia: por generación, causa del fin, éxito, heredados y lo que el legado
lleva de «meta NUTRITIVO» y «lava PELIGROSO» (demostrada o previo). Uso: python resumir_linajes.py f1.json[.gz] ..."""
import gzip
import json
import sys


def leer(r):
    with (gzip.open(r, "rt", encoding="utf-8") if r.endswith(".gz") else open(r, encoding="utf-8")) as f:
        return json.load(f)


def marca(props, previos, sujeto, rel):
    for d in props:
        if d["sujeto"] == sujeto and d["relacion"] == rel:
            return f"D{d['confianza']:.2f}"
    for d in previos:
        if d["sujeto"] == sujeto and d["relacion"] == rel:
            return f"P{d['confianza']:.2f}/{d['peso']:.2f}"
    return "-"


for ruta in sys.argv[1:]:
    d = leer(ruta)
    r = d["entornos"][0]
    print(f"== {ruta}  commit {d.get('commit', '?')[:7]} limpio {d.get('arbol_limpio')} cortados {r['latidos_cortados']}")
    lava = [0, 0]
    exitos = [0, 0]
    for f in r["por_episodio"]:
        g = f["generacion"]
        mitad = 0 if g <= 10 else 1
        lava[mitad] += f["causa_fin"] == "lava"
        exitos[mitad] += bool(f["exito"])
        print(f"  g{g:2d} {f['causa_fin']:8s} exito {int(f['exito'])} pasos {f['pasos']:4d} heredados {f['heredados']:2d}"
              f"  meta NUTR {marca(f['legado_proposiciones'], f.get('legado_previos', []), 'meta', 'NUTRITIVO'):12s}"
              f"  lava PELIG {marca(f['legado_proposiciones'], f.get('legado_previos', []), 'lava', 'PELIGROSO')}")
    lf = r["legado_final"]
    print(f"  éxitos 1-10 {exitos[0]}, 11-20 {exitos[1]}; muertes por lava 1-10 {lava[0]}, 11-20 {lava[1]}")
    print(f"  legado final: meta NUTRITIVO {marca(lf.get('proposiciones', []), lf.get('previos', []), 'meta', 'NUTRITIVO')},"
          f" lava PELIGROSO {marca(lf.get('proposiciones', []), lf.get('previos', []), 'lava', 'PELIGROSO')}")
