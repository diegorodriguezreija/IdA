"""Adaptador de la pradera al contrato ``Mundo`` de IdA (fase 2).

Especificación congelada: ``docs/propuestas/pradera.md`` (19/12/2026).
Con manual estricto por defecto (decisión del autor, 19/12/2026), sin Componentes de nicho y sin tocar la base (D20).
Usa el cuerpo de cuadrícula existente (``Cuadricula(locomocion="directa")``) con
integración de trayectoria (``Odometria``).
"""

from __future__ import annotations

import copy
import json
import os
from typing import Any, Dict, List, Optional, Set, Tuple

from ida.cuerpos.cuadricula import Cuadricula
from ida.cuerpos.cuadricula.odometria import Odometria
from ida.mundos.opciones import opcion
from ida.mundos.pradera.entorno import (
    ACCIONES,
    ARBUSTO_CON_BAYAS,
    ARBUSTO_SIN_BAYAS,
    ARIDA,
    DIRECCIONES,
    LLANURA,
    LOBO,
    LOBOS_DEFECTO,
    LONGITUD_DEFECTO,
    MAX_NECESIDAD,
    ORILLA,
    RADIO_DIA,
    REPOSICION_DEFECTO,
    RIO,
    VADO,
    EntornoPradera,
    Pos,
    _manhattan,
)
from ida.mundos.pradera.perfil import PERFIL_PRADERA
from ida.nucleo.mundo import Efecto, Entidad, Mundo, Observacion, Registro
from ida.nucleo.vocabulario import Verbo

LETRA = {
    RIO: "~",
    VADO: "=",
    ORILLA: ",",
    LLANURA: ".",
    ARIDA: ":",
    ARBUSTO_CON_BAYAS: "*",
    ARBUSTO_SIN_BAYAS: "o",
    LOBO: "L",
}


def _t(es: str, en: str) -> Dict[str, str]:
    return {"es": es, "en": en}


OPCIONES = [
    opcion(
        "lobos",
        "entero",
        LOBOS_DEFECTO,
        _t("Lobos", "Wolves"),
        _t("Número de lobos en el mapa (entre 1 y 5; 3 de partida).", "Number of wolves on the map (1 to 5; 3 default)."),
        min=1,
        max=5,
    ),
    opcion(
        "reposicion",
        "entero",
        REPOSICION_DEFECTO,
        _t("Reposición de bayas", "Berry regrowth"),
        _t("Pasos para recuperar 1 baya en un arbusto (60 de partida).", "Steps to regrow 1 berry on a bush (60 default)."),
        min=1,
        max=1000,
    ),
    opcion(
        "longitud",
        "entero",
        LONGITUD_DEFECTO,
        _t("Longitud de la vida", "Episode length"),
        _t("Máximo de pasos por vida (3000 = 10 días).", "Maximum steps per life (3000 = 10 days)."),
        min=100,
        max=1000000,
    ),
    opcion(
        "manual",
        "booleano",
        True,
        _t("Manual", "Manual"),
        _t("Carga al nacer los tres hechos estrictos de la pradera (río, arbusto con bayas y lobo).",
           "Loads at birth the three strict facts of the meadow (river, berry bush, and wolf)."),
    ),
    opcion(
        "hogar",
        "booleano",
        True,
        _t("Nacimiento en el hogar (pradera 2)", "Home birth (meadow 2)"),
        _t("Encendida (defecto): nace en la orilla junto al agua y una mancha natal de 5 arbustos sin reposición. Apagada: pradera 1.",
           "On (default): born on the riverbank near water and a 5-bush non-regrowing home patch. Off: meadow 1."),
    ),
]


def cargar_manual() -> Dict[str, Any]:
    """Manual estricto de la pradera (tres proposiciones citadas de ``docs/propuestas/pradera.md``)."""
    carpeta = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(carpeta, "pradera_manual.json"), encoding="utf-8") as f:
        datos = dict(json.load(f))
    return {
        "nombre": datos["nombre"],
        "fuentes": datos.get("fuentes", {}),
        "hechos": list(datos["hechos"]),
        "inventario": [],
    }


