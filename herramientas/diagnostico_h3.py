"""Diagnóstico del hito 3: ¿en qué eslabón de la cadena se rompe KeyCorridor?

En cada vida se anota el primer paso del entorno (``env.step``; 0 es la observación de nacer) en que ocurre cada eslabón,
o «nunca»:

1. ``ve_llave``: una llave en la vista del agente (``obs["image"]``, sin la casilla propia, que muestra lo que lleva).
2. ``coge_llave``: lleva una llave.
3. ``ve_puerta_con_llave``: lleva una llave y ve una puerta cerrada con llave.
4. ``abre_puerta``: una puerta que estaba cerrada con llave al nacer está abierta.
5. ``suelta_llave``: llevaba una llave y ya no la lleva, con la puerta ya abierta (soltarla antes de abrir no es el
   eslabón: queda aparte, en ``suelta_llave_antes``, la primera vez que la suelta sin haber abierto).
6. ``ve_objeto``: ve el objeto de la meta (``env.unwrapped.obj``: mismo tipo y color, sin la casilla propia).
7. ``coge_objeto``: lleva el objeto de la meta.

Todo se lee del estado del mundo (la observación que devuelve ``env.step`` y ``env.unwrapped``) desde un envoltorio del
entorno de gym que no cambia nada de lo que devuelve: IdA no recibe nada. ``tests/test_diagnostico_h3.py`` comprueba que
con y sin registro la vida sale idéntica acto a acto.

Configuración por defecto: MiniGrid-KeyCorridorS3R2-v0 y MiniGrid-KeyCorridorS3R1-v0, núcleo v2, ``contrato=2``, sin
manual, 20 linajes de 100 vidas con herencia, semilla 42, plazo lógico 40. Las piezas F, W y B del encargo 76 se apagan
con ``--sin`` (``familiaridad``, ``trazas``, ``defensa``; cualquier otra ablación de ``ABLACIONES_V2`` también vale).
Las semillas de vida son las del arnés (``ejecutar_linaje``: ``Azar(semilla).derivar(10000 · linaje + vida)``).

Los datos van a una carpeta temporal fuera del repositorio (``--dir``, una línea JSON por linaje; se reanuda saltando los
linajes ya hechos) y, al terminar, el informe y los resultados se copian a ``--destino``. El informe da, en las vidas 1–20
y 81–100 de todos los linajes, la probabilidad de cada eslabón condicionada a que ocurriera el anterior (el primero, sobre
todas las vidas), con su intervalo de Wilson al 95 %, y la mediana del primer paso.

Uso (Windows): ``.venv\\Scripts\\python.exe -u -m herramientas.diagnostico_h3 --procesos 1 [--sin familiaridad,trazas]``
Solo el informe de unos resultados ya hechos: ``--solo-informe``.

Ampliación (bucle de la llave): en cada vida se guarda también ``tras_abrir``, lo que pasa desde el paso en que la
puerta ya estaba abierta. La acción y la casilla de delante se leen antes de cada ``env.step`` (``front_pos`` y
``grid.get``, que no cambian nada), y lo que lleva, después:

- ``recoge``: veces que vuelve a coger una llave después de soltarla con la puerta abierta;
- ``sueltas``: veces que soltar deja de verdad lo que lleva;
- ``sin_efecto``: intentos de soltar que no dejan lo que lleva, por lo que había en la casilla de delante;
- ``sin_llevar``: intentos de soltar sin llevar nada;
- ``acciones``: cuántas veces elige cada acción de MiniGrid;
- ``max_pasos``, ``truncado`` y ``lleva_al_final``: el límite del episodio, si acabó por él y qué llevaba.

``--bucle`` añade al informe la sección del bucle sobre las vidas 81–100 que abren la puerta y fallan.
"""

from __future__ import annotations

import argparse
import datetime
import json
import math
import shutil
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from herramientas.arnes.config import validar_procesos
from herramientas.arnes.medicion import CONTRATO_ARNES, _ejecutar_vida_real, crear_mundo, ejecutar_linaje, preparar_perfil
from herramientas.metadatos_ejecucion import metadatos_ejecucion
from ida.nucleo.azar import Azar

