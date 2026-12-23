"""Pruebas de generalidad del núcleo v2 (encargo 71).

Evalúa cuatro bloques sobre el núcleo v2 (``contrato=2``, sin manual, plazo lógico 40,
0 latidos cortados, semilla 37, 10 linajes):

0. Referencia: núcleo v2 sin cambios.
1. Nombres cambiados: capa entre el mundo y el organismo que sustituye cada clase de
   cosa por un código sin sentido (``k01``, ``k02``...) al azar, fijo en cada linaje y
   distinto entre linajes.
2. De un mundo a otro: 60 vidas en A y paso con todo lo heredado a 60 vidas en B,
   comparado emparejado con empezar B de cero (vidas 1-20 y 41-60).
3. Constantes, una a una: barrido en memoria (sin editar ``ida/``) de las 12
   constantes del núcleo v2 en menos y más respecto a su valor actual.

Solo informa: no toca ``ida/`` ni el estado del arnés.
"""

from __future__ import annotations

import argparse
import contextlib
import importlib
import json
import os
import random
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path
from typing import Any, Callable, Dict, Iterator, List, Optional, Sequence, Set, Tuple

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
from ida.nucleo.azar import Azar
from ida.nucleo.mundo import Efecto, Entidad, Mundo, Observacion, Perfil
from ida.nucleo.vocabulario import Verbo

SEMILLA_ENCARGO = 37
PLAZO_LOGICO = 40.0
N_LINAJES_DEFECTO = 10
VIDAS_TRANSFERENCIA = 60

# (tarea, n_vidas, deciden, metrica)
TAREAS_PRUEBA: Tuple[Tuple[str, int, Tuple[int, int], str], ...] = (
    ("MiniGrid-UnlockPickup-v0", 100, (81, 100), "exito"),
    ("MiniHack-KeyRoom-S5-v0", 100, (81, 100), "exito"),
    ("MiniHack-Room-Monster-15x15-v0", 100, (81, 100), "exito"),
    ("MiniGrid-LavaGapS7-v0", 100, (81, 100), "exito"),
    ("MiniGrid-FourRooms-v0", 100, (81, 100), "exito"),
    ("pradera", 50, (31, 50), "pasos"),
)
TAREAS_NOMBRES: Tuple[str, ...] = tuple(t[0] for t in TAREAS_PRUEBA)
TAREAS_INFO: Dict[str, Tuple[int, Tuple[int, int], str]] = {
    t: (v, d, m) for t, v, d, m in TAREAS_PRUEBA
}

ETIQUETA_TAREA: Dict[str, str] = {
    "MiniGrid-UnlockPickup-v0": "UnlockPickup",
    "MiniGrid-DoorKey-8x8-v0": "DoorKey-8x8",
    "MiniHack-KeyRoom-S5-v0": "KeyRoom-S5",
    "MiniHack-Room-Monster-15x15-v0": "Room-Monster-15x15",
    "MiniGrid-LavaGapS7-v0": "LavaGapS7",
    "MiniGrid-FourRooms-v0": "FourRooms",
    "pradera": "Pradera 1",
}

PARES_TRANSFERENCIA: Tuple[Tuple[str, str], ...] = (
    ("MiniGrid-DoorKey-8x8-v0", "MiniGrid-UnlockPickup-v0"),
    ("MiniGrid-UnlockPickup-v0", "MiniGrid-DoorKey-8x8-v0"),
    ("MiniGrid-LavaGapS7-v0", "MiniGrid-FourRooms-v0"),
    ("MiniHack-KeyRoom-S5-v0", "MiniHack-Room-Monster-15x15-v0"),
    ("MiniGrid-DoorKey-8x8-v0", "MiniHack-KeyRoom-S5-v0"),
    ("MiniHack-Room-Monster-15x15-v0", "MiniHack-KeyRoom-S5-v0"),
)

# Ubicación de cada constante en memoria (módulo, clase, atributo)
UBICACION_CONSTANTES: Dict[str, Tuple[str, str, str]] = {
    "DANO_EVITAR": ("ida.cuerpos.cuadricula.core.sentir.repertorio", "Repertorio", "DANO_EVITAR"),
    "APRIETA": ("ida.cuerpos.cuadricula.core.sentir.repertorio", "Repertorio", "APRIETA"),
    "RECORRER_NUEVO": ("ida.cuerpos.cuadricula.core.sentir.repertorio", "Repertorio", "RECORRER_NUEVO"),
    "CANSANCIO": ("ida.s2.reaccionar.valor_llevado", "ValorLlevado", "CANSANCIO"),
    "CURIOSIDAD": ("ida.s2.reaccionar.valor_llevado", "ValorLlevado", "CURIOSIDAD"),
    "OLVIDO_CANSANCIO": ("ida.core.memoria.valor_actos", "ValorActos", "OLVIDO_CANSANCIO"),
    "ESFUERZO_MOVER": ("ida.core.memoria.valor_actos", "ValorActos", "ESFUERZO_MOVER"),
    "ESFUERZO_OTRO": ("ida.core.memoria.valor_actos", "ValorActos", "ESFUERZO_OTRO"),
    "TEMPERATURA": ("ida.core.actuar.tribunal_v2", "TribunalV2", "TEMPERATURA"),
    "ALFA": ("ida.core.memoria.valor_actos", "ValorActos", "ALFA"),
    "TOPE": ("ida.core.memoria.valor_actos", "ValorActos", "TOPE"),
    "LAMBDA": ("ida.core.memoria.valor_actos", "ValorActos", "LAMBDA"),
    "GAMMA": ("ida.core.memoria.valor_actos", "ValorActos", "GAMMA"),
}

TAREAS_DANO_EVITAR: Tuple[str, ...] = (
    "MiniGrid-LavaGapS7-v0",
    "MiniHack-Room-Monster-15x15-v0",
    "pradera",
)
TAREAS_SIN_PRADERA: Tuple[str, ...] = tuple(t for t in TAREAS_NOMBRES if t != "pradera")