class MundoPradera(Mundo):
    nombre = "pradera"
    perfil = PERFIL_PRADERA

    def __init__(
        self,
        lobos: Any = LOBOS_DEFECTO,
        reposicion: Any = REPOSICION_DEFECTO,
        longitud: Any = LONGITUD_DEFECTO,
        manual: Any = True,
        hogar: Any = True,
        **_: Any,
    ) -> None:
        self.n_lobos = int(lobos)
        self.reposicion = int(reposicion)
        self.longitud = int(longitud)
        self.usar_manual = manual is True or str(manual).lower() in ("1", "si", "sí", "true", "estricto")
        self.usar_hogar = hogar is True or str(hogar).lower() in ("1", "si", "sí", "true")
        self._manual: Dict[str, Any] = cargar_manual() if self.usar_manual else {}
        self.env = EntornoPradera(
            n_lobos=self.n_lobos,
            reposicion=self.reposicion,
            longitud=self.longitud,
            hogar=self.usar_hogar,
        )
        self.t = 0
        self.odometria = Odometria()
        self.correcciones: List[Pos] = []
        self._avance: Optional[bool] = None
        self._nacimiento: Pos = (0, 0)

    @classmethod
    def opciones(cls) -> List[Dict[str, Any]]:
        return copy.deepcopy(OPCIONES)

    def manual(self) -> Dict[str, Any]:
        """El manual estricto de la pradera si ``manual=True`` (defecto), o ``{}`` si ``manual=False``."""
        return copy.deepcopy(self._manual)

    # --- ciclo de vida -------------------------------------------------------
    def reiniciar(self, semilla: Optional[int], longitud: Optional[int] = None) -> None:
        if longitud is not None:
            self.env.longitud = int(longitud)
        else:
            self.env.longitud = self.longitud
        self.env.reiniciar(semilla)
        self.t = 0
        self.odometria.nacer()
        self.correcciones = []
        self._avance = None
        self._nacimiento = self.env.pos

    def _marco(self, pos: Pos) -> Pos:
        px, py = self.env.pos
        return self.odometria.en_marco((pos[0] - px, pos[1] - py))

    def error_posicion(self) -> int:
        (x, y), (rx, ry), (nx, ny) = self.odometria.posicion, self.env.pos, self._nacimiento
        return abs(x - (rx - nx)) + abs(y - (ry - ny))

    def _vitales(self) -> Dict[str, float]:
        escala = 100.0 / MAX_NECESIDAD
        return {
            "vitalidad": self.env.salud * escala,
            "alimentacion": min(self.env.comida, self.env.agua) * escala,
            "energia": self.env.energia * escala,
            "descanso": self.env.energia * escala,
            "comida": self.env.comida * escala,
            "agua": self.env.agua * escala,
        }

    # --- percepción ----------------------------------------------------------
    def _vista_terreno(self) -> Dict[Pos, str]:
        px, py = self.env.pos
        r = self.env.radio_vista()
        lado = self.env.lado
        vista: Dict[Pos, str] = {}
        for x in range(max(0, px - r), min(lado, px + r + 1)):
            for y in range(max(0, py - r), min(lado, py + r + 1)):
                vista[(x, y)] = self.env.terreno[x][y]
        return vista

    def _delante(self) -> Optional[Dict[str, str]]:
        delante = self.env.casilla_delante()
        if delante is None:
            return None
        lobo = self.env._lobos_por_pos.get(delante)
        if lobo is not None:
            return {"id": lobo.id, "clase": LOBO}
        arb = self.env.arbustos.get(delante)
        if arb is not None:
            return {"id": arb.id, "clase": arb.clase(self.env.paso, self.env.reposicion)}
        t = self.env.terreno[delante[0]][delante[1]]
        fx, fy = self._marco(delante)
        return {"id": f"{t}_{fx}_{fy}", "clase": t}

    def _cosa_delante(self) -> Optional[Dict[str, Any]]:
        """Lo de delante en bruto para el juicio del efecto (``MotorCuadricula.juicio``)."""
        delante = self.env.casilla_delante()
        if delante is None:
            return None
        lobo = self.env._lobos_por_pos.get(delante)
        if lobo is not None:
            return {"clase": LOBO, "id": lobo.id}
        arb = self.env.arbustos.get(delante)
        if arb is not None:
            return {"clase": arb.clase(self.env.paso, self.env.reposicion), "id": arb.id}
        t = self.env.terreno[delante[0]][delante[1]]
        return {"clase": t}

    def observar(self) -> Observacion:
        luz = 1.0 if self.env.es_dia() else 0.0
        pos = self.odometria.posicion
        if self.env.dormido:
            return Observacion(
                ubicacion=f"celda_{pos[0]}_{pos[1]}",
                entidades=[],
                vitales=self._vitales(),
                dormido=True,
                inventario={},
                cuerpo={
                    "orientacion": self.env.orientacion,
                    "delante": None,
                    "casillas": {},
                    "avance": self._avance,
                },
                ambiente={"luz": luz},
            )

        real = self.env.pos
        vistas = self._vista_terreno()
        correccion = self.odometria.percibir({(x - real[0], y - real[1]): c for (x, y), c in vistas.items()})
        if correccion is not None:
            self.correcciones.append(correccion)
        pos = self.odometria.posicion

        cosas: List[Tuple[str, str, Pos, bool]] = []
        for cpos, terr in vistas.items():
            if cpos == real:
                continue
            if terr == RIO:
                fx, fy = self._marco(cpos)
                cosas.append((f"{RIO}_{fx}_{fy}", RIO, cpos, False))
            arb = self.env.arbustos.get(cpos)
            if arb is not None:
                cosas.append((arb.id, arb.clase(self.env.paso, self.env.reposicion), cpos, False))
            lobo = self.env._lobos_por_pos.get(cpos)
            if lobo is not None:
                cosas.append((lobo.id, LOBO, cpos, True))

        cosas.sort(key=lambda c: (_manhattan(real, c[2]), c[2], c[0]))
        alcance = float(2 * RADIO_DIA + 1)
        entidades: List[Entidad] = []
        for cid, clase, cpos, es_agente in cosas:
            d = _manhattan(real, cpos)
            rasgos = {
                "proximidad": 1.0 if d <= 1 else max(0.0, 1.0 - d / alcance),
                "agente": 1.0 if es_agente else 0.0,
            }
            entidades.append(Entidad(cid, clase, rasgos, {"pos": self._marco(cpos)}))

        for dx, dy in DIRECCIONES:
            c = (real[0] + dx, real[1] + dy)
            if not self.env.es_transitable(c):
                continue
            f = (pos[0] + dx, pos[1] + dy)
            entidades.append(Entidad(f"celda_{f[0]}_{f[1]}", "suelo", {"lugar": 1.0, "proximidad": 1.0}, {"pos": f}))

        casillas = {self._marco(q): c for q, c in vistas.items()}
        return Observacion(
            ubicacion=f"celda_{pos[0]}_{pos[1]}",
            entidades=entidades,
            vitales=self._vitales(),
            dormido=False,
            inventario={},
            cuerpo={
                "orientacion": self.env.orientacion,
                "delante": self._delante(),
                "casillas": casillas,
                "avance": self._avance,
            },
            ambiente={"luz": luz},
        )

    # --- registro (D3) y cuerpo (D10) ----------------------------------------
    def registro(self) -> Registro:
        """Cuerpo de cuadrícula estándar, sin Componentes ni estrategias de nicho."""
        return Registro(
            cuerpo=Cuadricula(),
            opcionales=["Apetencia", "Amenaza"],
        )

    # --- acción --------------------------------------------------------------
    def verbos(self) -> Set[Verbo]:
        return {Verbo.MOVER, Verbo.COMER, Verbo.DORMIR, Verbo.ESPERAR}

    def primitivas(self) -> List[str]:
        return list(ACCIONES)

    def ejecutar_primitivas(self, primitivas: List[str]) -> Efecto:
        antes = {
            "salud": self.env.salud,
            "comida": self.env.comida,
            "agua": self.env.agua,
            "energia": self.env.energia,
        }
        self._avance = None
        ejecutadas = 0
        delante_antes: Optional[Dict[str, Any]] = None
        for primitiva in primitivas:
            if self.env.terminado:
                break
            delante_antes = self._cosa_delante()
            res = self.env.step(primitiva)
            ejecutadas += 1
            self.t = self.env.paso
            if primitiva.startswith("move_"):
                self._avance = bool(res["avance"])
                if self._avance:
                    self.odometria.avanzar(self.env.orientacion)

        ef = self._efecto(antes)
        ef.medidas = {
            "inventario_antes": {},
            "inventario_despues": {},
            "objetos": [],
            "ejecutadas": ejecutadas,
            "delante_antes": delante_antes,
            "delante_despues": self._cosa_delante(),
        }
        return ef

    def _efecto(self, antes: Dict[str, int]) -> Efecto:
        escala = 100.0 / MAX_NECESIDAD
        delta: Dict[str, float] = {
            "vitalidad": (self.env.salud - antes["salud"]) * escala,
            "alimentacion": (min(self.env.comida, self.env.agua) - min(antes["comida"], antes["agua"])) * escala,
            "energia": (self.env.energia - antes["energia"]) * escala,
            "comida": (self.env.comida - antes["comida"]) * escala,
            "agua": (self.env.agua - antes["agua"]) * escala,
        }
        if self.env.comida > antes["comida"] or self.env.agua > antes["agua"]:
            delta["alimentacion"] = max(
                delta["alimentacion"],
                max(self.env.comida - antes["comida"], self.env.agua - antes["agua"]) * escala,
            )
        delta = {k: round(v, 2) for k, v in delta.items() if v}
        return Efecto(True, delta, causa=None, obtenido=None, muerte=self.env.salud <= 0)

    def terminado(self) -> bool:
        return self.env.terminado

    # --- diagnóstico y resultados (solo para medir) --------------------------
    def diagnostico(self) -> Dict[str, Any]:
        """Registro crudo de la vida para las medidas de la fase 2. Ningún paquete de ``ida`` lo lee."""
        reg = copy.deepcopy(self.env.registro)
        reg["error_posicion"] = self.error_posicion()
        reg["n_lobos"] = self.n_lobos
        reg["reposicion"] = self.reposicion
        return reg

    def puntuacion(self) -> Dict[str, Any]:
        return {
            "pasos": self.env.paso,
            "bayas_comidas": int(self.env.registro.get("bayas_comidas", 0)),
            "causa_muerte": self.env.causa_muerte,
        }

    def vista(self) -> str:
        px, py = self.env.pos
        r = self.env.radio_vista()
        lado = self.env.lado
        filas: List[str] = []
        for y in range(py - r, py + r + 1):
            fila: List[str] = []
            for x in range(px - r, px + r + 1):
                if (x, y) == (px, py):
                    fila.append("Z" if self.env.dormido else "@")
                elif not (0 <= x < lado and 0 <= y < lado):
                    fila.append(" ")
                elif (x, y) in self.env._lobos_por_pos:
                    fila.append(LETRA[LOBO])
                elif (x, y) in self.env.arbustos:
                    c = self.env.arbustos[(x, y)].clase(self.env.paso, self.env.reposicion)
                    fila.append(LETRA[c])
                else:
                    fila.append(LETRA.get(self.env.terreno[x][y], "?"))
            filas.append("".join(fila))
        fase = "dia" if self.env.es_dia() else "noche"
        return (
            "\n".join(filas)
            + f"\npaso {self.env.paso} ({fase}) · salud {self.env.salud} comida {self.env.comida} "
            f"agua {self.env.agua} energia {self.env.energia}"
        )
