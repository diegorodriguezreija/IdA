"""Compara episodio a episodio dos JSON de evaluar_crafter.py (pasos y logros).

Uso: python comparar_episodios.py REFERENCIA.json MEDIDA.json [--episodio N]

Solo compara episodios completos: si MEDIDA se cortó por el tope de pasos (--pasos menor que el de la referencia),
su último episodio se descarta. Imprime cuántos son idénticos, el primero que difiere y, con --episodio, los datos de
ese episodio (índice base 0) en los dos ficheros.
"""
import json
import sys


def episodios(ruta):
    with open(ruta, encoding="utf-8") as f:
        d = json.load(f)
    return d.get("commit", "sin campo"), int(d.get("pasos", 0)), d["por_episodio"]


def firma(e):
    return int(e["pasos"]), tuple(sorted(e["logros"]))


def main():
    args = sys.argv[1:]
    episodio = None
    if "--episodio" in args:
        i = args.index("--episodio")
        episodio = int(args[i + 1])
        del args[i:i + 2]
    if len(args) != 2:
        print(__doc__)
        sys.exit(2)
    c_ref, p_ref, ref = episodios(args[0])
    c_med, p_med, med = episodios(args[1])
    completos_med = len(med) - 1 if p_med < p_ref else len(med)
    n = min(len(ref), completos_med)
    print(f"referencia: {args[0]} (commit {c_ref[:7]}, {len(ref)} episodios)")
    print(f"medida:     {args[1]} (commit {c_med[:7]}, {completos_med} episodios completos)")
    primero = next((i for i in range(n) if firma(ref[i]) != firma(med[i])), None)
    iguales = sum(1 for i in range(n) if firma(ref[i]) == firma(med[i]))
    print(f"idénticos: {iguales} de {n} episodios comparados")
    print("primer episodio distinto (índice base 0): " + ("ninguno" if primero is None else str(primero)))
    if episodio is not None:
        for nombre, lista in (("referencia", ref), ("medida", med)):
            if episodio < len(lista) and (nombre == "referencia" or episodio < completos_med):
                pasos, logros = firma(lista[episodio])
                print(f"episodio {episodio} en {nombre}: {pasos} pasos, {len(logros)} logros")
            else:
                print(f"episodio {episodio} en {nombre}: no medido o incompleto")


if __name__ == "__main__":
    main()
