"""Diagnóstico de las 30 vidas del piloto de la pradera (Parte A y Parte B).

Configuración fija: lobos=3, reposicion=60, semillas 31-33, 10 vidas/semilla
(sem_vida = s * 1000 + v), longitud=3000, plazo_logico=40, un solo proceso.
No modifica el mundo ni el organismo.
"""

from __future__ import annotations

import collections
import json
import os
import random
import statistics
import time
from collections import Counter
from typing import Any, Dict, List, Optional, Set, Tuple

from ida.core.latido import Organismo
from ida.mundos.pradera import MundoPradera
from ida.mundos.pradera.entorno import (
    ACCIONES,
    ARBUSTO_CON_BAYAS,
    MOVIMIENTOS,
    ORILLA,
    RIO,
    VADO,
    Pos,
)
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.nucleo.mundo import Observacion
from ida.sistemas import crear_sistemas

DIR_A_ACCION: Dict[Pos, str] = {v: k for k, v in MOVIMIENTOS.items()}
DIRS_ESPIRAL: Tuple[Pos, ...] = ((1, 0), (0, 1), (-1, 0), (0, -1))


def _categoria_accion(accion: str) -> str:
    if accion.startswith("move_"):
        return "moverse"
    if accion == "do":
        return "interactuar"
    if accion == "sleep":
        return "dormir"
    return "noop"


def _manhattan(a: Pos, b: Pos) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def _pos_de_ubicacion(ubicacion: str) -> Pos:
    partes = ubicacion.rsplit("_", 2)
    return int(partes[1]), int(partes[2])


