"""Tabla de los contadores de ``medir.py`` (decisión 8 y repasos). Uso: python ocupacion.py <carpeta> [...]"""
import glob
import json
import os
import sys

for c in sys.argv[1:]:
    rs = []
    for r in sorted(glob.glob(os.path.join(c, "cont", "*.json"))):
        with open(r, encoding="utf-8") as f:
            rs.append(json.load(f))
    if not rs:
        print(f"{c}: sin contadores")
        continue
    t = lambda k: sum(r.get(k, 0) for r in rs)  # noqa: E731
    n = t("valiosos_cerrados")
    media = sum((r["repasos_por_suceso_media"] or 0) * r["valiosos_cerrados"] for r in rs) / n if n else 0.0
    print(f"{os.path.basename(os.path.normpath(c))} ({rs[0]['condicion']}): {len(rs)} procesos, {t('almacenes')} vidas; ocupación máxima "
          f"{max(r['maximo_guardados'] for r in rs)} de {rs[0]['cota']}; sucesos valiosos {t('sucesos_valioso')}, nulos {t('sucesos_nulo')}, dañinos "
          f"{t('sucesos_dañino')}; repasos {t('repasos')}, de no valiosos {t('repasos_de_no_valiosos')}; media por suceso valioso {media:.2f}, "
          f"sin ninguno {t('sin_ningun_repaso')} de {n}" + (f"; elegidos {t('elegidos')}, no valiosos {t('elegidos_no_valiosos')}" if t("elegidos") else ""))
