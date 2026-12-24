"""Encargo 73 · ¿Dosis de curiosidad, herencia o estabilidad?

Compara cinco condiciones sobre el núcleo v2 (``contrato=2``, sin manual, plazo lógico 40,
0 latidos cortados, semilla 39, 24 linajes), sin tocar ``ida/`` ni ``herramientas/arnes/``:

- ``R`` (Referencia): núcleo v2 sin cambios.
- ``F`` (Familiaridad heredada): el hijo recibe las ``veces`` de ``PesosActos`` acumuladas
  por su linaje y las suma a las suyas al calcular la novedad.
- ``C`` (Media curiosidad): ``CURIOSIDAD = 0,25``, sin heredar nada nuevo.
- ``W`` (Trazas cortadas, Watkins): si el acto elegido no era el de mayor Q en el momento de
  elegirlo, la traza anterior se borra antes de añadir la suya.
- ``N`` (Sin herencia): cada vida empieza sin legado.

Tareas (en este orden, acabando todas las condiciones de una tarea antes de pasar a la
siguiente):
1. Pradera 1 (50 vidas; cuentan 31–50; R, F, C, W, N)
2. UnlockPickup (100 vidas; cuentan 41–60 y 81–100; R, F, C, W, N)
3. Room-Monster-15x15 (60 vidas; cuentan 41–60; R, F, C, W, N)
4. Room-Monster → KeyRoom-S5 (60 → 60 vidas; cuentan 1–20 y 41–60 de la segunda; R, F, C, W)
5. DoorKey-8x8 → UnlockPickup (60 → 60 vidas; cuentan 1–20 y 41–60 de la segunda; R, F, C, W)
"""

from __future__ import annotations

import argparse
import contextlib
import json
import math
import os
import statistics
import sys
import time
import weakref
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any, Callable, Dict, Iterator, List, Optional, Sequence, Tuple

from herramientas.arnes.config import validar_procesos
from herramientas.arnes.estadistica import ic95_emparejado, ic95_t
from herramientas.arnes.medicion import (
    CONTRATO_ARNES,
    LatidoCortadoError,
    _ejecutar_vida_real,
    crear_mundo,
    ejecutar_linaje,
    preparar_perfil,
)
from herramientas.generalidad import con_constantes
from ida.core.memoria.valor_actos import PesosActos, ValorActos
from ida.nucleo.azar import Azar

SEMILLA_ENCARGO = 39
PLAZO_LOGICO = 40.0
N_LINAJES_DEFECTO = 24

CLAVE_VECES_LEGADO = "valor_actos_veces"

CONDICIONES_TODAS: Tuple[str, ...] = ("R", "F", "C", "W", "N")
CONDICIONES_TRANSFERENCIA: Tuple[str, ...] = ("R", "F", "C", "W")
ETIQUETA_CONDICION: Dict[str, str] = {
    "R": "Referencia",
    "F": "Familiaridad heredada",
    "C": "Media curiosidad (0,25)",
    "W": "Trazas cortadas (Watkins)",
    "N": "Sin herencia",
}

