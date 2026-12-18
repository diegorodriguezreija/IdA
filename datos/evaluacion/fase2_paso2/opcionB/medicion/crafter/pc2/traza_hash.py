"""Prueba de identidad de la ablación (encargo 27, paso 11, regla a). Fuera del repositorio; no cambia código.

Llama a evaluar() de herramientas/evaluar_crafter.py del repositorio que sea el directorio actual, con las mismas
opciones que lanzar.sh (sin herencia, vista oficial, manual estricto, Equilibrado, plazo lógico 40), y guarda la traza
(episodio, latido, verbo, objetivo) con su sha256.
Uso: python traza_hash.py <pasos> <semilla> <salida.json>   (cwd = raíz del repositorio)
"""
import hashlib
import json
import os
import sys

RAIZ = os.getcwd()
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
import evaluar_crafter as ec  # noqa: E402

pasos, semilla, salida = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
traza: list = []
res = ec.evaluar(pasos, semilla, perfil="Equilibrado", vista="oficial", sin_herencia=True, manual="estricto",
                 quiet=True, traza=traza, plazo_logico=40.0)
texto = json.dumps([list(t) for t in traza], ensure_ascii=False)
eps = [{k: e.get(k) for k in ("pasos_entorno", "pasos", "score", "logros")} for e in res.get("por_episodio", [])]
out = {"raiz": RAIZ, "pasos": pasos, "semilla": semilla, "acciones": len(traza),
       "sha256_traza": hashlib.sha256(texto.encode("utf-8")).hexdigest(),
       "sha256_episodios": hashlib.sha256(json.dumps(eps, sort_keys=True, default=str).encode("utf-8")).hexdigest(),
       "latidos_cortados": res.get("latidos_cortados"), "plazo_logico": res.get("plazo_logico"),
       "episodios": len(eps)}
with open(salida, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
with open(salida + ".traza.json", "w", encoding="utf-8") as f:
    f.write(texto)
print(json.dumps(out, ensure_ascii=False))