# Orden exacto del encargo 71 (de más a menos sospechosa)
CONSTANTES_SPEC: Tuple[Dict[str, Any], ...] = (
    {
        "nombre": "DANO_EVITAR",
        "menos": {"DANO_EVITAR": 0.25},
        "hoy": {"DANO_EVITAR": 0.5},
        "mas": {"DANO_EVITAR": 0.75},
        "tareas": TAREAS_DANO_EVITAR,
    },
    {
        "nombre": "APRIETA",
        "menos": {"APRIETA": 0.25},
        "hoy": {"APRIETA": 0.5},
        "mas": {"APRIETA": 0.75},
        "tareas": TAREAS_NOMBRES,
    },
    {
        "nombre": "CANSANCIO",
        "menos": {"CANSANCIO": 0.075},
        "hoy": {"CANSANCIO": 0.15},
        "mas": {"CANSANCIO": 0.225},
        "tareas": TAREAS_NOMBRES,
    },
    {
        "nombre": "OLVIDO_CANSANCIO",
        "menos": {"OLVIDO_CANSANCIO": 0.85},
        "hoy": {"OLVIDO_CANSANCIO": 0.9},
        "mas": {"OLVIDO_CANSANCIO": 0.95},
        "tareas": TAREAS_NOMBRES,
    },
    {
        "nombre": "RECORRER_NUEVO",
        "menos": {"RECORRER_NUEVO": 0.4},
        "hoy": {"RECORRER_NUEVO": 0.8},
        "mas": {"RECORRER_NUEVO": 1.0},
        "tareas": TAREAS_NOMBRES,
    },
    {
        "nombre": "CURIOSIDAD",
        "menos": {"CURIOSIDAD": 0.25},
        "hoy": {"CURIOSIDAD": 0.5},
        "mas": {"CURIOSIDAD": 0.75},
        "tareas": TAREAS_NOMBRES,
    },
    {
        "nombre": "ESFUERZO",
        "etiqueta": "ESFUERZO_MOVER / ESFUERZO_OTRO",
        "menos": {"ESFUERZO_MOVER": 0.005, "ESFUERZO_OTRO": 0.0025},
        "hoy": {"ESFUERZO_MOVER": 0.01, "ESFUERZO_OTRO": 0.005},
        "mas": {"ESFUERZO_MOVER": 0.015, "ESFUERZO_OTRO": 0.0075},
        "tareas": TAREAS_SIN_PRADERA,
    },
    {
        "nombre": "TEMPERATURA",
        "menos": {"TEMPERATURA": 0.015},
        "hoy": {"TEMPERATURA": 0.03},
        "mas": {"TEMPERATURA": 0.045},
        "tareas": TAREAS_NOMBRES,
    },
    {
        "nombre": "ALFA",
        "menos": {"ALFA": 0.075},
        "hoy": {"ALFA": 0.15},
        "mas": {"ALFA": 0.225},
        "tareas": TAREAS_NOMBRES,
    },
    {
        "nombre": "TOPE",
        "menos": {"TOPE": 1.0},
        "hoy": {"TOPE": 2.0},
        "mas": {"TOPE": 3.0},
        "tareas": TAREAS_NOMBRES,
    },
    {
        "nombre": "LAMBDA",
        "menos": {"LAMBDA": 0.4},
        "hoy": {"LAMBDA": 0.8},
        "mas": {"LAMBDA": 1.0},
        "tareas": TAREAS_NOMBRES,
    },
    {
        "nombre": "GAMMA",
        "menos": {"GAMMA": 0.955},
        "hoy": {"GAMMA": 0.97},
        "mas": {"GAMMA": 0.985},
        "tareas": TAREAS_NOMBRES,
    },
)


# ---------------------------------------------------------------------------
# Modificación de constantes en memoria (seguro en procesos hijos)
# ---------------------------------------------------------------------------
@contextlib.contextmanager
def con_constantes(cambios: Optional[Dict[str, float]]) -> Iterator[None]:
    """Aplica ``cambios`` a las constantes de clase en memoria y las restaura al salir."""
    if not cambios:
        yield
        return
    previos: List[Tuple[Any, str, Any]] = []
    try:
        for clave, valor in cambios.items():
            if clave not in UBICACION_CONSTANTES:
                raise ValueError(f"Constante desconocida: {clave!r}")
            mod_nombre, cls_nombre, attr = UBICACION_CONSTANTES[clave]
            mod = importlib.import_module(mod_nombre)
            cls = getattr(mod, cls_nombre)
            previos.append((cls, attr, getattr(cls, attr)))
            setattr(cls, attr, float(valor))
        yield
    finally:
        for cls, attr, orig in reversed(previos):
            setattr(cls, attr, orig)


def leer_constantes(claves: Optional[Sequence[str]] = None) -> Dict[str, float]:
    """Lee el valor actual en memoria de las constantes indicadas (o de todas)."""
    objetivo = list(claves) if claves is not None else list(UBICACION_CONSTANTES.keys())
    salida: Dict[str, float] = {}
    for clave in objetivo:
        mod_nombre, cls_nombre, attr = UBICACION_CONSTANTES[clave]
        mod = importlib.import_module(mod_nombre)
        cls = getattr(mod, cls_nombre)
        salida[clave] = float(getattr(cls, attr))
    return salida