TAREAS_SPEC: Tuple[Dict[str, Any], ...] = (
    {
        "clave": "pradera",
        "etiqueta": "Pradera 1",
        "tarea": "pradera",
        "tarea_origen": None,
        "n_vidas": 50,
        "deciden": (31, 50),
        "ventanas": ((31, 50),),
        "informa": ((31, 50),),
        "metrica": "pasos",
        "condiciones": CONDICIONES_TODAS,
        "guardar_legado_vida": None,
    },
    {
        "clave": "unlockpickup",
        "etiqueta": "UnlockPickup",
        "tarea": "MiniGrid-UnlockPickup-v0",
        "tarea_origen": None,
        "n_vidas": 100,
        "deciden": (81, 100),
        "ventanas": ((41, 60), (81, 100)),
        "informa": ((1, 20), (41, 60), (81, 100)),
        "metrica": "exito",
        "condiciones": CONDICIONES_TODAS,
        "guardar_legado_vida": None,
    },
    {
        "clave": "room_monster",
        "etiqueta": "Room-Monster-15x15",
        "tarea": "MiniHack-Room-Monster-15x15-v0",
        "tarea_origen": None,
        "n_vidas": 60,
        "deciden": (41, 60),
        "ventanas": ((41, 60),),
        "informa": ((1, 20), (41, 60)),
        "metrica": "exito",
        "condiciones": CONDICIONES_TODAS,
        "guardar_legado_vida": 60,
    },
    {
        "clave": "room_monster_a_keyroom",
        "etiqueta": "Room-Monster → KeyRoom-S5",
        "tarea": "MiniHack-KeyRoom-S5-v0",
        "tarea_origen": "MiniHack-Room-Monster-15x15-v0",
        "n_vidas": 60,
        "deciden": (41, 60),
        "ventanas": ((1, 20), (41, 60)),
        "informa": ((1, 20), (41, 60)),
        "metrica": "exito",
        "condiciones": CONDICIONES_TRANSFERENCIA,
        "guardar_legado_vida": None,
    },
    {
        "clave": "doorkey_a_unlockpickup",
        "etiqueta": "DoorKey-8x8 → UnlockPickup",
        "tarea": "MiniGrid-UnlockPickup-v0",
        "tarea_origen": "MiniGrid-DoorKey-8x8-v0",
        "n_vidas": 60,
        "deciden": (41, 60),
        "ventanas": ((1, 20), (41, 60)),
        "informa": ((1, 20), (41, 60)),
        "metrica": "exito",
        "condiciones": CONDICIONES_TRANSFERENCIA,
        "guardar_legado_vida": None,
    },
)
TAREAS_POR_CLAVE: Dict[str, Dict[str, Any]] = {str(s["clave"]): s for s in TAREAS_SPEC}


# ---------------------------------------------------------------------------
# Variantes en memoria (sin editar ida/; se restauran siempre al salir)
# ---------------------------------------------------------------------------
@contextlib.contextmanager
def con_familiaridad_heredada() -> Iterator[None]:
    """Condición F: ``PesosActos`` hereda las ``veces`` acumuladas por el linaje."""
    orig_legado = PesosActos.legado
    orig_heredar = PesosActos.heredar

    def legado_con_veces(self: PesosActos, ahora: int) -> Dict[str, Any]:
        salida = orig_legado(self, ahora)
        if self.veces:
            salida[CLAVE_VECES_LEGADO] = [
                [acto, list(ctx_t), int(n)]
                for (acto, ctx_t), n in sorted(self.veces.items())
                if int(n) > 0
            ]
        return salida

    def heredar_con_veces(self: PesosActos, legado: Dict[str, Any], tasa: float = 1.0) -> int:
        n_pesos = orig_heredar(self, legado, tasa)
        if not self.activa or not self.hereda:
            return n_pesos
        brutos = legado.get(CLAVE_VECES_LEGADO) or []
        if not brutos:
            return n_pesos
        entradas: List[Tuple[Tuple[str, Tuple[str, ...]], int]] = [
            ((str(item[0]), tuple(str(x) for x in item[1])), int(item[2]))
            for item in brutos
            if int(item[2]) > 0
        ]
        if tasa < 1.0 and entradas:
            k = math.ceil(max(0.0, tasa) * len(entradas))
            entradas = sorted(entradas, key=lambda kv: (-kv[1], kv[0]))[:k]
        for clave, cuenta in entradas:
            self.veces[clave] = self.veces.get(clave, 0) + cuenta
        return n_pesos

    PesosActos.legado = legado_con_veces  # type: ignore[method-assign]
    PesosActos.heredar = heredar_con_veces  # type: ignore[method-assign]
    try:
        yield
    finally:
        PesosActos.legado = orig_legado  # type: ignore[method-assign]
        PesosActos.heredar = orig_heredar  # type: ignore[method-assign]


def _es_max_q(
    sec: PesosActos,
    acto: str,
    rasgos: Sequence[str],
    actos_disponibles: Sequence[str],
) -> bool:
    """True si ``acto`` alcanza (salvo tolerancia numérica) el máximo Q entre ``actos_disponibles``."""
    if not actos_disponibles:
        return True
    q_elegido = sec.q(acto, rasgos)
    max_q = max(sec.q(a, rasgos) for a in actos_disponibles)
    return q_elegido >= max_q - 1e-12