class BuscadorGuionizado:
    """Control del mundo (Parte B): usa solo la Observacion de la ventana y memoria de lo visto."""

    def __init__(self) -> None:
        self.visitadas: Dict[Pos, int] = {}
        self.paso_local: int = 0
        self.encontro_rio: bool = False
        # Espiral cuadrada: lados de 9, 9, 18, 18, 27, 27, ...
        self.esp_dir_idx: int = 0
        self.esp_lado: int = 9
        self.esp_pasos_en_tramo: int = 0
        self.esp_tramos_en_lado: int = 0
        self.ultimo_rumbo: Pos = (1, 0)

    def _paso_hacia(self, yo: Pos, objetivo: Pos, transitables: Set[Pos], mapa_visto: Dict[Pos, str]) -> str:
        # Si ya es adyacente, girar hacia el objetivo para quedar de cara
        if _manhattan(yo, objetivo) == 1:
            return DIR_A_ACCION[(objetivo[0] - yo[0], objetivo[1] - yo[1])]

        # BFS corto sobre lo visto para evitar rodeos atascados
        cola: collections.deque[Tuple[Pos, Optional[Pos]]] = collections.deque([(yo, None)])
        vistos: Set[Pos] = {yo}
        mejor_primer_paso: Optional[Pos] = None
        mejor_dist = _manhattan(yo, objetivo)

        while cola:
            actual, primero = cola.popleft()
            d = _manhattan(actual, objetivo)
            if d == 1 and primero is not None:
                return DIR_A_ACCION[(primero[0] - yo[0], primero[1] - yo[1])]
            if primero is not None and d < mejor_dist:
                mejor_dist = d
                mejor_primer_paso = primero
            for dx, dy in DIRS_ESPIRAL:
                np = (actual[0] + dx, actual[1] + dy)
                if np in vistos:
                    continue
                if actual == yo:
                    if np not in transitables:
                        continue
                    p_ini = np
                else:
                    terr = mapa_visto.get(np)
                    if terr not in ("vado", "orilla", "llanura", "arida"):
                        continue
                    p_ini = primero
                vistos.add(np)
                cola.append((np, p_ini))

        if mejor_primer_paso is not None:
            return DIR_A_ACCION[(mejor_primer_paso[0] - yo[0], mejor_primer_paso[1] - yo[1])]

        # Fallback: cualquier vecina transitable que más acerque
        if transitables:
            cand = min(transitables, key=lambda p: (_manhattan(p, objetivo), self.visitadas.get(p, -1)))
            return DIR_A_ACCION[(cand[0] - yo[0], cand[1] - yo[1])]
        return "noop"

    def decidir(self, obs: Observacion) -> str:
        if obs.dormido:
            return "noop"

        self.paso_local += 1
        yo = _pos_de_ubicacion(obs.ubicacion)
        self.visitadas[yo] = self.paso_local

        vit = obs.vitales or {}
        agua = int(round(vit.get("agua", 100.0) * 9.0 / 100.0))
        comida = int(round(vit.get("comida", 100.0) * 9.0 / 100.0))
        energia = int(round(vit.get("energia", 100.0) * 9.0 / 100.0))

        cuerpo = obs.cuerpo or {}
        delante = cuerpo.get("delante") or {}
        clase_delante = delante.get("clase")
        casillas: Dict[Pos, str] = cuerpo.get("casillas") or {}

        # Actualizar si ya encontró el río
        if any(t == RIO for t in casillas.values()):
            self.encontro_rio = True

        # 1. De cara al río y agua < 9: beber
        if clase_delante == RIO and agua < 9:
            return "do"

        # 2. De cara a un arbusto con bayas y comida < 9: comer
        if clase_delante == ARBUSTO_CON_BAYAS and comida < 9:
            return "do"

        # 3. Energía <= 3: dormir hasta que se llene
        if energia <= 3:
            return "sleep"

        # Recopilar transitables contiguas y objetivos visibles
        transitables: Set[Pos] = set()
        rios_vis: List[Pos] = []
        bayas_vis: List[Pos] = []
        for ent in obs.entidades:
            pos = ent.datos.get("pos")
            if not isinstance(pos, tuple):
                continue
            if ent.rasgos.get("lugar", 0.0) >= 0.5:
                transitables.add(pos)
            elif ent.clase == RIO:
                rios_vis.append(pos)
            elif ent.clase == ARBUSTO_CON_BAYAS:
                bayas_vis.append(pos)

        # 4. Si ve agua o bayas en la ventana y las necesita (< 6): ir hacia lo más cercano
        objetivos: List[Pos] = []
        if agua < 6 and rios_vis:
            objetivos.extend(rios_vis)
        if comida < 6 and bayas_vis:
            objetivos.extend(bayas_vis)
        if objetivos:
            obj = min(objetivos, key=lambda p: (_manhattan(yo, p), p))
            return self._paso_hacia(yo, obj, transitables, casillas)

        # 5. Si ya encontró el río: recorrer la orilla
        if self.encontro_rio:
            orillas_contiguas = [p for p in transitables if casillas.get(p) == ORILLA]
            if orillas_contiguas:
                # Preferir la menos recientemente visitada, manteniendo rumbo en empates
                def _clave_orilla(p: Pos) -> Tuple[int, int]:
                    d = (p[0] - yo[0], p[1] - yo[1])
                    return (self.visitadas.get(p, 0), 0 if d == self.ultimo_rumbo else 1)

                elegida = min(orillas_contiguas, key=_clave_orilla)
                self.ultimo_rumbo = (elegida[0] - yo[0], elegida[1] - yo[1])
                return DIR_A_ACCION[self.ultimo_rumbo]
            orillas_vis = [p for p, t in casillas.items() if t == ORILLA]
            if orillas_vis:
                obj = min(orillas_vis, key=lambda p: (_manhattan(yo, p), p))
                return self._paso_hacia(yo, obj, transitables, casillas)

        # 6. Espiral cuadrada desde su posición con lados 9, 9, 18, 18, 27, 27, ...
        for _ in range(4):
            dx, dy = DIRS_ESPIRAL[self.esp_dir_idx]
            destino = (yo[0] + dx, yo[1] + dy)
            if destino in transitables:
                self.esp_pasos_en_tramo += 1
                if self.esp_pasos_en_tramo >= self.esp_lado:
                    self.esp_pasos_en_tramo = 0
                    self.esp_dir_idx = (self.esp_dir_idx + 1) % 4
                    self.esp_tramos_en_lado += 1
                    if self.esp_tramos_en_lado >= 2:
                        self.esp_tramos_en_lado = 0
                        self.esp_lado += 9
                self.ultimo_rumbo = (dx, dy)
                return DIR_A_ACCION[(dx, dy)]
            # Obstáculo en el camino de la espiral: girar
            self.esp_pasos_en_tramo = 0
            self.esp_dir_idx = (self.esp_dir_idx + 1) % 4
        if transitables:
            p = min(transitables, key=lambda q: self.visitadas.get(q, 0))
            return DIR_A_ACCION[(p[0] - yo[0], p[1] - yo[1])]
        return "noop"


