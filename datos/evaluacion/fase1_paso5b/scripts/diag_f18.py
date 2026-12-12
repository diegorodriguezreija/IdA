"""F1-8, tarea 1 (diagnóstico, solo lectura): DoorKey-5x5 con el evaluador de MiniGrid del árbol RAIZ, y por episodio
cuántos latidos y Actuaciones del primer contacto (Accion con motivo «probar ...») hay antes de coger la llave por primera
vez, con el nivel de alimentación (y Soma.hambre()) en esos momentos.

Uso: diag_f18.py RAIZ SALIDA.json --semilla S --episodios N [--sin-manual] [--plazo-logico 40]
     [--entorno E] [--sin-primer-contacto] [--sin-regla]

- Envuelve ``Organismo.vivir`` del evaluador para anotar cada latido; no cambia la conducta (solo lee la Onda y el soma).
- ``--sin-primer-contacto``: ``Alimentarse.PRIMER_CONTACTO = False`` (ablación diagnóstica, tarea 1b).
- ``--sin-regla``: apaga la regla nueva de la rama (``Alimentarse.INCENTIVO = False``), si existe (P2).
"""
import argparse
import json
import os
import sys

p = argparse.ArgumentParser()
p.add_argument("raiz")
p.add_argument("salida")
p.add_argument("--semilla", type=int, required=True)
p.add_argument("--episodios", type=int, default=200)
p.add_argument("--entorno", default="MiniGrid-DoorKey-5x5-v0")
p.add_argument("--sin-manual", action="store_true")
p.add_argument("--plazo-logico", type=float, default=40.0)
p.add_argument("--sin-primer-contacto", action="store_true")
p.add_argument("--sin-regla", action="store_true")
a = p.parse_args()

raiz = os.path.abspath(a.raiz)
sys.path.insert(0, raiz)
sys.path.insert(0, os.path.join(raiz, "herramientas"))
import evaluar_minigrid as ev  # noqa: E402
from datos_json import escribir_episodios  # noqa: E402

ablaciones = []
if a.sin_primer_contacto or a.sin_regla:
    from ida.s1.reaccionar.estrategias.alimentarse import Alimentarse
    if a.sin_primer_contacto:
        Alimentarse.PRIMER_CONTACTO = False
        ablaciones.append("sin_primer_contacto")
    if a.sin_regla:
        if not hasattr(Alimentarse, "INCENTIVO"):
            raise SystemExit("este árbol no tiene Alimentarse.INCENTIVO")
        Alimentarse.INCENTIVO = False
        ablaciones.append("sin_regla")

EPISODIOS = []
Base = ev.Organismo


class Anotado(Base):  # type: ignore[misc,valid-type]
    def vivir(self, n, al_latir=None, **kw):
        m = self.mundo if hasattr(self, "mundo") else None
        reg = {"probar_latidos": [], "probar_propuesto": 0, "llave_latido": None, "llave_alim": None,
               "accion_llave_delante": {}}
        previo = {"probar": False}

        def anotar(o, onda, *resto):
            if al_latir is not None:
                al_latir(o, onda, *resto)
            mm = m if m is not None else o.mundo
            h = mm.hitos
            acc = onda.ef("Accion").get("Accion")
            motivo = str(acc.carga.get("motivo", "")) if acc is not None else ""
            en_mano = h.get("primera_llave") is not None
            if reg["llave_latido"] is None and en_mano:
                reg["llave_latido"] = o.ciclo
                reg["llave_paso"] = h.get("primera_llave")
                reg["llave_alim"] = round(float(o.soma.alimentacion), 2)
            propone = any(e.carga.get("nombre") == "alimentarse" and e.carga.get("paso") == "probar"
                          for e in onda.estrategias.values())
            if propone and not en_mano:
                reg["probar_propuesto"] += 1
            es_probar = motivo.startswith("probar ")
            if es_probar:
                reg["probar_latidos"].append({"latido": o.ciclo, "paso": mm.t, "alim": round(float(o.soma.alimentacion), 2),
                                              "hambre": round(float(o.soma.hambre()), 4), "antes_llave": not en_mano,
                                              "clase": motivo[len("probar "):], "nueva": not previo["probar"]})
            previo["probar"] = es_probar

        r = super().vivir(n, al_latir=anotar, **kw)
        EPISODIOS.append(reg)
        return r


ev.Organismo = Anotado
res = ev.evaluar_entorno(a.entorno, a.episodios, a.semilla, sin_manual=a.sin_manual, plazo_logico=a.plazo_logico,
                         constantes=False, quiet=True)
assert len(EPISODIOS) == len(res["por_episodio"])
for fila, reg in zip(res["por_episodio"], EPISODIOS):
    pl = reg["probar_latidos"]
    antes = [x for x in pl if x["antes_llave"]]
    fila["f18"] = {
        "probar_latidos_antes_llave": len(antes),
        "probar_actuaciones_antes_llave": sum(1 for x in antes if x["nueva"]),
        "probar_latidos_total": len(pl),
        "probar_propuesto_antes_llave": reg["probar_propuesto"],
        "alim_probar_antes_llave": [x["alim"] for x in antes if x["nueva"]],
        "hambre_probar_antes_llave": [x["hambre"] for x in antes if x["nueva"]],
        "paso_probar_antes_llave": [x["paso"] for x in antes if x["nueva"]],
        "clases_probar_antes_llave": [x["clase"] for x in antes if x["nueva"]],
        "probar_actuaciones": [{k: x[k] for k in ("paso", "alim", "hambre", "clase", "antes_llave")} for x in pl if x["nueva"]],
        "llave_paso": reg.get("llave_paso"),
        "llave_alim": reg["llave_alim"],
    }
res["f18"] = {"raiz": raiz, "ablaciones": ablaciones, "sin_manual": a.sin_manual, "plazo_logico": a.plazo_logico}
real = escribir_episodios(a.salida, res, ensure_ascii=False)
print(f"{a.entorno} s{a.semilla} {ablaciones}: éxito {res['tasa_exito']} % ({res['exitos']}/{res['episodios']}),"
      f" cortados {res['latidos_cortados']} -> {real}")
