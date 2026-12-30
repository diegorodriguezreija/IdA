"""Entorno de la pradera 2 (solo llano): cuerpo ``simple`` (encargo 92) y cuerpo en ``cascada`` (encargo 94)."""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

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
    "REPOSICION_DEFECTO",
    "RIO",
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

PASOS_DANO_DESPIERTA = 16
PASOS_DANO_DORMIDA = 31

PASOS_CURA_DESPIERTA = 26
PASOS_CURA_DORMIDA = 13

# --- Tasas del cuerpo en "cascada" (encargo 94) ------------------------------
CASCADA_AGUA_REPOSO = 78
CASCADA_AGUA_MOV = 39
CASCADA_AGUA_DORMIDA = 156

CASCADA_COMIDA_REPOSO = 195
CASCADA_COMIDA_MOV = 98
CASCADA_COMIDA_DORMIDA = 215

CASCADA_DESCANSO_REPOSO = 25
CASCADA_DESCANSO_MOV = 20
CASCADA_DESCANSO_DORMIDA = 11

# Caída de energía por carencia (sed ajustada en 7107 de 13 a 5 pasos/punto; hambre 30; descanso 425)
CASCADA_ENERGIA_BAJA_SED = 5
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
    ) -> None:
        if cuerpo not in CUERPOS_PRADERA2:
            raise ValueError(f"cuerpo debe ser uno de {CUERPOS_PRADERA2}, recibido {cuerpo!r}")
        if not (0 <= int(n_lobos) <= 5):
            raise ValueError(f"n_lobos debe estar entre 0 y 5, recibido {n_lobos}")

        self.cuerpo = cuerpo
        self.microsuenos = bool(microsuenos)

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

        self.necesidades_a_cero = []
        self._paso_cero = {"hambre": None, "sed": None, "agotamiento": None}
        self.registro["necesidades_a_cero"] = []
        if self.cuerpo == "cascada":
            self.registro["microsuenos_iniciados"] = 0
            self.registro["pasos_microsueno"] = 0

    # --- fracciones exactas y consultas de microsueño ------------------------
    def fraccion_hambre(self) -> float:
        return self._acc_hambre / self._u_hambre

    def fraccion_sed(self) -> float:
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
        if accion in MOVIMIENTOS:
            dx, dy = MOVIMIENTOS[accion]
            self.orientacion = (dx, dy)
            destino = (self.pos[0] + dx, self.pos[1] + dy)
            if self.es_transitable(destino):
                self.pos = destino
                avance = True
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
            if dormida:
                inc_h = self._u_hambre // self.pasos_hambre_dormida
            elif avance:
                inc_h = self._u_hambre // self.pasos_hambre_mov
            else:
                inc_h = self._u_hambre // self.pasos_hambre_reposo
            self._acc_hambre += inc_h
            if self._acc_hambre >= self._u_hambre:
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

        if not bebio:
            if dormida:
                inc_s = self._u_sed // self.pasos_agua_dormida
            elif avance:
                inc_s = self._u_sed // self.pasos_agua_mov
            else:
                inc_s = self._u_sed // self.pasos_agua_reposo
            self._acc_sed += inc_s
            if self._acc_sed >= self._u_sed:
                self._acc_sed -= self._u_sed
                if self.agua > 0:
                    self.agua -= 1
                if self.agua == 0:
                    self._acc_sed = 0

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
            if dormida:
                inc_h = self._u_hambre // self.pasos_hambre_dormida
            elif avance:
                inc_h = self._u_hambre // self.pasos_hambre_mov
            else:
                inc_h = self._u_hambre // self.pasos_hambre_reposo
            self._acc_hambre += inc_h
            if self._acc_hambre >= self._u_hambre:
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

        # 2. Agua (78 / 39 / 156 por defecto)
        if not bebio:
            if dormida:
                inc_s = self._u_sed // self.pasos_agua_dormida
            elif avance:
                inc_s = self._u_sed // self.pasos_agua_mov
            else:
                inc_s = self._u_sed // self.pasos_agua_reposo
            self._acc_sed += inc_s
            if self._acc_sed >= self._u_sed:
                self._acc_sed -= self._u_sed
                if self.agua > 0:
                    self.agua -= 1
                if self.agua == 0:
                    self._acc_sed = 0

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