class SondaVida:
    """Instrumentación de solo lectura sobre una vida de MundoPradera (no altera el estado)."""

    def __init__(self, mundo: MundoPradera) -> None:
        self.mundo = mundo
        env = mundo.env
        self.inicio: Pos = env.pos
        self.dist_agua_inicial: int = env.dist_agua[self.inicio[0]][self.inicio[1]]
        self.visitadas: Set[Pos] = {self.inicio}
        self.desplazamiento_max: int = 0

        self.vio_agua: bool = False
        self.vio_rio: bool = False
        self.vio_vado: bool = False
        self.paso_primera_vista_agua: Optional[int] = None
        self.rio_en_entidades: bool = False
        self.rio_candidato_onda: bool = False
        self.llego_junto_rio: bool = False
        self.paso_primer_trago: Optional[int] = None

        self.vio_baya: bool = False
        self.paso_primera_vista_baya: Optional[int] = None
        self.baya_en_entidades: bool = False
        self.baya_candidato_onda: bool = False
        self.llego_junto_baya: bool = False
        self.paso_primera_baya: Optional[int] = None

        self.acciones_total: Counter[str] = Counter()
        self.acciones_cara_rio: Counter[str] = Counter()
        self.acciones_cara_baya: Counter[str] = Counter()

        # Envolver env.step solo para registrar cada primitiva sin alterar el comportamiento
        self._step_orig = env.step

        def _step_envuelto(accion: str) -> Dict[str, Any]:
            cat = _categoria_accion(accion)
            self.acciones_total[cat] += 1
            if not env.dormido:
                delante = env.casilla_delante()
                if delante is not None:
                    if env.terreno[delante[0]][delante[1]] == RIO:
                        self.acciones_cara_rio[cat] += 1
                    arb = env.arbustos.get(delante)
                    if arb is not None and arb.bayas(env.paso, env.reposicion) > 0:
                        self.acciones_cara_baya[cat] += 1
            res = self._step_orig(accion)
            p = env.pos
            self.visitadas.add(p)
            d_ini = _manhattan(p, self.inicio)
            if d_ini > self.desplazamiento_max:
                self.desplazamiento_max = d_ini
            # Comprobar si está junto a río o arbusto con bayas
            for dx, dy in DIRS_ESPIRAL:
                nx, ny = p[0] + dx, p[1] + dy
                if 0 <= nx < env.lado and 0 <= ny < env.lado:
                    if env.terreno[nx][ny] == RIO:
                        self.llego_junto_rio = True
                    arb = env.arbustos.get((nx, ny))
                    if arb is not None and arb.bayas(env.paso, env.reposicion) > 0:
                        self.llego_junto_baya = True
            if res.get("bebio") and self.paso_primer_trago is None:
                self.paso_primer_trago = env.paso
            if res.get("comio") and self.paso_primera_baya is None:
                self.paso_primera_baya = env.paso
            return res

        env.step = _step_envuelto  # type: ignore[method-assign]

    def registrar_observacion(self, obs: Observacion, paso: int) -> None:
        casillas = (obs.cuerpo or {}).get("casillas") or {}
        hay_rio = any(t == RIO for t in casillas.values())
        hay_vado = any(t == VADO for t in casillas.values())
        if hay_rio or hay_vado:
            if not self.vio_agua:
                self.vio_agua = True
                self.paso_primera_vista_agua = paso
            if hay_rio:
                self.vio_rio = True
            if hay_vado:
                self.vio_vado = True

        for ent in obs.entidades:
            if ent.clase == RIO:
                self.rio_en_entidades = True
            elif ent.clase == ARBUSTO_CON_BAYAS:
                self.baya_en_entidades = True
                if not self.vio_baya:
                    self.vio_baya = True
                    self.paso_primera_vista_baya = paso

    def registrar_onda(self, onda: Any) -> None:
        if onda is None:
            return
        for p in onda.acc("Accion").values():
            c = p.carga
            clase = str(c.get("clase") or "")
            obj = str(c.get("objetivo") or "")
            if clase == RIO or obj.startswith(f"{RIO}_"):
                self.rio_candidato_onda = True
            if clase == ARBUSTO_CON_BAYAS:
                self.baya_candidato_onda = True

    def resumen_vida(self, sem_vida: int, semilla: int, guillotinas: int = 0) -> Dict[str, Any]:
        d = self.mundo.diagnostico()
        return {
            "semilla": semilla,
            "sem_vida": sem_vida,
            "dist_agua_inicial": self.dist_agua_inicial,
            "vio_agua": self.vio_agua,
            "vio_rio": self.vio_rio,
            "vio_vado": self.vio_vado,
            "paso_primera_vista_agua": self.paso_primera_vista_agua,
            "rio_en_entidades": self.rio_en_entidades,
            "rio_candidato_onda": self.rio_candidato_onda,
            "llego_junto_rio": self.llego_junto_rio,
            "acciones_cara_rio": dict(self.acciones_cara_rio),
            "paso_primer_trago": self.paso_primer_trago,
            "pasos_vista_a_trago": (
                (self.paso_primer_trago - self.paso_primera_vista_agua)
                if (self.paso_primer_trago is not None and self.paso_primera_vista_agua is not None)
                else None
            ),
            "desplazamiento_max": self.desplazamiento_max,
            "casillas_distintas": len(self.visitadas),
            "acciones_total": dict(self.acciones_total),
            "vio_baya": self.vio_baya,
            "paso_primera_vista_baya": self.paso_primera_vista_baya,
            "baya_en_entidades": self.baya_en_entidades,
            "baya_candidato_onda": self.baya_candidato_onda,
            "llego_junto_baya": self.llego_junto_baya,
            "acciones_cara_baya": dict(self.acciones_cara_baya),
            "paso_primera_baya": self.paso_primera_baya,
            "pasos_vista_a_baya": (
                (self.paso_primera_baya - self.paso_primera_vista_baya)
                if (self.paso_primera_baya is not None and self.paso_primera_vista_baya is not None)
                else None
            ),
            "bayas_comidas": d["bayas_comidas"],
            "tragos_bebidos": d["tragos_bebidos"],
            "pasos": d["pasos"],
            "causa_muerte": d["causa_muerte"] or "viva",
            "guillotinas": guillotinas,
        }


