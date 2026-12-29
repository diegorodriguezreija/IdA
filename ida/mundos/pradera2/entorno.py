"""Entorno de la pradera 2 (solo llano): reutiliza el paisaje y los lobos de la pradera con el cuerpo nuevo (encargo 92)."""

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
    "DANO_MORDISCO",
    "DIRECCIONES",
    "DURACION_DIA",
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
    "PASOS_CURA_DESPIERTA",
    "PASOS_CURA_DORMIDA",
    "PASOS_DANO_DESPIERTA",
    "PASOS_DANO_DORMIDA",
    "PASOS_ENERGIA_DORMIDA",
    "PASOS_ENERGIA_MOV",
    "PASOS_ENERGIA_REPOSO",
    "PASOS_HAMBRE_DORMIDA",
    "PASOS_HAMBRE_MOV",
    "PASOS_HAMBRE_REPOSO",
    "PASOS_LUZ",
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

# Horizonte y reposición de partida (secciones 1, 2 y 5 de A2 + cambios del encargo 92)
LONGITUD_DEFECTO = 6000
REPOSICION_DEFECTO = 60

# Tasas del cuerpo (pasos por punto, sobre 9 puntos por necesidad; agua ajustada en 7098 de 100/50/200 a 120/60/240)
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


class EntornoPradera2(EntornoPradera):
    """Pradera 2 (llano): reutiliza paisaje, recursos y lobos de ``EntornoPradera`` con el cuerpo del encargo 92."""

    def __init__(
        self,
        n_lobos: int = LOBOS_DEFECTO,
        reposicion: int = REPOSICION_DEFECTO,
        longitud: int = LONGITUD_DEFECTO,
        *,
        tasas_agua: Tuple[int, int, int] = (PASOS_AGUA_REPOSO, PASOS_AGUA_MOV, PASOS_AGUA_DORMIDA),
        tasas_hambre: Tuple[int, int, int] = (PASOS_HAMBRE_REPOSO, PASOS_HAMBRE_MOV, PASOS_HAMBRE_DORMIDA),
    ) -> None:
        if len(tasas_agua) != 3 or any(int(x) <= 0 for x in tasas_agua):
            raise ValueError(f"tasas_agua debe tener 3 enteros positivos (reposo, mov, dormida), recibido {tasas_agua}")
        if len(tasas_hambre) != 3 or any(int(x) <= 0 for x in tasas_hambre):
            raise ValueError(f"tasas_hambre debe tener 3 enteros positivos (reposo, mov, dormida), recibido {tasas_hambre}")

        self.pasos_agua_reposo, self.pasos_agua_mov, self.pasos_agua_dormida = (int(x) for x in tasas_agua)
        self.pasos_hambre_reposo, self.pasos_hambre_mov, self.pasos_hambre_dormida = (int(x) for x in tasas_hambre)
        self.pasos_energia_reposo = PASOS_ENERGIA_REPOSO
        self.pasos_energia_mov = PASOS_ENERGIA_MOV
        self.pasos_energia_dormida = PASOS_ENERGIA_DORMIDA
        self.pasos_dano_despierta = PASOS_DANO_DESPIERTA
        self.pasos_dano_dormida = PASOS_DANO_DORMIDA
        self.pasos_cura_despierta = PASOS_CURA_DESPIERTA
        self.pasos_cura_dormida = PASOS_CURA_DORMIDA

        # Denominadores enteros exactos (mínimo común múltiplo) para acumular fracciones sin deriva en coma flotante
        self._u_sed = math.lcm(self.pasos_agua_reposo, self.pasos_agua_mov, self.pasos_agua_dormida)
        self._u_hambre = math.lcm(self.pasos_hambre_reposo, self.pasos_hambre_mov, self.pasos_hambre_dormida)
        self._u_energia_baja = math.lcm(self.pasos_energia_reposo, self.pasos_energia_mov)
        self._u_dano = math.lcm(self.pasos_dano_despierta, self.pasos_dano_dormida)
        self._u_cura = math.lcm(self.pasos_cura_despierta, self.pasos_cura_dormida)

        self.necesidades_a_cero: List[str] = []
        self._paso_cero: Dict[str, Optional[int]] = {"hambre": None, "sed": None, "agotamiento": None}
        super().__init__(n_lobos=n_lobos, reposicion=reposicion, longitud=longitud)

    def reiniciar(self, semilla: Optional[int]) -> None:
        super().reiniciar(semilla)
        self.necesidades_a_cero = []
        self._paso_cero = {"hambre": None, "sed": None, "agotamiento": None}
        self.registro["necesidades_a_cero"] = []

    # --- fracciones exactas de las necesidades (en [0, 1)) -------------------
    def fraccion_hambre(self) -> float:
        return self._acc_hambre / self._u_hambre

    def fraccion_sed(self) -> float:
        return self._acc_sed / self._u_sed

    def fraccion_energia_baja(self) -> float:
        return self._acc_energia_baja / self._u_energia_baja

    # --- registro de muerte (cambio 8) ---------------------------------------
    def _necesidades_actualmente_a_cero(self) -> List[str]:
        ceros: List[str] = []
        if self.comida == 0:
            ceros.append("hambre")
        if self.agua == 0:
            ceros.append("sed")
        if self.energia == 0:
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
        """Ejecuta una acción primitiva y avanza el mundo 1 paso con las reglas del cuerpo de Pradera 2."""
        if accion not in ACCIONES:
            raise ValueError(f"Acción desconocida: {accion!r}")
        if self.terminado:
            return {"avance": False, "mordido": False, "comio": False, "bebio": False}

        avance = False
        comio = False
        bebio = False
        estaba_despierta = not self.dormido

        # 1. Acción del cuerpo (si está dormido no se mueve ni interactúa)
        if not self.dormido:
            if accion in MOVIMIENTOS:
                dx, dy = MOVIMIENTOS[accion]
                self.orientacion = (dx, dy)
                destino = (self.pos[0] + dx, self.pos[1] + dy)
                # Cambio 7: moverse solo cuenta si cambia de casilla; todo lo demás es reposo
                if self.es_transitable(destino):
                    self.pos = destino
                    avance = True
            elif accion == "do":
                delante = self.casilla_delante()
                if delante is not None:
                    if delante in self.arbustos:
                        # Cambio 6: comer lleno no gasta nada ni cuenta como comer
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
                        # Cambio 6: beber lleno no gasta nada ni cuenta como beber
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
                if self.energia < MAX_NECESIDAD:
                    self.dormido = True
                    self._acc_energia_baja = 0
                    self._acc_energia_sube = 0

        # 2. Avanzar el reloj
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

        # 3. Movimiento y ataque de los lobos
        dormida_antes_lobos = self.dormido
        mordido = self._actualizar_lobos()
        if dormida_antes_lobos and not self.dormido:
            self._acc_energia_sube = 0
            self._acc_energia_baja = 0
        if self.terminado and self.causa_muerte == "lobo":
            self._registrar_muerte("lobo")

        # 4. Necesidades, salud y sueño (si no murió por mordisco)
        if not self.terminado:
            self._actualizar_necesidades_v2(
                avance=avance,
                comio=comio,
                bebio=bebio,
                dormida_antes_lobos=dormida_antes_lobos,
                mordido=mordido,
            )

        if estaba_despierta:
            self.registro["suma_alimentacion_despierta"] += self.comida

        # 5. Horizonte de pasos y registro post-último-recurso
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

        # 1. Hambre (cambio 6: si comió en este paso, la fracción queda a cero)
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

        # 2. Agua (cambio 6: si bebió en este paso, la fracción queda a cero)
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

        # 3. Energía (cambio 1: -1 cada 25 en reposo, -1 cada 20 moviéndose; dormida, +1 cada 11)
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

        # 4. Daño y curación (cambios 2, 3 y 4: con energía 0 no hay daño mientras duerme)
        en_dano_despues = (self.comida == 0) or (self.agua == 0) or (self.energia == 0 and not dormida)
        perdio_salud_necesidad = False

        if en_dano_despues:
            self._acc_cura = 0
            if not en_dano_antes:
                # Cambio 2: el contador empieza de cero cuando una necesidad llega a 0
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

        # 5. Despertar (cambio 5: energía llena o cualquier pérdida de salud, en ese mismo paso)
        if self.dormido and (despertar_energia or perdio_salud_necesidad):
            self.dormido = False
            self._acc_energia_sube = 0
            self._acc_energia_baja = 0