@contextlib.contextmanager
def con_trazas_watkins() -> Iterator[None]:
    """Condición W: borra la traza anterior antes de añadir la del acto elegido si este no era el de mayor Q."""
    orig_td = ValorActos._td
    orig_aprender = ValorActos.aprender
    orig_aprender_ultimo = ValorActos.aprender_ultimo
    estados: weakref.WeakKeyDictionary[PesosActos, Dict[str, Any]] = weakref.WeakKeyDictionary()

    def _estado_de(sec: PesosActos) -> Dict[str, Any]:
        st = estados.get(sec)
        if st is None:
            st = {"actos_previos": None, "dormido_cortar": False, "cortar_td": False}
            estados[sec] = st
        return st

    def td_watkins(
        self: ValorActos,
        ctx: Any,
        sec: PesosActos,
        acto: str,
        rasgos: List[str],
        r: float,
        siguiente: float,
    ) -> float:
        st = estados.get(sec)
        if st is not None and st.get("cortar_td"):
            sec.traza.clear()
            st["cortar_td"] = False
        return orig_td(self, ctx, sec, acto, rasgos, r, siguiente)

    def aprender_watkins(self: ValorActos, ctx: Any) -> None:
        sec = self._seccion(ctx)
        rep = ctx.onda.ev("Repertorio").get("repertorio")
        if sec is None or rep is None:
            orig_aprender(self, ctx)
            return

        st = _estado_de(sec)
        st["cortar_td"] = False
        previa = ctx.onda.ei("Accion").get("Accion")
        acto = self._acto(previa)

        if ctx.soma.dormido:
            if sec.dormido_desde is None and sec.previo is not None and previa is not None and acto is not None:
                st["dormido_cortar"] = not _es_max_q(sec, acto, sec.previo[0], st["actos_previos"] or [])
        elif sec.dormido_desde is not None and acto is None:
            st["cortar_td"] = bool(st["dormido_cortar"])
            st["dormido_cortar"] = False
        else:
            if sec.dormido_desde is not None and acto is not None:
                st["dormido_cortar"] = False
            if sec.previo is not None and previa is not None and acto is not None:
                st["cortar_td"] = not _es_max_q(sec, acto, sec.previo[0], st["actos_previos"] or [])

        orig_aprender(self, ctx)
        st["cortar_td"] = False
        st["actos_previos"] = [str(a["clave"]) for a in rep.carga["actos"]]

    def aprender_ultimo_watkins(self: ValorActos, ctx: Any) -> None:
        sec = self._seccion(ctx)
        accion = ctx.onda.ef("Accion").get("Accion")
        acto = self._acto(accion)
        st = estados.get(sec) if sec is not None else None
        if sec is not None and st is not None:
            st["cortar_td"] = False
            if sec.dormido_desde is not None and accion is not None and acto is None:
                st["cortar_td"] = bool(st["dormido_cortar"])
                st["dormido_cortar"] = False
            elif sec.previo is not None and accion is not None and acto is not None:
                st["cortar_td"] = not _es_max_q(sec, acto, sec.previo[0], st["actos_previos"] or [])
        orig_aprender_ultimo(self, ctx)
        if st is not None:
            st["cortar_td"] = False

    ValorActos._td = td_watkins  # type: ignore[method-assign]
    ValorActos.aprender = aprender_watkins  # type: ignore[method-assign]
    ValorActos.aprender_ultimo = aprender_ultimo_watkins  # type: ignore[method-assign]
    try:
        yield
    finally:
        ValorActos._td = orig_td  # type: ignore[method-assign]
        ValorActos.aprender = orig_aprender  # type: ignore[method-assign]
        ValorActos.aprender_ultimo = orig_aprender_ultimo  # type: ignore[method-assign]


@contextlib.contextmanager
def con_condicion(condicion: str) -> Iterator[None]:
    """Activa en memoria la condición ``R``, ``F``, ``C``, ``W`` o ``N`` y la retira al salir."""
    if condicion in ("R", "N"):
        yield
        return
    if condicion == "F":
        with con_familiaridad_heredada():
            yield
        return
    if condicion == "C":
        with con_constantes({"CURIOSIDAD": 0.25}):
            yield
        return
    if condicion == "W":
        with con_trazas_watkins():
            yield
        return
    raise ValueError(f"Condición desconocida: {condicion!r} (esperada una de {CONDICIONES_TODAS})")


