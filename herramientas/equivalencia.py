"""Arnés de equivalencia para la reorganización por Componentes.

Permite generar la línea base desde una referencia git (por defecto eaeadaa) y
comparar el árbol actual con la línea base para comprobar la equivalencia de conducta.

Uso:
    python herramientas/equivalencia.py --base [--ref eaeadaa]   genera la línea base
    python herramientas/equivalencia.py                           compara el árbol actual con la base

Además de Crafter y de la invariancia, compara una vida del laboratorio (F2-16): la respuesta demorada con sucesos, donde
la memoria episódica decide las elecciones. Su base lleva dentro el commit con que se hizo; puede ser otro que el de las demás.
"""

import argparse
import os
import subprocess
import sys
import tempfile
from typing import Any, Dict, List, Optional, Set

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.append(os.path.dirname(os.path.abspath(__file__)))   # datos_json (política de datos), junto a esta herramienta
from datos_json import leer_json, ruta_existente  # noqa: E402

SEMILLAS = (31, 32)
PASOS = 3000
PLAZO_LOGICO = "40"
REF_DEFECTO = "06a4589"
SEMILLA_LAB = 31      # F2-16: una vida (la 1) de la prueba del paso 3 de la fase 2
PRUEBA_LAB = "respuesta_demorada_sucesos"
BASE_LAB = f"base_laboratorio_{SEMILLA_LAB}.json"
DIR_DATOS = os.path.join(RAIZ, "datos", "equivalencia")
CLAVES_IGNORADAS: Set[str] = {
    "tiempo_segundos",
    "ms_por_paso",
    "ms_por_latido",
    "plazo_logico",
    "commit",
    "arbol_limpio",
    "ficheros_sin_confirmar",
    "versiones",
    "t_segundos",
    "fecha",
}
# P0: claves que evaluar_crafter.py añadió al contar pasos del entorno. Las bases guardadas no las tienen (no se
# regeneran); se comparan solo si la base las tiene. ``pasos`` sigue siendo latidos con ``--contar latidos``.
CLAVES_NUEVAS_P0: Set[str] = {"contabilidad", "pasos_entorno", "latidos", "primitivas_por_latido", "ms_por_latido",
                              "piezas_de_mundo"}
# O22: las constantes por sistema (arriba y en cada episodio de ``por_episodio``). Solo observan; se comparan solo si la
# base las tiene, como las de P0.
CLAVES_NUEVAS_O22: Set[str] = {"constantes"}
# M7: Reward de Crafter por episodio y su media/std global (solo diagnóstico, no entra en el organismo).
CLAVES_NUEVAS_M7: Set[str] = {"recompensa", "recompensa_media", "recompensa_std"}
# Fase 2, paso 0b (C1): los diagnósticos del aprovechamiento de §6.4 (arriba y por episodio) y la vivencia por episodio.
# Solo leen; se comparan solo si la base las tiene, como las anteriores.
CLAVES_NUEVAS_C1: Set[str] = {"diagnosticos", "vivencia", "fraccion_hambre"}
CLAVES_NUEVAS: Set[str] = CLAVES_NUEVAS_P0 | CLAVES_NUEVAS_O22 | CLAVES_NUEVAS_M7 | CLAVES_NUEVAS_C1


def argumentos_contabilidad(raiz_arbol: str) -> List[str]:
    """``--contar latidos`` (la contabilidad de las bases guardadas) si el evaluar_crafter.py del árbol la admite; los
    árboles anteriores a P0 solo cuentan latidos y no conocen la opción."""
    with open(os.path.join(raiz_arbol, "herramientas", "evaluar_crafter.py"), encoding="utf-8") as f:
        return ["--contar", "latidos"] if '"--contar"' in f.read() else []


def resolver_hash_git(ref: str) -> str:
    """Obtiene el hash de commit completo para una referencia git."""
    res = subprocess.run(["git", "rev-parse", ref], capture_output=True, text=True, check=True, cwd=RAIZ)
    return res.stdout.strip()


def ejecutar_evaluacion(
    raiz_arbol: str,
    semilla: int,
    salida_json: str,
    con_herencia: bool = False,
    legado_salida: Optional[str] = None,
) -> None:
    """Ejecuta evaluar_crafter.py del árbol indicado con los parámetros fijados."""
    script_evaluar = os.path.join(raiz_arbol, "herramientas", "evaluar_crafter.py")
    cmd = [
        sys.executable,
        script_evaluar,
        "--pasos",
        str(PASOS),
        "--semilla",
        str(semilla),
        "--vista",
        "oficial",
        *([] if con_herencia else ["--sin-herencia"]),
        "--manual",
        "estricto",
        "--plazo-logico",
        PLAZO_LOGICO,
        *argumentos_contabilidad(raiz_arbol),
        "--quiet",
        "--salida",
        salida_json,
        *(["--legado-salida", legado_salida] if legado_salida else []),
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, check=True, cwd=raiz_arbol)