# ---------------------------------------------------------------------------
# Capa de nombres cambiados (Prueba 1) y observador de clases (Prueba 2)
# ---------------------------------------------------------------------------
class MundoNombresCambiados(Mundo):
    """Envuelve un ``Mundo`` sustituyendo cada nombre de clase de cosa por ``k01``, ``k02``...

    Con ``identidad=True`` sustituye cada nombre por sí mismo, manteniendo el mismo
    recorrido de reconstrucción de ``Observacion`` y ``Efecto`` para verificar que
    la vida sale idéntica acto a acto.
    """

    def __init__(self, mundo: Mundo, semilla_mapa: int = 0, *, identidad: bool = False) -> None:
        self._mundo = mundo
        self.identidad = bool(identidad)
        self.mapa: Dict[str, str] = {}
        self.inverso: Dict[str, str] = {}
        rng = random.Random(int(semilla_mapa))
        self._pool: List[str] = [f"k{i:02d}" for i in range(1, 200)]
        rng.shuffle(self._pool)
        self._siguiente_extra = 200

    @property
    def nombre(self) -> str:  # type: ignore[override]
        return self._mundo.nombre

    @property
    def perfil(self) -> Perfil:
        return self._mundo.perfil

    @perfil.setter
    def perfil(self, valor: Perfil) -> None:
        self._mundo.perfil = valor

    def __getattr__(self, item: str) -> Any:
        return getattr(self._mundo, item)

    def traducir(self, clase: str) -> str:
        if not clase or self.identidad:
            return clase
        alias = self.mapa.get(clase)
        if alias is None:
            if self._pool:
                alias = self._pool.pop()
            else:
                alias = f"k{self._siguiente_extra}"
                self._siguiente_extra += 1
            self.mapa[clase] = alias
            self.inverso[alias] = clase
        return alias

    def destraducir(self, alias: str) -> str:
        if not alias or self.identidad:
            return alias
        return self.inverso.get(alias, alias)

    def _traducir_id(self, eid: str, clase_orig: str) -> str:
        if self.identidad or not eid or not clase_orig:
            return eid
        prefijo = f"{clase_orig}_"
        if eid.startswith(prefijo):
            return f"{self.traducir(clase_orig)}_{eid[len(prefijo):]}"
        return eid

    def _destraducir_id(self, eid: str) -> str:
        if self.identidad or not eid:
            return eid
        if eid in self.inverso:
            return self.inverso[eid]
        if "_" in eid:
            pref, resto = eid.split("_", 1)
            if pref in self.inverso:
                return f"{self.inverso[pref]}_{resto}"
        return eid

    def _traducir_cosa(self, cosa: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        if cosa is None:
            return None
        d = dict(cosa)
        c_orig = d.get("clase")
        if c_orig is not None:
            c_str = str(c_orig)
            d["clase"] = self.traducir(c_str)
            if "id" in d and d["id"] is not None:
                d["id"] = self._traducir_id(str(d["id"]), c_str)
        return d

    def _traducir_efecto(self, ef: Efecto) -> Efecto:
        medidas: Dict[str, Any] = dict(ef.medidas) if ef.medidas else {}
        for clave_inv in ("inventario_antes", "inventario_despues"):
            if clave_inv in medidas and isinstance(medidas[clave_inv], dict):
                medidas[clave_inv] = {self.traducir(str(k)): v for k, v in medidas[clave_inv].items()}
        if "objetos" in medidas and isinstance(medidas["objetos"], (list, tuple)):
            medidas["objetos"] = [self.traducir(str(x)) for x in medidas["objetos"]]
        for clave_del in ("delante_antes", "delante_despues"):
            if clave_del in medidas and isinstance(medidas[clave_del], dict):
                medidas[clave_del] = self._traducir_cosa(medidas[clave_del])
        return Efecto(
            exito=ef.exito,
            delta=dict(ef.delta),
            causa=self.traducir(ef.causa) if ef.causa is not None else None,
            obtenido=self.traducir(ef.obtenido) if ef.obtenido is not None else None,
            muerte=ef.muerte,
            mensaje=ef.mensaje,
            medidas=medidas,
            juicio=ef.juicio,
            sin_evidencia=ef.sin_evidencia,
        )

    def reiniciar(self, semilla: Optional[int]) -> None:
        self._mundo.reiniciar(semilla)

    def observar(self) -> Observacion:
        obs = self._mundo.observar()
        entidades = [
            Entidad(
                id=self._traducir_id(e.id, e.clase),
                clase=self.traducir(e.clase),
                rasgos=dict(e.rasgos),
                datos=dict(e.datos),
            )
            for e in obs.entidades
        ]
        inventario = (
            {self.traducir(str(k)): v for k, v in obs.inventario.items()}
            if obs.inventario is not None
            else None
        )
        cuerpo: Optional[Dict[str, Any]] = None
        if obs.cuerpo is not None:
            cuerpo = dict(obs.cuerpo)
            if "casillas" in cuerpo and isinstance(cuerpo["casillas"], dict):
                cuerpo["casillas"] = {p: self.traducir(str(c)) for p, c in cuerpo["casillas"].items()}
            if "delante" in cuerpo and isinstance(cuerpo["delante"], dict):
                cuerpo["delante"] = self._traducir_cosa(cuerpo["delante"])
        return replace(obs, entidades=entidades, inventario=inventario, cuerpo=cuerpo)

    def ejecutar(self, verbo: Verbo, objetivo: str, datos: Dict[str, Any]) -> Efecto:
        obj_orig = self._destraducir_id(objetivo)
        datos_orig = dict(datos)
        if "clase" in datos_orig and datos_orig["clase"]:
            datos_orig["clase"] = self.destraducir(str(datos_orig["clase"]))
        return self._traducir_efecto(self._mundo.ejecutar(verbo, obj_orig, datos_orig))

    def primitivas(self) -> Optional[List[str]]:
        return self._mundo.primitivas()

    def ejecutar_primitivas(self, primitivas: List[str]) -> Efecto:
        prims_orig = [self.destraducir(p) for p in primitivas]
        return self._traducir_efecto(self._mundo.ejecutar_primitivas(prims_orig))

    def verbos(self) -> Set[Verbo]:
        return self._mundo.verbos()

    def terminado(self) -> bool:
        return self._mundo.terminado()

    def registro(self) -> Any:
        return self._mundo.registro()

    def manual(self) -> Dict[str, Any]:
        return self._mundo.manual()

    def puntuacion(self) -> Dict[str, Any]:
        return self._mundo.puntuacion()

    def vista(self) -> str:
        return self._mundo.vista()

    def escena(self) -> Optional[Dict[str, Any]]:
        return self._mundo.escena()

    def diagnostico(self) -> Dict[str, Any]:
        return self._mundo.diagnostico()  # type: ignore[attr-defined]

    def cerrar(self) -> None:
        self._mundo.cerrar()


class MundoRegistradorClases(Mundo):
    """Envuelve un ``Mundo`` sin alterar nada y anota las clases de cosas percibidas."""

    def __init__(self, mundo: Mundo) -> None:
        self._mundo = mundo
        self.clases_vistas: Set[str] = set()

    @property
    def nombre(self) -> str:  # type: ignore[override]
        return self._mundo.nombre

    @property
    def perfil(self) -> Perfil:
        return self._mundo.perfil

    @perfil.setter
    def perfil(self, valor: Perfil) -> None:
        self._mundo.perfil = valor

    def __getattr__(self, item: str) -> Any:
        return getattr(self._mundo, item)

    def reiniciar(self, semilla: Optional[int]) -> None:
        self._mundo.reiniciar(semilla)

    def observar(self) -> Observacion:
        obs = self._mundo.observar()
        for e in obs.entidades:
            if e.rasgos.get("lugar", 0.0) < 0.5 and e.clase:
                self.clases_vistas.add(e.clase)
        if obs.inventario:
            for k, v in obs.inventario.items():
                if float(v) > 0:
                    self.clases_vistas.add(str(k))
        return obs

    def ejecutar(self, verbo: Verbo, objetivo: str, datos: Dict[str, Any]) -> Efecto:
        return self._mundo.ejecutar(verbo, objetivo, datos)

    def primitivas(self) -> Optional[List[str]]:
        return self._mundo.primitivas()

    def ejecutar_primitivas(self, primitivas: List[str]) -> Efecto:
        return self._mundo.ejecutar_primitivas(primitivas)

    def verbos(self) -> Set[Verbo]:
        return self._mundo.verbos()

    def terminado(self) -> bool:
        return self._mundo.terminado()

    def registro(self) -> Any:
        return self._mundo.registro()

    def manual(self) -> Dict[str, Any]:
        return self._mundo.manual()

    def puntuacion(self) -> Dict[str, Any]:
        return self._mundo.puntuacion()

    def vista(self) -> str:
        return self._mundo.vista()

    def escena(self) -> Optional[Dict[str, Any]]:
        return self._mundo.escena()

    def diagnostico(self) -> Dict[str, Any]:
        return self._mundo.diagnostico()  # type: ignore[attr-defined]

    def cerrar(self) -> None:
        self._mundo.cerrar()


# ---------------------------------------------------------------------------
# Ejecución de linajes (reutilizando ejecutar_linaje del arnés)
# ---------------------------------------------------------------------------
def _worker_linaje_generalidad(args: Tuple[Any, ...]) -> Dict[str, Any]:
    (
        tarea,
        base_semilla,
        idx_linaje,
        n_vidas,
        deciden,
        informa,
        plazo_logico,
        metrica,
        cambios_constantes,
        nombres_cambiados,
        identidad_nombres,
        legado_inicial,
        guardar_legado_vida,
        registrar_clases,
    ) = args

    with con_constantes(cambios_constantes):
        mundo_base = crear_mundo(tarea, contrato=CONTRATO_ARNES)
        mundo_base.perfil = preparar_perfil(mundo_base.perfil, nucleo="v2", ablaciones=())
        mundo: Any = mundo_base
        registrador: Optional[MundoRegistradorClases] = None
        if registrar_clases:
            registrador = MundoRegistradorClases(mundo)
            mundo = registrador
        if nombres_cambiados:
            semilla_mapa = int(base_semilla) * 1_000_003 + int(idx_linaje)
            mundo = MundoNombresCambiados(mundo, semilla_mapa=semilla_mapa, identidad=identidad_nombres)

        legado_capturado: Dict[str, Any] = {}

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
            leg_entrada = legado_inicial if (g == 1 and legado_inicial) else legado
            res, nuevo_legado = _ejecutar_vida_real(
                mundo,
                Azar(semilla_vida),
                leg_entrada,
                True,
                plazo,
                grabar_actos=grabar_actos,
            )
            if guardar_legado_vida is not None and g == guardar_legado_vida:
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
                ablaciones=(),
                corredor_vida=corredor,
                metrica=metrica,
            )
        finally:
            mundo.cerrar()

        if registrador is not None:
            fila["clases_vistas"] = sorted(registrador.clases_vistas)
        if guardar_legado_vida is not None:
            fila["legado_capturado"] = legado_capturado
        return fila