def correr_main(semillas: Tuple[int, ...] = (31, 32, 33), vidas_por_semilla: int = 10) -> List[Dict[str, Any]]:
    salida: List[Dict[str, Any]] = []
    for s in semillas:
        for v in range(vidas_por_semilla):
            sem_vida = s * 1000 + v
            mundo = MundoPradera(lobos=3, reposicion=60, longitud=3000, hogar=False)
            mundo.reiniciar(sem_vida)
            sonda = SondaVida(mundo)

            obs_orig = mundo.observar

            def _obs_envuelta() -> Observacion:
                obs = obs_orig()
                sonda.registrar_observacion(obs, mundo.env.paso)
                return obs

            mundo.observar = _obs_envuelta  # type: ignore[method-assign]

            org = Organismo(mundo, crear_sistemas(), Arquetipo(), Memoria(), Azar(sem_vida))
            org.ops_por_ms = 40.0
            while not mundo.terminado() and org.soma.esta_vivo:
                onda = org.latir()
                sonda.registrar_onda(onda)
            salida.append(sonda.resumen_vida(sem_vida, s, int(org.contadores["guillotinas"])))
    return salida


def correr_aleatorio(semillas: Tuple[int, ...] = (31, 32, 33), vidas_por_semilla: int = 10) -> List[Dict[str, Any]]:
    salida: List[Dict[str, Any]] = []
    for s in semillas:
        for v in range(vidas_por_semilla):
            sem_vida = s * 1000 + v
            mundo = MundoPradera(lobos=3, reposicion=60, longitud=3000, hogar=False)
            mundo.reiniciar(sem_vida)
            sonda = SondaVida(mundo)
            rng = random.Random(sem_vida + 55555)
            while not mundo.terminado():
                obs = mundo.observar()
                sonda.registrar_observacion(obs, mundo.env.paso)
                mundo.ejecutar_primitivas([rng.choice(ACCIONES)])
            salida.append(sonda.resumen_vida(sem_vida, s, 0))
    return salida


