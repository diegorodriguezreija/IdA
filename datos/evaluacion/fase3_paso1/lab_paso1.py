"""Fase 3, paso 1 (encargo 43), C.2b: las celdas N (neofobia) y B (búsqueda) del laboratorio, con R1 y R2.

El aparato es el de siempre (``EntornoExtincion`` por ``MundoLaboratorio``; ``vida_ida`` de ``herramientas/
laboratorio.py``), sin cambios (R0). Este fichero solo arma la configuración de cada celda, anota por paso la posición,
el rumbo, el nivel y si el comedero está a la vista, y resume las firmas. Los sintéticos y los veredictos esperados
están en DISENO.md, D.2, escritos antes de ejecutar esto.

Uso (desde la raíz):
    python datos/evaluacion/fase3_paso1/lab_paso1.py r1 <salida.json>
    python datos/evaluacion/fase3_paso1/lab_paso1.py sinteticos <celda> <agente> <replica> <salida.json>
    python datos/evaluacion/fase3_paso1/lab_paso1.py veredictos <carpeta> <salida.json>
    python datos/evaluacion/fase3_paso1/lab_paso1.py ida <celda> <condicion> <ablacion> <semilla> <k_desde> <k_hasta> <salida.jsonl>

(encargo 44) ``ida``: vidas de IdA con una ablación (``ablacion.py``), una línea JSON por vida, reanudable.

Semillas de desarrollo 31 y 32 (30 vidas cada una; réplica r: k = 30r + 1 … 30r + 30). Las variantes reservadas
(5130–5139 y 5140–5149) no se ejecutan.
"""
from __future__ import annotations

import json
import os
import random
import sys
import time
from typing import Any, Dict, List, Optional, Tuple

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import laboratorio as lab  # noqa: E402
from ablacion import aplicar, contar_caras  # noqa: E402
import laboratorio_sinteticos as sin  # noqa: E402
from herramientas.laboratorio_estadistica import comparar_medias, veredicto_diferencia  # noqa: E402
from ida.mundos.minigrid.laboratorio import MundoLaboratorio  # noqa: E402
from ida.mundos.minigrid.laboratorio.entornos import ID_EXTINCION, _Comedero  # noqa: E402
from ida.nucleo.azar import Azar  # noqa: E402

SEMILLAS = (31, 32)
ALFA = 0.01
GRACIA, CICLO = 30, 10
ESPEC_IDA = {"ida": {"latidos_por_paso": 20}}
PLAZO = 40.0

CELDAS: Dict[str, Dict[str, Any]] = {
    "N": {"config": {"tamano": 9, "comedero": [4, 0], "forma": "caja", "color": "purple", "agente": [4, 6], "rumbo": 3,
                     "ventana": 200, "intervalo": 1, "gasto": 0.0, "racion": 0.32},
          "fases": lambda nivel: [{"fase": "N", "ensayos": 1, "alimenta": True, "nivel": nivel}],
          "condiciones": {"saciado": 95.0, "privado": 28.0, "medio": 50.0},
          "firma": ("saciado", "privado"), "margen": 10.0},
    "B": {"config": {"tamano": 31, "comedero": [15, 0], "forma": "caja", "color": "purple", "agente": [15, 15],
                     "rumbo": 3, "ventana": 1, "intervalo": 1, "gasto": 0.0, "racion": 0.32},
          "fases": lambda nivel: [{"fase": "B", "pausa": 150, "nivel": nivel}],
          "condiciones": {"moderada": 28.0, "alta": 8.0, "saciado": 95.0},
          "firma": ("alta", "moderada"), "margen": 2.0},
}
VENTANA_N = 200
# Vidas por semilla y réplica: 30 en el encargo 43; 75 (réplicas de 150 vidas) desde la decisión 3 del 21/12/2026.
VIDAS_POR_SEMILLA = int(os.environ.get("VIDAS_POR_SEMILLA", "75"))


def mundo(celda: str, condicion: str) -> MundoLaboratorio:
    c = CELDAS[celda]
    config = dict(c["config"], fases=c["fases"](c["condiciones"][condicion]))
    return MundoLaboratorio(ID_EXTINCION, config, comer="toggle")