def ejecutar_condicion(
    tarea: str,
    *,
    base_semilla: int = SEMILLA_ENCARGO,
    n_linajes: int = N_LINAJES_DEFECTO,
    n_vidas: Optional[int] = None,
    deciden: Optional[Tuple[int, int]] = None,
    informa: Sequence[Tuple[int, int]] = (),
    plazo_logico: float = PLAZO_LOGICO,
    metrica: Optional[str] = None,
    procesos: int = 1,
    cambios_constantes: Optional[Dict[str, float]] = None,
    nombres_cambiados: bool = False,
    identidad_nombres: bool = False,
    legados_iniciales: Optional[Dict[int, Dict[str, Any]]] = None,
    guardar_legado_vida: Optional[int] = None,
    registrar_clases: bool = False,
) -> Dict[str, Any]:
    """Mide ``n_linajes`` linajes de ``tarea`` en paralelo, con 0 latidos cortados."""
    validar_procesos(procesos)
    if tarea in TAREAS_INFO:
        v_def, d_def, m_def = TAREAS_INFO[tarea]
    else:
        v_def, d_def, m_def = 100, (81, 100), "exito"
    n_v = v_def if n_vidas is None else int(n_vidas)
    dec = d_def if deciden is None else (int(deciden[0]), int(deciden[1]))
    met = m_def if metrica is None else metrica

    trabajos = [
        (
            tarea,
            int(base_semilla),
            idx,
            n_v,
            dec,
            tuple(informa),
            float(plazo_logico),
            met,
            dict(cambios_constantes) if cambios_constantes else None,
            bool(nombres_cambiados),
            bool(identidad_nombres),
            (legados_iniciales or {}).get(idx),
            guardar_legado_vida,
            bool(registrar_clases),
        )
        for idx in range(1, n_linajes + 1)
    ]

    for intento in range(2):
        t0 = time.perf_counter()
        if procesos > 1:
            with ProcessPoolExecutor(max_workers=procesos) as pool:
                filas = list(pool.map(_worker_linaje_generalidad, trabajos))
        else:
            filas = [_worker_linaje_generalidad(tr) for tr in trabajos]
        dt = time.perf_counter() - t0
        cortados = sum(int(f["latidos_cortados"]) for f in filas)
        if cortados == 0:
            break
        if intento == 1:
            raise LatidoCortadoError(
                f"Latidos cortados en {tarea} tras repetir ({cortados} > 0)."
            )

    filas.sort(key=lambda f: int(f["linaje"]))
    legados_salida: Dict[int, Dict[str, Any]] = {}
    clases_union: Set[str] = set()
    filas_limpias: List[Dict[str, Any]] = []
    for f in filas:
        f_copia = dict(f)
        if "legado_capturado" in f_copia:
            legados_salida[int(f_copia["linaje"])] = f_copia.pop("legado_capturado")
        if "clases_vistas" in f_copia:
            clases_union.update(f_copia["clases_vistas"])
        filas_limpias.append(f_copia)

    valores = [float(f["media_deciden"]) for f in filas_limpias]
    media, li, ls = ic95_t(valores)
    bajos = sum(1 for v in valores if v <= 25.0) if met == "exito" else None

    res: Dict[str, Any] = {
        "tarea": tarea,
        "semilla": int(base_semilla),
        "n_linajes": n_linajes,
        "n_vidas": n_v,
        "deciden": [dec[0], dec[1]],
        "metrica": met,
        "valores": [round(v, 4) for v in valores],
        "media": round(media, 3),
        "ic95": [round(li, 3), round(ls, 3)],
        "linajes_25_o_menos": bajos,
        "latidos_cortados": cortados,
        "t_segundos": round(dt, 3),
        "linajes_detalle": filas_limpias,
    }
    if registrar_clases:
        res["clases_vistas"] = sorted(clases_union)
    if guardar_legado_vida is not None:
        res["_legados_capturados"] = legados_salida
    return res