def correr_buscador(semillas: Tuple[int, ...] = (31, 32, 33), vidas_por_semilla: int = 10) -> List[Dict[str, Any]]:
    salida: List[Dict[str, Any]] = []
    for s in semillas:
        for v in range(vidas_por_semilla):
            sem_vida = s * 1000 + v
            mundo = MundoPradera(lobos=3, reposicion=60, longitud=3000, hogar=False)
            mundo.reiniciar(sem_vida)
            sonda = SondaVida(mundo)
            agente = BuscadorGuionizado()
            while not mundo.terminado():
                obs = mundo.observar()
                sonda.registrar_observacion(obs, mundo.env.paso)
                accion = agente.decidir(obs)
                mundo.ejecutar_primitivas([accion])
            salida.append(sonda.resumen_vida(sem_vida, s, 0))
    return salida


def _pct_reparto(contadores: List[Dict[str, int]]) -> Dict[str, float]:
    tot: Counter[str] = Counter()
    for c in contadores:
        tot.update(c)
    s = sum(tot.values())
    if s == 0:
        return {"moverse": 0.0, "interactuar": 0.0, "dormir": 0.0, "noop": 0.0, "n": 0}
    return {
        "moverse": tot["moverse"] * 100.0 / s,
        "interactuar": tot["interactuar"] * 100.0 / s,
        "dormir": tot["dormir"] * 100.0 / s,
        "noop": tot["noop"] * 100.0 / s,
        "n": s,
    }


def resumir_agente(nombre: str, vidas: List[Dict[str, Any]]) -> Dict[str, Any]:
    pasos = [v["pasos"] for v in vidas]
    dist_ini = [v["dist_agua_inicial"] for v in vidas]
    desp = [v["desplazamiento_max"] for v in vidas]
    cas = [v["casillas_distintas"] for v in vidas]
    p_vista_agua = [v["paso_primera_vista_agua"] for v in vidas if v["paso_primera_vista_agua"] is not None]
    p_trago = [v["paso_primer_trago"] for v in vidas if v["paso_primer_trago"] is not None]
    p_vista_trago = [v["pasos_vista_a_trago"] for v in vidas if v["pasos_vista_a_trago"] is not None]
    p_vista_baya = [v["paso_primera_vista_baya"] for v in vidas if v["paso_primera_vista_baya"] is not None]
    p_baya = [v["paso_primera_baya"] for v in vidas if v["paso_primera_baya"] is not None]
    p_vista_baya_com = [v["pasos_vista_a_baya"] for v in vidas if v["pasos_vista_a_baya"] is not None]
    causas = Counter(v["causa_muerte"] for v in vidas)

    return {
        "nombre": nombre,
        "n": len(vidas),
        "guillotinas": sum(v["guillotinas"] for v in vidas),
        "vida_media": statistics.mean(pasos),
        "vida_mediana": statistics.median(pasos),
        "dist_agua_media": statistics.mean(dist_ini),
        "dist_agua_mediana": statistics.median(dist_ini),
        "vio_agua_n": sum(1 for v in vidas if v["vio_agua"]),
        "vio_rio_n": sum(1 for v in vidas if v["vio_rio"]),
        "paso_vista_agua_mediana": statistics.median(p_vista_agua) if p_vista_agua else None,
        "rio_entidades_n": sum(1 for v in vidas if v["rio_en_entidades"]),
        "rio_candidato_n": sum(1 for v in vidas if v["rio_candidato_onda"]),
        "llego_junto_rio_n": sum(1 for v in vidas if v["llego_junto_rio"]),
        "bebio_n": len(p_trago),
        "paso_primer_trago_mediana": statistics.median(p_trago) if p_trago else None,
        "pasos_vista_a_trago_mediana": statistics.median(p_vista_trago) if p_vista_trago else None,
        "cara_rio_pct": _pct_reparto([v["acciones_cara_rio"] for v in vidas]),
        "desplazamiento_media": statistics.mean(desp),
        "desplazamiento_mediana": statistics.median(desp),
        "casillas_media": statistics.mean(cas),
        "casillas_mediana": statistics.median(cas),
        "acciones_pct": _pct_reparto([v["acciones_total"] for v in vidas]),
        "vio_baya_n": sum(1 for v in vidas if v["vio_baya"]),
        "paso_vista_baya_mediana": statistics.median(p_vista_baya) if p_vista_baya else None,
        "baya_entidades_n": sum(1 for v in vidas if v["baya_en_entidades"]),
        "baya_candidato_n": sum(1 for v in vidas if v["baya_candidato_onda"]),
        "llego_junto_baya_n": sum(1 for v in vidas if v["llego_junto_baya"]),
        "comio_n": len(p_baya),
        "paso_primera_baya_mediana": statistics.median(p_baya) if p_baya else None,
        "pasos_vista_a_baya_mediana": statistics.median(p_vista_baya_com) if p_vista_baya_com else None,
        "cara_baya_pct": _pct_reparto([v["acciones_cara_baya"] for v in vidas]),
        "causas": dict(causas),
    }


