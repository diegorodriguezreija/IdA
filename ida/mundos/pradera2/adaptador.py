"""Adaptador de la pradera 2 al contrato ``Mundo`` de IdA (encargos 92 y 94).

Soporta ``cuerpo="simple"`` (por defecto, trazas idénticas a ``origin/main``) y ``cuerpo="cascada"`` (energía y descanso
separados de 0 a 9, microsueños en calma y necesidad ``cansancio`` leyendo ``descanso``).
"""

from __future__ import annotations

import copy
from typing import Any, Dict, List, Optional, Tuple

from ida.cuerpos.cuadricula.odometria import Odometria
from ida.mundos.opciones import VERDADEROS, opcion
from ida.mundos.pradera.adaptador import LETRA, MundoPradera, _t, cargar_manual
from ida.mundos.pradera2.entorno import (
    CUERPOS_PRADERA2,
    CUERPO_DEFECTO,
    DANO_MORDISCO,
    DANO_MORDISCO_DORMIDA,
    DIRECCIONES,
    LOBO,
    LOBOS_DEFECTO,
    LONGITUD_DEFECTO,
    MAX_NECESIDAD,
    RADIO_DIA,
    REPOSICION_DEFECTO,
    RIO,
    ROCA,
    EntornoPradera2,
    Pos,
    _manhattan,
)
from ida.mundos.pradera2.perfil import PERFIL_PRADERA2, PERFIL_PRADERA2_CASCADA
from ida.nucleo.mundo import Efecto, Entidad, Observacion

LETRA_PRADERA2 = {**LETRA, ROCA: "#"}


def _como_bool(valor: Any) -> bool:
    if isinstance(valor, bool):
        return valor
    return str(valor).strip().lower() in VERDADEROS

OPCIONES_PRADERA2 = [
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
        _t(
            f"Pasos para recuperar 1 baya en un arbusto ({REPOSICION_DEFECTO} por defecto).",
            f"Steps to regrow 1 berry on a bush ({REPOSICION_DEFECTO} default).",
        ),
        min=1,
        max=2000,
    ),
    opcion(
        "longitud",
        "entero",
        LONGITUD_DEFECTO,
        _t("Longitud de la vida", "Episode length"),
        _t("Máximo de pasos por vida (6000 = 20 días).", "Maximum steps per life (6000 = 20 days)."),
        min=100,
        max=1000000,
    ),
    opcion(
        "manual",
        "booleano",
        True,
        _t("Manual", "Manual"),
        _t(
            "Carga al nacer los tres hechos estrictos de la pradera (río, arbusto con bayas y lobo).",
            "Loads at birth the three strict facts of the meadow (river, berry bush, and wolf).",
        ),
    ),
    opcion(
        "cuerpo",
        "opcion",
        CUERPO_DEFECTO,
        _t("Cuerpo", "Body"),
        _t(
            "Simple: presión de sueño y reserva unificadas en energía. Cascada: descanso y energía separados con microsueños en calma.",
            "Simple: sleep pressure and reserve unified in energy. Cascade: separate rest and energy with calm-only microsleeps.",
        ),
        valores=list(CUERPOS_PRADERA2),
        etiquetas_valores={
            "simple": _t("Simple (energía única)", "Simple (unified energy)"),
            "cascada": _t("En cascada (descanso y energía separados)", "Cascade (separate rest and energy)"),
        },
    ),
    opcion(
        "relieve",
        "booleano",
        False,
        _t("Relieve", "Relief"),
        _t(
            "Altura suave con subida desde el agua, colinas y hondonadas secas; encarece subir y abarata bajar.",
            "Smooth elevation rising from water with hills and dry basins; increases uphill cost and lowers downhill cost.",
        ),
    ),
    opcion(
        "rocas",
        "booleano",
        False,
        _t("Rocas", "Rocks"),
        _t(
            "Grupos de rocas intransitables (3-5 % de llanura y zona árida), sin tapar la vista ni aislar zonas.",
            "Impassable rock clusters (3-5% of plain and arid tiles), without blocking sight or isolating areas.",
        ),
    ),
    opcion(
        "dano_mordisco",
        "entero",
        DANO_MORDISCO,
        _t("Daño del mordisco", "Bite damage"),
        _t(
            "Salud (de 9) que quita un mordisco despierta (3 por defecto).",
            "Health (out of 9) lost to a bite while awake (3 default).",
        ),
        min=0,
        max=MAX_NECESIDAD,
    ),
    opcion(
        "dano_mordisco_dormida",
        "entero",
        DANO_MORDISCO_DORMIDA,
        _t("Daño del mordisco dormida", "Bite damage while asleep"),
        _t(
            "Salud (de 9) que quita un mordisco dormida (6 por defecto).",
            "Health (out of 9) lost to a bite while asleep (6 default).",
        ),
        min=0,
        max=MAX_NECESIDAD,
    ),
]


