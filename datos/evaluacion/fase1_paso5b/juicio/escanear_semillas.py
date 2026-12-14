"""Paso 5b, juicio, 0e: busca las semillas MiniGrid 89-92 y Crafter 125-131 en las cabeceras de datos/
(árbol de trabajo y todas las ramas remotas) y en los nombres de fichero."""
import gzip, json, os, re, subprocess, sys, zlib
from pathlib import Path

RAIZ = Path(sys.argv[1])
MG = set(range(89, 93)); CR = set(range(125, 132)); BUSCADAS = MG | CR
CLAVES = ("semilla", "semilla_base", "semillas", "semilla_inicial")

def git(*a, **k):
    return subprocess.run(["git", "-C", str(RAIZ), *a], capture_output=True, **k)

def cabecera(datos: bytes, gz: bool):
    if gz:
        try:
            datos = gzip.decompress(datos)
        except Exception as e:
            return None, f"gz ilegible: {e}"
    try:
        d = json.loads(datos)
    except Exception as e:
        return None, f"json ilegible: {e}"
    return d, None

def semillas_de(d):
    out = set()
    if isinstance(d, dict):
        for k in CLAVES:
            v = d.get(k)
            if isinstance(v, int): out.add(v)
            elif isinstance(v, list): out |= {x for x in v if isinstance(x, int)}
        # cabeceras anidadas de un nivel (p. ej. 'cabecera', 'meta')
        for k in ("cabecera", "meta", "metadatos", "ejecucion"):
            if isinstance(d.get(k), dict):
                out |= semillas_de(d[k])
    elif isinstance(d, list):
        for x in d[:5]:
            if isinstance(x, dict): out |= semillas_de(x)
    return out

hallazgos = []; ilegibles = []; nombres = []
pat_nombre = re.compile(r"(?<!\d)(89|9[0-2]|12[5-9]|13[01])(?!\d)")

# 1. Árbol de trabajo
n_arbol = 0
for p in (RAIZ / "datos").rglob("*"):
    if not p.is_file() or not (p.name.endswith(".json") or p.name.endswith(".json.gz")): continue
    n_arbol += 1
    d, err = cabecera(p.read_bytes(), p.name.endswith(".gz"))
    if err: ilegibles.append(("arbol", str(p.relative_to(RAIZ)), err)); continue
    s = semillas_de(d) & BUSCADAS
    if s: hallazgos.append(("arbol", str(p.relative_to(RAIZ)), sorted(s), d.get("herramienta") if isinstance(d, dict) else None))

# 2. Ramas remotas: blobs únicos
ramas = [r for r in git("for-each-ref", "--format=%(refname:short)", "refs/remotes/origin", text=True).stdout.split() if r != "origin/HEAD" and r != "origin"]
blobs = {}
for r in ramas:
    for linea in git("ls-tree", "-r", r, "--", "datos/", text=True).stdout.splitlines():
        meta, ruta = linea.split("\t", 1)
        h = meta.split()[2]
        if ruta.endswith(".json") or ruta.endswith(".json.gz"):
            blobs.setdefault(h, set()).add((r, ruta))
print(f"ramas remotas: {len(ramas)}; blobs JSON únicos en datos/: {len(blobs)}; ficheros del árbol: {n_arbol}")
proc = subprocess.Popen(["git", "-C", str(RAIZ), "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
for h, usos in blobs.items():
    proc.stdin.write((h + "\n").encode()); proc.stdin.flush()
    cab = proc.stdout.readline().split()
    tam = int(cab[2]); datos = proc.stdout.read(tam); proc.stdout.read(1)
    ruta = next(iter(usos))[1]
    d, err = cabecera(datos, ruta.endswith(".gz"))
    if err: ilegibles.append(("blob " + h[:8], ruta, err)); continue
    s = semillas_de(d) & BUSCADAS
    if s:
        for r, ru in sorted(usos):
            hallazgos.append((r, ru, sorted(s), d.get("herramienta") if isinstance(d, dict) else None))
proc.stdin.close(); proc.wait()

# 3. Nombres de fichero con el número como semilla (_89.json, _125.json.gz ...)
pat_fin = re.compile(r"_(89|9[0-2]|12[5-9]|13[01])\.json(\.gz)?$")
for h, usos in blobs.items():
    for r, ru in usos:
        if pat_fin.search(ru): nombres.append((r, ru))

print(f"HALLAZGOS EN CABECERAS: {len(hallazgos)}")
for x in hallazgos[:200]: print("  ", x)
print(f"NOMBRES CON SUFIJO DE SEMILLA BUSCADA: {len(nombres)}")
for x in sorted(nombres)[:200]: print("  ", x)
print(f"ILEGIBLES: {len(ilegibles)}")
for x in ilegibles[:50]: print("  ", x)
