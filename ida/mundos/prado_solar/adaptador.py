"""Adaptador del prado solar al contrato ``Mundo`` de IdA (encargo 98).

Traduce la batería (0-100), las casillas visibles con su clase (``sol``, ``sombra``, ``roca``, ``arbol``) y la luz en la
propia casilla (única pista de la hora) al contrato estándar de ``Mundo`` sobre ``Cuadricula(locomocion="directa")``.
No altera el núcleo ni introduce atajos para esquivar sus huecos:
- Cargarse en este mundo ocurre por permanecer en una casilla ``sol``, no por ejecutar ``Verbo.COMER`` (``do``) sobre
  una casilla vecina. Lo dice el manual (``"modo": "estando"``, D28) y lo usa ``Alimentarse`` con ``Perfil.saciarse_estando``.
- ``Verbo.DORMIR`` (``sleep``) es una suspensión voluntaria paso a paso para ahorrar batería, sin presión de sueño.
"""

from __future__ import annotations

import copy
import json
import os
from typing import Any, Dict, List, Optional, Set, Tuple

from ida.cuerpos.cuadricula import Cuadricula
from ida.cuerpos.cuadricula.odometria import Odometria
from ida.mundos.opciones import VERDADEROS, opcion
from ida.mundos.prado_solar.entorno import (
    ACCIONES,
    ARBOL,
    DIRECCIONES,
    LONGITUD_DEFECTO,
    RADIO_DIA,
    ROCA,
    SOL,
    SOMBRA,
    EntornoPradoSolar,
    Pos,
)
from ida.mundos.prado_solar.perfil import PERFIL_PRADO_SOLAR
from ida.nucleo.mundo import Efecto, Entidad, Mundo, Observacion, Registro
from ida.nucleo.vocabulario import Verbo

LETRA = {
    SOL: ".",
    SOMBRA: ",",
    ROCA: "#",
    ARBOL: "T",
}


def _t(es: str, en: str) -> Dict[str, str]:
    return {"es": es, "en": en}


def _como_bool(valor: Any) -> bool:
    if isinstance(valor, bool):
        return valor
    return str(valor).strip().lower() in VERDADEROS


OPCIONES_PRADO_SOLAR = [
    opcion(
        "longitud",
        "entero",
        LONGITUD_DEFECTO,
        _t("Longitud de la vida", "Episode length"),
        _t("Máximo de pasos por vida (6000 = 20 días de 300 pasos).", "Maximum steps per life (6000 = 20 days of 300 steps)."),
        min=100,
        max=1000000,
    ),
    opcion(
        "manual",
        "booleano",
        True,
        _t("Manual", "Manual"),
        _t(
            "Carga al nacer el hecho mínimo del prado solar: el sol carga la batería.",
            "Loads at birth the minimal fact of the solar meadow: sunlight charges the battery.",
        ),
    ),
]


def cargar_manual() -> Dict[str, Any]:
    """Manual mínimo del prado solar: una sola proposición citada (el sol carga la batería)."""
    carpeta = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(carpeta, "prado_solar_manual.json"), encoding="utf-8") as f:
        datos = dict(json.load(f))
    return {
        "nombre": datos["nombre"],
        "fuentes": datos.get("fuentes", {}),
        "hechos": list(datos["hechos"]),
        "inventario": [],
    }


def _manhattan(a: Pos, b: Pos) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


