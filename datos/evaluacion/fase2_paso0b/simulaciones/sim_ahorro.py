"""F1-13: el ahorro con su nulo correcto, a nivel de ensayo (sin mundo, sin IdA).

A: 12 ensayos que alimentan; el primer contacto se fuerza en el ensayo c (antes no responde). Después responde con
p = q0 + (1 − q0)·V y cada respuesta refuerza V += alfa·(1 − V). Retención larga. T: 12 ensayos que alimentan.
- borrado (sin ahorro): T empieza con V = 0 y aprende igual que en A, sin espera forzada (responde con q0 desde el 1).
- positivo (con ahorro): T empieza con la recuperación en ~0, pero la fuerza guardada se recupera entera con el primer
  refuerzo (como ``Olvido`` de laboratorio_sinteticos: tras reforzar, R = V).
Medida antigua: L = criterio − primera, o n si no se llega (``ensayos_hasta_criterio``); ahorro = L(A) − L(T).
Medida propuesta: S = tasa de respuesta en los H ensayos que siguen a la primera respuesta, T − A; sin H ensayos
después de la primera respuesta en A o en T, la vida no cuenta (se informa).
"""
import os
import random
import sys

sys.path.insert(0, os.environ.get("IDA_HERRAMIENTAS", "herramientas"))   # la carpeta herramientas/ del repositorio
from laboratorio_estadistica import comparar_medias, ensayos_hasta_criterio  # noqa: E402

import os
N_A = 12
N_T = int(os.environ.get("AH_T", 12))
Q0, ALFA_A = 0.1, 0.3
H = int(os.environ.get("AH_H", 4))


def fase(rng, v, forzado, ahorro_guardado=None, n=12):
    resp = []
    for i in range(1, n + 1):
        if forzado is not None and i < forzado:
            resp.append(False); continue
        if forzado is not None and i == forzado:
            r = True
        else:
            r = rng.random() < Q0 + (1 - Q0) * v
        resp.append(r)
        if r:
            if ahorro_guardado is not None:
                v = max(v, ahorro_guardado); ahorro_guardado = None
            v += ALFA_A * (1 - v)
    return resp, v


def s_tasa(resp):
    try:
        i = resp.index(True)
    except ValueError:
        return None
    sig = resp[i + 1:i + 1 + H]
    return sum(sig) / H if len(sig) == H else None


def vida(rng, c, modelo):
    a, v = fase(rng, 0.0, c)
    if modelo == "borrado":
        t, _ = fase(rng, 0.0, None, n=N_T)
    else:
        t, _ = fase(rng, 0.0, None, ahorro_guardado=v, n=N_T)
    la, lt = ensayos_hasta_criterio(a, 2)["L"], ensayos_hasta_criterio(t, 2)["L"]
    sa, st = s_tasa(a), s_tasa(t)
    return la - lt, (st - sa) if sa is not None and st is not None else None


def veredicto(c):
    if c["p"] < 0.01 and c["media"] > 0:
        return "aparece"
    if c["dentro_margen"] or (c["p"] < 0.01 and c["media"] < 0):
        return "no"
    return "sinpot"


if __name__ == "__main__":
    R, V = int(sys.argv[1]), int(sys.argv[2])
    for modelo in ("borrado", "positivo"):
        for c in (1, 5, 8):
            cuenta_l, cuenta_s, ml, ms, excl = {}, {}, [], [], 0
            for rep in range(R):
                rng = random.Random(rep * 1000 + c)
                ds = [vida(rng, c, modelo) for _ in range(V)]
                l = comparar_medias([d[0] for d in ds], 0.01, 2.0)
                sv = [d[1] for d in ds if d[1] is not None]
                excl += V - len(sv)
                s = comparar_medias(sv, 0.01, 0.15)
                vl, vs = veredicto(l), veredicto(s)
                cuenta_l[vl] = cuenta_l.get(vl, 0) + 1; cuenta_s[vs] = cuenta_s.get(vs, 0) + 1
                ml.append(l["media"]); ms.append(s["media"])
            print(f"{modelo:9s} contacto A {c}: L(A)−L(T) media {sum(ml)/R:+.2f} {cuenta_l} | S media {sum(ms)/R:+.3f} "
                  f"{cuenta_s} | vidas sin H ensayos tras la 1.ª: {excl / R:.1f} de {V}")
