"""Entorno de la pradera 2 (solo llano): cuerpo ``simple`` (encargo 92) y cuerpo en ``cascada`` (encargo 94)."""

from __future__ import annotations

import collections
import math
import random
from typing import Any, Dict, List, Optional, Set, Tuple

from ida.mundos.pradera.entorno import (
    ACCIONES,
    ARBUSTO_CON_BAYAS,
    ARBUSTO_SIN_BAYAS,
    ARIDA,
    DANO_MORDISCO,
    DIRECCIONES,
    DURACION_DIA,
    ESPERA_MORDISCO,
    LADO_MAPA,
    LLANURA,
    LOBO,
    LOBOS_DEFECTO,
    MAX_BAYAS,
    MAX_NECESIDAD,
    MOVIMIENTOS,
    ORILLA,
    PASOS_LUZ,
    RADIO_DIA,
    RADIO_LOBO_DIA,
    RADIO_LOBO_NOCHE,
    RADIO_NOCHE,
    RIO,
    TERRENOS_TRANSITABLES,
    VADO,
    Arbusto,
    EntornoPradera,
    Lobo,
    Pos,
    _chebyshev,
    _manhattan,
)

__all__ = [
    "ACCIONES",
    "ARBUSTO_CON_BAYAS",
    "ARBUSTO_SIN_BAYAS",
    "ARIDA",
    "CASCADA_AGUA_DORMIDA",
    "CASCADA_AGUA_MOV",
    "CASCADA_AGUA_REPOSO",
    "CASCADA_COMIDA_DORMIDA",
    "CASCADA_COMIDA_MOV",
    "CASCADA_COMIDA_REPOSO",
    "CASCADA_DESCANSO_DORMIDA",
    "CASCADA_DESCANSO_MOV",
    "CASCADA_DESCANSO_REPOSO",
    "CASCADA_ENERGIA_BAJA_DESCANSO",
    "CASCADA_ENERGIA_BAJA_HAMBRE",
    "CASCADA_ENERGIA_BAJA_SED",
    "CASCADA_ENERGIA_SUBE_DESPIERTA",
    "CASCADA_ENERGIA_SUBE_DORMIDA",
    "CUERPOS_PRADERA2",
    "CUERPO_DEFECTO",
    "DANO_MORDISCO",
    "DANO_MORDISCO_DORMIDA",
    "DIRECCIONES",
    "DURACION_DIA",
    "DURACION_MICROSUENO",
    "ESPERA_MORDISCO",
    "EntornoPradera2",
    "LADO_MAPA",
    "LLANURA",
    "LOBO",
    "LOBOS_DEFECTO",
    "LONGITUD_DEFECTO",
    "MAX_BAYAS",
    "MAX_NECESIDAD",
    "MOVIMIENTOS",
    "ORILLA",
    "PASOS_AGUA_DORMIDA",
    "PASOS_AGUA_MOV",
    "PASOS_AGUA_REPOSO",
    "PASOS_CALMA_TRAS_PELIGRO",
    "PASOS_CURA_DESPIERTA",
    "PASOS_CURA_DORMIDA",
    "PASOS_DANO_DESPIERTA",
    "PASOS_DANO_DORMIDA",
    "PASOS_ENERGIA_DORMIDA",
    "PASOS_ENERGIA_MOV",
    "PASOS_ENERGIA_REPOSO",
    "PASOS_GRACIA_MICROSUENO",
    "PASOS_HAMBRE_DORMIDA",
    "PASOS_HAMBRE_MOV",
    "PASOS_HAMBRE_REPOSO",
    "PASOS_LUZ",
    "PASOS_RAMPA_MICROSUENO",
    "PROB_MICROSUENO_MAX",
    "PROB_MICROSUENO_MIN",
    "Pos",
    "RADIO_DIA",
    "RADIO_LOBO_DIA",
    "RADIO_LOBO_NOCHE",
    "RADIO_NOCHE",
    "RELIEVE_ALTURA_COLINA",
    "RELIEVE_COEF_SUBIDA",
    "RELIEVE_FACTOR_MAX",
    "RELIEVE_FACTOR_MIN",
    "RELIEVE_GRADIENTE_AGUA",
    "REPOSICION_DEFECTO",
    "RIO",
    "ROCA",
    "ROCAS_FRAC_MAX",
    "ROCAS_FRAC_MIN",
    "TERRENOS_TRANSITABLES",
    "VADO",
    "Arbusto",
    "Lobo",
    "_chebyshev",
    "_manhattan",
]

CUERPOS_PRADERA2: Tuple[str, ...] = ("simple", "cascada")
CUERPO_DEFECTO = "simple"

# Horizonte y reposición de partida
LONGITUD_DEFECTO = 6000
REPOSICION_DEFECTO = 60

# --- Tasas del cuerpo "simple" (encargo 92, congeladas) ----------------------
PASOS_AGUA_REPOSO = 120
PASOS_AGUA_MOV = 60
PASOS_AGUA_DORMIDA = 240

PASOS_HAMBRE_REPOSO = 220
PASOS_HAMBRE_MOV = 110
PASOS_HAMBRE_DORMIDA = 240

PASOS_ENERGIA_REPOSO = 25
PASOS_ENERGIA_MOV = 20
PASOS_ENERGIA_DORMIDA = 11

DANO_MORDISCO_DORMIDA = DANO_MORDISCO * 2
PASOS_DANO_DESPIERTA = 16
PASOS_DANO_DORMIDA = 31

PASOS_CURA_DESPIERTA = 26
PASOS_CURA_DORMIDA = 13

# --- Tasas del cuerpo en "cascada" (encargo 94, segunda parte) ---------------
CASCADA_AGUA_REPOSO = 120
CASCADA_AGUA_MOV = 60
CASCADA_AGUA_DORMIDA = 240

CASCADA_COMIDA_REPOSO = 195
CASCADA_COMIDA_MOV = 98
CASCADA_COMIDA_DORMIDA = 215

CASCADA_DESCANSO_REPOSO = 25
CASCADA_DESCANSO_MOV = 20
CASCADA_DESCANSO_DORMIDA = 11

CASCADA_ENERGIA_BAJA_SED = 13
CASCADA_ENERGIA_BAJA_HAMBRE = 30
CASCADA_ENERGIA_BAJA_DESCANSO = 425

CASCADA_ENERGIA_SUBE_DESPIERTA = 26
CASCADA_ENERGIA_SUBE_DORMIDA = 13

# Microsueños en calma (punto 4 del encargo 94)
PASOS_GRACIA_MICROSUENO = 150
DURACION_MICROSUENO = 3
PASOS_RAMPA_MICROSUENO = 3 * DURACION_DIA   # 900 pasos (3 días)
PROB_MICROSUENO_MIN = 1.0 / 100.0
PROB_MICROSUENO_MAX = 1.0 / 20.0
PASOS_CALMA_TRAS_PELIGRO = 20

# --- Relieve y rocas (encargo 97, apagados por defecto) ----------------------
ROCA = "roca"
ROCAS_FRAC_MIN = 0.03
ROCAS_FRAC_MAX = 0.05

RELIEVE_GRADIENTE_AGUA = 0.06
RELIEVE_ALTURA_COLINA = 0.55
RELIEVE_COEF_SUBIDA = 6.0
RELIEVE_FACTOR_MAX = 3.0
RELIEVE_FACTOR_MIN = 0.5


