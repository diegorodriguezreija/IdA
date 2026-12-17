"""La clave de la regla d (HOJA_DE_RUTA, «Reglas de medición y organización (17/12/2026)», 1d) de los datos de B1.

Uso: python clave.py <raiz_worktree> <carpeta_b1> <salida.json>

La clave junta: el commit de `main` con el que se midió (y que el árbol estaba limpio, de las cabeceras), los hashes de
blob de git de la herramienta que mide y de lo que importa del repositorio fuera de `ida/` (lanzador, vida de IdA,
estadística, sintéticos, lectura y escritura de datos), las opciones de cada orden y el hash de la especificación de
cada mundo. Su SHA-256 (JSON canónico) es la `clave`. Los resultados de B1 se reutilizan como `main` en el paso 2 si la
clave que se calcule entonces es la misma.
"""
import glob
import hashlib
import json
import os
import subprocess
import sys

RAIZ, B1, SALIDA = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
import laboratorio as lab  # noqa: E402
import laboratorio_rd as lrd  # noqa: E402
from datos_json import leer_json  # noqa: E402

HERRAMIENTA = ["herramientas/laboratorio_rd.py", "herramientas/laboratorio.py", "herramientas/laboratorio_estadistica.py",
               "herramientas/laboratorio_sinteticos_rd.py", "herramientas/laboratorio_sinteticos.py",
               "herramientas/datos_json.py", "herramientas/metadatos_ejecucion.py"]


def git(*args):
    return subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True, check=True).stdout.strip()


cabeceras = []
for r in sorted(glob.glob(os.path.join(B1, "rd_*_b1_*.json.gz"))):
    j = leer_json(r)
    cabeceras.append({"fichero": os.path.basename(r), "commit": j.get("commit"), "arbol_limpio": j.get("arbol_limpio"),
                      "mundo": j.get("mundo"), "agente": j["agente"], "semilla": j["semilla"], "vidas": j["vidas"],
                      "plazo_logico": j.get("plazo_logico"), "variante_reservada": j.get("variante_reservada"),
                      "replica": j.get("replica"), "hash_especificacion": j["hash_especificacion"]})
commits = {c["commit"] for c in cabeceras}
if len(commits) != 1 or not all(c["arbol_limpio"] for c in cabeceras):
    raise SystemExit(f"los datos no son de un único commit limpio: {commits}")
commit = commits.pop()
if git("rev-parse", "HEAD") != commit:
    raise SystemExit("el worktree no está en el commit de los datos")
contenido = {
    "main": commit,
    "herramienta": {f: git("rev-parse", f"{commit}:{f}") for f in HERRAMIENTA},
    "opciones": sorted([{k: c[k] for k in ("mundo", "agente", "semilla", "vidas", "plazo_logico", "variante_reservada",
                                            "replica")} for c in cabeceras], key=lambda x: json.dumps(x, sort_keys=True)),
    "especificacion": {m: lab.hash_json(lrd.leer_espec(m)) for m in sorted(lrd.CARPETAS)},
}
if {c["hash_especificacion"] for c in cabeceras} != set(contenido["especificacion"].values()):
    raise SystemExit("los hashes de especificación de los datos no coinciden con los del worktree")
clave = hashlib.sha256(json.dumps(contenido, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
salida = {"clave": clave, "contenido": contenido, "ficheros": cabeceras,
          "regla": "HOJA_DE_RUTA, «Reglas de medición y organización (17/12/2026)», 1d"}
with open(SALIDA, "w", encoding="utf-8") as f:
    json.dump(salida, f, ensure_ascii=False, indent=1)
print("clave", clave)
