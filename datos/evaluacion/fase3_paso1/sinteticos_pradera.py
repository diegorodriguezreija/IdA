"""Fase 3, paso 1 (encargo 43), parte D.1: los sintéticos de la pradera, sin IdA.

Agentes guionizados que leen solo la Observación (como el ``BuscadorGuionizado`` del piloto) y las medidas de
``medidas_paso1.py`` sobre el mismo mundo. Los agentes y los veredictos esperados están en DISENO.md, D.1, escritos
antes de ejecutar esto.

- ``ninguna``: la conducta de ``main`` guionizada. ``i``: más la cara (i). ``ii``: más la cara (ii). ``dos``: las dos.
- ``buscador``: el ``BuscadorGuionizado`` del piloto, sin cambios (techo).
- Sufijo ``_sin`` / ``_con``: sin manual (lo que es comida se sabe al probarlo) o con manual (se sabe desde el nacer).

Uso (desde la raíz):
    python datos/evaluacion/fase3_paso1/sinteticos_pradera.py vidas <agente> <replica> <salida.json>
    python datos/evaluacion/fase3_paso1/sinteticos_pradera.py veredictos <carpeta> <salida.json>

Réplica r (0–4): semillas 31–33, ``sem_vida = s·1000 + n·r + v`` con v = 0 … n − 1; n = ``VIDAS_POR_SEMILLA``
(10 en el encargo 43; 50, réplicas de 150 vidas, desde la decisión 3 del 21/12/2026). lobos=3, reposicion=60, longitud=3000.
"""
from __future__ import annotations

import importlib.util
import json
import math
import os
import random
import statistics
import sys
import time
from typing import Any, Dict, List, Set, Tuple

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from herramientas.laboratorio_estadistica import comparar_medias, ic_media, veredicto_diferencia  # noqa: E402
from ida.mundos.pradera import MundoPradera  # noqa: E402
from ida.mundos.pradera.entorno import ARBUSTO_CON_BAYAS, MOVIMIENTOS, RIO, Pos  # noqa: E402
from medidas_paso1 import UMBRAL, SondaPaso1, medidas_vida, urgencia  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "diagnostico_piloto", os.path.join(RAIZ, "datos", "evaluacion", "pradera", "piloto", "diagnostico_piloto.py"))
piloto = importlib.util.module_from_spec(_spec)
assert _spec.loader is not None
_spec.loader.exec_module(piloto)

LOBOS, REPOSICION, LONGITUD = 3, 60, 3000
SEMILLAS = (31, 32, 33)
DIR_A_ACCION: Dict[Pos, str] = {v: k for k, v in MOVIMIENTOS.items()}
ALFA = 0.01
VIDAS_POR_SEMILLA = int(os.environ.get("VIDAS_POR_SEMILLA", "50"))
GRACIA, CICLO = 30, 10   # el ciclo de agotamiento visto en B.0.2: 30 latidos seguidos y después 10 y 10