RAIZ = Path(__file__).resolve().parents[1]
TAREAS = ("MiniGrid-KeyCorridorS3R2-v0", "MiniGrid-KeyCorridorS3R1-v0")
EXTRA = ("suelta_llave_antes",)   # se anota y no es eslabón
ESLABONES = ("ve_llave", "coge_llave", "ve_puerta_con_llave", "abre_puerta", "suelta_llave", "ve_objeto", "coge_objeto")
NOMBRES = {"ve_llave": "ve la llave", "coge_llave": "la coge", "ve_puerta_con_llave": "ve la puerta con llave llevándola",
           "abre_puerta": "la abre", "suelta_llave": "suelta la llave", "ve_objeto": "ve el objeto de la meta",
           "coge_objeto": "lo coge"}
VENTANAS = ((1, 20), (81, 100))
LINAJES, VIDAS, SEMILLA, PLAZO = 20, 100, 42, 40.0
PUERTA_CON_LLAVE = 2   # minigrid.core.constants.STATE_TO_IDX["locked"]
ACCIONES = ("left", "right", "forward", "pickup", "drop", "toggle", "done")   # minigrid.core.actions.Actions


# --- el registro: solo lee ------------------------------------------------------------------------------------------------

class EntornoEspiado:
    """Envuelve el entorno de gym del adaptador: ``reset`` y ``step`` devuelven exactamente lo del entorno y, después,
    el registro lee la observación y ``unwrapped``. Todo lo demás pasa tal cual."""

    def __init__(self, env: Any, registro: "RegistroCadena") -> None:
        self._env = env
        self._registro = registro

    def reset(self, *args: Any, **kwargs: Any) -> Any:
        salida = self._env.reset(*args, **kwargs)
        self._registro.nacer(self._env.unwrapped, salida[0])
        return salida

    def step(self, accion: Any) -> Any:
        self._registro.antes(self._env.unwrapped, accion)
        salida = self._env.step(accion)
        self._registro.paso(self._env.unwrapped, salida[0], bool(salida[3]))
        return salida

    def __getattr__(self, nombre: str) -> Any:
        return getattr(self._env, nombre)


