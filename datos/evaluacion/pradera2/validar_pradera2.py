"""Validación del mundo pradera 2 antes de medir IdA (encargo 50, docs/propuestas/pradera2.md).

Ejecuta el agente guionizado de la especificación (forrajeo desde el hogar con excursiones
por la orilla, alternando dirección, volviendo antes del anochecer) y el agente aleatorio
en las semillas 31-33 (30 vidas por semilla = 90 vidas).
Regla fijada en la especificación:
- al menos el 90 % de las vidas comen de otra mancha antes de vaciar el hogar;
- vida mediana de al menos 600 pasos.
"""

from __future__ import annotations

import argparse
import collections
import json
import pathlib
import random
import statistics
import sys
from typing import Any, Dict, List, Optional, Set, Tuple

RAIZ = pathlib.Path(__file__).resolve().parents[3]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from ida.mundos.pradera.entorno import (  # noqa: E402
    ACCIONES,
    ARBUSTO_CON_BAYAS,
    DIRECCIONES,
    DURACION_DIA,
    LLANURA,
    MOVIMIENTOS,
    ORILLA,
    RIO,
    VADO,
    EntornoPradera,
    Pos,
    _chebyshev,
    _manhattan,
)

VEC_A_ACCION: Dict[Pos, str] = {v: k for k, v in MOVIMIENTOS.items()}


class AgenteExcursionPradera2:
    """Agente guionizado que solo lee lo visible dentro de ``radio_vista()`` en cada paso."""

    def __init__(self, semilla: int) -> None:
        self.rng = random.Random(semilla)
        self.hogar: Pos = (0, 0)
        self.visitadas: Set[Pos] = set()
        self.terreno_visto: Dict[Pos, str] = {}
        self.arbustos_vistos: Dict[Pos, bool] = {}  # pos -> tiene bayas la última vez visto
        self.aguas_vistas: Set[Pos] = set()
        self.dir_excursion: int = 1  # alterna +1 / -1 cada día
        self.ultimo_dia: int = -1

    def _percibir(self, env: EntornoPradera) -> List[Pos]:
        if env.paso == 0:
            self.hogar = env.pos
        self.visitadas.add(env.pos)
        if env.dormido:
            return []
        px, py = env.pos
        r = env.radio_vista()
        lobos_vis: List[Pos] = []
        for x in range(max(0, px - r), min(env.lado, px + r + 1)):
            for y in range(max(0, py - r), min(env.lado, py + r + 1)):
                p = (x, y)
                t = env.terreno[x][y]
                self.terreno_visto[p] = t
                if t == RIO:
                    self.aguas_vistas.add(p)
                arb = env.arbustos.get(p)
                if arb is not None:
                    self.arbustos_vistos[p] = arb.clase(env.paso, env.reposicion) == ARBUSTO_CON_BAYAS
                if p in env._lobos_por_pos:
                    lobos_vis.append(p)
        return lobos_vis

    def _paso_hacia(self, env: EntornoPradera, destino: Pos, evitar: Optional[List[Pos]] = None) -> str:
        px, py = env.pos
        mejor: Optional[Tuple[int, int, str]] = None
        for dx, dy in DIRECCIONES:
            np = (px + dx, py + dy)
            if not env.es_transitable(np):
                continue
            pen = 0
            if evitar and any(_manhattan(np, lpos) <= 2 for lpos in evitar):
                pen = 50
            cand = (_manhattan(np, destino) + pen, 0 if np not in self.visitadas else 1, VEC_A_ACCION[(dx, dy)])
            if mejor is None or cand < mejor:
                mejor = cand
        return mejor[2] if mejor is not None else self.rng.choice(list(MOVIMIENTOS))

    def _interactuar(self, env: EntornoPradera, blanco: Pos, lobos: List[Pos]) -> str:
        if _manhattan(env.pos, blanco) == 1:
            dx = blanco[0] - env.pos[0]
            dy = blanco[1] - env.pos[1]
            if env.orientacion == (dx, dy):
                return "do"
            return VEC_A_ACCION[(dx, dy)]
        return self._paso_hacia(env, blanco, evitar=lobos)

    def decidir(self, env: EntornoPradera) -> str:
        lobos = self._percibir(env)
        if env.dormido:
            return "noop"
        dia = env.paso // DURACION_DIA
        pd = env.paso_del_dia()
        if dia != self.ultimo_dia:
            self.ultimo_dia = dia
            self.dir_excursion = 1 if dia % 2 == 0 else -1

        # 1. Huir de lobo cercano
        if lobos:
            cercano = min(lobos, key=lambda lpos: _manhattan(env.pos, lpos))
            if _manhattan(env.pos, cercano) <= 4:
                mejor_h: Optional[Tuple[int, str]] = None
                for dx, dy in DIRECCIONES:
                    np = (env.pos[0] + dx, env.pos[1] + dy)
                    if env.es_transitable(np):
                        d = _manhattan(np, cercano)
                        if mejor_h is None or d > mejor_h[0]:
                            mejor_h = (d, VEC_A_ACCION[(dx, dy)])
                if mejor_h is not None:
                    return mejor_h[1]

        # 2. Comer arbusto con bayas adyacente si hay hambre o en otra mancha
        for dx, dy in DIRECCIONES:
            np = (env.pos[0] + dx, env.pos[1] + dy)
            if self.arbustos_vistos.get(np) and env.comida < 9:
                return self._interactuar(env, np, lobos)

        # 3. Sed
        if env.agua <= 5 and self.aguas_vistas:
            agua = min(self.aguas_vistas, key=lambda p: _manhattan(env.pos, p))
            return self._interactuar(env, agua, lobos)

        # 4. Hambre: ir al arbusto con bayas recordado más cercano
        con_bayas = [p for p, ok in self.arbustos_vistos.items() if ok]
        if env.comida <= 5 and con_bayas:
            arb = min(con_bayas, key=lambda p: _manhattan(env.pos, p))
            return self._interactuar(env, arb, lobos)

        # 5. Si ve un arbusto nuevo con bayas fuera del hogar, acercarse a comerlo (registra descubrimiento)
        lejanos_bayas = [p for p in con_bayas if _chebyshev(p, self.hogar) >= 7]
        if lejanos_bayas and env.comida < 9:
            arb = min(lejanos_bayas, key=lambda p: _manhattan(env.pos, p))
            return self._interactuar(env, arb, lobos)

        # 6. Noche o atardecer: volver al hogar y dormir si hace falta energía
        if pd >= 135:
            if _chebyshev(env.pos, self.hogar) > 3:
                return self._paso_hacia(env, self.hogar, evitar=lobos)
            if env.energia <= 6:
                return "sleep"
            return "noop"

        # 7. De día: si energía muy baja, dormir un momento
        if env.energia <= 2:
            return "sleep"

        # 8. Excursión por la orilla, alternando dirección y evitando repetir casillas
        candidatos: List[Tuple[int, int, int, str]] = []
        for dx, dy in DIRECCIONES:
            np = (env.pos[0] + dx, env.pos[1] + dy)
            if not env.es_transitable(np):
                continue
            t = self.terreno_visto.get(np, LLANURA)
            no_orilla = 0 if t in (ORILLA, VADO) else 1
            ya_vis = 1 if np in self.visitadas else 0
            avance_dir = -self.dir_excursion * (dx + dy)
            candidatos.append((no_orilla, ya_vis, avance_dir, VEC_A_ACCION[(dx, dy)]))
        if candidatos:
            candidatos.sort()
            return candidatos[0][3]
        return self.rng.choice(list(MOVIMIENTOS))


