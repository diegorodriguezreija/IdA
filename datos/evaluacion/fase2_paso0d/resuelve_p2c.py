"""Fase 2, paso 0d (P2c): resuelve los tres conflictos de la combinación con el aparato, según DISENO.md, apartado 8
(aprobado el 16/12). Solo en los worktrees de medición, sin commit. Ninguna línea de ningún lado cambia:
- ``.gitignore`` y ``herramientas/laboratorio_estadistica.py``: los dos lados, uno tras otro (en el segundo, separados
  por dos líneas en blanco, como entre funciones);
- ``docs/HOJA_DE_RUTA.md``: el lado de la base (no afecta a la ejecución).

Uso: resuelve_p2c.py WORKTREE [FICHERO ...]   (por defecto, los tres)
"""

import os
import re
import sys

BLOQUE = re.compile(r"^<<<<<<< [^\n]*\n(.*?)^=======\r?\n(.*?)^>>>>>>> [^\n]*\n", re.S | re.M)
REGLAS = {".gitignore": "union", "herramientas/laboratorio_estadistica.py": "union_funciones",
          "docs/HOJA_DE_RUTA.md": "base"}


def resolver(texto: str, regla: str) -> str:
    def uno(m: "re.Match[str]") -> str:
        base, aparato = m.group(1), m.group(2)
        if regla == "base":
            return base
        if regla == "union_funciones" and base.strip() and aparato.strip():
            fin = "\r\n" if base.endswith("\r\n") else "\n"
            return base.rstrip("\r\n") + fin * 3 + aparato
        return base + aparato
    if "<<<<<<<" not in texto:
        raise SystemExit("sin marcas de conflicto")
    nuevo, n = BLOQUE.subn(uno, texto)
    if n == 0 or "<<<<<<<" in nuevo or ">>>>>>>" in nuevo:
        raise SystemExit("conflicto inesperado")
    return nuevo


def main() -> None:
    raiz = sys.argv[1]
    for ruta in sys.argv[2:] or list(REGLAS):
        regla = REGLAS[ruta]
        p = os.path.join(raiz, ruta)
        with open(p, encoding="utf-8", newline="") as f:
            texto = f.read()
        nuevo = resolver(texto, regla)  # antes de abrir para escribir: si falla, el fichero queda como estaba
        with open(p, "w", encoding="utf-8", newline="") as f:
            f.write(nuevo)
        print(f"{ruta}: {regla}")


if __name__ == "__main__":
    main()