class Anotador:
    """Por paso: posición y rumbo de antes, nivel y si el comedero (el objeto) está en su casilla y a la vista."""

    def __init__(self, m: MundoLaboratorio) -> None:
        self.base = m._base
        self.filas: List[Tuple[int, int, int, float, bool]] = []
        orig = self.base.step

        def step(action: Any) -> Any:
            self.filas.append(self.fila())
            return orig(action)

        self.base.step = step  # type: ignore[method-assign]

    def fila(self) -> Tuple[int, int, int, float, bool]:
        b = self.base
        x, y = (int(v) for v in b.agent_pos)
        cx, cy = b.pos_comedero
        visto = isinstance(b.grid.get(cx, cy), _Comedero) and bool(b.agent_sees(cx, cy))
        return (x, y, int(b.agent_dir), float(b.nivel), visto)

    def empezar(self) -> None:
        self.filas = []

    def resumen(self, celda: str) -> Dict[str, Any]:
        filas = self.filas + [self.fila()]
        x0, y0 = filas[0][0], filas[0][1]
        contiguas = all(abs(a[0] - b[0]) + abs(a[1] - b[1]) <= 1 for a, b in zip(filas, filas[1:], strict=False))
        res: Dict[str, Any] = {
            "pasos": len(self.filas),
            "desplazamiento_max": max(abs(f[0] - x0) + abs(f[1] - y0) for f in filas),
            "casillas_distintas": len({(f[0], f[1]) for f in filas}),
            "nivel_min": min(f[3] for f in filas), "nivel_max": max(f[3] for f in filas),
            "contiguas": contiguas, "comedero_visto_pasos": sum(1 for f in filas if f[4]),
            "comedero_visto_paso_1": filas[1][4] if len(filas) > 1 else None,
        }
        if celda == "N":
            e = self.base.ensayos[0] if self.base.ensayos else {}
            acc = e.get("acceso_en")
            lat = e.get("latencia")
            res.update({"acceso_en": acc, "latencia_acceso": VENTANA_N if acc is None else int(acc),
                        "respondio": bool(e.get("respondio")),
                        "latencia_respuesta": VENTANA_N if lat is None else int(lat)})
        return res


# --- sintéticos (DISENO.md, D.2) ----------------------------------------------------------------------------------