class MundoPradera2(MundoPradera):
    nombre = "pradera2"
    perfil = PERFIL_PRADERA2

    def __init__(
        self,
        lobos: Any = LOBOS_DEFECTO,
        reposicion: Any = REPOSICION_DEFECTO,
        longitud: Any = LONGITUD_DEFECTO,
        manual: Any = True,
        cuerpo: Any = CUERPO_DEFECTO,
        relieve: Any = False,
        rocas: Any = False,
        dano_mordisco: Any = DANO_MORDISCO,
        dano_mordisco_dormida: Any = DANO_MORDISCO_DORMIDA,
        **_: Any,
    ) -> None:
        cuerpo_str = str(cuerpo).strip()
        if cuerpo_str not in CUERPOS_PRADERA2:
            raise ValueError(f"cuerpo debe ser uno de {CUERPOS_PRADERA2}, recibido {cuerpo!r}")
        self.cuerpo = cuerpo_str
        self.relieve = _como_bool(relieve)
        self.rocas = _como_bool(rocas)
        self.perfil = PERFIL_PRADERA2_CASCADA if self.cuerpo == "cascada" else PERFIL_PRADERA2
        self.n_lobos = int(lobos)
        self.reposicion = int(reposicion)
        self.longitud = int(longitud)
        self.usar_manual = manual is True or str(manual).lower() in ("1", "si", "sí", "true", "estricto")
        self._manual: Dict[str, Any] = cargar_manual() if self.usar_manual else {}
        self.env: EntornoPradera2 = EntornoPradera2(
            n_lobos=self.n_lobos,
            reposicion=self.reposicion,
            longitud=self.longitud,
            cuerpo=self.cuerpo,
            relieve=self.relieve,
            rocas=self.rocas,
            dano_mordisco=int(dano_mordisco),
            dano_mordisco_dormida=int(dano_mordisco_dormida),
        )
        self.t = 0
        self.odometria = Odometria()
        self.correcciones = []
        self._avance = None
        self._nacimiento = (0, 0)

    @classmethod
    def opciones(cls) -> List[Dict[str, Any]]:
        return copy.deepcopy(OPCIONES_PRADERA2)

    def _vitales(self) -> Dict[str, float]:
        if self.cuerpo != "cascada":
            return super()._vitales()
        escala = 100.0 / MAX_NECESIDAD
        return {
            "vitalidad": self.env.salud * escala,
            "alimentacion": min(self.env.comida, self.env.agua) * escala,
            "energia": self.env.energia * escala,
            "descanso": self.env.descanso * escala,
            "comida": self.env.comida * escala,
            "agua": self.env.agua * escala,
        }

    def ejecutar_primitivas(self, primitivas: List[str]) -> Efecto:
        if self.cuerpo != "cascada":
            return super().ejecutar_primitivas(primitivas)
        antes = {
            "salud": self.env.salud,
            "comida": self.env.comida,
            "agua": self.env.agua,
            "energia": self.env.energia,
            "descanso": self.env.descanso,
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
        if self.cuerpo != "cascada":
            return super()._efecto(antes)
        escala = 100.0 / MAX_NECESIDAD
        delta: Dict[str, float] = {
            "vitalidad": (self.env.salud - antes["salud"]) * escala,
            "alimentacion": (min(self.env.comida, self.env.agua) - min(antes["comida"], antes["agua"])) * escala,
            "energia": (self.env.energia - antes["energia"]) * escala,
            "descanso": (self.env.descanso - antes["descanso"]) * escala,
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

    def observar(self) -> Observacion:
        if not self.relieve and not self.rocas:
            return super().observar()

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
        h_propia = self.env.altura_en(real) if self.relieve else 0.0

        cosas: List[Tuple[str, str, Pos, bool]] = []
        for cpos, terr in vistas.items():
            if cpos == real:
                continue
            if terr == RIO:
                fx, fy = self._marco(cpos)
                cosas.append((f"{RIO}_{fx}_{fy}", RIO, cpos, False))
            elif self.rocas and terr == ROCA:
                fx, fy = self._marco(cpos)
                cosas.append((f"{ROCA}_{fx}_{fy}", ROCA, cpos, False))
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
            datos_ent: Dict[str, Any] = {"pos": self._marco(cpos)}
            if self.relieve:
                datos_ent["desnivel"] = round(self.env.altura_en(cpos) - h_propia, 4)
            entidades.append(Entidad(cid, clase, rasgos, datos_ent))

        for dx, dy in DIRECCIONES:
            c = (real[0] + dx, real[1] + dy)
            if not self.env.es_transitable(c):
                continue
            f = (pos[0] + dx, pos[1] + dy)
            datos_lugar: Dict[str, Any] = {"pos": f}
            if self.relieve:
                datos_lugar["desnivel"] = round(self.env.altura_en(c) - h_propia, 4)
            entidades.append(Entidad(f"celda_{f[0]}_{f[1]}", "suelo", {"lugar": 1.0, "proximidad": 1.0}, datos_lugar))

        casillas = {self._marco(q): c for q, c in vistas.items()}
        cuerpo_obs: Dict[str, Any] = {
            "orientacion": self.env.orientacion,
            "delante": self._delante(),
            "casillas": casillas,
            "avance": self._avance,
        }
        if self.relieve:
            cuerpo_obs["desniveles"] = {
                self._marco(q): round(self.env.altura_en(q) - h_propia, 4)
                for q in vistas
            }
        return Observacion(
            ubicacion=f"celda_{pos[0]}_{pos[1]}",
            entidades=entidades,
            vitales=self._vitales(),
            dormido=False,
            inventario={},
            cuerpo=cuerpo_obs,
            ambiente={"luz": luz},
        )

    def diagnostico_riesgo(self) -> Dict[str, Any]:
        """Encargo 104: el daño fijado, los mordiscos despierta y dormida y los pasos con cada necesidad por debajo de un
        tercio. Solo para medir, como ``diagnostico`` (que no cambia); ningún paquete de ``ida`` lo lee."""
        return {
            "dano_mordisco": self.env.dano_mordisco,
            "dano_mordisco_dormida": self.env.dano_mordisco_dormida,
            **copy.deepcopy(self.env.registro_riesgo),
        }

    def puntuacion(self) -> Dict[str, Any]:
        base = super().puntuacion()
        base["necesidades_a_cero"] = list(self.env.necesidades_a_cero)
        return base

    def vista(self) -> str:
        if not self.rocas:
            texto = super().vista()
        else:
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
                        fila.append(LETRA_PRADERA2[LOBO])
                    elif (x, y) in self.env.arbustos:
                        c = self.env.arbustos[(x, y)].clase(self.env.paso, self.env.reposicion)
                        fila.append(LETRA_PRADERA2[c])
                    else:
                        fila.append(LETRA_PRADERA2.get(self.env.terreno[x][y], "?"))
                filas.append("".join(fila))
            fase = "dia" if self.env.es_dia() else "noche"
            texto = (
                "\n".join(filas)
                + f"\npaso {self.env.paso} ({fase}) · salud {self.env.salud} comida {self.env.comida} "
                f"agua {self.env.agua} energia {self.env.energia}"
            )
        if self.cuerpo == "cascada":
            return texto + f" descanso {self.env.descanso}"
        return texto
