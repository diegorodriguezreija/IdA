"""Regenera la base de equivalencia desde el worktree de main (origin/main), con las funciones de
herramientas/equivalencia.py de ese árbol, y compara main con ella. Sin comandos de git: el worktree de main ya está en
origin/main, así que no hace falta el worktree temporal que crea ``--base`` (y que borra con ``--force``).

Uso: python base_equivalencia.py generar|comparar <raiz_main> <carpeta_base>
"""
import os
import sys

orden, raiz, carpeta = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
sys.path.insert(0, os.path.join(raiz, "herramientas"))
import equivalencia as eq  # noqa: E402

assert os.path.abspath(eq.RAIZ) == raiz, (eq.RAIZ, raiz)
eq.DIR_DATOS = carpeta
os.makedirs(carpeta, exist_ok=True)
if orden == "generar":
    for s in eq.SEMILLAS:
        eq.ejecutar_evaluacion(raiz, s, os.path.join(carpeta, f"base_{s}.json"), con_herencia=False)
    eq.ejecutar_evaluacion(raiz, 31, os.path.join(carpeta, "base_herencia_31.json"), con_herencia=True,
                           legado_salida=os.path.join(carpeta, "legado_herencia_31.json"))
    with open(os.path.join(carpeta, "base_ref.txt"), "w", encoding="utf-8") as f:
        f.write(f"{sys.argv[4]}\n")
        f.write("python.exe herramientas/equivalencia.py --base (sus funciones ejecutar_evaluacion, con los mismos "
                "parámetros, sobre el worktree de origin/main; sin el worktree temporal)\n")
    print("BASE GENERADA")
else:
    raise SystemExit(eq.comparar_con_base())
