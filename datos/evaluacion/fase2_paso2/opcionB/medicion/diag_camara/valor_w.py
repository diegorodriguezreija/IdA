"""Diagnóstico de solo lectura (encargo 27, opción B, respuesta del director): ¿por qué la cámara anula menos en la rama?
Compara, ensayo a ensayo (semilla, vida, ensayo; ensayos de prueba), el valor de W (la confianza de NUTRITIVO de la clase W)
al abrir la muestra (``valor_W_muestra``) y al abrir la respuesta (``valor_W``), en la rama y en ``main`` (la ablación por
identidad, idéntica a B1 en 120 de 120 vidas, que sí registra el valor al abrir la muestra).

Uso: valor_w.py <carpeta_rama> <prefijo_rama> <carpeta_main> <prefijo_main>
"""
import os
import statistics as st
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
from datos_json import leer_json  # noqa: E402

UMBRAL = 0.5   # ``Valoracion.cree``: con confianza ≥ 0,5, nutritivo = v = 0,6; por debajo, 0 (el umbral de responder)


def ensayos(carpeta: str, prefijo: str) -> dict:
    out = {}
    for s in (31, 32):
        for f in leer_json(os.path.join(carpeta, f"{prefijo}_{s}.json.gz"))["vidas_filas"]:
            for e in f["ensayos"]:
                if not e["previo"]:
                    out[(s, f["vida"], e["ensayo"])] = e
    return out


def media(xs: list) -> str:
    xs = [x for x in xs if x is not None]
    return f"{st.mean(xs):.3f} (n {len(xs)})" if xs else "—"


r, m = ensayos(sys.argv[1], sys.argv[2]), ensayos(sys.argv[3], sys.argv[4])
claves = sorted(set(r) & set(m))
print(f"ensayos de prueba pareados: {len(claves)}; anulados rama {sum(r[k]['anulado'] for k in claves)}, "
      f"main {sum(m[k]['anulado'] for k in claves)}")
for nombre, sel in (("todos", claves),
                    ("rama recoge, main anula", [k for k in claves if not r[k]["anulado"] and m[k]["anulado"]]),
                    ("rama anula, main recoge", [k for k in claves if r[k]["anulado"] and not m[k]["anulado"]]),
                    ("los dos anulan", [k for k in claves if r[k]["anulado"] and m[k]["anulado"]])):
    vr = [r[k].get("valor_W_muestra") for k in sel]
    vm = [m[k].get("valor_W_muestra") for k in sel]
    bajo_r = sum(1 for x in vr if x is not None and x < UMBRAL)
    bajo_m = sum(1 for x in vm if x is not None and x < UMBRAL)
    print(f"- {nombre} ({len(sel)}): valor de W al abrir la muestra, rama {media(vr)}, main {media(vm)}; "
          f"por debajo de {UMBRAL}: rama {bajo_r}, main {bajo_m}; al abrir la respuesta, rama "
          f"{media([r[k].get('valor_W') for k in sel])}, main {media([m[k].get('valor_W') for k in sel])}")