class MundoPradoSolar(Mundo):
    nombre = "prado_solar"
    perfil = PERFIL_PRADO_SOLAR

    def __init__(
        self,
        longitud: Any = LONGITUD_DEFECTO,
        manual: Any = True,
        **_: Any,
    ) -> None:
        self.longitud = int(longitud)
        self.usar_manual = _como_bool(manual) or str(manual).strip().lower() == "estricto"
        self._manual: Dict[str, Any] = cargar_manual() if self.usar_manual else {}
        self.env = EntornoPradoSolar(longitud=self.longitud)
        self.t = 0
        self.odometria = Odometria()
        self.correcciones: List[Pos] = []
        self._avance: Optional[bool] = None
        self._nacimiento: Pos = (0, 0)

    @classmethod
    def opciones(cls) -> List[Dict[str, Any]]:
        return copy.deepcopy(OPCIONES_PRADO_SOLAR)

    def manual(self) -> Dict[str, Any]:
        return copy.deepcopy(self._manual)

    # --- ciclo de vida -------------------------------------------------------
    def reiniciar(self, semilla: Optional[int], longitud: Optional[int] = None) -> None:
        self.env.longitud = int(longitud) if longitud is not None else self.longitud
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
        bat = round(self.env.bateria, 2)
        vivo = 100.0 if self.env.bateria > 0.0 else 0.0
        return {
            "bateria": bat,
            "vitalidad": vivo,
            "alimentacion": bat,
            "energia": 100.0,   # la batería es lo que se ingiere (alimentacion), no el cansancio
            "descanso": 100.0,
        }

    # --- percepción ----------------------------------------------------------
    def _vista_casillas(self) -> Dict[Pos, str]:
        px, py = self.env.pos
        r = self.env.radio_vista()
        lado = self.env.lado
        vista: Dict[Pos, str] = {}
        for x in range(max(0, px - r), min(lado, px + r + 1)):
            for y in range(max(0, py - r), min(lado, py + r + 1)):
                vista[(x, y)] = self.env.clase_casilla(x, y)
        return vista

    def _delante(self) -> Optional[Dict[str, str]]:
        delante = self.env.casilla_delante()
        if delante is None:
            return None
        clase = self.env.clase_casilla(delante[0], delante[1])
        fx, fy = self._marco(delante)
        return {"id": f"{clase}_{fx}_{fy}", "clase": clase}

    def _cosa_delante(self) -> Optional[Dict[str, Any]]:
        delante = self.env.casilla_delante()
        if delante is None:
            return None
        return {"clase": self.env.clase_casilla(delante[0], delante[1])}

    def observar(self) -> Observacion:
        real = self.env.pos
        luz_propia = self.env.luz_en_casilla(real)
        vistas = self._vista_casillas()
        # Odometría sobre las estructuras estáticas vistas (roca/árbol frente a suelo abierto) para no confundir el giro
        # de las sombras con una deriva espacial del cuerpo, entregando en cuerpo["casillas"] las 4 clases reales.
        correccion = self.odometria.percibir(
            {
                (x - real[0], y - real[1]): (c if c in (ROCA, ARBOL) else "suelo")
                for (x, y), c in vistas.items()
            }
        )
        if correccion is not None:
            self.correcciones.append(correccion)
        pos = self.odometria.posicion

        cosas: List[Tuple[str, str, Pos]] = []
        for cpos, clase in vistas.items():
            if cpos == real:
                continue
            fx, fy = self._marco(cpos)
            cosas.append((f"{clase}_{fx}_{fy}", clase, cpos))

        cosas.sort(key=lambda c: (_manhattan(real, c[2]), c[2], c[0]))
        alcance = float(2 * RADIO_DIA + 1)
        entidades: List[Entidad] = []
        for cid, clase, cpos in cosas:
            d = _manhattan(real, cpos)
            rasgos = {
                "proximidad": 1.0 if d <= 1 else max(0.0, 1.0 - d / alcance),
                "agente": 0.0,
            }
            entidades.append(Entidad(cid, clase, rasgos, {"pos": self._marco(cpos)}))

        # Casillas vecinas transitables como lugares del cuerpo Cuadricula
        for dx, dy in DIRECCIONES:
            c = (real[0] + dx, real[1] + dy)
            if not self.env.es_transitable(c):
                continue
            f = (pos[0] + dx, pos[1] + dy)
            entidades.append(
                Entidad(
                    f"celda_{f[0]}_{f[1]}",
                    vistas.get(c, SOMBRA),
                    {"lugar": 1.0, "proximidad": 1.0},
                    {"pos": f},
                )
            )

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
                "clase_propia": vistas.get(real, SOMBRA),
                "suspendido": self.env.suspendido,
                "avance": self._avance,
            },
            ambiente={"luz": luz_propia},
        )

    # --- registro y acción ---------------------------------------------------
    def registro(self) -> Registro:
        return Registro(
            cuerpo=Cuadricula(),
            opcionales=["Apetencia"],
        )

    def verbos(self) -> Set[Verbo]:
        return {Verbo.MOVER, Verbo.COMER, Verbo.DORMIR, Verbo.ESPERAR}

    def primitivas(self) -> List[str]:
        return list(ACCIONES)

    def ejecutar_primitivas(self, primitivas: List[str]) -> Efecto:
        bat_antes = self.env.bateria
        vivo_antes = 100.0 if bat_antes > 0.0 else 0.0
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

        bat_despues = self.env.bateria
        vivo_despues = 100.0 if bat_despues > 0.0 else 0.0
        d_bat = round(bat_despues - bat_antes, 2)
        d_vivo = round(vivo_despues - vivo_antes, 2)
        delta: Dict[str, float] = {}
        if d_bat:
            delta["bateria"] = d_bat
            delta["alimentacion"] = d_bat
        if d_vivo:
            delta["vitalidad"] = d_vivo

        ef = Efecto(True, delta, causa=None, obtenido=None, muerte=self.env.bateria <= 0.0)
        ef.medidas = {
            "inventario_antes": {},
            "inventario_despues": {},
            "objetos": [],
            "ejecutadas": ejecutadas,
            "delante_antes": delante_antes,
            "delante_despues": self._cosa_delante(),
        }
        return ef

    def terminado(self) -> bool:
        return self.env.terminado

    def diagnostico(self) -> Dict[str, Any]:
        reg = copy.deepcopy(self.env.registro)
        reg["bateria_final"] = round(self.env.bateria, 2)
        reg["error_posicion"] = self.error_posicion()
        return reg

    def puntuacion(self) -> Dict[str, Any]:
        return {
            "pasos": self.env.paso,
            "carga_solar": round(float(self.env.registro.get("carga_solar_total", 0.0)), 1),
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
                    fila.append("Z" if self.env.suspendido else "@")
                elif not (0 <= x < lado and 0 <= y < lado):
                    fila.append(" ")
                else:
                    fila.append(LETRA.get(self.env.clase_casilla(x, y), "?"))
            filas.append("".join(fila))
        luz = self.env.luz_en_casilla(self.env.pos)
        return "\n".join(filas) + f"\npaso {self.env.paso} · luz {luz:.2f} · bateria {self.env.bateria:.1f}"
