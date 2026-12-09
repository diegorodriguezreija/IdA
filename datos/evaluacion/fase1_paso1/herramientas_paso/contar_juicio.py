"""Fase 1, paso 1: cuántas veces el cuerpo juzga cada resultado y cuántas veces COMER no es evidencia («saciado» o
«agente»), en Crafter y en MiniGrid. Solo observa: envuelve ``Organismo.vivir`` con un gancho de lectura y llama a la
herramienta de evaluación de siempre con sus argumentos.

Uso: python contar_juicio.py RAIZ_ARBOL SALIDA.json {crafter|minigrid} ARGUMENTOS_DE_LA_HERRAMIENTA...
"""
import json
import os
import sys
from collections import Counter

RAIZ, SALIDA, MUNDO, ARGS = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
from ida.core import latido  # noqa: E402

cuenta: Counter = Counter()
original = latido.Organismo.vivir


def vivir(self, max_latidos, al_latir=None):
    def gancho(o, onda):
        a = onda.ef("Accion").get("Accion")
        if a is not None and a.carga.get("juicio") is not None:
            c = a.carga
            verbo = getattr(c.get("verbo"), "value", str(c.get("verbo")))
            clase = str(c.get("clase", "")) if verbo == "COMER" else "*"
            cuenta[f"{verbo}|{c['juicio']}|{c.get('sin_evidencia') or '-'}|{clase}"] += 1
        if al_latir is not None:
            al_latir(o, onda)
    return original(self, max_latidos, al_latir=gancho)


latido.Organismo.vivir = vivir
if MUNDO == "crafter":
    import evaluar_crafter as herramienta
else:
    import evaluar_minigrid as herramienta
codigo = herramienta.main(ARGS)
with open(SALIDA, "w", encoding="utf-8") as f:
    json.dump({"mundo": MUNDO, "argumentos": ARGS, "cuenta": dict(sorted(cuenta.items()))}, f, ensure_ascii=False, indent=1)
sys.exit(codigo or 0)
