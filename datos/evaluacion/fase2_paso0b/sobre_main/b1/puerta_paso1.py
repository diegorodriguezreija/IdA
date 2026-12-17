"""Puerta del paso 1 del encargo 25: los veredictos de cada sintético por réplica y mundo frente a la tabla esperada,
escrita antes de medir (INFORME_B1.md, §1).

Uso: python puerta_paso1.py <raiz_worktree> <carpeta_datos> <salida.json>

Para cada mundo llama a ``laboratorio_rd.resumir`` (réplicas 0 a 4; el resumen ya empareja cada sintético con la base de
su réplica) y toma de ``replicas`` el veredicto de (b) (``b_pasa``) y de (c) por réplica. Un veredicto que entra en la
puerta debe salir en al menos 4 de 5 réplicas. «sin potencia» en (c), o (b) sin datos, no cuenta como el esperado.
"""
import json
import os
import sys

RAIZ, DATOS, SALIDA = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
import laboratorio_rd as lrd  # noqa: E402

MINIMO = 4
N_REPLICAS = 5
# sintético -> ((b) esperado, (c) esperado); None = se informa sin juzgar. Igual en los dos mundos (INFORME_B1.md, §1).
ESPERADO = {
    "sin_memoria": ("no pasa", "no aparece"),
    "capacidad_2": ("pasa", "aparece"),
    "perfecta": ("pasa", "no aparece"),
    "decaimiento": ("pasa", "no aparece"),
    "motiv_nulo": ("no pasa", "no aparece"),
    "un_lugar": ("no pasa", "aparece"),
    "motiv_cap2": ("pasa", "aparece"),
    "ruido_cap2": (None, "aparece"),
    "ruido_cap4": ("pasa", "aparece"),
}


def b_texto(x):
    return None if x is None else ("pasa" if x else "no pasa")


salida = {"minimo": MINIMO, "replicas": N_REPLICAS, "mundos": {}}
cumple_todo = True
for mundo in ("camara", "minigrid"):
    res = lrd.resumir(DATOS, mundo, n_replicas=N_REPLICAS)
    filas = {}
    for ag, (eb, ec) in ESPERADO.items():
        lista = res["replicas"].get(ag)
        if lista is None or len(lista) != N_REPLICAS:
            raise SystemExit(f"{mundo} {ag}: faltan réplicas ({0 if lista is None else len(lista)})")
        bs = [b_texto(x["b_pasa"]) for x in lista]
        cs = [x["c"] for x in lista]
        fila = {"b_por_replica": bs, "c_por_replica": cs,
                "c_carga": [x["c_carga"] for x in lista], "c_demora": [x["c_demora"] for x in lista]}
        for medida, esperado, valores in (("b", eb, bs), ("c", ec, cs)):
            n = sum(1 for v in valores if v == esperado) if esperado else sum(1 for v in valores if v == "pasa")
            fila[medida] = {"esperado": esperado, "n_esperado" if esperado else "n_pasa": n,
                            "puerta": esperado is not None,
                            "cumple": (n >= MINIMO) if esperado is not None else None}
            if esperado is not None and n < MINIMO:
                cumple_todo = False
        filas[ag] = fila
    salida["mundos"][mundo] = {"latidos_cortados": res["latidos_cortados"], "hash_especificacion": res["hash_especificacion"],
                               "ficheros_medidos_no_usados": res["ficheros_medidos_no_usados"], "sinteticos": filas}
salida["cumple"] = cumple_todo
with open(SALIDA, "w", encoding="utf-8") as f:
    json.dump(salida, f, ensure_ascii=False, indent=1)
for mundo, m in salida["mundos"].items():
    for ag, f in m["sinteticos"].items():
        print(f"{mundo:8s} {ag:12s} (b) {f['b_por_replica']} -> {f['b']}  (c) {f['c_por_replica']} -> {f['c']}")
    print(f"{mundo}: cortados {m['latidos_cortados']}")
print("PASO 1:", "CUMPLE" if cumple_todo else "NO CUMPLE (PARAR)")