class RegistroCadena:
    """El primer paso de cada eslabón en la vida en curso (None: nunca)."""

    def __init__(self) -> None:
        from minigrid.core.constants import IDX_TO_COLOR, IDX_TO_OBJECT
        self._objeto, self._color = IDX_TO_OBJECT, IDX_TO_COLOR
        self.primeros: Dict[str, Optional[int]] = {}
        self.pasos = 0
        self._cerradas: List[Tuple[int, int]] = []
        self._llevaba_llave = False
        self.tras_abrir: Dict[str, Any] = {}
        self._antes: Optional[Tuple[int, str, Any, bool]] = None   # acción, casilla de delante, lo que llevaba, ¿abierta?

    def nacer(self, base: Any, obs: Any) -> None:
        self.primeros = dict.fromkeys(ESLABONES + EXTRA)
        self.pasos = 0
        self._llevaba_llave = False
        self._antes = None
        self.tras_abrir = {"recoge": 0, "sueltas": 0, "sin_efecto": {}, "sin_llevar": 0, "acciones": {},
                           "max_pasos": int(getattr(base, "max_steps", 0)), "truncado": False, "lleva_al_final": None}
        self._cerradas = [(x, y) for x in range(base.grid.width) for y in range(base.grid.height)
                          for c in [base.grid.get(x, y)] if c is not None and c.type == "door" and c.is_locked]
        self._mirar(base, obs)

    def antes(self, base: Any, accion: Any) -> None:
        """Antes de ``env.step``: la acción, qué hay en la casilla de delante, qué lleva y si la puerta ya está abierta."""
        delante = base.grid.get(*base.front_pos)
        self._antes = (int(accion), "vacía" if delante is None else str(delante.type), base.carrying,
                       self.primeros.get("abre_puerta") is not None)

    def paso(self, base: Any, obs: Any, truncado: bool = False) -> None:
        self.pasos += 1
        recogida = self.primeros.get("suelta_llave") is not None and not self._llevaba_llave
        self._mirar(base, obs)
        llevado = base.carrying
        t = self.tras_abrir
        t["truncado"] = truncado
        t["lleva_al_final"] = None if llevado is None else str(llevado.type)
        if recogida and self._llevaba_llave:
            t["recoge"] += 1
        if self._antes is None or not self._antes[3]:
            return
        accion, delante, antes, _ = self._antes
        nombre = ACCIONES[accion] if 0 <= accion < len(ACCIONES) else str(accion)
        t["acciones"][nombre] = t["acciones"].get(nombre, 0) + 1
        if nombre == "drop":
            if antes is None:
                t["sin_llevar"] += 1
            elif llevado is antes:
                t["sin_efecto"][delante] = t["sin_efecto"].get(delante, 0) + 1
            else:
                t["sueltas"] += 1

    def _vistas(self, obs: Any) -> List[Tuple[str, str, int]]:
        """(tipo, color, estado) de cada casilla visible, sin la propia (que muestra lo que se lleva)."""
        img = obs["image"]
        lado = int(img.shape[0])
        propia = (lado // 2, int(img.shape[1]) - 1)
        return [(self._objeto[int(img[i, j, 0])], self._color[int(img[i, j, 1])], int(img[i, j, 2]))
                for i in range(lado) for j in range(int(img.shape[1])) if (i, j) != propia]

    def _mirar(self, base: Any, obs: Any) -> None:
        vistas = self._vistas(obs)
        llevado = base.carrying
        lleva_llave = llevado is not None and llevado.type == "key"
        meta = getattr(base, "obj", None)
        ahora = {
            "ve_llave": any(t == "key" for t, _, _ in vistas),
            "coge_llave": lleva_llave,
            "ve_puerta_con_llave": lleva_llave and any(t == "door" and s == PUERTA_CON_LLAVE for t, _, s in vistas),
            "abre_puerta": any(base.grid.get(*p) is not None and base.grid.get(*p).is_open for p in self._cerradas),
        }
        abierta = ahora["abre_puerta"] or self.primeros["abre_puerta"] is not None
        suelta = self._llevaba_llave and not lleva_llave
        ahora |= {
            "suelta_llave": suelta and abierta,
            "suelta_llave_antes": suelta and not abierta,
            "ve_objeto": meta is not None and any(t == meta.type and c == meta.color for t, c, _ in vistas),
            "coge_objeto": meta is not None and llevado is meta,
        }
        for e, ocurre in ahora.items():
            if ocurre and self.primeros[e] is None:
                self.primeros[e] = self.pasos
        self._llevaba_llave = lleva_llave


def espiar(mundo: Any) -> RegistroCadena:
    """Pone el registro en el entorno del adaptador de MiniGrid (lo crea como lo crea el adaptador si aún no existe)."""
    registro = RegistroCadena()
    if mundo.env is None:
        mundo.env = mundo._gym.make(mundo.entorno, disable_env_checker=True)
    mundo.env = EntornoEspiado(mundo.env, registro)
    return registro


# --- linajes ---------------------------------------------------------------------------------------------------------------

def vida(mundo: Any, registro: Optional[RegistroCadena], semilla_vida: int, legado: Dict[str, Any], con_herencia: bool,
         plazo: float, grabar_actos: bool = False) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Una vida con la máquina del arnés; con registro, añade ``eslabones`` al resultado."""
    res, nuevo = _ejecutar_vida_real(mundo, Azar(semilla_vida), legado, con_herencia, plazo, grabar_actos=grabar_actos)
    if registro is not None:
        res["eslabones"] = dict(registro.primeros)
        res["tras_abrir"] = json.loads(json.dumps(registro.tras_abrir))
    return res, nuevo


def linaje(args: Tuple[str, int, int, int, Tuple[str, ...], float]) -> Dict[str, Any]:
    tarea, semilla, idx, n_vidas, sin, plazo = args
    mundo = crear_mundo(tarea, contrato=CONTRATO_ARNES)
    mundo.perfil = preparar_perfil(mundo.perfil, nucleo="v2", ablaciones=sin)
    registro = espiar(mundo)
    con_herencia = "herencia" not in sin
    vidas: List[Dict[str, Any]] = []

    def corredor(_t: str, semilla_vida: int, _i: int, _g: int, _b: int, _n: str, _a: Tuple[str, ...], plazo_v: float,
                 legado: Dict[str, Any], _grabar: bool) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        res, nuevo = vida(mundo, registro, semilla_vida, legado, con_herencia, plazo_v)
        vidas.append({"exito": bool(res["exito"]), "pasos": int(res["pasos"]), "causa": res["causa_fin"],
                      "cortados": int(res["latidos_cortados"]), "eslabones": res["eslabones"],
                      "tras_abrir": res["tras_abrir"]})
        return res, nuevo

    try:
        fila = ejecutar_linaje(tarea, semilla, idx, n_vidas, VENTANAS[0], VENTANAS, plazo, nucleo="v2", ablaciones=sin,
                               corredor_vida=corredor)
    finally:
        mundo.cerrar()
    return {"tarea": tarea, "semilla": semilla, "linaje": idx, "sin": list(sin), "latidos_cortados": fila["latidos_cortados"],
            "vidas": vidas}


# --- informe ---------------------------------------------------------------------------------------------------------------

def wilson(k: int, n: int, z: float = 1.96) -> Tuple[float, float]:
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    centro = (p + z * z / (2 * n)) / (1 + z * z / n)
    margen = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, centro - margen), min(1.0, centro + margen)


def condicionales(vidas: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Por eslabón: cuántas vidas llegaron al anterior (todas, para el primero), cuántas de ellas a este, la probabilidad
    condicional con su intervalo de Wilson y la mediana del primer paso de las que llegaron."""
    filas = []
    previas = list(vidas)
    for e in ESLABONES:
        llegan = [v for v in previas if v["eslabones"][e] is not None]
        lo, hi = wilson(len(llegan), len(previas))
        filas.append({"eslabon": e, "n": len(previas), "k": len(llegan),
                      "p": len(llegan) / len(previas) if previas else float("nan"), "ic95": (lo, hi),
                      "mediana_paso": statistics.median(v["eslabones"][e] for v in llegan) if llegan else None})
        previas = llegan
    return filas


def _cifra(x: float, dec: int = 3) -> str:
    return "—" if x != x else f"{x:.{dec}f}".replace(".", ",")


def informe(filas: Sequence[Dict[str, Any]], meta: Dict[str, Any], bucle: bool = False) -> str:
    lineas = ["# Diagnóstico del hito 3 · ¿Dónde se rompe la cadena de KeyCorridor?", "",
              f"- **Fecha:** {meta.get('fecha')} · **Commit:** `{meta.get('commit')}` · **Comando:** `{meta.get('comando')}`",
              f"- **Configuración:** núcleo v2, `contrato=2`, sin manual, semilla {meta.get('semilla')}, "
              f"{meta.get('linajes')} linajes × {meta.get('vidas')} vidas, plazo lógico {_cifra(float(meta.get('plazo', PLAZO)), 0)}, "
              f"`nucleo_sin` = {meta.get('sin') or '()'}.",
              "- **Lectura:** probabilidad de cada eslabón entre las vidas que llegaron al anterior (el primero, entre todas), "
              "con su IC de Wilson al 95 %; mediana del primer paso (`env.step`) de las que llegaron. Los eslabones se leen del "
              "estado del mundo; IdA no recibe nada.", ""]
    for tarea in sorted({f["tarea"] for f in filas}, key=lambda t: TAREAS.index(t) if t in TAREAS else 99):
        de_tarea = sorted((f for f in filas if f["tarea"] == tarea), key=lambda f: f["linaje"])
        cortados = sum(int(f["latidos_cortados"]) for f in de_tarea)
        lineas += [f"## {tarea}", "", f"{len(de_tarea)} linajes; latidos cortados: {cortados}.", ""]
        for a, b in VENTANAS:
            vidas = [v for f in de_tarea for v in f["vidas"][a - 1:b]]
            exito = sum(1 for v in vidas if v["exito"])
            antes = sum(1 for v in vidas if v["eslabones"].get("suelta_llave_antes") is not None)
            lineas += [f"### Vidas {a}–{b} ({len(vidas)} vidas; éxito {exito}/{len(vidas)})", "",
                       "| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |",
                       "| --- | ---: | ---: | --- | ---: |"]
            for c in condicionales(vidas):
                lo, hi = c["ic95"]
                med = "—" if c["mediana_paso"] is None else _cifra(float(c["mediana_paso"]), 1)
                lineas.append(f"| {NOMBRES[c['eslabon']]} | {c['k']} / {c['n']} | {_cifra(c['p'])} | "
                              f"[{_cifra(lo)}; {_cifra(hi)}] | {med} |")
            lineas += ["", f"Soltaron la llave alguna vez antes de abrir: {antes}/{len(vidas)} vidas.", ""]
        if bucle:
            lineas += informe_bucle(de_tarea)
    return "\n".join(lineas) + "\n"


def resumen_bucle(vidas: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """Sobre las vidas que abren la puerta y fallan (con ``tras_abrir``): recogidas, intentos sin efecto, pasos tras abrir."""
    vs = [v for v in vidas if v["eslabones"]["abre_puerta"] is not None and not v["exito"] and "tras_abrir" in v]
    sin_efecto: Dict[str, int] = {}
    acciones: Dict[str, int] = {}
    causas: Dict[str, int] = {}
    for v in vs:
        t = v["tras_abrir"]
        for k, n in t["sin_efecto"].items():
            sin_efecto[k] = sin_efecto.get(k, 0) + n
        for k, n in t["acciones"].items():
            acciones[k] = acciones.get(k, 0) + n
        clave = f"{v['causa']}, {'truncado' if t['truncado'] else 'sin truncar'}, lleva {t['lleva_al_final'] or 'nada'}"
        causas[clave] = causas.get(clave, 0) + 1
    tras = [v["pasos"] - v["eslabones"]["abre_puerta"] for v in vs]
    quedan = [v["tras_abrir"]["max_pasos"] - v["eslabones"]["abre_puerta"] for v in vs]
    return {"n": len(vs), "con_recogida": sum(1 for v in vs if v["tras_abrir"]["recoge"] > 0),
            "recogidas": sum(v["tras_abrir"]["recoge"] for v in vs),
            "max_recogidas": max((v["tras_abrir"]["recoge"] for v in vs), default=0),
            "sueltas": sum(v["tras_abrir"]["sueltas"] for v in vs),
            "con_sin_efecto": sum(1 for v in vs if v["tras_abrir"]["sin_efecto"]),
            "sin_efecto": dict(sorted(sin_efecto.items(), key=lambda x: -x[1])),
            "sin_llevar": sum(v["tras_abrir"]["sin_llevar"] for v in vs),
            "acciones": dict(sorted(acciones.items(), key=lambda x: -x[1])),
            "sueltan": sum(1 for v in vs if v["eslabones"]["suelta_llave"] is not None),
            "pasos_tras_abrir": tras, "quedaban": quedan, "causas": causas}


def informe_bucle(de_tarea: Sequence[Dict[str, Any]], ventana: Tuple[int, int] = VENTANAS[1]) -> List[str]:
    a, b = ventana
    r = resumen_bucle([v for f in de_tarea for v in f["vidas"][a - 1:b]])
    n = r["n"]
    if n == 0:
        return [f"### Bucle de la llave, vidas {a}–{b}", "", "Ninguna vida abre la puerta y falla.", ""]

    def med(xs: Sequence[int]) -> str:
        return f"mediana {_cifra(float(statistics.median(xs)), 1)} (mín. {min(xs)}, máx. {max(xs)})"

    sin_ef = sum(r["sin_efecto"].values())
    lineas = [f"### Bucle de la llave, vidas {a}–{b}: las {n} vidas que abren la puerta y fallan", "",
              f"- Sueltan la llave con la puerta abierta: {r['sueltan']}/{n} vidas.",
              f"- Vuelven a coger la llave después de soltarla con la puerta abierta: {r['con_recogida']}/{n} vidas "
              f"({_cifra(r['con_recogida'] / n)}); {r['recogidas']} recogidas en total, hasta {r['max_recogidas']} en una vida.",
              f"- Soltar con efecto, tras abrir: {r['sueltas']} veces.",
              f"- Intentos de soltar sin efecto, tras abrir: {sin_ef} en {r['con_sin_efecto']}/{n} vidas; por lo que había "
              "delante: " + (", ".join(f"{k} {v}" for k, v in r["sin_efecto"].items()) or "ninguno") + ".",
              f"- Intentos de soltar sin llevar nada, tras abrir: {r['sin_llevar']}.",
              f"- Pasos del entorno desde que abrió hasta el final: {med(r['pasos_tras_abrir'])}; "
              f"pasos que quedaban hasta el límite del episodio al abrir: {med(r['quedaban'])}.",
              "- Cómo acabó la vida: " + "; ".join(f"{k}: {v}" for k, v in sorted(r["causas"].items(), key=lambda x: -x[1])) + ".",
              "- Acciones elegidas tras abrir (total): " + ", ".join(f"{k} {v}" for k, v in r["acciones"].items()) + ".", ""]
    return lineas


# --- principal -------------------------------------------------------------------------------------------------------------

def cargar(ruta: Path) -> List[Dict[str, Any]]:
    if not ruta.exists():
        return []
    return [json.loads(x) for x in ruta.read_text(encoding="utf-8").splitlines() if x.strip()]


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--tareas", default=",".join(TAREAS))
    ap.add_argument("--linajes", type=int, default=LINAJES)
    ap.add_argument("--vidas", type=int, default=VIDAS)
    ap.add_argument("--semilla", type=int, default=SEMILLA)
    ap.add_argument("--plazo", type=float, default=PLAZO)
    ap.add_argument("--sin", default="", help="ablaciones de nucleo_sin separadas por comas (p. ej. familiaridad,trazas)")
    ap.add_argument("--procesos", type=int, default=1)
    ap.add_argument("--dir", type=Path, default=RAIZ.parent / "tmp" / "diagnostico_h3")
    ap.add_argument("--destino", type=Path, default=RAIZ / "datos" / "evaluacion" / "diagnostico_h3")
    ap.add_argument("--solo-informe", action="store_true")
    ap.add_argument("--bucle", action="store_true", help="añade la sección del bucle de la llave (vidas 81–100)")
    a = ap.parse_args(argv)
    validar_procesos(a.procesos)
    sin = tuple(sorted(x for x in a.sin.split(",") if x))
    sufijo = "sin_" + "_".join(sin) if sin else "todas"
    a.dir.mkdir(parents=True, exist_ok=True)
    ruta = a.dir / f"resultados_{sufijo}.jsonl"
    hechos = {(f["tarea"], f["linaje"]) for f in cargar(ruta) if f["semilla"] == a.semilla}
    tareas = [t for t in a.tareas.split(",") if t]
    meta = {"fecha": datetime.date.today().isoformat(), "semilla": a.semilla, "linajes": a.linajes, "vidas": a.vidas,
            "plazo": a.plazo, "sin": list(sin), "comando": " ".join(["python -m herramientas.diagnostico_h3", *sys.argv[1:]]),
            "ejecucion": metadatos_ejecucion(str(RAIZ), ["minigrid", "gymnasium"])}
    meta["commit"] = meta["ejecucion"].get("commit")
    if not a.solo_informe:
        for tarea in tareas:   # una tarea entera antes de la siguiente
            pendientes = [(tarea, a.semilla, i, a.vidas, sin, a.plazo) for i in range(1, a.linajes + 1) if (tarea, i) not in hechos]
            if a.procesos > 1:
                with ProcessPoolExecutor(max_workers=a.procesos) as pool:
                    resultados = pool.map(linaje, pendientes)
                    for fila in resultados:
                        _guardar(ruta, fila)
            else:
                for args in pendientes:
                    _guardar(ruta, linaje(args))
    filas = [f for f in cargar(ruta) if f["semilla"] == a.semilla and f["tarea"] in tareas]
    texto = informe(filas, meta, bucle=a.bucle)
    (a.dir / f"INFORME_{sufijo}.md").write_text(texto, encoding="utf-8")
    (a.dir / f"meta_{sufijo}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    if not a.solo_informe:
        a.destino.mkdir(parents=True, exist_ok=True)
        for nombre in (ruta.name, f"INFORME_{sufijo}.md", f"meta_{sufijo}.json"):
            shutil.copy2(a.dir / nombre, a.destino / nombre)
    print(texto)
    return 0


def _guardar(ruta: Path, fila: Dict[str, Any]) -> None:
    with ruta.open("a", encoding="utf-8") as f:
        f.write(json.dumps(fila, ensure_ascii=False) + "\n")
    print(f"{fila['tarea']} linaje {fila['linaje']}: éxitos {sum(v['exito'] for v in fila['vidas'])}/{len(fila['vidas'])}, "
          f"latidos cortados {fila['latidos_cortados']}", flush=True)
    if int(fila["latidos_cortados"]) > 0:   # regla de medición: con un latido cortado se para (lo guardado queda)
        raise SystemExit(f"PARADA: {fila['tarea']} linaje {fila['linaje']} con {fila['latidos_cortados']} latidos cortados")


if __name__ == "__main__":
    raise SystemExit(main())