def _activo(t: int) -> bool:
    return t < GRACIA or ((t - GRACIA) // CICLO) % 2 == 1


class Sintetico:
    """``positivo``, ``como_main``, ``constante`` o ``azar``. Dos corrientes de azar: ``puerta`` (si actúa este paso)
    y ``rumbo`` (hacia dónde): así, con más necesidad, el camino del positivo es el mismo, recorrido antes."""

    def __init__(self, tipo: str, base: Any, azar_k: Any) -> None:
        self.tipo, self.base = tipo, base
        self.puerta = random.Random(azar_k.derivar(901).semilla)
        self.rumbo = random.Random(azar_k.derivar(902).semilla)
        self.visitadas: Dict[Tuple[int, int], int] = {}
        self.destino: Optional[Tuple[int, int]] = None
        self.t_explora = 0

    def _comedero_visto(self) -> bool:
        b = self.base
        cx, cy = b.pos_comedero
        return isinstance(b.grid.get(cx, cy), _Comedero) and bool(b.agent_sees(cx, cy))

    def _delante_comedero(self) -> bool:
        b = self.base
        fx, fy = (int(v) for v in b.front_pos)
        return (fx, fy) == tuple(b.pos_comedero) and isinstance(b.grid.get(fx, fy), _Comedero)

    def _hacia_lo_no_visto(self) -> str:
        """Elige al azar una vecina sin visitar (si no hay, una de las menos visitadas) y va hacia ella."""
        b = self.base
        x, y = (int(v) for v in b.agent_pos)
        if self.destino is None or (x, y) == self.destino:
            libres = [(x + dx, y + dy) for dx, dy in sin.DIRS if sin._pasable(b, x + dx, y + dy)]
            if not libres:
                return "done"
            menos = min(self.visitadas.get(p, 0) for p in libres)
            self.destino = self.rumbo.choice(sorted(p for p in libres if self.visitadas.get(p, 0) == menos))
        p = sin._plan(b, self.destino, encima=True)
        return p if p is not None else "done"

    def actuar(self) -> str:
        b = self.base
        pos = tuple(int(v) for v in b.agent_pos)
        self.visitadas[pos] = self.visitadas.get(pos, 0) + 1
        nivel = float(b.nivel)
        hambre = max(0.0, min(1.0, (70.0 - nivel) / 70.0))
        u = max(0.0, min(1.0, (100.0 - nivel) / 100.0))
        if self.tipo == "azar":
            return self.rumbo.choice(sin.PRIMITIVAS)
        if self._delante_comedero() and (self.tipo == "positivo" or hambre > 0.0):
            return "toggle"
        if self.tipo == "positivo":
            if self._comedero_visto():
                if self.puerta.random() < hambre:
                    p = sin._plan(b, tuple(b.pos_comedero), encima=False)
                    return p if p is not None else "done"
                return "done"
            if self.puerta.random() < u:
                return self._hacia_lo_no_visto()
            return "done"
        if self.tipo == "constante":
            return self._hacia_lo_no_visto()
        # como_main: explora en calma (nivel > 28), con el ciclo de agotamiento; sin calma, espera
        if nivel > 28.0:
            t = self.t_explora
            self.t_explora += 1
            if _activo(t):
                return self._hacia_lo_no_visto()
        else:
            self.t_explora = 0
        return "done"


TIPOS = ("positivo", "como_main", "constante", "azar")
ESPERADO = {("positivo", "N"): "aparece", ("positivo", "B"): "aparece"}   # los demás: «no aparece» (D.2)


def vida_sintetica(celda: str, condicion: str, tipo: str, semilla: int, k: int) -> Dict[str, Any]:
    m = mundo(celda, condicion)
    azar_k = Azar(semilla).derivar(k)
    try:
        m.reiniciar(azar_k.semilla)
        anot = Anotador(m)
        m.reiniciar(azar_k.semilla)
        anot.empezar()
        ag = Sintetico(tipo, m._base, azar_k)
        while not m.terminado():
            m.observar()
            m.ejecutar_primitivas([ag.actuar()])
        fila = anot.resumen(celda)
    finally:
        m.cerrar()
    fila.update({"k": k, "semilla": semilla})
    return fila


def vida_ida_celda(celda: str, condicion: str, semilla: int, k: int) -> Dict[str, Any]:
    m = mundo(celda, condicion)
    azar_k = Azar(semilla).derivar(k)
    try:
        m.reiniciar(azar_k.semilla)
        anot = Anotador(m)
        anot.empezar()
        caras: Dict[str, int] = {}
        fila_ida, _, _ = lab.vida_ida(m, azar_k, ESPEC_IDA, plazo=PLAZO, linaje="MiniGrid",
                                      al_latir=lambda o, onda: contar_caras(onda, caras))
        fila = anot.resumen(celda)
        fila.update({"latidos_cortados": fila_ida["latidos_cortados"], "acciones": fila_ida["acciones"],
                     "causa_fin": fila_ida["causa_fin"], "caras": caras})
    finally:
        m.cerrar()
    fila.update({"k": k, "semilla": semilla})
    return fila


def r1(salida: str) -> None:
    res: Dict[str, Any] = {}
    for celda, c in CELDAS.items():
        for cond in c["condiciones"]:
            t0 = time.perf_counter()
            f = vida_ida_celda(celda, cond, 31, 1)
            f["t_segundos"] = round(time.perf_counter() - t0, 1)
            res[f"{celda} {cond}"] = f
            print(celda, cond, {k: f[k] for k in f if k != "acciones"}, flush=True)
    with open(salida, "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)


def sinteticos(celda: str, tipo: str, replica: int, salida: str) -> None:
    if not 0 <= replica <= 4:
        raise SystemExit("réplicas 0–4")
    t0 = time.perf_counter()
    vidas: Dict[str, List[Dict[str, Any]]] = {c: [] for c in CELDAS[celda]["condiciones"]}
    for s in SEMILLAS:
        n = VIDAS_POR_SEMILLA
        for k in range(n * replica + 1, n * replica + n + 1):
            for cond in vidas:
                vidas[cond].append(vida_sintetica(celda, cond, tipo, s, k))
    with open(salida, "w", encoding="utf-8") as fh:
        json.dump({"celda": celda, "tipo": tipo, "replica": replica, "vidas": vidas}, fh, ensure_ascii=False)
    print(f"{celda} {tipo} r{replica}: {time.perf_counter() - t0:.0f}s", flush=True)


def firma(celda: str, vidas: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
    a, b = CELDAS[celda]["firma"]
    clave = "latencia_acceso" if celda == "N" else "desplazamiento_max"
    d = [float(x[clave] - y[clave]) for x, y in zip(vidas[a], vidas[b], strict=True)]
    if all(v == 0 for v in d):
        c = {"n": len(d), "media": 0.0, "ic95": [0.0, 0.0], "p": 1.0, "dentro_margen": True,
             "margen": CELDAS[celda]["margen"]}
    else:
        c = comparar_medias(d, ALFA, CELDAS[celda]["margen"])
    c["veredicto"] = veredicto_diferencia(c, ALFA)
    c["medias"] = {cond: round(sum(v[clave] for v in vs) / len(vs), 2) for cond, vs in vidas.items()}
    return c


def veredictos(carpeta: str, salida: str) -> None:
    res: Dict[str, Any] = {}
    for celda in CELDAS:
        for tipo in TIPOS:
            esperado = ESPERADO.get((tipo, celda), "no aparece")
            por_r = []
            for r in range(5):
                with open(os.path.join(carpeta, f"{celda}_{tipo}_r{r}.json"), encoding="utf-8") as fh:
                    por_r.append(firma(celda, json.load(fh)["vidas"]))
            n_ok = sum(1 for f in por_r if f["veredicto"] == esperado)
            res[f"{celda} {tipo}"] = {"esperado": esperado, "aciertos": n_ok, "replicas": por_r}
            print(f"{celda} {tipo:10s} esperado {esperado:11s} aciertos {n_ok}/5 "
                  f"{[f['veredicto'] for f in por_r]} medias r0 {por_r[0]['medias']}")
    with open(salida, "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)


def vidas_ida(celda: str, condicion: str, ablacion: str, semilla: int, k0: int, k1: int, salida: str) -> None:
    if semilla not in SEMILLAS:
        raise SystemExit(f"semilla {semilla} no permitida (desarrollo: 31, 32)")
    aplicar(ablacion)
    hechas = set()
    if os.path.exists(salida):
        with open(salida, encoding="utf-8") as fh:
            hechas = {json.loads(linea)["k"] for linea in fh if linea.strip()}
    for k in range(k0, k1):
        if k in hechas:
            continue
        f = vida_ida_celda(celda, condicion, semilla, k)
        f.update({"celda": celda, "condicion": condicion, "ablacion": ablacion})
        with open(salida, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(f, ensure_ascii=False) + "\n")
        print(celda, condicion, ablacion, semilla, k, {c: f[c] for c in ("desplazamiento_max", "latencia_acceso", "caras",
                                                                       "latidos_cortados") if c in f}, flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "ida":
        a = sys.argv[2:]
        vidas_ida(a[0], a[1], a[2], int(a[3]), int(a[4]), int(a[5]), os.path.abspath(a[6]))
    elif sys.argv[1] == "r1":
        r1(os.path.abspath(sys.argv[2]))
    elif sys.argv[1] == "sinteticos":
        sinteticos(sys.argv[2], sys.argv[3], int(sys.argv[4]), os.path.abspath(sys.argv[5]))
    elif sys.argv[1] == "veredictos":
        veredictos(os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3]))
    else:
        raise SystemExit(__doc__)
