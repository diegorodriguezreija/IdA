"""Encargo 54, parte B: ajedrez, 100 partidas de una semilla, en el árbol actual (cwd).
Uso: python ajedrez_b.py <main|apagado> <semilla> <partidas> <salida.json.gz>
En «main» desempata (DESEMPATAR_SALIDA True, como main); en «apagado» no (el árbol ya tiene los arreglos apagados)."""
import gzip, json, os, sys
RAIZ = os.getcwd()
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "datos", "evaluacion", "fase3_huir"))
from medir_huir import medir_ajedrez  # noqa: E402
v, s, n, sal = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
res = medir_ajedrez([s], n, desempatar=(v == "main"))
with gzip.open(sal, "wt", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False)
print({k: x for k, x in res.items() if k != "partidas_detalle"})