class EntornoPradera2(EntornoPradera):
    """Pradera 2 (llano): reutiliza paisaje, recursos y lobos de ``EntornoPradera`` con cuerpo ``simple`` o ``cascada``."""

    def __init__(
        self,
        n_lobos: int = LOBOS_DEFECTO,
        reposicion: int = REPOSICION_DEFECTO,
        longitud: int = LONGITUD_DEFECTO,
        *,
        cuerpo: str = CUERPO_DEFECTO,
        tasas_agua: Optional[Tuple[int, int, int]] = None,
        tasas_hambre: Optional[Tuple[int, int, int]] = None,
        tasas_energia_carencia: Tuple[int, int, int] = (
            CASCADA_ENERGIA_BAJA_SED,
            CASCADA_ENERGIA_BAJA_HAMBRE,
            CASCADA_ENERGIA_BAJA_DESCANSO,
        ),
        tasas_energia_sube: Tuple[int, int] = (
            CASCADA_ENERGIA_SUBE_DESPIERTA,
            CASCADA_ENERGIA_SUBE_DORMIDA,
        ),
        microsuenos: bool = True,
        relieve: bool = False,
        rocas: bool = False,
        coef_subida: float = RELIEVE_COEF_SUBIDA,
        altura_colina: float = RELIEVE_ALTURA_COLINA,
        n_hondonadas: Optional[int] = None,
        dano_mordisco: int = DANO_MORDISCO,
        dano_mordisco_dormida: int = DANO_MORDISCO_DORMIDA,
    ) -> None:
        if cuerpo not in CUERPOS_PRADERA2:
            raise ValueError(f"cuerpo debe ser uno de {CUERPOS_PRADERA2}, recibido {cuerpo!r}")
        if not (0 <= int(n_lobos) <= 5):
            raise ValueError(f"n_lobos debe estar entre 0 y 5, recibido {n_lobos}")
        if float(coef_subida) < 0.0:
            raise ValueError(f"coef_subida debe ser >= 0, recibido {coef_subida}")
        if float(altura_colina) < 0.0:
            raise ValueError(f"altura_colina debe ser >= 0, recibido {altura_colina}")
        if n_hondonadas is not None and int(n_hondonadas) < 0:
            raise ValueError(f"n_hondonadas debe ser >= 0 o None, recibido {n_hondonadas}")

        for nombre_dano, dano in (("dano_mordisco", dano_mordisco), ("dano_mordisco_dormida", dano_mordisco_dormida)):
            if not (0 <= int(dano) <= MAX_NECESIDAD):
                raise ValueError(f"{nombre_dano} debe estar entre 0 y {MAX_NECESIDAD}, recibido {dano}")

        self.dano_mordisco = int(dano_mordisco)
        self.dano_mordisco_dormida = int(dano_mordisco_dormida)
        # Encargo 104: aparte de ``registro``, cuyas claves fijan las huellas de trazas de ``tests/test_pradera2.py``
        self.registro_riesgo: Dict[str, Any] = {}
        self.cuerpo = cuerpo
        self.microsuenos = bool(microsuenos)
        self.relieve = bool(relieve)
        self.rocas = bool(rocas)
        self.coef_subida = float(coef_subida)
        self.altura_colina = float(altura_colina)
        self.n_hondonadas_cfg: Optional[int] = None if n_hondonadas is None else int(n_hondonadas)

        if tasas_agua is None:
            tasas_agua = (
                (CASCADA_AGUA_REPOSO, CASCADA_AGUA_MOV, CASCADA_AGUA_DORMIDA)
                if cuerpo == "cascada"
                else (PASOS_AGUA_REPOSO, PASOS_AGUA_MOV, PASOS_AGUA_DORMIDA)
            )
        if tasas_hambre is None:
            tasas_hambre = (
                (CASCADA_COMIDA_REPOSO, CASCADA_COMIDA_MOV, CASCADA_COMIDA_DORMIDA)
                if cuerpo == "cascada"
                else (PASOS_HAMBRE_REPOSO, PASOS_HAMBRE_MOV, PASOS_HAMBRE_DORMIDA)
            )

        if len(tasas_agua) != 3 or any(int(x) <= 0 for x in tasas_agua):
            raise ValueError(f"tasas_agua debe tener 3 enteros positivos (reposo, mov, dormida), recibido {tasas_agua}")
        if len(tasas_hambre) != 3 or any(int(x) <= 0 for x in tasas_hambre):
            raise ValueError(f"tasas_hambre debe tener 3 enteros positivos (reposo, mov, dormida), recibido {tasas_hambre}")
        if len(tasas_energia_carencia) != 3 or any(int(x) <= 0 for x in tasas_energia_carencia):
            raise ValueError(
                f"tasas_energia_carencia debe tener 3 enteros positivos (sed, hambre, descanso), recibido {tasas_energia_carencia}"
            )
        if len(tasas_energia_sube) != 2 or any(int(x) <= 0 for x in tasas_energia_sube):
            raise ValueError(
                f"tasas_energia_sube debe tener 2 enteros positivos (despierta, dormida), recibido {tasas_energia_sube}"
            )

        self.pasos_agua_reposo, self.pasos_agua_mov, self.pasos_agua_dormida = (int(x) for x in tasas_agua)
        self.pasos_hambre_reposo, self.pasos_hambre_mov, self.pasos_hambre_dormida = (int(x) for x in tasas_hambre)

        self.pasos_energia_reposo = PASOS_ENERGIA_REPOSO
        self.pasos_energia_mov = PASOS_ENERGIA_MOV
        self.pasos_energia_dormida = PASOS_ENERGIA_DORMIDA

        self.pasos_descanso_reposo = CASCADA_DESCANSO_REPOSO
        self.pasos_descanso_mov = CASCADA_DESCANSO_MOV
        self.pasos_descanso_dormida = CASCADA_DESCANSO_DORMIDA

        (
            self.pasos_energia_baja_sed,
            self.pasos_energia_baja_hambre,
            self.pasos_energia_baja_descanso,
        ) = (int(x) for x in tasas_energia_carencia)
        self.pasos_energia_sube_despierta, self.pasos_energia_sube_dormida = (int(x) for x in tasas_energia_sube)

        self.pasos_dano_despierta = PASOS_DANO_DESPIERTA
        self.pasos_dano_dormida = PASOS_DANO_DORMIDA
        self.pasos_cura_despierta = PASOS_CURA_DESPIERTA
        self.pasos_cura_dormida = PASOS_CURA_DORMIDA

        # Denominadores enteros exactos (mínimo común múltiplo)
        self._u_sed = math.lcm(self.pasos_agua_reposo, self.pasos_agua_mov, self.pasos_agua_dormida)
        self._u_hambre = math.lcm(self.pasos_hambre_reposo, self.pasos_hambre_mov, self.pasos_hambre_dormida)
        self._u_energia_baja = math.lcm(self.pasos_energia_reposo, self.pasos_energia_mov)
        self._u_descanso_baja = math.lcm(self.pasos_descanso_reposo, self.pasos_descanso_mov)
        self._u_energia_cascada_baja = math.lcm(
            self.pasos_energia_baja_sed,
            self.pasos_energia_baja_hambre,
            self.pasos_energia_baja_descanso,
        )
        self._u_energia_cascada_sube = math.lcm(self.pasos_energia_sube_despierta, self.pasos_energia_sube_dormida)
        self._u_dano = math.lcm(self.pasos_dano_despierta, self.pasos_dano_dormida)
        self._u_cura = math.lcm(self.pasos_cura_despierta, self.pasos_cura_dormida)

        self.descanso: int = MAX_NECESIDAD
        self._acc_descanso_baja = 0
        self._acc_descanso_sube = 0
        self._acc_energia_cascada_baja = 0
        self._acc_energia_cascada_sube = 0
        self._dreno_carencia: Dict[str, int] = {"sed": 0, "hambre": 0, "agotamiento": 0}
        self._pasos_descanso_cero = 0
        self._en_microsueno = False
        self._microsueno_restante = 0
        self._ultimo_paso_peligro: Optional[int] = None

        self.necesidades_a_cero: List[str] = []
        self._paso_cero: Dict[str, Optional[int]] = {"hambre": None, "sed": None, "agotamiento": None}
        self._acc_hambre_rel: float = 0.0
        self._acc_sed_rel: float = 0.0
        self._pendiente_paso: float = 0.0
        self.altura: List[List[float]] = []
        self.hondonadas_secas: List[Pos] = []
        self.rocas_pos: Set[Pos] = set()
        self._total_llanura_arida_base: int = 0
        super().__init__(n_lobos=max(1, int(n_lobos)), reposicion=reposicion, longitud=longitud)
        self.n_lobos = int(n_lobos)

    def reiniciar(self, semilla: Optional[int]) -> None:
        super().reiniciar(semilla)
        self.descanso = MAX_NECESIDAD
        self._acc_descanso_baja = 0
        self._acc_descanso_sube = 0
        self._acc_energia_cascada_baja = 0
        self._acc_energia_cascada_sube = 0
        self._dreno_carencia = {"sed": 0, "hambre": 0, "agotamiento": 0}
        self._pasos_descanso_cero = 0
        self._en_microsueno = False
        self._microsueno_restante = 0
        self._ultimo_paso_peligro = None
        self._acc_hambre_rel = 0.0
        self._acc_sed_rel = 0.0
        self._pendiente_paso = 0.0

        self.necesidades_a_cero = []
        self._paso_cero = {"hambre": None, "sed": None, "agotamiento": None}
        self.registro["necesidades_a_cero"] = []
        if self.cuerpo == "cascada":
            self.registro["microsuenos_iniciados"] = 0
            self.registro["pasos_microsueno"] = 0
        self.registro_riesgo = {
            "mordiscos_despierta": 0,
            "mordiscos_dormida": 0,
            "pasos_bajo_tercio": dict.fromkeys(self._niveles_necesidades(), 0),
        }

        self.altura = []
        self.hondonadas_secas = []
        self.rocas_pos = set()
        self._total_llanura_arida_base = sum(
            1
            for x in range(self.lado)
            for y in range(self.lado)
            if self.terreno[x][y] in (LLANURA, ARIDA)
        )
        sem_base = 0 if semilla is None else int(semilla)
        if self.relieve:
            rng_relieve = random.Random((sem_base * 0x9E3779B97F4A7C15 + 0x517CC1B727220A95) & ((1 << 64) - 1))
            self._generar_relieve(rng_relieve)
        if self.rocas:
            rng_rocas = random.Random((sem_base * 0xBF58476D1CE4E5B9 + 0x94D049BB133111EB) & ((1 << 64) - 1))
            self._generar_rocas(rng_rocas)

    # --- generación de relieve y rocas (generadores independientes) ----------
    def altura_en(self, pos: Pos) -> float:
        if not self.relieve or not self.altura:
            return 0.0
        return self.altura[pos[0]][pos[1]]

    def factor_coste_pendiente(self, pendiente: float) -> float:
        """Multiplicador del gasto de agua y comida al moverse con pendiente ``i`` (Minetti y otros, 2002)."""
        crudo = 1.0 + self.coef_subida * float(pendiente)
        return min(RELIEVE_FACTOR_MAX, max(RELIEVE_FACTOR_MIN, crudo))

    def _generar_relieve(self, rng_rel: random.Random) -> None:
        lado = self.lado
        # 1) Colinas suaves lejos de la lámina de agua
        candidatas_colina = [
            (x, y)
            for x in range(4, lado - 4)
            for y in range(4, lado - 4)
            if self.dist_agua[x][y] >= 8
        ]
        n_colinas = rng_rel.randint(3, 5)
        colinas: List[Tuple[float, float, float, float]] = []
        for _ in range(n_colinas):
            if not candidatas_colina:
                break
            cx, cy = rng_rel.choice(candidatas_colina)
            amp = self.altura_colina * rng_rel.uniform(0.75, 1.20)
            sigma = rng_rel.uniform(10.0, 15.0)
            colinas.append((float(cx), float(cy), amp, 2.0 * sigma * sigma))

        # 2) 2 o 3 hondonadas secas lejos del agua (cuencas cerradas sin río)
        n_hond = rng_rel.randint(2, 3) if self.n_hondonadas_cfg is None else self.n_hondonadas_cfg
        candidatas_hond = [
            (x, y)
            for x in range(6, lado - 6)
            for y in range(6, lado - 6)
            if self.dist_agua[x][y] >= 15
        ]
        if len(candidatas_hond) < max(1, n_hond):
            candidatas_hond = [
                (x, y)
                for x in range(5, lado - 5)
                for y in range(5, lado - 5)
                if self.dist_agua[x][y] >= 11
            ]
        rng_rel.shuffle(candidatas_hond)
        centros_hond: List[Pos] = []
        for sep_min in (22, 16, 11):
            for p in candidatas_hond:
                if len(centros_hond) >= n_hond:
                    break
                if p not in centros_hond and all(_manhattan(p, c) >= sep_min for c in centros_hond):
                    centros_hond.append(p)
            if len(centros_hond) >= n_hond:
                break
        self.hondonadas_secas = list(centros_hond)
        hondonadas_param: List[Tuple[float, float, float, float]] = []
        for hx, hy in centros_hond:
            prof = rng_rel.uniform(0.76, 0.85)
            sigma_h = rng_rel.uniform(8.0, 10.5)
            hondonadas_param.append((float(hx), float(hy), prof, 2.0 * sigma_h * sigma_h))

        # 3) Campo base: río y vados exactamente a 0.0 (lo más bajo); fuera del agua, siempre > 0.0
        campo = [[0.0 for _ in range(lado)] for _ in range(lado)]
        for x in range(lado):
            for y in range(lado):
                if self.terreno[x][y] in (RIO, VADO):
                    campo[x][y] = 0.0
                    continue
                d = float(self.dist_agua[x][y])
                amort = min(1.0, (d / 6.0) ** 2)
                h = RELIEVE_GRADIENTE_AGUA * d
                for cx_f, cy_f, amp, dos_s2 in colinas:
                    dx_c = x - cx_f
                    dy_c = y - cy_f
                    r2 = dx_c * dx_c + dy_c * dy_c
                    if r2 < 4.5 * dos_s2:
                        h += amort * amp * math.exp(-r2 / dos_s2)
                factor_h = 1.0
                for hx_f, hy_f, prof, dos_sh2 in hondonadas_param:
                    dx_h = x - hx_f
                    dy_h = y - hy_f
                    r2h = dx_h * dx_h + dy_h * dy_h
                    if r2h < 4.5 * dos_sh2:
                        factor_h *= 1.0 - amort * prof * math.exp(-r2h / dos_sh2)
                campo[x][y] = max(0.015, h * factor_h)

        # 4) Dos pasadas de suavizado local conservando RIO y VADO en 0.0 (mínimo global estricto)
        for _ in range(2):
            suav = [[0.0 for _ in range(lado)] for _ in range(lado)]
            for x in range(lado):
                for y in range(lado):
                    if self.terreno[x][y] in (RIO, VADO):
                        suav[x][y] = 0.0
                        continue
                    acc = 4.0 * campo[x][y]
                    peso = 4.0
                    for dx, dy in DIRECCIONES:
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < lado and 0 <= ny < lado:
                            acc += campo[nx][ny]
                            peso += 1.0
                    suav[x][y] = max(0.015, acc / peso)
            campo = suav

        self.altura = campo

    def _es_libre_estatico(self, x: int, y: int) -> bool:
        return (
            0 <= x < self.lado
            and 0 <= y < self.lado
            and self.terreno[x][y] in TERRENOS_TRANSITABLES
            and (x, y) not in self.arbustos
        )

    def _grupo_aisla_zona(self, grupo: Set[Pos]) -> bool:
        """True si convertir ``grupo`` en roca desconectaría entre sí a sus vecinas transitables estáticas."""
        frontera: List[Pos] = []
        vistos_f: Set[Pos] = set()
        for gx, gy in grupo:
            for dx, dy in DIRECCIONES:
                nx, ny = gx + dx, gy + dy
                np = (nx, ny)
                if np not in grupo and np not in vistos_f and self._es_libre_estatico(nx, ny):
                    vistos_f.add(np)
                    frontera.append(np)
        if not frontera:
            return True
        if len(frontera) == 1:
            return False

        pendientes = set(frontera[1:])
        visitados: Set[Pos] = {frontera[0]}
        cola: collections.deque[Pos] = collections.deque([frontera[0]])
        while cola and pendientes:
            cx, cy = cola.popleft()
            for dx, dy in DIRECCIONES:
                nx, ny = cx + dx, cy + dy
                np = (nx, ny)
                if np not in visitados and np not in grupo and self._es_libre_estatico(nx, ny):
                    visitados.add(np)
                    pendientes.discard(np)
                    cola.append(np)
        return bool(pendientes)

    def comprobar_conectividad_transitable(self) -> bool:
        """Comprueba por BFS completo que toda la red transitable accesible desde ``self.pos`` forma una sola pieza
        sin zonas transitables aisladas por las rocas."""
        if not self._es_libre_estatico(self.pos[0], self.pos[1]):
            return False
        # Componentes sin rocas (por si algún grupo original de arbustos ya encerraba 1 celda en el mapa base)
        terreno_sin_roca: Dict[Pos, str] = {}
        for rx, ry in self.rocas_pos:
            terreno_sin_roca[(rx, ry)] = self.terreno[rx][ry]
            self.terreno[rx][ry] = LLANURA
        try:
            comp_id: Dict[Pos, int] = {}
            reps: Dict[int, List[Pos]] = {}
            cid = 0
            for x in range(self.lado):
                for y in range(self.lado):
                    if self._es_libre_estatico(x, y) and (x, y) not in comp_id:
                        cid += 1
                        lista: List[Pos] = []
                        cola: collections.deque[Pos] = collections.deque([(x, y)])
                        comp_id[(x, y)] = cid
                        while cola:
                            px, py = cola.popleft()
                            lista.append((px, py))
                            for dx, dy in DIRECCIONES:
                                nx, ny = px + dx, py + dy
                                if self._es_libre_estatico(nx, ny) and (nx, ny) not in comp_id:
                                    comp_id[(nx, ny)] = cid
                                    cola.append((nx, ny))
                        reps[cid] = lista
        finally:
            for (rx, ry), t_prev in terreno_sin_roca.items():
                self.terreno[rx][ry] = t_prev

        # Verificar que en cada componente original todas las celdas que no son roca siguen conectadas entre sí
        for _, celdas in reps.items():
            restantes = [p for p in celdas if p not in self.rocas_pos]
            if not restantes:
                return False
            vis: Set[Pos] = {restantes[0]}
            cola2: collections.deque[Pos] = collections.deque([restantes[0]])
            while cola2:
                px, py = cola2.popleft()
                for dx, dy in DIRECCIONES:
                    nx, ny = px + dx, py + dy
                    np = (nx, ny)
                    if np not in vis and self._es_libre_estatico(nx, ny):
                        vis.add(np)
                        cola2.append(np)
            if len(vis) != len(restantes):
                return False
        return True

    def _generar_rocas(self, rng_roc: random.Random) -> None:
        lado = self.lado
        ocupadas_inicio: Set[Pos] = set(self.arbustos.keys()) | {self.pos} | {lobo.pos for lobo in self.lobos}
        candidatas = [
            (x, y)
            for x in range(lado)
            for y in range(lado)
            if self.terreno[x][y] in (LLANURA, ARIDA) and (x, y) not in ocupadas_inicio
        ]
        total_la = self._total_llanura_arida_base
        if total_la <= 0 or not candidatas:
            return

        min_rocas = math.ceil(ROCAS_FRAC_MIN * total_la)
        max_rocas = math.floor(ROCAS_FRAC_MAX * total_la)
        objetivo = max(min_rocas, min(max_rocas, int(round(total_la * rng_roc.uniform(0.036, 0.044)))))

        intentos = 0
        max_intentos = 1200
        while len(self.rocas_pos) < objetivo and intentos < max_intentos:
            intentos += 1
            sem = rng_roc.choice(candidatas)
            if sem in self.rocas_pos or self.terreno[sem[0]][sem[1]] not in (LLANURA, ARIDA):
                continue
            faltan = max_rocas - len(self.rocas_pos)
            if faltan <= 0:
                break
            tam = min(faltan, rng_roc.randint(4, 9))
            grupo: List[Pos] = [sem]
            en_grupo: Set[Pos] = {sem}
            while len(grupo) < tam:
                frontera_g: List[Pos] = []
                for gx, gy in grupo:
                    for dx, dy in DIRECCIONES:
                        nx, ny = gx + dx, gy + dy
                        np = (nx, ny)
                        if (
                            0 <= nx < lado
                            and 0 <= ny < lado
                            and np not in en_grupo
                            and np not in self.rocas_pos
                            and np not in ocupadas_inicio
                            and self.terreno[nx][ny] in (LLANURA, ARIDA)
                        ):
                            frontera_g.append(np)
                if not frontera_g:
                    break
                elegida = rng_roc.choice(frontera_g)
                grupo.append(elegida)
                en_grupo.add(elegida)

            if self._grupo_aisla_zona(en_grupo):
                continue

            for gx, gy in en_grupo:
                self.terreno[gx][gy] = ROCA
                self.rocas_pos.add((gx, gy))

        # Verificación global de conectividad por BFS completo
        if not self.comprobar_conectividad_transitable():
            # Respaldo defensivo celda a celda si hiciera falta (no debería ocurrir gracias a _grupo_aisla_zona)
            for p in list(self.rocas_pos):
                self.terreno[p[0]][p[1]] = ARIDA if self.dist_agua[p[0]][p[1]] > 25 else LLANURA
            self.rocas_pos.clear()
            for p in candidatas:
                if len(self.rocas_pos) >= objetivo:
                    break
                if not self._grupo_aisla_zona({p}):
                    self.terreno[p[0]][p[1]] = ROCA
                    self.rocas_pos.add(p)

    # --- fracciones exactas y consultas de microsueño ------------------------
    def fraccion_hambre(self) -> float:
        if self.relieve:
            return self._acc_hambre_rel / self._u_hambre
        return self._acc_hambre / self._u_hambre

    def fraccion_sed(self) -> float:
        if self.relieve:
            return self._acc_sed_rel / self._u_sed
        return self._acc_sed / self._u_sed

    def fraccion_energia_baja(self) -> float:
        if self.cuerpo == "cascada":
            return self._acc_energia_cascada_baja / self._u_energia_cascada_baja
        return self._acc_energia_baja / self._u_energia_baja

    def fraccion_descanso_baja(self) -> float:
        if self.cuerpo == "cascada":
            return self._acc_descanso_baja / self._u_descanso_baja
        return self.fraccion_energia_baja()

    @property
    def en_microsueno(self) -> bool:
        return self._en_microsueno and self.dormido

    def prob_microsueno(self) -> float:
        """Probabilidad por paso de microsueño en calma según los pasos acumulados con ``descanso == 0``."""
        if self.cuerpo != "cascada" or not self.microsuenos or self.descanso > 0:
            return 0.0
        if self._pasos_descanso_cero <= PASOS_GRACIA_MICROSUENO:
            return 0.0
        tramo = max(1, PASOS_RAMPA_MICROSUENO - (PASOS_GRACIA_MICROSUENO + 1))
        frac = min(1.0, max(0.0, (self._pasos_descanso_cero - (PASOS_GRACIA_MICROSUENO + 1)) / tramo))
        return PROB_MICROSUENO_MIN + frac * (PROB_MICROSUENO_MAX - PROB_MICROSUENO_MIN)

    def _hay_peligro_lobo(self) -> bool:
        """True si hay algún lobo dentro del radio de vista actual o si algún lobo está persiguiendo."""
        r_vis = self.radio_vista()
        return any(lobo.persiguiendo or _chebyshev(lobo.pos, self.pos) <= r_vis for lobo in self.lobos)

    def en_peligro_para_microsueno(self) -> bool:
        if self._hay_peligro_lobo():
            return True
        if self._ultimo_paso_peligro is not None and (self.paso - self._ultimo_paso_peligro) <= PASOS_CALMA_TRAS_PELIGRO:
            return True
        return False

    # --- registro de muerte (cambio 8) ---------------------------------------
    def _necesidades_actualmente_a_cero(self) -> List[str]:
        ceros: List[str] = []
        if self.comida == 0:
            ceros.append("hambre")
        if self.agua == 0:
            ceros.append("sed")
        nivel_sueno = self.descanso if self.cuerpo == "cascada" else self.energia
        if nivel_sueno == 0:
            ceros.append("agotamiento")
        return ceros

    def _registrar_muerte(self, causa_principal: str) -> None:
        self.terminado = True
        self.causa_muerte = causa_principal
        self.necesidades_a_cero = self._necesidades_actualmente_a_cero()
        self.registro["causa_muerte"] = self.causa_muerte
        self.registro["necesidades_a_cero"] = list(self.necesidades_a_cero)

    # --- registro del riesgo (encargo 104) -----------------------------------
    def _niveles_necesidades(self) -> Dict[str, int]:
        """Nivel (0 a 9) de cada necesidad; el descanso solo cuenta aparte en ``cascada`` (en ``simple`` es la energía)."""
        niveles = {"comida": self.comida, "agua": self.agua, "energia": self.energia}
        if self.cuerpo == "cascada":
            niveles["descanso"] = self.descanso
        return niveles

    def _actualizar_lobos(self) -> bool:
        """Los lobos de la pradera; cuenta además los mordiscos recibidos despierta y dormida. El primer mordisco la
        despierta, así que en un mismo paso solo el primero puede encontrarla dormida."""
        dormida = self.dormido
        antes = self.registro["mordiscos_recibidos"]
        mordido = super()._actualizar_lobos()
        nuevos = self.registro["mordiscos_recibidos"] - antes
        en_sueno = 1 if dormida and nuevos else 0
        self.registro_riesgo["mordiscos_dormida"] += en_sueno
        self.registro_riesgo["mordiscos_despierta"] += nuevos - en_sueno
        return mordido

    # --- paso del entorno ----------------------------------------------------
    def step(self, accion: str) -> Dict[str, Any]:
        if self.cuerpo == "cascada":
            return self._step_cascada(accion)
        return self._step_simple(accion)

    def _ejecutar_accion_cuerpo(self, accion: str, *, es_cascada: bool) -> Tuple[bool, bool, bool]:
        """Ejecuta movimiento, interacción o inicio voluntario de sueño cuando el organismo está despierto."""
        avance = False
        comio = False
        bebio = False
        self._pendiente_paso = 0.0
        if accion in MOVIMIENTOS:
            dx, dy = MOVIMIENTOS[accion]
            self.orientacion = (dx, dy)
            pos_antes = self.pos
            destino = (pos_antes[0] + dx, pos_antes[1] + dy)
            if self.es_transitable(destino):
                self.pos = destino
                avance = True
                if self.relieve and self.altura:
                    self._pendiente_paso = self.altura[destino[0]][destino[1]] - self.altura[pos_antes[0]][pos_antes[1]]
        elif accion == "do":
            delante = self.casilla_delante()
            if delante is not None:
                if delante in self.arbustos:
                    if self.comida < MAX_NECESIDAD:
                        arb = self.arbustos[delante]
                        if arb.comer(self.paso, self.reposicion):
                            comio = True
                            self.comida = min(MAX_NECESIDAD, self.comida + 1)
                            self._acc_hambre = 0
                            self._acc_hambre_rel = 0.0
                            self._paso_cero["hambre"] = None
                            self.registro["bayas_comidas"] += 1
                            if arb.id != self._ultimo_arbusto_comido:
                                fuera = arb.id not in self._visibles_al_partir
                                visto_antes = arb.id in self._vistos_antes_del_recorrido
                                if not fuera:
                                    tipo_llegada = "a_la_vista"
                                    self.registro["llegadas_a_la_vista"] += 1
                                elif visto_antes:
                                    tipo_llegada = "vuelta_a_lo_recordado"
                                    self.registro["vueltas_a_lo_recordado"] += 1
                                else:
                                    tipo_llegada = "descubrimiento"
                                    self.registro["descubrimientos"] += 1
                                self.registro["llegadas_arbusto_con_bayas"].append(
                                    {
                                        "paso": self.paso + 1,
                                        "arbusto_id": arb.id,
                                        "mancha_id": arb.mancha_id,
                                        "fuera_de_vista": fuera,
                                        "visto_antes": visto_antes,
                                        "tipo": tipo_llegada,
                                    }
                                )
                                self._ultimo_arbusto_comido = arb.id
                            if self._ultimo_bocado is not None:
                                paso_b, id_b, vacio_b = self._ultimo_bocado
                                if arb.id != id_b or vacio_b:
                                    self.registro["tiempos_siguiente_comida"].append((self.paso + 1) - paso_b)
                            self._ultimo_bocado = (self.paso + 1, arb.id, arb.bayas(self.paso, self.reposicion) == 0)
                            visibles_ahora = self._arbustos_visibles_ids()
                            self._arbustos_vistos_en_vida.update(visibles_ahora)
                            self._visibles_al_partir = set(visibles_ahora)
                            self._vistos_antes_del_recorrido = set(self._arbustos_vistos_en_vida)
                            self._paso_ultima_baya = self.paso + 1
                            self._baya_entradas_tras_baya = 0
                            self._baya_visible_previo = self._hay_baya_en_ventana()
                        else:
                            self.registro["interacciones_arbusto_vacio"] += 1
                            if arb.id not in self._visibles_al_partir and arb.id in self._vistos_antes_del_recorrido:
                                self.registro["interacciones_arbusto_vacio_recordado"] += 1
                            else:
                                self.registro["interacciones_arbusto_vacio_no_recordado"] += 1
                elif self.terreno[delante[0]][delante[1]] == RIO:
                    if self.agua < MAX_NECESIDAD:
                        bebio = True
                        self.agua = min(MAX_NECESIDAD, self.agua + 1)
                        self._acc_sed = 0
                        self._acc_sed_rel = 0.0
                        self._paso_cero["sed"] = None
                        self.registro["tragos_bebidos"] += 1
                        self._paso_ultimo_trago = self.paso + 1
                        self._agua_entradas_tras_trago = 0
                        self._agua_visible_previo = True
        elif accion == "sleep":
            if es_cascada:
                if self.descanso < MAX_NECESIDAD:
                    self.dormido = True
                    self._en_microsueno = False
                    self._microsueno_restante = 0
                    self._acc_descanso_baja = 0
                    self._acc_descanso_sube = 0
            else:
                if self.energia < MAX_NECESIDAD:
                    self.dormido = True
                    self._acc_energia_baja = 0
                    self._acc_energia_sube = 0
        return avance, comio, bebio

    def _cerrar_paso_registro(self, *, estaba_despierta: bool, comio: bool, bebio: bool) -> None:
        for nombre, nivel in self._niveles_necesidades().items():
            if 3 * nivel < MAX_NECESIDAD:
                self.registro_riesgo["pasos_bajo_tercio"][nombre] += 1
        if estaba_despierta:
            self.registro["suma_alimentacion_despierta"] += self.comida

        if not self.terminado and self.paso >= self.longitud:
            self.terminado = True

        if not bebio and self._paso_ultimo_trago is not None:
            agua_vis = self._hay_agua_en_ventana()
            if agua_vis and not self._agua_visible_previo:
                self._agua_entradas_tras_trago += 1
            self._agua_visible_previo = agua_vis
        if not comio and self._paso_ultima_baya is not None:
            baya_vis = self._hay_baya_en_ventana()
            if baya_vis and not self._baya_visible_previo:
                self._baya_entradas_tras_baya += 1
            self._baya_visible_previo = baya_vis

        self.registro["paso_ultimo_trago"] = self._paso_ultimo_trago
        self.registro["paso_ultima_baya"] = self._paso_ultima_baya
        if self.causa_muerte == "sed":
            self.registro["muerte_necesidad"] = {
                "necesidad": "sed",
                "pasos_desde_ultimo": (
                    (self.paso - self._paso_ultimo_trago) if self._paso_ultimo_trago is not None else "nunca"
                ),
                "volvio_a_entrar": (
                    (self._agua_entradas_tras_trago > 0) if self._paso_ultimo_trago is not None else False
                ),
                "entradas_ventana": self._agua_entradas_tras_trago if self._paso_ultimo_trago is not None else 0,
            }
        elif self.causa_muerte == "hambre":
            self.registro["muerte_necesidad"] = {
                "necesidad": "hambre",
                "pasos_desde_ultimo": (
                    (self.paso - self._paso_ultima_baya) if self._paso_ultima_baya is not None else "nunca"
                ),
                "volvio_a_entrar": (
                    (self._baya_entradas_tras_baya > 0) if self._paso_ultima_baya is not None else False
                ),
                "entradas_ventana": self._baya_entradas_tras_baya if self._paso_ultima_baya is not None else 0,
            }
        self.registro["causa_muerte"] = self.causa_muerte
        self.registro["necesidades_a_cero"] = list(self.necesidades_a_cero)

    # --- modo "simple" (idéntico a origin/main) ------------------------------
    def _step_simple(self, accion: str) -> Dict[str, Any]:
        if accion not in ACCIONES:
            raise ValueError(f"Acción desconocida: {accion!r}")
        if self.terminado:
            return {"avance": False, "mordido": False, "comio": False, "bebio": False}

        avance = False
        comio = False
        bebio = False
        estaba_despierta = not self.dormido

        if not self.dormido:
            avance, comio, bebio = self._ejecutar_accion_cuerpo(accion, es_cascada=False)

        self.paso += 1
        self.registro["pasos"] = self.paso
        if estaba_despierta:
            self.registro["pasos_despierta"] += 1
        else:
            self.registro["pasos_dormida"] += 1

        visibles_paso = self._arbustos_visibles_ids()
        self._arbustos_vistos_en_vida.update(visibles_paso)
        if self._ultimo_arbusto_comido is not None and self._ultimo_arbusto_comido not in visibles_paso:
            self._ultimo_arbusto_comido = None
            self._visibles_al_partir = set(visibles_paso)
            self._vistos_antes_del_recorrido = set(self._arbustos_vistos_en_vida)

        dormida_antes_lobos = self.dormido
        mordido = self._actualizar_lobos()
        if dormida_antes_lobos and not self.dormido:
            self._acc_energia_sube = 0
            self._acc_energia_baja = 0
        if self.terminado and self.causa_muerte == "lobo":
            self._registrar_muerte("lobo")

        if not self.terminado:
            self._actualizar_necesidades_v2(
                avance=avance,
                comio=comio,
                bebio=bebio,
                dormida_antes_lobos=dormida_antes_lobos,
                mordido=mordido,
            )
        self.descanso = self.energia

        self._cerrar_paso_registro(estaba_despierta=estaba_despierta, comio=comio, bebio=bebio)
        return {"avance": avance, "mordido": mordido, "comio": comio, "bebio": bebio}

    def _sincronizar_paso_cero_previo(self) -> None:
        for clave, val in (("hambre", self.comida), ("sed", self.agua), ("agotamiento", self.energia)):
            if val > 0:
                self._paso_cero[clave] = None
            elif self._paso_cero[clave] is None:
                self._paso_cero[clave] = self.paso - 1

    def _actualizar_paso_cero_posterior(self) -> None:
        for clave, val in (("hambre", self.comida), ("sed", self.agua), ("agotamiento", self.energia)):
            if val > 0:
                self._paso_cero[clave] = None
            elif self._paso_cero[clave] is None:
                self._paso_cero[clave] = self.paso

    def _actualizar_necesidades_v2(
        self,
        *,
        avance: bool,
        comio: bool,
        bebio: bool,
        dormida_antes_lobos: bool,
        mordido: bool,
    ) -> None:
        self._sincronizar_paso_cero_previo()
        dormida = self.dormido
        en_dano_antes = (self.comida == 0) or (self.agua == 0) or (self.energia == 0 and not dormida_antes_lobos)

        if not comio:
            if self.relieve:
                if dormida:
                    inc_h_f = float(self._u_hambre // self.pasos_hambre_dormida)
                elif avance:
                    factor_p = self.factor_coste_pendiente(self._pendiente_paso)
                    inc_h_f = max(
                        self._u_hambre / self.pasos_hambre_reposo,
                        (self._u_hambre / self.pasos_hambre_mov) * factor_p,
                    )
                else:
                    inc_h_f = float(self._u_hambre // self.pasos_hambre_reposo)
                self._acc_hambre_rel += inc_h_f
                llego_h = (self._acc_hambre_rel + 1e-9) >= self._u_hambre
            else:
                if dormida:
                    inc_h = self._u_hambre // self.pasos_hambre_dormida
                elif avance:
                    inc_h = self._u_hambre // self.pasos_hambre_mov
                else:
                    inc_h = self._u_hambre // self.pasos_hambre_reposo
                self._acc_hambre += inc_h
                llego_h = self._acc_hambre >= self._u_hambre
            if llego_h:
                if self.relieve:
                    self._acc_hambre_rel = max(0.0, self._acc_hambre_rel - self._u_hambre)
                else:
                    self._acc_hambre -= self._u_hambre
                self.registro["gasto_alimentacion"] += 1
                if dormida:
                    self.registro["gasto_alimentacion_dormida"] += 1
                else:
                    self.registro["gasto_alimentacion_despierta"] += 1
                if self.comida > 0:
                    self.comida -= 1
                if self.comida == 0:
                    self._acc_hambre = 0
                    self._acc_hambre_rel = 0.0

        if not bebio:
            if self.relieve:
                if dormida:
                    inc_s_f = float(self._u_sed // self.pasos_agua_dormida)
                elif avance:
                    factor_p = self.factor_coste_pendiente(self._pendiente_paso)
                    inc_s_f = max(
                        self._u_sed / self.pasos_agua_reposo,
                        (self._u_sed / self.pasos_agua_mov) * factor_p,
                    )
                else:
                    inc_s_f = float(self._u_sed // self.pasos_agua_reposo)
                self._acc_sed_rel += inc_s_f
                llego_s = (self._acc_sed_rel + 1e-9) >= self._u_sed
            else:
                if dormida:
                    inc_s = self._u_sed // self.pasos_agua_dormida
                elif avance:
                    inc_s = self._u_sed // self.pasos_agua_mov
                else:
                    inc_s = self._u_sed // self.pasos_agua_reposo
                self._acc_sed += inc_s
                llego_s = self._acc_sed >= self._u_sed
            if llego_s:
                if self.relieve:
                    self._acc_sed_rel = max(0.0, self._acc_sed_rel - self._u_sed)
                else:
                    self._acc_sed -= self._u_sed
                if self.agua > 0:
                    self.agua -= 1
                if self.agua == 0:
                    self._acc_sed = 0
                    self._acc_sed_rel = 0.0

        despertar_energia = False
        if dormida:
            self._acc_energia_sube += 1
            if self._acc_energia_sube >= self.pasos_energia_dormida:
                self._acc_energia_sube = 0
                if self.energia < MAX_NECESIDAD:
                    self.energia += 1
                if self.energia >= MAX_NECESIDAD:
                    despertar_energia = True
        else:
            inc_e = (
                (self._u_energia_baja // self.pasos_energia_mov)
                if avance
                else (self._u_energia_baja // self.pasos_energia_reposo)
            )
            self._acc_energia_baja += inc_e
            if self._acc_energia_baja >= self._u_energia_baja:
                self._acc_energia_baja -= self._u_energia_baja
                if self.energia > 0:
                    self.energia -= 1
                if self.energia == 0:
                    self._acc_energia_baja = 0

        self._actualizar_paso_cero_posterior()

        en_dano_despues = (self.comida == 0) or (self.agua == 0) or (self.energia == 0 and not dormida)
        perdio_salud_necesidad = False

        if en_dano_despues:
            self._acc_cura = 0
            if not en_dano_antes:
                self._acc_dano = 0
            else:
                inc_d = (
                    (self._u_dano // self.pasos_dano_dormida)
                    if dormida
                    else (self._u_dano // self.pasos_dano_despierta)
                )
                self._acc_dano += inc_d
                if self._acc_dano >= self._u_dano:
                    self._acc_dano = 0
                    self.salud = max(0, self.salud - 1)
                    perdio_salud_necesidad = True
                    if self.salud <= 0:
                        activas: List[Tuple[int, int, str]] = []
                        if self.comida == 0:
                            activas.append((self._paso_cero["hambre"] or 0, 0, "hambre"))
                        if self.agua == 0:
                            activas.append((self._paso_cero["sed"] or 0, 1, "sed"))
                        if self.energia == 0 and not dormida:
                            activas.append((self._paso_cero["agotamiento"] or 0, 2, "agotamiento"))
                        activas.sort()
                        causa_principal = activas[0][2] if activas else "agotamiento"
                        self._registrar_muerte(causa_principal)
        else:
            self._acc_dano = 0
            if mordido or self.salud >= MAX_NECESIDAD:
                self._acc_cura = 0
            else:
                inc_c = (
                    (self._u_cura // self.pasos_cura_dormida)
                    if dormida
                    else (self._u_cura // self.pasos_cura_despierta)
                )
                self._acc_cura += inc_c
                if self._acc_cura >= self._u_cura:
                    self._acc_cura = 0
                    self.salud = min(MAX_NECESIDAD, self.salud + 1)

        if self.dormido and (despertar_energia or perdio_salud_necesidad):
            self.dormido = False
            self._acc_energia_sube = 0
            self._acc_energia_baja = 0

    # --- modo "cascada" (encargo 94) -----------------------------------------
    def _step_cascada(self, accion: str) -> Dict[str, Any]:
        if accion not in ACCIONES:
            raise ValueError(f"Acción desconocida: {accion!r}")
        if self.terminado:
            return {"avance": False, "mordido": False, "comio": False, "bebio": False}

        avance = False
        comio = False
        bebio = False
        estaba_despierta = not self.dormido
        era_microsueno_inicio = self._en_microsueno and self.dormido

        if not self.dormido:
            avance, comio, bebio = self._ejecutar_accion_cuerpo(accion, es_cascada=True)

        self.paso += 1
        self.registro["pasos"] = self.paso
        if estaba_despierta:
            self.registro["pasos_despierta"] += 1
        else:
            self.registro["pasos_dormida"] += 1
        if era_microsueno_inicio:
            self.registro["pasos_microsueno"] += 1

        visibles_paso = self._arbustos_visibles_ids()
        self._arbustos_vistos_en_vida.update(visibles_paso)
        if self._ultimo_arbusto_comido is not None and self._ultimo_arbusto_comido not in visibles_paso:
            self._ultimo_arbusto_comido = None
            self._visibles_al_partir = set(visibles_paso)
            self._vistos_antes_del_recorrido = set(self._arbustos_vistos_en_vida)

        # Lobos y detección de peligro (vista, persecución o mordisco)
        peligro_previo = self._hay_peligro_lobo()
        dormida_antes_lobos = self.dormido
        mordido = self._actualizar_lobos()
        peligro_post = mordido or self._hay_peligro_lobo()
        hay_peligro_paso = peligro_previo or peligro_post
        if hay_peligro_paso:
            self._ultimo_paso_peligro = self.paso

        desperto_este_paso = False
        if dormida_antes_lobos and not self.dormido:
            # Despertó por mordisco de lobo
            self._en_microsueno = False
            self._microsueno_restante = 0
            self._acc_descanso_sube = 0
            self._acc_descanso_baja = 0
            desperto_este_paso = True
        elif self._en_microsueno and self.dormido and hay_peligro_paso:
            # Punto 4: si aparece el peligro durante un microsueño, se despierta en ese mismo paso
            self.dormido = False
            self._en_microsueno = False
            self._microsueno_restante = 0
            self._acc_descanso_sube = 0
            self._acc_descanso_baja = 0
            desperto_este_paso = True

        if self.terminado and self.causa_muerte == "lobo":
            self._registrar_muerte("lobo")

        if not self.terminado:
            self._actualizar_necesidades_cascada(
                avance=avance,
                comio=comio,
                bebio=bebio,
                mordido=mordido,
                desperto_antes=desperto_este_paso,
            )

        self._cerrar_paso_registro(estaba_despierta=estaba_despierta, comio=comio, bebio=bebio)
        return {"avance": avance, "mordido": mordido, "comio": comio, "bebio": bebio}

    def _actualizar_necesidades_cascada(
        self,
        *,
        avance: bool,
        comio: bool,
        bebio: bool,
        mordido: bool,
        desperto_antes: bool,
    ) -> None:
        dormida = self.dormido
        comida_antes = self.comida
        agua_antes = self.agua
        descanso_antes = self.descanso
        carencia_antes = (comida_antes == 0) or (agua_antes == 0) or (descanso_antes == 0)
        dano_salud_antes = carencia_antes and (self.energia == 0)

        # 1. Comida (195 / 98 / 215 por defecto)
        if not comio:
            if self.relieve:
                if dormida:
                    inc_h_f = float(self._u_hambre // self.pasos_hambre_dormida)
                elif avance:
                    factor_p = self.factor_coste_pendiente(self._pendiente_paso)
                    inc_h_f = max(
                        self._u_hambre / self.pasos_hambre_reposo,
                        (self._u_hambre / self.pasos_hambre_mov) * factor_p,
                    )
                else:
                    inc_h_f = float(self._u_hambre // self.pasos_hambre_reposo)
                self._acc_hambre_rel += inc_h_f
                llego_h = (self._acc_hambre_rel + 1e-9) >= self._u_hambre
            else:
                if dormida:
                    inc_h = self._u_hambre // self.pasos_hambre_dormida
                elif avance:
                    inc_h = self._u_hambre // self.pasos_hambre_mov
                else:
                    inc_h = self._u_hambre // self.pasos_hambre_reposo
                self._acc_hambre += inc_h
                llego_h = self._acc_hambre >= self._u_hambre
            if llego_h:
                if self.relieve:
                    self._acc_hambre_rel = max(0.0, self._acc_hambre_rel - self._u_hambre)
                else:
                    self._acc_hambre -= self._u_hambre
                self.registro["gasto_alimentacion"] += 1
                if dormida:
                    self.registro["gasto_alimentacion_dormida"] += 1
                else:
                    self.registro["gasto_alimentacion_despierta"] += 1
                if self.comida > 0:
                    self.comida -= 1
                if self.comida == 0:
                    self._acc_hambre = 0
                    self._acc_hambre_rel = 0.0

        # 2. Agua (120 / 60 / 240 por defecto)
        if not bebio:
            if self.relieve:
                if dormida:
                    inc_s_f = float(self._u_sed // self.pasos_agua_dormida)
                elif avance:
                    factor_p = self.factor_coste_pendiente(self._pendiente_paso)
                    inc_s_f = max(
                        self._u_sed / self.pasos_agua_reposo,
                        (self._u_sed / self.pasos_agua_mov) * factor_p,
                    )
                else:
                    inc_s_f = float(self._u_sed // self.pasos_agua_reposo)
                self._acc_sed_rel += inc_s_f
                llego_s = (self._acc_sed_rel + 1e-9) >= self._u_sed
            else:
                if dormida:
                    inc_s = self._u_sed // self.pasos_agua_dormida
                elif avance:
                    inc_s = self._u_sed // self.pasos_agua_mov
                else:
                    inc_s = self._u_sed // self.pasos_agua_reposo
                self._acc_sed += inc_s
                llego_s = self._acc_sed >= self._u_sed
            if llego_s:
                if self.relieve:
                    self._acc_sed_rel = max(0.0, self._acc_sed_rel - self._u_sed)
                else:
                    self._acc_sed -= self._u_sed
                if self.agua > 0:
                    self.agua -= 1
                if self.agua == 0:
                    self._acc_sed = 0
                    self._acc_sed_rel = 0.0

        # 3. Descanso (-1 cada 25/20 despierta, +1 cada 11 dormida)
        despertar_descanso = False
        if dormida:
            self._acc_descanso_sube += 1
            if self._acc_descanso_sube >= self.pasos_descanso_dormida:
                self._acc_descanso_sube = 0
                if self.descanso < MAX_NECESIDAD:
                    self.descanso += 1
                if self.descanso >= MAX_NECESIDAD:
                    despertar_descanso = True
        else:
            inc_desc = (
                (self._u_descanso_baja // self.pasos_descanso_mov)
                if avance
                else (self._u_descanso_baja // self.pasos_descanso_reposo)
            )
            self._acc_descanso_baja += inc_desc
            if self._acc_descanso_baja >= self._u_descanso_baja:
                self._acc_descanso_baja -= self._u_descanso_baja
                if self.descanso > 0:
                    self.descanso -= 1
                if self.descanso == 0:
                    self._acc_descanso_baja = 0

        # Contador continuo de pasos transcurridos con descanso == 0
        if self.descanso > 0:
            self._pasos_descanso_cero = 0
        elif descanso_antes == 0:
            self._pasos_descanso_cero += 1
        else:
            self._pasos_descanso_cero = 0

        # 4. Energía en cascada (punto 2: -1/13 sed, -1/30 hambre, -1/425 descanso sumados; si ninguna a 0, +1/26 o +1/13)
        carencia_despues = (self.comida == 0) or (self.agua == 0) or (self.descanso == 0)
        if carencia_despues:
            self._acc_energia_cascada_sube = 0
            if not carencia_antes:
                self._acc_energia_cascada_baja = 0
            else:
                inc_eb = 0
                if agua_antes == 0 and self.agua == 0:
                    u_s = self._u_energia_cascada_baja // self.pasos_energia_baja_sed
                    inc_eb += u_s
                    self._dreno_carencia["sed"] += u_s
                if comida_antes == 0 and self.comida == 0:
                    u_h = self._u_energia_cascada_baja // self.pasos_energia_baja_hambre
                    inc_eb += u_h
                    self._dreno_carencia["hambre"] += u_h
                if descanso_antes == 0 and self.descanso == 0:
                    u_d = self._u_energia_cascada_baja // self.pasos_energia_baja_descanso
                    inc_eb += u_d
                    self._dreno_carencia["agotamiento"] += u_d
                self._acc_energia_cascada_baja += inc_eb
                while self._acc_energia_cascada_baja >= self._u_energia_cascada_baja:
                    self._acc_energia_cascada_baja -= self._u_energia_cascada_baja
                    if self.energia > 0:
                        self.energia -= 1
                if self.energia == 0:
                    self._acc_energia_cascada_baja = 0
        else:
            self._acc_energia_cascada_baja = 0
            if self.energia < MAX_NECESIDAD:
                inc_es = (
                    (self._u_energia_cascada_sube // self.pasos_energia_sube_dormida)
                    if dormida
                    else (self._u_energia_cascada_sube // self.pasos_energia_sube_despierta)
                )
                self._acc_energia_cascada_sube += inc_es
                if self._acc_energia_cascada_sube >= self._u_energia_cascada_sube:
                    self._acc_energia_cascada_sube = 0
                    self.energia = min(MAX_NECESIDAD, self.energia + 1)
            else:
                self._acc_energia_cascada_sube = 0
            if self.energia >= MAX_NECESIDAD and self.salud >= MAX_NECESIDAD:
                self._dreno_carencia = {"sed": 0, "hambre": 0, "agotamiento": 0}

        # 5. Salud en cascada (punto 3: solo baja por carencias con energía a 0; se cura si energía > 0 y ninguna a 0)
        dano_salud_despues = carencia_despues and (self.energia == 0)
        perdio_salud_carencia = False

        if dano_salud_despues:
            self._acc_cura = 0
            if not dano_salud_antes:
                self._acc_dano = 0
            else:
                inc_d = (
                    (self._u_dano // self.pasos_dano_dormida)
                    if dormida
                    else (self._u_dano // self.pasos_dano_despierta)
                )
                self._acc_dano += inc_d
                if self._acc_dano >= self._u_dano:
                    self._acc_dano = 0
                    self.salud = max(0, self.salud - 1)
                    perdio_salud_carencia = True
                    if self.salud <= 0:
                        candidatas: List[Tuple[int, int, str]] = []
                        if self.agua == 0:
                            candidatas.append((self._dreno_carencia["sed"], 3, "sed"))
                        if self.comida == 0:
                            candidatas.append((self._dreno_carencia["hambre"], 2, "hambre"))
                        if self.descanso == 0:
                            candidatas.append((self._dreno_carencia["agotamiento"], 1, "agotamiento"))
                        candidatas.sort(reverse=True)
                        causa_principal = candidatas[0][2] if candidatas else "agotamiento"
                        self._registrar_muerte(causa_principal)
        else:
            self._acc_dano = 0
            if (not carencia_despues) and self.energia > 0 and (not mordido) and self.salud < MAX_NECESIDAD:
                inc_c = (
                    (self._u_cura // self.pasos_cura_dormida)
                    if dormida
                    else (self._u_cura // self.pasos_cura_despierta)
                )
                self._acc_cura += inc_c
                if self._acc_cura >= self._u_cura:
                    self._acc_cura = 0
                    self.salud = min(MAX_NECESIDAD, self.salud + 1)
                    if self.energia >= MAX_NECESIDAD and self.salud >= MAX_NECESIDAD:
                        self._dreno_carencia = {"sed": 0, "hambre": 0, "agotamiento": 0}
            else:
                self._acc_cura = 0

        # 6. Despertar y microsueños en calma (punto 4)
        desperto_este_paso = desperto_antes
        if self.dormido and (despertar_descanso or perdio_salud_carencia):
            self.dormido = False
            self._en_microsueno = False
            self._microsueno_restante = 0
            self._acc_descanso_sube = 0
            self._acc_descanso_baja = 0
            desperto_este_paso = True
        elif self.dormido and self._en_microsueno:
            self._microsueno_restante -= 1
            if self._microsueno_restante <= 0:
                self.dormido = False
                self._en_microsueno = False
                self._microsueno_restante = 0
                self._acc_descanso_sube = 0
                self._acc_descanso_baja = 0
                desperto_este_paso = True

        if (
            self.microsuenos
            and not self.terminado
            and not self.dormido
            and not desperto_este_paso
            and self.descanso == 0
            and self._pasos_descanso_cero > PASOS_GRACIA_MICROSUENO
            and not self.en_peligro_para_microsueno()
        ):
            p = self.prob_microsueno()
            if p > 0.0 and self.rng.random() < p:
                self.dormido = True
                self._en_microsueno = True
                self._microsueno_restante = DURACION_MICROSUENO
                self._acc_descanso_baja = 0
                self._acc_descanso_sube = 0
                self.registro["microsuenos_iniciados"] += 1
