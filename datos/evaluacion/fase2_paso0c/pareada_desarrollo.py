"""Fase 2, paso 0c (N2 y N3): la comparación pareada del apartado 6 de PROTOCOLO_MINIGRID con semillas de desarrollo.

``resumen_minigrid.py pareada`` solo admite semillas de validación (guarda del protocolo, que no se toca). Este guion
usa sus mismas funciones (``agrupar``, ``emparejar``, ``newcombe_pareadas``, ``mcnemar_exacto``, ``veredicto_pareado``
y el margen de −5 pp) sobre las semillas 31 y 32, sin esa comprobación. Además, para N2, la diferencia pareada de las
muertes por choque (``causa_fin`` «otra»; rama − main) con su IC 95 % de Newcombe. Uso:

    pareada_desarrollo.py --referencia MAIN.json ... --nueva RAMA.json ... [--choques] [--salida RES.json]
"""

import argparse
import json
import os
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))

import resumen_minigrid as rm  # noqa: E402


def tabla(ref, nue, clave):
    """(a, b, c, d) con 1 = nueva y 2 = referencia, para el suceso ``clave(fila)``, emparejado por semilla de episodio."""
    r = {f["semilla"]: bool(clave(f)) for f in ref}
    n = {f["semilla"]: bool(clave(f)) for f in nue}
    assert set(r) == set(n), "los episodios no casan"
    a = sum(1 for s in r if n[s] and r[s])
    b = sum(1 for s in r if n[s] and not r[s])
    c = sum(1 for s in r if not n[s] and r[s])
    return a, b, c, len(r) - a - b - c


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--referencia", nargs="+", required=True)
    p.add_argument("--nueva", nargs="+", required=True)
    p.add_argument("--choques", action="store_true")
    p.add_argument("--salida", default=None)
    a = p.parse_args()
    ref, nue = rm.leer(a.referencia), rm.leer(a.nueva)
    rm.comprobar_configuracion([*ref, *nue])
    g_ref, g_nue = rm.agrupar(ref), rm.agrupar(nue)
    filas = []
    for conf, t in sorted(set(g_ref) & set(g_nue), key=lambda k: (rm.CONFIGURACIONES.index(k[0]), rm._pos(k[1]))):
        A = B = C = D = 0
        ch = [0, 0, 0, 0]
        for s in g_ref[(conf, t)]:
            ta, tb, tc, td = rm.emparejar(g_ref[(conf, t)][s], g_nue[(conf, t)][s])
            A, B, C, D = A + ta, B + tb, C + tc, D + td
            if a.choques:
                for i, x in enumerate(tabla(g_ref[(conf, t)][s], g_nue[(conf, t)][s], lambda f: f["causa_fin"] == "otra")):
                    ch[i] += x
        n = A + B + C + D
        pv = rm.mcnemar_exacto(B, C)
        dif, lo, hi = rm.newcombe_pareadas(A, B, C, D)
        mejora = (A + B) > (A + C) and pv < rm.ALFA
        veredicto = rm.veredicto_pareado(mejora, lo > rm.MARGEN_NO_INFERIORIDAD, B, C, pv, hi)
        fila = {"configuracion": conf, "entorno": t, "n": n, "exito_ref": (A + C) / n, "exito_nueva": (A + B) / n,
                "b": B, "c": C, "p": pv, "dif": dif, "ic": [lo, hi], "veredicto": veredicto}
        linea = (f"{conf:10s} {t:38s} ref {100 * (A + C) / n:5.1f} % nueva {100 * (A + B) / n:5.1f} % b {B:3d} c {C:3d} "
                 f"p {pv:.4f} dif {100 * dif:+6.2f} pp IC [{100 * lo:+6.2f}; {100 * hi:+6.2f}] {veredicto}")
        if a.choques:
            cdif, clo, chi = rm.newcombe_pareadas(*ch)
            fila["choques"] = {"ref": (ch[0] + ch[2]) / n, "nueva": (ch[0] + ch[1]) / n, "b": ch[1], "c": ch[2],
                               "dif": cdif, "ic": [clo, chi], "cumple": chi <= 0.05}
            linea += (f" | choques ref {100 * (ch[0] + ch[2]) / n:.1f} % nueva {100 * (ch[0] + ch[1]) / n:.1f} % "
                      f"dif {100 * cdif:+.2f} pp IC [{100 * clo:+.2f}; {100 * chi:+.2f}]")
        print(linea)
        filas.append(fila)
    inferiores = [f["entorno"] + " (" + f["configuracion"] + ")" for f in filas if f["veredicto"] == "INFERIOR"]
    print("INFERIOR:", ", ".join(inferiores) if inferiores else "ninguna")
    if a.salida:
        with open(a.salida, "w", encoding="utf-8") as f:
            json.dump({"referencia": a.referencia, "nueva": a.nueva, "filas": filas}, f, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