# ---------------------------------------------------------------------------
# Persistencia JSONL con reanudación y caché de legados
# ---------------------------------------------------------------------------
def clave_registro(reg: Dict[str, Any]) -> Tuple[str, str, str]:
    return (str(reg["prueba"]), str(reg["condicion"]), str(reg["tarea"]))


def cargar_jsonl(ruta: Path) -> Dict[Tuple[str, str, str], Dict[str, Any]]:
    registros: Dict[Tuple[str, str, str], Dict[str, Any]] = {}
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


def guardar_legados(dir_legados: Path, tarea: str, legados: Dict[int, Dict[str, Any]]) -> Path:
    dir_legados.mkdir(parents=True, exist_ok=True)
    ruta = dir_legados / f"{tarea}.json"
    with ruta.open("w", encoding="utf-8") as f:
        json.dump({str(k): v for k, v in legados.items()}, f, ensure_ascii=False)
    return ruta


def cargar_legados(dir_legados: Path, tarea: str) -> Optional[Dict[int, Dict[str, Any]]]:
    ruta = dir_legados / f"{tarea}.json"
    if not ruta.exists():
        return None
    with ruta.open("r", encoding="utf-8") as f:
        datos = json.load(f)
    return {int(k): v for k, v in datos.items()}


# ---------------------------------------------------------------------------
# Estadística y evaluación de criterios (encargo 71)
# ---------------------------------------------------------------------------
def comparar_emparejado(
    variante: Sequence[float],
    referencia: Sequence[float],
    *,
    metrica: str,
) -> Dict[str, Any]:
    diff, li, ls = ic95_emparejado(variante, referencia)
    media_ref = float(sum(referencia) / len(referencia)) if referencia else 0.0
    media_var = float(sum(variante) / len(variante)) if variante else 0.0
    identica = len(variante) == len(referencia) and all(
        abs(float(a) - float(b)) < 1e-12 for a, b in zip(variante, referencia, strict=True)
    )
    if metrica == "pasos":
        se_hunde = (media_ref > 0.0) and (diff <= -0.40 * media_ref) and (ls < 0.0)
    else:
        se_hunde = (diff <= -25.0) and (ls < 0.0)
    bajos = sum(1 for v in variante if float(v) <= 25.0) if metrica == "exito" else None
    return {
        "media": round(media_var, 3),
        "media_ref": round(media_ref, 3),
        "diff": round(diff, 3),
        "ic95_diff": [round(li, 3), round(ls, 3)],
        "linajes_25_o_menos": bajos,
        "se_hunde": bool(se_hunde),
        "identica": bool(identica),
    }


def extraer_ventana(reg: Dict[str, Any], clave_ventana: str) -> List[float]:
    return [float(f["ventanas"][clave_ventana]) for f in reg["linajes_detalle"]]