def ejecutar_laboratorio(raiz_arbol: str, salida_json: str) -> None:
    """Ejecuta una vida de IdA en la respuesta demorada con sucesos, con el árbol indicado."""
    cmd = [sys.executable, os.path.join(raiz_arbol, "herramientas", "laboratorio_rd.py"), "ejecutar", "--prueba", PRUEBA_LAB,
           "--mundo", "minigrid", "--agente", "ida", "--semilla", str(SEMILLA_LAB), "--vidas", "1", "--plazo-logico", PLAZO_LOGICO,
           "--quiet", "--salida", salida_json]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, check=True, cwd=raiz_arbol)


def generar_base(ref: str, solo_faltan: bool = False) -> int:
    """Genera la línea base en datos/equivalencia/ clonando ref en un worktree temporal fuera del repo."""
    os.makedirs(DIR_DATOS, exist_ok=True)
    hash_ref = resolver_hash_git(ref)
    comando_exacto = f"{os.path.basename(sys.executable)} " + " ".join(sys.argv)

    tmp_dir = tempfile.gettempdir()
    wt_dir = os.path.join(tmp_dir, f"ida_wt_base_{os.getpid()}")
    try:
        subprocess.run(["git", "worktree", "add", "--detach", wt_dir, ref], capture_output=True, text=True, check=True, cwd=RAIZ)
        for s in SEMILLAS:
            salida = os.path.join(DIR_DATOS, f"base_{s}.json")
            if not (solo_faltan and os.path.exists(ruta_existente(salida))):
                ejecutar_evaluacion(wt_dir, s, salida, con_herencia=False)

        salida_herencia = os.path.join(DIR_DATOS, "base_herencia_31.json")
        salida_legado = os.path.join(DIR_DATOS, "legado_herencia_31.json")
        if not (solo_faltan and os.path.exists(ruta_existente(salida_herencia)) and os.path.exists(salida_legado)):
            ejecutar_evaluacion(wt_dir, 31, salida_herencia, con_herencia=True, legado_salida=salida_legado)

        salida_lab = os.path.join(DIR_DATOS, BASE_LAB)
        if not (solo_faltan and os.path.exists(ruta_existente(salida_lab))):
            ejecutar_laboratorio(wt_dir, salida_lab)

        if not solo_faltan:
            ref_txt = os.path.join(DIR_DATOS, "base_ref.txt")
            with open(ref_txt, "w", encoding="utf-8") as f:
                f.write(f"{hash_ref}\n{comando_exacto}\n")
    finally:
        subprocess.run(["git", "worktree", "remove", "--force", wt_dir], capture_output=True, text=True, cwd=RAIZ)
    return 0


def comparar_estructuras(base: Any, actual: Any, ruta: str = "") -> List[str]:
    """Compara recursivamente dos estructuras ignorando CLAVES_IGNORADAS a cualquier profundidad."""
    diferencias: List[str] = []
    if isinstance(base, dict) and isinstance(actual, dict):
        todas_claves = sorted(set(base.keys()) | set(actual.keys()))
        for k in todas_claves:
            if k in CLAVES_IGNORADAS or (k in CLAVES_NUEVAS and k not in base):
                continue
            subruta = f"{ruta}.{k}" if ruta else str(k)
            if k not in base:
                diferencias.append(f"{subruta}: <no presente en base> → {actual[k]!r}")
            elif k not in actual:
                diferencias.append(f"{subruta}: {base[k]!r} → <no presente en actual>")
            else:
                diferencias.extend(comparar_estructuras(base[k], actual[k], subruta))
    elif isinstance(base, list) and isinstance(actual, list):
        if len(base) != len(actual):
            diferencias.append(f"{ruta}: longitud {len(base)} → {len(actual)}")
        for i in range(min(len(base), len(actual))):
            subruta = f"{ruta}[{i}]"
            diferencias.extend(comparar_estructuras(base[i], actual[i], subruta))
    else:
        if base != actual:
            diferencias.append(f"{ruta}: {base!r} → {actual!r}")
    return diferencias