# ---------------------------------------------------------------------------
# Ejecución de linajes (reutilizando ejecutar_linaje del arnés)
# ---------------------------------------------------------------------------
def _worker_linaje(args: Tuple[Any, ...]) -> Dict[str, Any]:
    (
        tarea,
        condicion,
        base_semilla,
        idx_linaje,
        n_vidas,
        deciden,
        informa,
        plazo_logico,
        metrica,
        legado_inicial,
        guardar_legado_vida,
    ) = args

    con_herencia = condicion != "N"
    ablaciones: Tuple[str, ...] = () if con_herencia else ("herencia",)

    with con_condicion(condicion):
        mundo = crear_mundo(tarea, contrato=CONTRATO_ARNES)
        mundo.perfil = preparar_perfil(mundo.perfil, nucleo="v2", ablaciones=ablaciones)
        legado_capturado: Dict[str, Any] = {}
        tragos_por_vida: List[int] = []
        bayas_por_vida: List[int] = []

        def corredor(
            _tarea: str,
            semilla_vida: int,
            _idx: int,
            g: int,
            _base: int,
            _nucleo: str,
            _abl: Tuple[str, ...],
            plazo: float,
            legado: Dict[str, Any],
            grabar_actos: bool,
        ) -> Tuple[Dict[str, Any], Dict[str, Any]]:
            if not con_herencia:
                leg_entrada: Dict[str, Any] = {}
            else:
                leg_entrada = legado_inicial if (g == 1 and legado_inicial) else legado
            res, nuevo_legado = _ejecutar_vida_real(
                mundo,
                Azar(semilla_vida),
                leg_entrada,
                con_herencia,
                plazo,
                grabar_actos=grabar_actos,
            )
            if tarea == "pradera":
                diag = mundo.diagnostico()
                tragos_por_vida.append(int(diag.get("tragos_bebidos", 0)))
                bayas_por_vida.append(int(diag.get("bayas_comidas", 0)))
            if guardar_legado_vida is not None and g == guardar_legado_vida and con_herencia:
                legado_capturado.clear()
                legado_capturado.update(nuevo_legado)
            return res, nuevo_legado

        try:
            fila = ejecutar_linaje(
                tarea,
                base_semilla,
                idx_linaje,
                n_vidas,
                deciden,
                informa,
                plazo_logico,
                nucleo="v2",
                ablaciones=ablaciones,
                corredor_vida=corredor,
                metrica=metrica,
            )
        finally:
            mundo.cerrar()

        if tarea == "pradera":
            tramo_dec = tragos_por_vida[max(0, deciden[0] - 1) : deciden[1]]
            beben_dec = sum(1 for t in tramo_dec if t > 0)
            beben_tot = sum(1 for t in tragos_por_vida if t > 0)
            fila["pradera_bebida"] = {
                "vidas_beben_deciden": beben_dec,
                "n_deciden": len(tramo_dec),
                "fraccion_beben_deciden": round(beben_dec / len(tramo_dec), 6) if tramo_dec else 0.0,
                "vidas_beben_todas": beben_tot,
                "n_todas": len(tragos_por_vida),
                "fraccion_beben_todas": round(beben_tot / len(tragos_por_vida), 6) if tragos_por_vida else 0.0,
                "tragos_deciden": sum(tramo_dec),
                "bayas_deciden": sum(bayas_por_vida[max(0, deciden[0] - 1) : deciden[1]]),
            }
        if guardar_legado_vida is not None:
            fila["legado_capturado"] = legado_capturado
        return fila


def es_hundido(valor: float, metrica: str) -> bool:
    """Linaje hundido: ≤ 25 % de éxito, o < 400 pasos en la pradera."""
    if metrica == "pasos":
        return float(valor) < 400.0
    return float(valor) <= 25.0