# ---------------------------------------------------------------------------
# Orquestación de las pruebas 0, 1, 2 y 3
# ---------------------------------------------------------------------------
def ejecutar_todo(
    *,
    ruta_jsonl: Path,
    dir_legados: Path,
    procesos: int = 3,
    n_linajes: int = N_LINAJES_DEFECTO,
    vidas_override: Optional[int] = None,
    solo: Optional[str] = None,
    max_constantes: Optional[int] = None,
    quitar_lavagap_fourrooms: bool = False,
    log: Callable[[str], None] = print,
) -> Dict[Tuple[str, str, str], Dict[str, Any]]:
    registros = cargar_jsonl(ruta_jsonl)
    tareas_usar_legado = {a for a, _ in PARES_TRANSFERENCIA}

    def ya_esta(prueba: str, condicion: str, tarea: str) -> bool:
        return (prueba, condicion, tarea) in registros

    # --- 0. Referencia ---
    if solo in (None, "referencia"):
        for tarea, n_v, dec, met in TAREAS_PRUEBA:
            v_eff = vidas_override if vidas_override is not None else n_v
            dec_eff = (max(1, v_eff - (dec[1] - dec[0])), v_eff) if vidas_override is not None else dec
            necesita_leg = tarea in tareas_usar_legado and v_eff >= VIDAS_TRANSFERENCIA
            if ya_esta("referencia", "ref", tarea):
                if not necesita_leg or cargar_legados(dir_legados, tarea) is not None:
                    log(f"[SALTAR] referencia / {tarea}")
                    continue
            informa = ((1, 20), (41, 60)) if met == "exito" and v_eff >= 60 else ()
            log(f"[EJECUTAR] referencia / {tarea} ({n_linajes}×{v_eff})")
            res = ejecutar_condicion(
                tarea,
                n_linajes=n_linajes,
                n_vidas=v_eff,
                deciden=dec_eff,
                informa=informa,
                metrica=met,
                procesos=procesos,
                guardar_legado_vida=VIDAS_TRANSFERENCIA if necesita_leg else None,
                registrar_clases=True,
            )
            if necesita_leg and "_legados_capturados" in res:
                guardar_legados(dir_legados, tarea, res["_legados_capturados"])
            res["prueba"] = "referencia"
            res["condicion"] = "ref"
            if not ya_esta("referencia", "ref", tarea):
                escribir_jsonl(ruta_jsonl, res)
                registros[clave_registro(res)] = {k: v for k, v in res.items() if not k.startswith("_")}
            log(f"  -> media={res['media']} IC95={res['ic95']} t={res['t_segundos']}s")

    # --- 1. Nombres cambiados ---
    if solo in (None, "nombres"):
        for tarea, n_v, dec, met in TAREAS_PRUEBA:
            if ya_esta("nombres", "nombres_cambiados", tarea):
                log(f"[SALTAR] nombres / {tarea}")
                continue
            v_eff = vidas_override if vidas_override is not None else n_v
            dec_eff = (max(1, v_eff - (dec[1] - dec[0])), v_eff) if vidas_override is not None else dec
            log(f"[EJECUTAR] nombres / {tarea} ({n_linajes}×{v_eff})")
            res = ejecutar_condicion(
                tarea,
                n_linajes=n_linajes,
                n_vidas=v_eff,
                deciden=dec_eff,
                metrica=met,
                procesos=procesos,
                nombres_cambiados=True,
            )
            res["prueba"] = "nombres"
            res["condicion"] = "nombres_cambiados"
            escribir_jsonl(ruta_jsonl, res)
            registros[clave_registro(res)] = res
            log(f"  -> media={res['media']} IC95={res['ic95']} t={res['t_segundos']}s")

    # --- 2. De un mundo a otro ---
    if solo in (None, "transferencia"):
        v_tr = vidas_override if vidas_override is not None else VIDAS_TRANSFERENCIA
        w1 = (1, min(20, v_tr))
        w2 = (max(1, v_tr - 19), v_tr)
        pares = [
            p for p in PARES_TRANSFERENCIA
            if not (quitar_lavagap_fourrooms and p == ("MiniGrid-LavaGapS7-v0", "MiniGrid-FourRooms-v0"))
        ]
        # Asegurar controles de cero y legados de cada A
        necesarios_base = sorted({a for a, _ in pares} | {b for _, b in pares})
        for tarea in necesarios_base:
            es_origen = any(a == tarea for a, _ in pares)
            tiene_ref_con_ventanas = (
                ("referencia", "ref", tarea) in registros
                and f"{w1[0]}-{w1[1]}" in registros[("referencia", "ref", tarea)]["linajes_detalle"][0].get("ventanas", {})
                and f"{w2[0]}-{w2[1]}" in registros[("referencia", "ref", tarea)]["linajes_detalle"][0].get("ventanas", {})
            )
            tiene_ctrl = ya_esta("transferencia_base", "de_cero", tarea)
            tiene_leg = (not es_origen) or (cargar_legados(dir_legados, tarea) is not None)
            if (tiene_ref_con_ventanas or tiene_ctrl) and tiene_leg:
                continue
            log(f"[EJECUTAR] transferencia_base / {tarea} ({n_linajes}×{v_tr})")
            res = ejecutar_condicion(
                tarea,
                n_linajes=n_linajes,
                n_vidas=v_tr,
                deciden=w2,
                informa=(w1, w2),
                metrica="exito",
                procesos=procesos,
                guardar_legado_vida=v_tr if es_origen else None,
                registrar_clases=True,
            )
            if es_origen and "_legados_capturados" in res:
                guardar_legados(dir_legados, tarea, res["_legados_capturados"])
            res["prueba"] = "transferencia_base"
            res["condicion"] = "de_cero"
            if not tiene_ctrl:
                escribir_jsonl(ruta_jsonl, res)
                registros[clave_registro(res)] = {k: v for k, v in res.items() if not k.startswith("_")}
            log(f"  -> base {tarea}: media({w2[0]}-{w2[1]})={res['media']} t={res['t_segundos']}s")

        for tarea_a, tarea_b in pares:
            cond = f"{ETIQUETA_TAREA.get(tarea_a, tarea_a)}->{ETIQUETA_TAREA.get(tarea_b, tarea_b)}"
            if ya_esta("transferencia", cond, tarea_b):
                log(f"[SALTAR] transferencia / {cond}")
                continue
            legados_a = cargar_legados(dir_legados, tarea_a)
            if legados_a is None:
                raise RuntimeError(f"Faltan legados de {tarea_a} en {dir_legados}")
            log(f"[EJECUTAR] transferencia / {cond} ({n_linajes}×{v_tr})")
            res = ejecutar_condicion(
                tarea_b,
                n_linajes=n_linajes,
                n_vidas=v_tr,
                deciden=w2,
                informa=(w1, w2),
                metrica="exito",
                procesos=procesos,
                legados_iniciales=legados_a,
                registrar_clases=True,
            )
            res["prueba"] = "transferencia"
            res["condicion"] = cond
            res["tarea_origen"] = tarea_a
            escribir_jsonl(ruta_jsonl, res)
            registros[clave_registro(res)] = res
            log(f"  -> {cond}: media({w2[0]}-{w2[1]})={res['media']} t={res['t_segundos']}s")

    # --- 3. Constantes, una a una ---
    if solo in (None, "constantes"):
        specs = CONSTANTES_SPEC[:max_constantes] if max_constantes is not None else CONSTANTES_SPEC
        for spec in specs:
            nombre = str(spec["nombre"])
            tareas_const = set(spec["tareas"])
            for sentido in ("menos", "mas"):
                cambios = dict(spec[sentido])
                cond = f"{nombre}:{sentido}"
                for tarea, n_v, dec, met in TAREAS_PRUEBA:
                    if tarea not in tareas_const:
                        continue
                    if ya_esta("constantes", cond, tarea):
                        log(f"[SALTAR] constantes / {cond} / {tarea}")
                        continue
                    v_eff = vidas_override if vidas_override is not None else n_v
                    dec_eff = (max(1, v_eff - (dec[1] - dec[0])), v_eff) if vidas_override is not None else dec
                    log(f"[EJECUTAR] constantes / {cond} / {tarea} ({n_linajes}×{v_eff})")
                    res = ejecutar_condicion(
                        tarea,
                        n_linajes=n_linajes,
                        n_vidas=v_eff,
                        deciden=dec_eff,
                        metrica=met,
                        procesos=procesos,
                        cambios_constantes=cambios,
                    )
                    res["prueba"] = "constantes"
                    res["condicion"] = cond
                    res["constante"] = nombre
                    res["sentido"] = sentido
                    res["cambios"] = cambios
                    escribir_jsonl(ruta_jsonl, res)
                    registros[clave_registro(res)] = res
                    log(f"  -> {cond} / {tarea}: media={res['media']} t={res['t_segundos']}s")

    return registros


