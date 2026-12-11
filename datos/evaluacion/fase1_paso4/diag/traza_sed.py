"""Diagnóstico de la sed en Crafter (punto 2 del director): ¿se olvida el valor de beber entre una sed y la siguiente?
Uso (desde la raíz del árbol): python traza_sed.py <semilla> <pasos> <salida.json> [--sin-herencia]

Ejecuta evaluar_crafter.evaluar en el modo del humo (vista oficial, manual estricto, Equilibrado, plazo lógico 40) y anota:
- cada refuerzo del valor de la acción con la sed entre las necesidades que subió (beber): el latido, los latidos desde el
  refuerzo anterior para la sed, lo guardado y lo que se recuperaba justo antes (``valor_en``), los refuerzos y las
  consolidaciones;
- cada confirmación de la creencia «agua NUTRITIVO»: lo guardado y lo recuperado justo antes;
- cada descanso (``_consolidar_descanso``).
Cada Memoria nueva es una vida nueva (el índice coincide con ``por_episodio``). No cambia la conducta (solo lee)."""
import json
import sys

sys.path.insert(0, ".")
sys.path.insert(0, "herramientas")

import evaluar_crafter as ec  # noqa: E402
from ida.nucleo.memoria import proposiciones as pr  # noqa: E402
from ida.nucleo.vocabulario import Relacion  # noqa: E402

semilla, pasos, salida = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
sin_herencia = "--sin-herencia" in sys.argv
EVENTOS = []
vida = [-1]


def _vida(reloj):
    return vida[0]


from ida.nucleo.memoria import Memoria  # noqa: E402

orig_init = Memoria.__init__


def init(self, *a, **k):
    orig_init(self, *a, **k)
    vida[0] += 1


Memoria.__init__ = init


orig_reforzar = pr.Registro.reforzar


def reforzar(self, reloj, necesidades=()):
    if "sed" in necesidades:
        t, n = self.refuerzos_necesidad.get("sed", (reloj, 0))
        entrada = self.por_necesidad.get("sed")
        EVENTOS.append({"ev": "beber", "vida": _vida(reloj), "latido": reloj, "dt": reloj - t if n else None, "n": n,
                        "consolidadas": self.consolidadas,
                        "guardado": round(entrada[0], 4) if entrada else None,
                        "recuperado": round(self.valor_en(reloj, "sed"), 4) if entrada else None})
    return orig_reforzar(self, reloj, necesidades)


orig_confirmar = pr.Proposicion.confirmar


def confirmar(self, ahora, *a, **k):
    if self.sujeto == "agua" and self.relacion == Relacion.NUTRITIVO:
        EVENTOS.append({"ev": "creencia", "vida": _vida(ahora), "latido": ahora,
                        "dt": ahora - self.t_confirmacion if self.c_base is not None else None,
                        "practica": self.practica, "guardado": round(self.c_exp, 4),
                        "recuperado": round(self.c_exp_en(ahora), 4)})
    return orig_confirmar(self, ahora, *a, **k)


orig_descanso = pr.Proposiciones._consolidar_descanso


def descanso(self, ahora):
    n = orig_descanso(self, ahora)
    EVENTOS.append({"ev": "descanso", "vida": _vida(ahora), "latido": ahora, "consolidadas": n})
    return n


pr.Registro.reforzar = reforzar
pr.Proposicion.confirmar = confirmar
pr.Proposiciones._consolidar_descanso = descanso
res = ec.evaluar(pasos_objetivo=pasos, semilla_base=semilla, perfil="Equilibrado", vista="oficial", sin_herencia=sin_herencia,
                 manual="estricto", quiet=True, plazo_logico=40.0)
out = {"semilla": semilla, "pasos": pasos, "sin_herencia": sin_herencia, "score": res["score"],
       "causas_muerte": res["causas_muerte"], "latidos_cortados": res["latidos_cortados"],
       "por_episodio": [{"latidos": e["latidos"], "causa": e.get("causa_muerte")} for e in res["por_episodio"]],
       "eventos": EVENTOS}
json.dump(out, open(salida, "w", encoding="utf-8"), ensure_ascii=False)
print(json.dumps({k: out[k] for k in ("score", "causas_muerte", "latidos_cortados")}, ensure_ascii=False))