def comparar_con_base() -> int:
    """Ejecuta las mediciones en el árbol actual y las compara con la línea base."""
    ficheros_base = [
        os.path.join(DIR_DATOS, f"base_{s}.json") for s in SEMILLAS
    ] + [
        os.path.join(DIR_DATOS, "base_herencia_31.json"),
        os.path.join(DIR_DATOS, "legado_herencia_31.json"),
        os.path.join(DIR_DATOS, BASE_LAB),
    ]
    for base_path in ficheros_base:
        if not os.path.exists(ruta_existente(base_path)):
            print(f"Error: falta el fichero de base {base_path}. Ejecuta primero con --base.", file=sys.stderr)
            print("EQUIVALENCIA: FALLA")
            return 1

    todas_identicas = True
    with tempfile.TemporaryDirectory(prefix="ida_equiv_actual_") as tmp_actual:
        for s in SEMILLAS:
            salida_actual = os.path.join(tmp_actual, f"actual_{s}.json")
            ejecutar_evaluacion(RAIZ, s, salida_actual, con_herencia=False)

            base_path = os.path.join(DIR_DATOS, f"base_{s}.json")
            base_json: Dict[str, Any] = leer_json(base_path)
            actual_json: Dict[str, Any] = leer_json(salida_actual)

            diffs = comparar_estructuras(base_json, actual_json)
            if not diffs:
                print(f"{s}: IDÉNTICO")
            else:
                todas_identicas = False
                for d in diffs[:20]:
                    print(d)

        # Medición Crafter con herencia (semilla 31, 3000 pasos)
        salida_actual_h = os.path.join(tmp_actual, "actual_herencia_31.json")
        salida_actual_legado = os.path.join(tmp_actual, "actual_legado_31.json")
        ejecutar_evaluacion(RAIZ, 31, salida_actual_h, con_herencia=True, legado_salida=salida_actual_legado)

        base_h_path = os.path.join(DIR_DATOS, "base_herencia_31.json")
        base_h_json: Dict[str, Any] = leer_json(base_h_path)
        actual_h_json: Dict[str, Any] = leer_json(salida_actual_h)

        diffs_h = comparar_estructuras(base_h_json, actual_h_json)
        if not diffs_h:
            print("31h: IDÉNTICO")
        else:
            todas_identicas = False
            for d in diffs_h[:20]:
                print(d)

        base_legado_path = os.path.join(DIR_DATOS, "legado_herencia_31.json")
        base_legado_json = leer_json(base_legado_path)
        actual_legado_json = leer_json(salida_actual_legado)

        diffs_legado = comparar_estructuras(base_legado_json, actual_legado_json)
        if not diffs_legado:
            print("31h legado: IDÉNTICO")
        else:
            todas_identicas = False
            for d in diffs_legado[:20]:
                print(d)

        # Una vida del laboratorio en la que la memoria episódica decide (F2-16)
        salida_lab = os.path.join(tmp_actual, "actual_laboratorio.json")
        ejecutar_laboratorio(RAIZ, salida_lab)
        diffs_lab = comparar_estructuras(leer_json(os.path.join(DIR_DATOS, BASE_LAB)), leer_json(salida_lab))
        if not diffs_lab:
            print("laboratorio: IDÉNTICO")
        else:
            todas_identicas = False
            print(f"laboratorio: {len(diffs_lab)} diferencias")
            for d in diffs_lab[:20]:
                print(d)

    proc_inv = subprocess.run([sys.executable, os.path.join(RAIZ, "herramientas", "invariancia.py")], capture_output=True, text=True, cwd=RAIZ)
    if proc_inv.stdout:
        sys.stdout.write(proc_inv.stdout)
    if proc_inv.stderr:
        sys.stderr.write(proc_inv.stderr)

    if todas_identicas and proc_inv.returncode == 0:
        print("EQUIVALENCIA: OK")
        return 0

    print("EQUIVALENCIA: FALLA")
    return 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", action="store_true", help="genera la línea base")
    parser.add_argument("--solo-faltan", action="store_true", help="con --base, solo genera los ficheros base que falten")
    parser.add_argument("--ref", default=REF_DEFECTO, help=f"referencia git para la base (por defecto {REF_DEFECTO})")
    args = parser.parse_args()

    if args.base:
        return generar_base(args.ref, solo_faltan=args.solo_faltan)
    return comparar_con_base()


if __name__ == "__main__":
    raise SystemExit(main())