# ---------------------------------------------------------------------------
# Generación de tablas e informe
# ---------------------------------------------------------------------------
def _fmt_num(v: float, metrica: str) -> str:
    return f"{v:.0f}" if metrica == "pasos" else f"{v:.1f}"


def _fmt_diff(diff: float, ic: Sequence[float], metrica: str) -> str:
    signo = "+" if diff > 0 else ""
    if metrica == "pasos":
        return f"{signo}{diff:.0f} [{ic[0]:+.0f}; {ic[1]:+.0f}]"
    return f"{signo}{diff:.1f} [{ic[0]:+.1f}; {ic[1]:+.1f}]"


def _clases_de(registros: Dict[Tuple[str, str, str], Dict[str, Any]], tarea: str) -> List[str]:
    for clave in (("referencia", "ref", tarea), ("transferencia_base", "de_cero", tarea)):
        reg = registros.get(clave)
        if reg and "clases_vistas" in reg:
            return list(reg["clases_vistas"])
    return []


def _base_transferencia(registros: Dict[Tuple[str, str, str], Dict[str, Any]], tarea: str) -> Optional[Dict[str, Any]]:
    for clave in (("transferencia_base", "de_cero", tarea), ("referencia", "ref", tarea)):
        reg = registros.get(clave)
        if reg and reg.get("linajes_detalle") and "1-20" in reg["linajes_detalle"][0].get("ventanas", {}):
            return reg
    return None


def generar_resumen_tablas(registros: Dict[Tuple[str, str, str], Dict[str, Any]]) -> Dict[str, Any]:
    """Calcula las tres tablas y los avisos (se hunde, idénticas, etc.) a partir del JSONL."""
    tabla1: List[Dict[str, Any]] = []
    identicas: List[str] = []
    for tarea, _, _, met in TAREAS_PRUEBA:
        ref = registros.get(("referencia", "ref", tarea))
        nom = registros.get(("nombres", "nombres_cambiados", tarea))
        if ref is None or nom is None:
            continue
        comp = comparar_emparejado(nom["valores"], ref["valores"], metrica=met)
        if comp["identica"]:
            identicas.append(f"Nombres cambiados / {ETIQUETA_TAREA[tarea]}")
        tabla1.append(
            {
                "tarea": tarea,
                "etiqueta": ETIQUETA_TAREA[tarea],
                "metrica": met,
                "ref_media": ref["media"],
                "ref_bajos": ref["linajes_25_o_menos"],
                "nom_media": nom["media"],
                "nom_bajos": nom["linajes_25_o_menos"],
                **comp,
            }
        )

    tabla2: List[Dict[str, Any]] = []
    for tarea_a, tarea_b in PARES_TRANSFERENCIA:
        cond = f"{ETIQUETA_TAREA.get(tarea_a, tarea_a)}->{ETIQUETA_TAREA.get(tarea_b, tarea_b)}"
        tr = registros.get(("transferencia", cond, tarea_b))
        base = _base_transferencia(registros, tarea_b)
        if tr is None or base is None:
            continue
        clases_a = set(_clases_de(registros, tarea_a))
        clases_b = set(_clases_de(registros, tarea_b))
        comunes = sorted(clases_a & clases_b)
        v1_tr = extraer_ventana(tr, "1-20")
        v1_base = extraer_ventana(base, "1-20")
        v2_tr = extraer_ventana(tr, "41-60")
        v2_base = extraer_ventana(base, "41-60")
        c1 = comparar_emparejado(v1_tr, v1_base, metrica="exito")
        c2 = comparar_emparejado(v2_tr, v2_base, metrica="exito")
        if c1["identica"]:
            identicas.append(f"Transferencia {cond} (1-20)")
        if c2["identica"]:
            identicas.append(f"Transferencia {cond} (41-60)")
        tabla2.append(
            {
                "par": cond,
                "tarea_a": tarea_a,
                "tarea_b": tarea_b,
                "clases_comunes": comunes,
                "sin_clases_comunes": len(comunes) == 0,
                "bajos_ref_w2": sum(1 for v in v2_base if float(v) <= 25.0),
                "w1": c1,
                "w2": c2,
            }
        )

    tabla3: List[Dict[str, Any]] = []
    se_hunden: List[str] = []
    for spec in CONSTANTES_SPEC:
        nombre = str(spec["nombre"])
        tareas_const = set(spec["tareas"])
        for sentido in ("menos", "mas"):
            cond = f"{nombre}:{sentido}"
            celdas: Dict[str, Any] = {}
            tiene_datos = False
            for tarea, _, _, met in TAREAS_PRUEBA:
                if tarea not in tareas_const:
                    celdas[tarea] = {"no_aplica": True}
                    continue
                ref = registros.get(("referencia", "ref", tarea))
                var = registros.get(("constantes", cond, tarea))
                if ref is None or var is None:
                    celdas[tarea] = {"pendiente": True}
                    continue
                tiene_datos = True
                comp = comparar_emparejado(var["valores"], ref["valores"], metrica=met)
                celdas[tarea] = comp
                if comp["se_hunde"]:
                    se_hunden.append(f"{cond} en {ETIQUETA_TAREA[tarea]} ({_fmt_diff(comp['diff'], comp['ic95_diff'], met)})")
                if comp["identica"]:
                    identicas.append(f"{cond} en {ETIQUETA_TAREA[tarea]}")
            if tiene_datos:
                tabla3.append(
                    {
                        "constante": nombre,
                        "etiqueta": str(spec.get("etiqueta", nombre)),
                        "sentido": sentido,
                        "valores_const": spec[sentido],
                        "celdas": celdas,
                    }
                )

    return {
        "tabla1": tabla1,
        "tabla2": tabla2,
        "tabla3": tabla3,
        "se_hunden": se_hunden,
        "identicas": identicas,
    }