def ejecutar_condicion(
    tarea: str,
    condicion: str,
    *,
    base_semilla: int = SEMILLA_ENCARGO,
    n_linajes: int = N_LINAJES_DEFECTO,
    n_vidas: int,
    deciden: Tuple[int, int],
    informa: Sequence[Tuple[int, int]],
    plazo_logico: float = PLAZO_LOGICO,
    metrica: str,
    procesos: int = 1,
    legados_iniciales: Optional[Dict[int, Dict[str, Any]]] = None,
    guardar_legado_vida: Optional[int] = None,
) -> Dict[str, Any]:
    """Mide ``n_linajes`` linajes de ``tarea`` bajo ``condicion``. Exige 0 latidos cortados."""
    validar_procesos(procesos)
    trabajos = [
        (
            tarea,
            condicion,
            int(base_semilla),
            idx,
            int(n_vidas),
            (int(deciden[0]), int(deciden[1])),
            tuple((int(a), int(b)) for a, b in informa),
            float(plazo_logico),
            metrica,
            (legados_iniciales or {}).get(idx),
            guardar_legado_vida,
        )
        for idx in range(1, n_linajes + 1)
    ]

    t0 = time.perf_counter()
    if procesos > 1:
        with ProcessPoolExecutor(max_workers=procesos) as pool:
            filas = list(pool.map(_worker_linaje, trabajos))
    else:
        filas = [_worker_linaje(tr) for tr in trabajos]
    dt = time.perf_counter() - t0

    cortados = sum(int(f["latidos_cortados"]) for f in filas)
    if cortados > 0:
        raise LatidoCortadoError(
            f"Aparecieron {cortados} latidos cortados en {tarea} / {condicion}. Parando como exige el encargo."
        )

    filas.sort(key=lambda f: int(f["linaje"]))
    legados_salida: Dict[int, Dict[str, Any]] = {}
    filas_limpias: List[Dict[str, Any]] = []
    for f in filas:
        f_copia = dict(f)
        if "legado_capturado" in f_copia:
            legados_salida[int(f_copia["linaje"])] = f_copia.pop("legado_capturado")
        filas_limpias.append(f_copia)

    valores = [float(f["media_deciden"]) for f in filas_limpias]
    media, li, ls = ic95_t(valores)
    mediana = float(statistics.median(valores)) if valores else 0.0
    hundidos = sum(1 for v in valores if es_hundido(v, metrica))

    res: Dict[str, Any] = {
        "tarea": tarea,
        "condicion": condicion,
        "semilla": int(base_semilla),
        "n_linajes": n_linajes,
        "n_vidas": int(n_vidas),
        "deciden": [int(deciden[0]), int(deciden[1])],
        "metrica": metrica,
        "valores": [round(v, 4) for v in valores],
        "media": round(media, 3),
        "mediana": round(mediana, 3),
        "ic95": [round(li, 3), round(ls, 3)],
        "linajes_hundidos": hundidos,
        "latidos_cortados": cortados,
        "t_segundos": round(dt, 3),
        "linajes_detalle": filas_limpias,
    }
    if tarea == "pradera":
        beben_dec = sum(int(f["pradera_bebida"]["vidas_beben_deciden"]) for f in filas_limpias)
        n_dec_tot = sum(int(f["pradera_bebida"]["n_deciden"]) for f in filas_limpias)
        beben_tot = sum(int(f["pradera_bebida"]["vidas_beben_todas"]) for f in filas_limpias)
        n_tot = sum(int(f["pradera_bebida"]["n_todas"]) for f in filas_limpias)
        res["fraccion_beben"] = round(beben_dec / n_dec_tot, 4) if n_dec_tot else 0.0
        res["vidas_beben_deciden"] = beben_dec
        res["n_vidas_deciden"] = n_dec_tot
        res["fraccion_beben_todas"] = round(beben_tot / n_tot, 4) if n_tot else 0.0
        res["fraccion_beben_por_linaje"] = [
            float(f["pradera_bebida"]["fraccion_beben_deciden"]) for f in filas_limpias
        ]
    if guardar_legado_vida is not None:
        res["_legados_capturados"] = legados_salida
    return res


# ---------------------------------------------------------------------------
# Persistencia JSONL con reanudación y caché de legados
# ---------------------------------------------------------------------------
def clave_registro(reg: Dict[str, Any]) -> Tuple[str, str]:
    return (str(reg["tarea_clave"]), str(reg["condicion"]))


def cargar_jsonl(ruta: Path) -> Dict[Tuple[str, str], Dict[str, Any]]:
    registros: Dict[Tuple[str, str], Dict[str, Any]] = {}
    if not ruta.exists():
        return registros
    with ruta.open("r", encoding="utf-8") as f:
        for linea in f:
            s = linea.strip()
            if not s:
                continue
            reg = json.loads(s)
            registros[clave_registro(reg)] = reg
    return registros


