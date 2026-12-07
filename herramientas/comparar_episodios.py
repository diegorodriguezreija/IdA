"""Compara episodio a episodio dos JSON de evaluar_crafter.py (pasos y logros) o de evaluar_minigrid.py.

Uso: python comparar_episodios.py REFERENCIA.json MEDIDA.json [--episodio N]
     python comparar_episodios.py BASE.json CONTINUACION.json --unir SALIDA.json      (solo MiniGrid)

Crafter: solo compara episodios completos: si MEDIDA se cortó por el tope de pasos (--pasos menor que el de la
referencia), su último episodio se descarta. Imprime cuántos son idénticos, el primero que difiere y, con --episodio, los
datos de ese episodio (índice base 0) en los dos ficheros.

MiniGrid (JSON con «entornos»): por cada tarea de los dos ficheros, compara los episodios comunes (por su número, base
1) por su firma (semilla, éxito, causa de fin, pasos, latidos y posición final) e imprime cuántos son idénticos y el
primero que difiere. Con ``--unir SALIDA``, si la configuración es la misma (semilla base, configuración, plazo lógico,
latidos por paso y herencia) y todos los episodios comunes son idénticos, escribe en SALIDA las tareas comunes con los
episodios de los dos ficheros (sin repetir los comunes), que deben ir seguidos desde el 1: así se reutiliza una
medición (BASE) y se mide solo lo que falta (CONTINUACION, con ``evaluar_minigrid.py --desde``). Si no, no escribe nada
y sale con código 1.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from herramientas.resumen_minigrid import wilson  # noqa: E402
sys.path.append(os.path.dirname(os.path.abspath(__file__)))   # datos_json (política de datos), junto a esta herramienta
from datos_json import escribir_episodios, leer_json  # noqa: E402

CAMPOS_MINIGRID = ("semilla", "exito", "causa_fin", "pasos", "latidos", "pos_final")
CONFIG_MINIGRID = ("semilla", "configuracion", "plazo_logico", "latidos_por_paso", "herencia")


def _leer(ruta):
    return leer_json(ruta)


def episodios(ruta):
    d = _leer(ruta)
    return d.get("commit", "sin campo"), int(d.get("pasos", 0)), d["por_episodio"]


def firma(e):
    return int(e["pasos"]), tuple(sorted(e["logros"]))


def firma_minigrid(e):
    return tuple(json.dumps(e.get(c), sort_keys=True) for c in CAMPOS_MINIGRID)


def comparar_minigrid(ref, med):
    """{tarea: (números de episodio comunes, idénticos, primer número distinto o None)} de las tareas comunes."""
    r = {e["entorno"]: {f["episodio"]: f for f in e["por_episodio"]} for e in ref["entornos"]}
    m = {e["entorno"]: {f["episodio"]: f for f in e["por_episodio"]} for e in med["entornos"]}
    salida = {}
    for t in [e["entorno"] for e in ref["entornos"] if e["entorno"] in m]:
        comunes = sorted(set(r[t]) & set(m[t]))
        distintos = [k for k in comunes if firma_minigrid(r[t][k]) != firma_minigrid(m[t][k])]
        salida[t] = (comunes, len(comunes) - len(distintos), distintos[0] if distintos else None)
    return salida


def unir_minigrid(ref, med, ruta_ref, ruta_med):
    """El JSON unido (ver el docstring del módulo), o ValueError con el motivo si no se puede unir."""
    for c in CONFIG_MINIGRID:
        if ref.get(c) != med.get(c):
            raise ValueError(f"configuración distinta: «{c}» = {ref.get(c)!r} frente a {med.get(c)!r}")
    comparacion = comparar_minigrid(ref, med)
    if not comparacion:
        raise ValueError("no hay tareas comunes")
    por_med = {e["entorno"]: e for e in med["entornos"]}
    entornos = []
    for e_ref in ref["entornos"]:
        t = e_ref["entorno"]
        if t not in comparacion:
            continue
        comunes, iguales, primero = comparacion[t]
        if primero is not None:
            raise ValueError(f"{t}: el episodio {primero} difiere ({iguales} de {len(comunes)} comunes idénticos)")
        filas = {f["episodio"]: f for f in e_ref["por_episodio"]}
        for f in por_med[t]["por_episodio"]:
            filas.setdefault(f["episodio"], f)
        numeros = sorted(filas)
        if numeros != list(range(1, len(numeros) + 1)):
            raise ValueError(f"{t}: los episodios unidos no van seguidos desde el 1")
        todas = [filas[k] for k in numeros]
        exitos = sum(1 for f in todas if f["exito"])
        causas = {}
        for f in todas:
            causas[f["causa_fin"]] = causas.get(f["causa_fin"], 0) + 1
        lo, hi = wilson(exitos, len(todas))
        entornos.append({"entorno": t, "episodios": len(todas), "exitos": exitos,
                         "tasa_exito": round(100.0 * exitos / len(todas), 1), "ic95_exito": [round(100 * lo, 1), round(100 * hi, 1)],
                         "causas_fin": dict(sorted(causas.items())),
                         "latidos_cortados": sum(int(f["latidos_cortados"]) for f in todas),
                         "misiones_no_reconocidas": sum(1 for f in todas if not f.get("mision_reconocida", True)),
                         "por_episodio": todas})
    n = {e["episodios"] for e in entornos}
    unido = {k: v for k, v in ref.items() if k != "entornos"}
    unido.update({"herramienta": "comparar_episodios.py --unir", "episodios": n.pop() if len(n) == 1 else None, "desde": 1,
                  "unido_de": [{"ruta": os.path.basename(p), "commit": d.get("commit"), "desde": d.get("desde", 1),
                                "episodios": d.get("episodios")} for p, d in ((ruta_ref, ref), (ruta_med, med))],
                  "entornos": entornos})
    return unido


def _main_minigrid(ruta_ref, ruta_med, ref, med, salida):
    print(f"referencia: {ruta_ref} (commit {str(ref.get('commit'))[:7]})")
    print(f"medida:     {ruta_med} (commit {str(med.get('commit'))[:7]})")
    for t, (comunes, iguales, primero) in comparar_minigrid(ref, med).items():
        rango = f"{comunes[0]}–{comunes[-1]}" if comunes else "ninguno"
        print(f"{t}: idénticos {iguales} de {len(comunes)} episodios comunes ({rango}); primer episodio distinto: "
              + ("ninguno" if primero is None else str(primero)))
    if salida:
        try:
            unido = unir_minigrid(ref, med, ruta_ref, ruta_med)
        except ValueError as e:
            print(f"NO SE UNE: {e}")
            sys.exit(1)
        salida = escribir_episodios(salida, unido, ensure_ascii=False, indent=1)
        print("unido en " + salida + ": " + "; ".join(f"{e['entorno']} {e['exitos']}/{e['episodios']}" for e in unido["entornos"]))


def main():
    args = sys.argv[1:]
    episodio = salida = None
    if "--episodio" in args:
        i = args.index("--episodio")
        episodio = int(args[i + 1])
        del args[i:i + 2]
    if "--unir" in args:
        i = args.index("--unir")
        salida = args[i + 1]
        del args[i:i + 2]
    if len(args) != 2:
        print(__doc__)
        sys.exit(2)
    d_ref, d_med = _leer(args[0]), _leer(args[1])
    if "entornos" in d_ref or "entornos" in d_med:
        _main_minigrid(args[0], args[1], d_ref, d_med, salida)
        return
    if salida:
        print("--unir solo admite JSON de evaluar_minigrid.py")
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