def renderizar_tablas_md(resumen: Dict[str, Any]) -> Tuple[str, str, str]:
    """Devuelve las tres tablas en formato Markdown."""
    # Tabla 1: Referencia vs Nombres cambiados
    l1 = [
        "| Tarea | Referencia | Nombres cambiados | Dif. emparejada [IC 95 %] | Linajes ≤ 25 % (ref / nom) |",
        "| --- | ---: | ---: | ---: | :---: |",
    ]
    for f in resumen["tabla1"]:
        m = f["metrica"]
        bajos = "—" if m == "pasos" else f"{f['ref_bajos']} / {f['nom_bajos']}"
        marca = " (idéntica)" if f["identica"] else ""
        l1.append(
            f"| {f['etiqueta']} | {_fmt_num(f['ref_media'], m)} | {_fmt_num(f['nom_media'], m)} "
            f"| {_fmt_diff(f['diff'], f['ic95_diff'], m)}{marca} | {bajos} |"
        )

    # Tabla 2: De un mundo a otro
    l2 = [
        (
            "| A → B | Clases comunes | Vidas 1–20: B tras A vs cero (dif. [IC 95 %]) "
            "| Vidas 41–60: B tras A vs cero (dif. [IC 95 %]) | Linajes ≤ 25 % (41–60, tras A / cero) |"
        ),
        "| --- | --- | ---: | ---: | :---: |",
    ]
    for f in resumen["tabla2"]:
        com = ", ".join(f["clases_comunes"]) if f["clases_comunes"] else "«sin clases comunes»"
        c1, c2 = f["w1"], f["w2"]
        s1 = f"{c1['media']:.1f} vs {c1['media_ref']:.1f} ({_fmt_diff(c1['diff'], c1['ic95_diff'], 'exito')})"
        s2 = f"{c2['media']:.1f} vs {c2['media_ref']:.1f} ({_fmt_diff(c2['diff'], c2['ic95_diff'], 'exito')})"
        bajos_ref = f["bajos_ref_w2"]
        bajos_tr = c2["linajes_25_o_menos"]
        l2.append(f"| {f['par']} | {com} | {s1} | {s2} | {bajos_tr} / {bajos_ref} |")

    # Tabla 3: Constantes, una a una
    cabecera = ["Constante (valor)"] + [ETIQUETA_TAREA[t] for t in TAREAS_NOMBRES]
    l3 = [
        "| " + " | ".join(cabecera) + " |",
        "| --- | " + " | ".join(["---:"] * len(TAREAS_NOMBRES)) + " |",
    ]
    for f in resumen["tabla3"]:
        vals_str = ", ".join(f"{v:g}" for v in f["valores_const"].values())
        fila = [f"`{f['constante']}` {f['sentido']} ({vals_str})"]
        for tarea, _, _, met in TAREAS_PRUEBA:
            c = f["celdas"][tarea]
            if c.get("no_aplica"):
                fila.append("no aplica")
            elif c.get("pendiente"):
                fila.append("—")
            else:
                txt = _fmt_diff(c["diff"], c["ic95_diff"], met)
                if c["se_hunde"]:
                    txt = f"**se hunde** {txt}"
                elif c["identica"]:
                    txt = f"idéntica ({txt})"
                fila.append(txt)
        l3.append("| " + " | ".join(fila) + " |")

    return "\n".join(l1), "\n".join(l2), "\n".join(l3)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Pruebas de generalidad del núcleo v2 (encargo 71).")
    raiz = Path(__file__).resolve().parent.parent
    parser.add_argument(
        "--salida",
        type=Path,
        default=raiz.parent / "tmp" / "generalidad_71" / "resultados.jsonl",
        help="Ruta del fichero JSONL de resultados (reanudable).",
    )
    parser.add_argument(
        "--legados",
        type=Path,
        default=raiz.parent / "tmp" / "generalidad_71" / "legados",
        help="Carpeta temporal para los legados de la vida 60 (prueba 2).",
    )
    parser.add_argument("--procesos", type=int, default=3, help="Procesos en paralelo (1..3).")
    parser.add_argument("--linajes", type=int, default=N_LINAJES_DEFECTO, help="Número de linajes (10).")
    parser.add_argument("--vidas", type=int, default=None, help="Sobrescribe el número de vidas (solo pruebas).")
    parser.add_argument(
        "--solo",
        choices=("referencia", "nombres", "transferencia", "constantes", "resumen"),
        default=None,
        help="Ejecuta solo un bloque o imprime el resumen desde el JSONL.",
    )
    parser.add_argument("--max-constantes", type=int, default=None, help="Limita el número de constantes desde arriba.")
    parser.add_argument(
        "--quitar-lavagap-fourrooms",
        action="store_true",
        help="Omite el par LavaGapS7 -> FourRooms si falta tiempo.",
    )
    args = parser.parse_args(argv)

    if args.solo == "resumen":
        regs = cargar_jsonl(args.salida)
        resumen = generar_resumen_tablas(regs)
        t1, t2, t3 = renderizar_tablas_md(resumen)
        print("## Tabla 1: Nombres cambiados\n" + t1 + "\n")
        print("## Tabla 2: De un mundo a otro\n" + t2 + "\n")
        print("## Tabla 3: Constantes\n" + t3 + "\n")
        print("Se hunden:", resumen["se_hunden"])
        print("Idénticas:", resumen["identicas"])
        return 0

    ejecutar_todo(
        ruta_jsonl=args.salida,
        dir_legados=args.legados,
        procesos=args.procesos,
        n_linajes=args.linajes,
        vidas_override=args.vidas,
        solo=args.solo,
        max_constantes=args.max_constantes,
        quitar_lavagap_fourrooms=args.quitar_lavagap_fourrooms,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