def escribir_jsonl(ruta: Path, reg: Dict[str, Any]) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    copia = {k: v for k, v in reg.items() if not k.startswith("_")}
    with ruta.open("a", encoding="utf-8") as f:
        f.write(json.dumps(copia, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())


def ruta_legados(dir_legados: Path, tarea: str, condicion: str) -> Path:
    return dir_legados / f"{tarea}__{condicion}.json"


def guardar_legados(dir_legados: Path, tarea: str, condicion: str, legados: Dict[int, Dict[str, Any]]) -> Path:
    dir_legados.mkdir(parents=True, exist_ok=True)
    ruta = ruta_legados(dir_legados, tarea, condicion)
    with ruta.open("w", encoding="utf-8") as f:
        json.dump({str(k): v for k, v in legados.items()}, f, ensure_ascii=False)
    return ruta


def cargar_legados(dir_legados: Path, tarea: str, condicion: str) -> Optional[Dict[int, Dict[str, Any]]]:
    ruta = ruta_legados(dir_legados, tarea, condicion)
    if not ruta.exists():
        return None
    with ruta.open("r", encoding="utf-8") as f:
        datos = json.load(f)
    return {int(k): v for k, v in datos.items()}


# ---------------------------------------------------------------------------
# Orquestación
# ---------------------------------------------------------------------------
def _ajustar_ventana(ventana: Tuple[int, int], n_vidas: int) -> Tuple[int, int]:
    a, b = ventana
    if b <= n_vidas:
        return (a, b)
    ancho = b - a
    return (max(1, n_vidas - ancho), n_vidas)


def ejecutar_todo(
    *,
    ruta_jsonl: Path,
    dir_legados: Path,
    procesos: int = 1,
    n_linajes: int = N_LINAJES_DEFECTO,
    vidas_override: Optional[int] = None,
    solo_tareas: Optional[Sequence[str]] = None,
    solo_condiciones: Optional[Sequence[str]] = None,
    sin_ultima_fila: bool = False,
    log: Callable[[str], None] = print,
) -> Dict[Tuple[str, str], Dict[str, Any]]:
    registros = cargar_jsonl(ruta_jsonl)
    specs = list(TAREAS_SPEC[:-1] if sin_ultima_fila else TAREAS_SPEC)
    if solo_tareas:
        permitidas_t = set(solo_tareas)
        specs = [s for s in specs if s["clave"] in permitidas_t]

    for spec in specs:
        clave = str(spec["clave"])
        tarea = str(spec["tarea"])
        tarea_origen: Optional[str] = spec["tarea_origen"]
        metrica = str(spec["metrica"])
        n_v = int(vidas_override if vidas_override is not None else spec["n_vidas"])
        dec = _ajustar_ventana(spec["deciden"], n_v) if vidas_override is not None else spec["deciden"]
        inf = tuple(_ajustar_ventana(w, n_v) for w in spec["informa"]) if vidas_override is not None else spec["informa"]
        guardar_vida: Optional[int] = (
            min(n_v, int(spec["guardar_legado_vida"])) if spec["guardar_legado_vida"] is not None else None
        )

        conds = list(spec["condiciones"])
        if solo_condiciones:
            permitidas_c = set(solo_condiciones)
            conds = [c for c in conds if c in permitidas_c]

        for cond in conds:
            necesita_guardar_leg = guardar_vida is not None and cond in CONDICIONES_TRANSFERENCIA
            if (clave, cond) in registros:
                if not necesita_guardar_leg or cargar_legados(dir_legados, tarea, cond) is not None:
                    log(f"[SALTAR] {clave} / {cond}")
                    continue

            legados_init: Optional[Dict[int, Dict[str, Any]]] = None
            t_origen = 0.0
            if tarea_origen is not None:
                legados_init = cargar_legados(dir_legados, tarea_origen, cond)
                if legados_init is None:
                    log(f"[ORIGEN] {clave} / {cond}: generando legados de {tarea_origen} ({n_linajes}×{n_v})")
                    res_orig = ejecutar_condicion(
                        tarea_origen,
                        cond,
                        n_linajes=n_linajes,
                        n_vidas=n_v,
                        deciden=dec,
                        informa=inf,
                        metrica="exito",
                        procesos=procesos,
                        guardar_legado_vida=n_v,
                    )
                    legados_init = res_orig["_legados_capturados"]
                    t_origen = float(res_orig["t_segundos"])
                    guardar_legados(dir_legados, tarea_origen, cond, legados_init)
                    log(f"  -> origen {tarea_origen}/{cond}: media={res_orig['media']} t={t_origen:.1f}s")

            log(f"[EJECUTAR] {clave} / {cond} ({n_linajes}×{n_v}, procesos={procesos})")
            res = ejecutar_condicion(
                tarea,
                cond,
                n_linajes=n_linajes,
                n_vidas=n_v,
                deciden=dec,
                informa=inf,
                metrica=metrica,
                procesos=procesos,
                legados_iniciales=legados_init,
                guardar_legado_vida=guardar_vida if necesita_guardar_leg else None,
            )
            if necesita_guardar_leg and "_legados_capturados" in res:
                guardar_legados(dir_legados, tarea, cond, res["_legados_capturados"])

            res["tarea_clave"] = clave
            res["etiqueta"] = spec["etiqueta"]
            res["tarea_origen"] = tarea_origen
            if t_origen > 0.0:
                res["t_segundos_origen"] = round(t_origen, 3)

            if (clave, cond) not in registros:
                escribir_jsonl(ruta_jsonl, res)
                registros[(clave, cond)] = {k: v for k, v in res.items() if not k.startswith("_")}

            extra_beb = f" beben={res['fraccion_beben']:.3f}" if "fraccion_beben" in res else ""
            log(
                f"  -> {clave}/{cond}: media={res['media']} mediana={res['mediana']} "
                f"hundidos={res['linajes_hundidos']}/{n_linajes}{extra_beb} t={res['t_segundos']}s"
            )

    return registros


# ---------------------------------------------------------------------------
# Estadística y resumen
# ---------------------------------------------------------------------------
def extraer_valores_ventana(reg: Dict[str, Any], ventana: Tuple[int, int]) -> List[float]:
    clave = f"{ventana[0]}-{ventana[1]}"
    detalles = reg.get("linajes_detalle") or []
    if detalles and clave in (detalles[0].get("ventanas") or {}):
        return [float(f["ventanas"][clave]) for f in detalles]
    if reg.get("deciden") == [ventana[0], ventana[1]]:
        return [float(v) for v in reg["valores"]]
    raise KeyError(f"Ventana {clave} no encontrada en registro {reg.get('tarea_clave')}/{reg.get('condicion')}")


def resumir_muestra(valores: Sequence[float], metrica: str) -> Dict[str, Any]:
    media, li, ls = ic95_t(valores)
    mediana = float(statistics.median(valores)) if valores else 0.0
    hundidos = sum(1 for v in valores if es_hundido(v, metrica))
    return {
        "media": round(media, 3),
        "mediana": round(mediana, 3),
        "ic95": [round(li, 3), round(ls, 3)],
        "hundidos": hundidos,
        "n": len(valores),
    }


def comparar_par(a: Sequence[float], b: Sequence[float]) -> Dict[str, Any]:
    diff, li, ls = ic95_emparejado(a, b)
    return {
        "diff": round(diff, 3),
        "ic95": [round(li, 3), round(ls, 3)],
    }


def generar_resumen(registros: Dict[Tuple[str, str], Dict[str, Any]]) -> Dict[str, Any]:
    """Calcula todas las métricas del informe y las lecturas de 'Cómo se lee'."""
    bloques: List[Dict[str, Any]] = []
    for spec in TAREAS_SPEC:
        clave = str(spec["clave"])
        metrica = str(spec["metrica"])
        for ventana in spec["ventanas"]:
            ref_reg = registros.get((clave, "R"))
            if ref_reg is None:
                continue
            vals_r = extraer_valores_ventana(ref_reg, ventana)
            filas_cond: Dict[str, Dict[str, Any]] = {}
            vals_por_cond: Dict[str, List[float]] = {}
            for cond in spec["condiciones"]:
                reg = registros.get((clave, cond))
                if reg is None:
                    continue
                vals = extraer_valores_ventana(reg, ventana)
                vals_por_cond[cond] = vals
                info = resumir_muestra(vals, metrica)
                if cond != "R":
                    info["vs_R"] = comparar_par(vals, vals_r)
                if clave == "pradera":
                    info["fraccion_beben"] = reg.get("fraccion_beben")
                    info["fraccion_beben_todas"] = reg.get("fraccion_beben_todas")
                filas_cond[cond] = info
            comp_fc = (
                comparar_par(vals_por_cond["F"], vals_por_cond["C"])
                if ("F" in vals_por_cond and "C" in vals_por_cond)
                else None
            )
            bloques.append(
                {
                    "tarea_clave": clave,
                    "etiqueta": spec["etiqueta"],
                    "ventana": f"{ventana[0]}–{ventana[1]}",
                    "metrica": metrica,
                    "condiciones": filas_cond,
                    "F_menos_C": comp_fc,
                }
            )
    return {"bloques": bloques}


def _fmt_val(v: float, metrica: str) -> str:
    return f"{v:.0f}" if metrica == "pasos" else f"{v:.1f}"


def _fmt_diff(comp: Dict[str, Any], metrica: str) -> str:
    d = float(comp["diff"])
    li, ls = float(comp["ic95"][0]), float(comp["ic95"][1])
    if metrica == "pasos":
        return f"{d:+.0f} [{li:+.0f}; {ls:+.0f}]"
    return f"{d:+.1f} [{li:+.1f}; {ls:+.1f}]"


def renderizar_resumen_md(resumen: Dict[str, Any]) -> str:
    lineas: List[str] = []
    for b in resumen["bloques"]:
        met = b["metrica"]
        es_pradera = b["tarea_clave"] == "pradera"
        lineas.append(f"### {b['etiqueta']} (vidas {b['ventana']})")
        if es_pradera:
            lineas.append("| Cond. | Media | Mediana | Dif. vs R [IC 95 %] | Hundidos (<400) | Frac. beben |")
            lineas.append("| --- | ---: | ---: | ---: | :---: | ---: |")
        else:
            lineas.append("| Cond. | Media | Mediana | Dif. vs R [IC 95 %] | Hundidos (≤25 %) |")
            lineas.append("| --- | ---: | ---: | ---: | :---: |")
        for cond, info in b["condiciones"].items():
            dif_txt = "ref." if cond == "R" else _fmt_diff(info["vs_R"], met)
            hund_txt = f"{info['hundidos']}/{info['n']}"
            if es_pradera:
                beb = info.get("fraccion_beben")
                beb_txt = f"{beb:.3f}" if beb is not None else "—"
                lineas.append(
                    f"| {cond} | {_fmt_val(info['media'], met)} | {_fmt_val(info['mediana'], met)} "
                    f"| {dif_txt} | {hund_txt} | {beb_txt} |"
                )
            else:
                lineas.append(
                    f"| {cond} | {_fmt_val(info['media'], met)} | {_fmt_val(info['mediana'], met)} "
                    f"| {dif_txt} | {hund_txt} |"
                )
        if b["F_menos_C"] is not None:
            lineas.append(f"- **F − C:** {_fmt_diff(b['F_menos_C'], met)}")
        lineas.append("")
    return "\n".join(lineas)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Encargo 73: dosis de curiosidad, herencia o estabilidad.")
    raiz = Path(__file__).resolve().parent.parent
    parser.add_argument(
        "--salida",
        type=Path,
        default=raiz.parent / "tmp" / "dosis_herencia_73" / "resultados.jsonl",
        help="Ruta del JSONL de resultados (reanudable).",
    )
    parser.add_argument(
        "--legados",
        type=Path,
        default=raiz.parent / "tmp" / "dosis_herencia_73" / "legados",
        help="Carpeta temporal para legados de vida 60 en transferencias.",
    )
    parser.add_argument("--procesos", type=int, default=1, help="Procesos en paralelo (máximo mitad de CPUs − 1).")
    parser.add_argument("--linajes", type=int, default=N_LINAJES_DEFECTO, help="Número de linajes (24).")
    parser.add_argument("--vidas", type=int, default=None, help="Sobrescribe el número de vidas (solo pruebas).")
    parser.add_argument(
        "--tarea",
        action="append",
        choices=tuple(TAREAS_POR_CLAVE.keys()),
        default=None,
        help="Ejecuta solo la(s) tarea(s) indicada(s).",
    )
    parser.add_argument(
        "--condicion",
        action="append",
        choices=CONDICIONES_TODAS,
        default=None,
        help="Ejecuta solo la(s) condición(es) indicada(s).",
    )
    parser.add_argument(
        "--sin-ultima-fila",
        action="store_true",
        help="Omite la última fila (DoorKey-8x8 -> UnlockPickup) si la estimación supera 5 horas.",
    )
    parser.add_argument(
        "--resumen",
        action="store_true",
        help="No mide nada: lee el JSONL e imprime las tablas en Markdown.",
    )
    args = parser.parse_args(argv)

    if args.resumen:
        regs = cargar_jsonl(args.salida)
        print(renderizar_resumen_md(generar_resumen(regs)))
        return 0

    ejecutar_todo(
        ruta_jsonl=args.salida,
        dir_legados=args.legados,
        procesos=args.procesos,
        n_linajes=args.linajes,
        vidas_override=args.vidas,
        solo_tareas=args.tarea,
        solo_condiciones=args.condicion,
        sin_ultima_fila=args.sin_ultima_fila,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