def _activo(t: int) -> bool:
    """¿Toca moverse en el t-ésimo paso seguido con la estrategia elegible? 30 sí, después 10 no y 10 sí."""
    return t < GRACIA or ((t - GRACIA) // CICLO) % 2 == 1


class AgenteCaras:
    """La conducta de ``main`` guionizada, con las caras (i) y (ii) opcionales."""

    def __init__(self, cara_i: bool, cara_ii: bool, manual: bool, semilla: int) -> None:
        self.cara_i, self.cara_ii = cara_i, cara_ii
        self.conoce = {RIO: manual, ARBUSTO_CON_BAYAS: manual}
        self.rng = random.Random(semilla)
        self.visitadas: Dict[Pos, int] = {}
        self.suma = [0.0, 0.0]
        self.t_explora = 0
        self.t_busca = 0

    def _hacia(self, yo: Pos, obj: Pos, transitables: Set[Pos], casillas: Dict[Pos, str]) -> str:
        return piloto.BuscadorGuionizado._paso_hacia(self, yo, obj, transitables, casillas)  # type: ignore[arg-type]

    def _menos_visitado(self, yo: Pos, transitables: Set[Pos], alejarse: bool) -> str:
        n = max(1, len(self.visitadas))
        cx, cy = self.suma[0] / n, self.suma[1] / n

        def clave(p: Pos) -> Tuple[float, float, float]:
            lejos = -(abs(p[0] - cx) + abs(p[1] - cy)) if alejarse else 0.0
            return (self.visitadas.get(p, 0), lejos, self.rng.random())

        p = min(transitables, key=clave)
        return DIR_A_ACCION[(p[0] - yo[0], p[1] - yo[1])]

    def decidir(self, obs: Any) -> str:
        if obs.dormido:
            return "noop"
        yo = piloto._pos_de_ubicacion(obs.ubicacion)
        self.visitadas[yo] = self.visitadas.get(yo, 0) + 1
        self.suma[0] += yo[0]
        self.suma[1] += yo[1]
        vit = obs.vitales or {}
        nivel = {RIO: int(round(vit.get("agua", 100.0) * 9.0 / 100.0)),
                 ARBUSTO_CON_BAYAS: int(round(vit.get("comida", 100.0) * 9.0 / 100.0))}
        energia = int(round(vit.get("energia", 100.0) * 9.0 / 100.0))
        u = {c: urgencia(n) for c, n in nivel.items()}
        u_max = max(u.values())
        cuerpo = obs.cuerpo or {}
        delante = (cuerpo.get("delante") or {}).get("clase")
        casillas: Dict[Pos, str] = cuerpo.get("casillas") or {}

        # Consumir lo que tiene delante: lo conocido si le falta; lo no probado si u > 0,3 (prueba al alcance)
        if delante in self.conoce:
            if self.conoce[delante] and nivel[delante] < 9:
                return "do"
            if not self.conoce[delante] and u_max > UMBRAL:
                self.conoce[delante] = True
                return "do"
        if energia <= 3:
            self.t_explora = self.t_busca = 0
            return "sleep"

        transitables: Set[Pos] = set()
        vis: Dict[str, List[Pos]] = {RIO: [], ARBUSTO_CON_BAYAS: []}
        for ent in obs.entidades:
            pos = ent.datos.get("pos")
            if not isinstance(pos, tuple):
                continue
            if ent.rasgos.get("lugar", 0.0) >= 0.5:
                transitables.add(pos)
            elif ent.clase in vis:
                vis[ent.clase].append(pos)

        def cercano(ps: List[Pos]) -> Pos:
            return min(ps, key=lambda p: (abs(p[0] - yo[0]) + abs(p[1] - yo[1]), p))

        # Lo conocido a la vista, si lo necesita (intensidad > 0,3)
        objetivos = [p for c in vis if self.conoce[c] and u[c] > UMBRAL for p in vis[c]]
        if objetivos:
            self.t_explora = self.t_busca = 0
            return self._hacia(yo, cercano(objetivos), transitables, casillas)
        # Lo no probado al alcance, con u > 0,3: girarse hacia ello para probarlo
        nuevos = [p for c in vis if not self.conoce[c] for p in vis[c]]
        al_alcance = [p for p in nuevos if abs(p[0] - yo[0]) + abs(p[1] - yo[1]) == 1]
        if al_alcance and u_max > UMBRAL:
            return self._hacia(yo, cercano(al_alcance), transitables, casillas)
        # Cara (i): acercarse a lo no probado a la vista, con probabilidad u por paso
        if self.cara_i and nuevos and u_max > UMBRAL and self.rng.random() < u_max:
            return self._hacia(yo, cercano(nuevos), transitables, casillas)
        if not transitables:
            return "noop"
        # Explorar en calma (el mínimo de comida y agua ≥ 3), con el ciclo de agotamiento
        if min(nivel.values()) >= 3:
            t = self.t_explora
            self.t_explora += 1
            if _activo(t):
                return self._menos_visitado(yo, transitables, alejarse=False)
        else:
            self.t_explora = 0
        # Cara (ii): buscar, si una necesidad con u > 0,3 no tiene nada conocido a la vista
        sin_fuente = [c for c in u if u[c] > UMBRAL and not (self.conoce[c] and vis[c])]
        if self.cara_ii and sin_fuente:
            t = self.t_busca
            self.t_busca += 1
            ganas = max(u[c] for c in sin_fuente)
            if _activo(t) and self.rng.random() < ganas:
                return self._menos_visitado(yo, transitables, alejarse=True)
        elif not sin_fuente:
            self.t_busca = 0
        return "noop"


def vida(agente: str, sem_vida: int) -> Dict[str, Any]:
    nombre, _, manual_txt = agente.partition("_")
    manual = manual_txt == "con"
    mundo = MundoPradera(lobos=LOBOS, reposicion=REPOSICION, longitud=LONGITUD, manual=False)
    mundo.reiniciar(sem_vida)
    sonda = SondaPaso1(mundo)
    if nombre == "buscador":
        guion: Any = piloto.BuscadorGuionizado()
    else:
        guion = AgenteCaras(nombre in ("i", "dos"), nombre in ("ii", "dos"), manual, sem_vida)
    while not mundo.terminado():
        mundo.ejecutar_primitivas([guion.decidir(mundo.observar())])
    fila = medidas_vida(sonda, mundo.env.paso)
    fila.update({"sem_vida": sem_vida, "causa": mundo.diagnostico().get("causa_muerte")})
    return fila


def correr(agente: str, replica: int, salida: str) -> None:
    if not 0 <= replica <= 4:
        raise SystemExit("réplicas 0–4")
    t0 = time.perf_counter()
    vidas = []
    for s in SEMILLAS:
        for v in range(VIDAS_POR_SEMILLA):
            vidas.append(vida(agente, s * 1000 + VIDAS_POR_SEMILLA * replica + v))
    with open(salida, "w", encoding="utf-8") as f:
        json.dump({"agente": agente, "replica": replica, "t_segundos": round(time.perf_counter() - t0, 1),
                   "vidas": vidas}, f, ensure_ascii=False, indent=1)
    print(f"{agente} r{replica}: {len(vidas)} vidas, mediana {statistics.median(v['pasos'] for v in vidas)}, "
          f"{time.perf_counter() - t0:.0f}s", flush=True)


# --- veredictos -------------------------------------------------------------------------------------------------

def _comparar(d: List[float], margen: float) -> Dict[str, Any]:
    if len(d) < 2:
        return {"n": len(d), "veredicto": "sin potencia (n < 2)"}
    if all(x == 0 for x in d):
        c = {"n": len(d), "media": 0.0, "ic95": [0.0, 0.0], "p": 1.0, "dentro_margen": True, "margen": margen}
    else:
        c = comparar_medias(d, ALFA, margen)
    c["veredicto"] = veredicto_diferencia(c, ALFA)
    return c


def _mcnemar(x: List[bool], y: List[bool], margen: float) -> Dict[str, Any]:
    """«Aparece» si x es verdadero más veces que y (McNemar exacto bilateral, α = 0,01). «No aparece» si la diferencia
    va al revés con p < α o si el IC 95 % de la diferencia de proporciones pareada queda dentro de ±margen."""
    from scipy.stats import binomtest
    b = sum(1 for p, q in zip(x, y, strict=True) if p and not q)
    c = sum(1 for p, q in zip(x, y, strict=True) if q and not p)
    p = float(binomtest(b, b + c, 0.5).pvalue) if b + c else 1.0
    d = [float(p_) - float(q_) for p_, q_ in zip(x, y, strict=True)]
    _, lo, hi = ic_media(d) if any(d) else (0.0, 0.0, 0.0)
    if p < ALFA and b > c:
        v = "aparece"
    elif (p < ALFA and b < c) or (lo >= -margen and hi <= margen):
        v = "no aparece"
    else:
        v = "sin potencia"
    return {"n": len(x), "b": b, "c": c, "p": round(p, 6), "ic95": [round(lo, 4), round(hi, 4)], "veredicto": v}


def _pares(a: List[Dict[str, Any]], b: List[Dict[str, Any]], clave: str) -> List[Tuple[float, float]]:
    return [(x[clave], y[clave]) for x, y in zip(a, b, strict=True) if x[clave] is not None and y[clave] is not None]


def firmas(x: List[Dict[str, Any]], sin_cara: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Las firmas de C.2 como «X − X sin la cara», con el signo para que «aparece» sea positivo."""
    lat = [(p, q) for p, q in _pares(x, sin_cara, "latencia_vista_sed_trago")]
    return {
        "i_a_acercamiento": _comparar([p - q for p, q in _pares(x, sin_cara, "acercamiento")], 0.10),
        "i_b_conversion": _mcnemar([v["bebio"] for v in x], [v["bebio"] for v in sin_cara], 0.10),
        "i_c_latencia": _comparar([q - p for p, q in lat], 20.0),
        "ii_a_noop_sin_nada": _comparar([q - p for p, q in _pares(x, sin_cara, "noop_sin_nada")], 0.05),
        "ii_b_radio": _comparar([p - q for p, q in _pares(x, sin_cara, "radio_urgencia")], 0.10),
        "ii_c_nunca_ve_agua": _mcnemar([not v["nunca_ve_agua"] for v in x], [not v["nunca_ve_agua"] for v in sin_cara],
                                       0.10),
    }


ESPERADO = {  # DISENO.md, D.1 (None = sin predicción o no se juzga)
    ("i", "ninguna", "sin"): {"i_a_acercamiento": "aparece", "i_b_conversion": "aparece", "i_c_latencia": "aparece",
                              "ii_a_noop_sin_nada": "no aparece", "ii_b_radio": "no aparece",
                              "ii_c_nunca_ve_agua": "no aparece"},
    ("i", "ninguna", "con"): {"ii_a_noop_sin_nada": "no aparece", "ii_b_radio": "no aparece",
                              "ii_c_nunca_ve_agua": "no aparece"},
    ("dos", "ii", "sin"): {"i_a_acercamiento": "aparece"},
    ("ii", "ninguna", "sin"): {"i_a_acercamiento": "no aparece", "ii_a_noop_sin_nada": "aparece",
                               "ii_b_radio": "aparece", "ii_c_nunca_ve_agua": "aparece"},
    ("ii", "ninguna", "con"): {"ii_a_noop_sin_nada": "aparece", "ii_b_radio": "aparece",
                               "ii_c_nunca_ve_agua": "aparece"},
    ("dos", "i", "sin"): {"ii_a_noop_sin_nada": "aparece", "ii_b_radio": "aparece", "ii_c_nunca_ve_agua": "aparece"},
    ("dos", "i", "con"): {"ii_a_noop_sin_nada": "aparece", "ii_b_radio": "aparece", "ii_c_nunca_ve_agua": "aparece"},
}


def veredictos(carpeta: str, salida: str) -> None:
    def cargar(agente: str, r: int) -> List[Dict[str, Any]]:
        with open(os.path.join(carpeta, f"{agente}_r{r}.json"), encoding="utf-8") as f:
            return json.load(f)["vidas"]

    res: Dict[str, Any] = {"comparaciones": {}, "aciertos": {}, "vida": {}, "potencia_C3": {}}
    for (x, y, m), esperado in ESPERADO.items():
        nombre = f"{x} - {y} ({m})"
        por_r = [firmas(cargar(f"{x}_{m}", r), cargar(f"{y}_{m}", r)) for r in range(5)]
        res["comparaciones"][nombre] = por_r
        res["aciertos"][nombre] = {f: {"esperado": e, "veredictos": [p[f]["veredicto"] for p in por_r],
                                       "aciertos": sum(1 for p in por_r if p[f]["veredicto"] == e)}
                                   for f, e in esperado.items()}
    for ag in ("ninguna_sin", "i_sin", "ii_sin", "dos_sin", "ninguna_con", "i_con", "ii_con", "dos_con", "buscador_sin"):
        pasos = [[v["pasos"] for v in cargar(ag, r)] for r in range(5)]
        res["vida"][ag] = {"mediana_por_replica": [statistics.median(p) for p in pasos],
                           "media_por_replica": [round(statistics.mean(p), 1) for p in pasos]}
    for m in ("sin", "con"):
        d = [a["pasos"] - b["pasos"] for r in range(5) for a, b in zip(cargar(f"dos_{m}", r), cargar(f"ninguna_{m}", r),
                                                                         strict=True)]
        res["potencia_C3"][m] = {"n": len(d), "media": round(statistics.mean(d), 1),
                                 "sigma": round(statistics.stdev(d), 1),
                                 "n_para_media_100_alfa_0_05_potencia_0_8": math.ceil(
                                     ((1.96 + 0.84) * statistics.stdev(d) / 100.0) ** 2)}
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    for nombre, fs in res["aciertos"].items():
        for f_, a in fs.items():
            print(f"{nombre:24s} {f_:20s} esperado {a['esperado']:11s} aciertos {a['aciertos']}/5  {a['veredictos']}")
    for ag, v in res["vida"].items():
        print(f"vida {ag:13s} medianas {v['mediana_por_replica']}")
    print("potencia C.3:", res["potencia_C3"])


if __name__ == "__main__":
    if sys.argv[1] == "vidas":
        correr(sys.argv[2], int(sys.argv[3]), os.path.abspath(sys.argv[4]))
    elif sys.argv[1] == "veredictos":
        veredictos(os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3]))
    else:
        raise SystemExit(__doc__)