def validar_agente(tipo: str, semillas: List[int], vidas_por_sem: int) -> Dict[str, Any]:
    vidas: List[Dict[str, Any]] = []
    for sem in semillas:
        for k in range(vidas_por_sem):
            sv = sem * 1000 + k
            env = EntornoPradera(n_lobos=3, reposicion=60, longitud=3000, hogar=True)
            env.reiniciar(sv)
            if tipo == "guionizado":
                ag = AgenteExcursionPradera2(sv)
                while not env.terminado:
                    env.step(ag.decidir(env))
            else:
                rng = random.Random(sv + 777)
                while not env.terminado:
                    env.step(rng.choice(ACCIONES))
            reg = env.registro
            p_otra = reg["paso_primer_bocado_otra_mancha"]
            p_vacio = reg["paso_hogar_vacio"]
            a_tiempo = p_otra is not None and (p_vacio is None or int(p_otra) < int(p_vacio))
            vidas.append(
                {
                    "sem_vida": sv,
                    "pasos": int(reg["pasos"]),
                    "causa_muerte": reg["causa_muerte"],
                    "paso_hogar_vacio": p_vacio,
                    "paso_primer_bocado_otra_mancha": p_otra,
                    "segunda_mancha_a_tiempo": a_tiempo,
                    "vueltas_a_casa": int(reg["vueltas_a_casa"]),
                    "n_excursiones": len(reg["excursiones"]),
                }
            )
    pasos = [int(v["pasos"]) for v in vidas]
    tasa_otra = sum(1 for v in vidas if v["segunda_mancha_a_tiempo"]) / len(vidas)
    mediana = float(statistics.median(pasos))
    causas = collections.Counter(str(v["causa_muerte"]) for v in vidas)
    cumple = (tasa_otra >= 0.90) and (mediana >= 600.0)
    return {
        "agente": tipo,
        "vidas": len(vidas),
        "segunda_mancha_a_tiempo_pct": round(100.0 * tasa_otra, 2),
        "vida_mediana": mediana,
        "vida_media": round(statistics.mean(pasos), 1),
        "causas_muerte": dict(causas.most_common()),
        "cumple_regla": cumple,
        "por_vida": vidas,
    }


def main(argv: List[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Valida la pradera 2 con agente guionizado y aleatorio.")
    ap.add_argument("--semillas", type=int, nargs="+", default=[31, 32, 33])
    ap.add_argument("--vidas", type=int, default=30)
    ap.add_argument("--salida", type=pathlib.Path, required=True)
    args = ap.parse_args(argv)

    res = {
        "guionizado": validar_agente("guionizado", args.semillas, args.vidas),
        "aleatorio": validar_agente("aleatorio", args.semillas, args.vidas),
    }
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    args.salida.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for k in ("guionizado", "aleatorio"):
        v = res[k]
        print(
            f"[{k}] segunda_mancha_a_tiempo={v['segunda_mancha_a_tiempo_pct']}% "
            f"vida_med={v['vida_mediana']} media={v['vida_media']} cumple={v['cumple_regla']} causas={v['causas_muerte']}"
        )
    return 0 if res["guionizado"]["cumple_regla"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