def main() -> None:
    t0 = time.perf_counter()
    vidas_main = correr_main()
    t1 = time.perf_counter()
    vidas_aleat = correr_aleatorio()
    t2 = time.perf_counter()
    vidas_busc = correr_buscador()
    t3 = time.perf_counter()

    res = {
        "tiempos_s": {"main": round(t1 - t0, 2), "aleatorio": round(t2 - t1, 2), "buscador": round(t3 - t2, 2)},
        "resumen": {
            "main": resumir_agente("main (371c77ec)", vidas_main),
            "aleatorio": resumir_agente("aleatorio", vidas_aleat),
            "buscador": resumir_agente("buscador guionizado", vidas_busc),
        },
        "vidas": {"main": vidas_main, "aleatorio": vidas_aleat, "buscador": vidas_busc},
    }
    carpeta = os.path.dirname(os.path.abspath(__file__))
    ruta_json = os.path.join(carpeta, "diagnostico_30vidas.json")
    with open(ruta_json, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2, ensure_ascii=False)

    for clave in ("main", "aleatorio", "buscador"):
        r = res["resumen"][clave]
        print(f"=== {r['nombre']} (n={r['n']}, guill={r['guillotinas']}) ===")
        print(f"  vida: media={r['vida_media']:.1f}, mediana={r['vida_mediana']:.1f} | causas={r['causas']}")
        print(
            f"  agua: vio={r['vio_agua_n']}/30 (rio={r['vio_rio_n']}, ent={r['rio_entidades_n']}, cand={r['rio_candidato_n']}, "
            f"junto={r['llego_junto_rio_n']}, bebio={r['bebio_n']}) | "
            f"med vista={r['paso_vista_agua_mediana']} med trago={r['paso_primer_trago_mediana']} "
            f"med vista->trago={r['pasos_vista_a_trago_mediana']}"
        )
        print(f"  cara_rio: {r['cara_rio_pct']}")
        print(
            f"  baya: vio={r['vio_baya_n']}/30 (ent={r['baya_entidades_n']}, cand={r['baya_candidato_n']}, "
            f"junto={r['llego_junto_baya_n']}, comio={r['comio_n']}) | "
            f"med vista={r['paso_vista_baya_mediana']} med baya={r['paso_primera_baya_mediana']} "
            f"med vista->baya={r['pasos_vista_a_baya_mediana']}"
        )
        print(f"  cara_baya: {r['cara_baya_pct']}")
        print(
            f"  espacio: dist_ini med={r['dist_agua_mediana']} | desp media={r['desplazamiento_media']:.1f} med={r['desplazamiento_mediana']:.1f} | "
            f"casillas media={r['casillas_media']:.1f} med={r['casillas_mediana']:.1f}"
        )
        print(f"  acciones: {r['acciones_pct']}")


if __name__ == "__main__":
    main()
