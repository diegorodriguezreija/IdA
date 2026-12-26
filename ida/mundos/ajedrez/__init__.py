"""Ajedrez contra un bot local (SPDX-License-Identifier: GPL-3.0-or-later; ver ``LICENCIA.md``).

Traducción al vocabulario común:
- Lugares: cada jugada legal. El sensor de este mundo mira la respuesta del rival para
  calcular sus rasgos: ``nutritivo`` es el material que gana más un pequeño valor posicional
  (centro, desarrollo, enroque); ``peligro`` es el material que puede perder justo después
  (1 si permite mate en 1).
- Clase de cada jugada: su tipo (``captura_dama``, ``jaque``, ``enroque``, ``caballo``...), para
  que la experiencia generalice entre jugadas parecidas.
- Entidades: las piezas propias atacadas y sin defensa suficiente (peligro) y el jaque.
- Cuerpo: ganar material alimenta, perder material daña; recibir mate es la muerte.

La jugada del rival se hace dentro de ``ejecutar`` (tiempo del mundo: no cuenta en la guillotina).

**Contrato** (argumento ``contrato``, no declarado como opción): 1 (por defecto), lo de siempre; 2, las reglas comunes del núcleo nuevo, en lo que faltaba aquí:
(a) solo el mate mata: la pérdida de vitalidad del ``Efecto`` va en la escala de la vitalidad observada, y no puede agotarla;
(b) la meta sacia (D19): el Perfil gana la necesidad del tiempo, ``50 · (1 − jugadas / MAX_JUGADAS)``, y ganar la deja en 100.
No es el hambre porque, con ventaja de material, ya está saciada y ganar no aliviaría nada;
(c) el tope es real: tras ``MAX_JUGADAS`` jugadas propias sin final, la partida acaba en tablas, justo cuando la necesidad del
tiempo llega a 0. Las dos cosas leen la misma constante.

**Señal hecha para el ajedrez** (ya existía, en los dos contratos): la constante ``alimentacion`` sale del balance de material,
``60 + 5 · (propio − rival)``, y capturar la sube (``Efecto``, +6 por punto ganado). Comer equivale a capturar: es una
traducción de este mundo, no algo que IdA descubra. Lo mismo ``vitalidad``, que sale del material propio.

Opciones: ``--opcion dificultad=0..3`` (por defecto 2), ``--opcion color=negras``,
``--opcion stockfish=RUTA`` con ``--opcion elo=1350`` para usar Stockfish como rival.
"""

import copy
from dataclasses import replace
from typing import Any, Dict, List, Optional, Set

import chess
import chess.engine

from ida.nucleo.azar import Azar
from ida.nucleo.mundo import Efecto, Entidad, Mundo, Necesidad, Observacion, Perfil
from ida.nucleo.vocabulario import Verbo
from ida.mundos.opciones import opcion
from ida.mundos.ajedrez.rival import VALOR, RivalLocal

NOMBRE = {chess.PAWN: "peon", chess.KNIGHT: "caballo", chess.BISHOP: "alfil", chess.ROOK: "torre", chess.QUEEN: "dama", chess.KING: "rey"}
PUNTOS = {t: v / 100 for t, v in VALOR.items()}   # peón = 1


def _pieza(tablero: chess.Board, casilla: int) -> chess.Piece:
    """La pieza de una casilla que se sabe ocupada (origen de una jugada legal)."""
    pieza = tablero.piece_at(casilla)
    assert pieza is not None, chess.square_name(casilla)
    return pieza


def material(tablero: chess.Board, color: bool) -> float:
    return sum(PUNTOS[p.piece_type] for p in tablero.piece_map().values() if p.color == color)


def perdida_inmediata(tablero: chess.Board) -> float:
    """Lo peor que puede ganar en material el bando que mueve con una sola jugada (y la réplica)."""
    peor = 0.0
    for r in tablero.legal_moves:
        tablero.push(r)
        if tablero.is_checkmate():
            tablero.pop()
            return 99.0
        tablero.pop()
        if not tablero.is_capture(r):
            continue
        victima = tablero.piece_at(r.to_square)
        valor = PUNTOS[victima.piece_type] if victima else 1.0   # captura al paso
        atacante = tablero.piece_at(r.from_square)
        tablero.push(r)
        defendida = tablero.is_attacked_by(tablero.turn, r.to_square)
        tablero.pop()
        ganancia = valor - (PUNTOS[atacante.piece_type] if defendida and atacante else 0.0)
        peor = max(peor, ganancia)
    return peor


def _t(es: str, en: str) -> Dict[str, str]:
    return {"es": es, "en": en}


OPCIONES = [
    opcion("color", "opcion", "blancas",
           _t("Color de IdA", "IdA colour"),
           _t("Bando con el que juega IdA: blancas (mueven primero) o negras.",
              "Side IdA plays as: white (moves first) or black."),
           valores=["blancas", "negras"],
           etiquetas_valores={"blancas": _t("Blancas", "White"), "negras": _t("Negras", "Black")}),
    opcion("dificultad", "entero", 2,
           _t("Dificultad del rival", "Opponent difficulty"),
           _t("Nivel del bot rival local: 0 (azar), 1 (material), 2 (posicional) o 3 (profundo).",
              "Local bot difficulty: 0 (random), 1 (material), 2 (positional) or 3 (deep)."),
           min=0, max=3),
    opcion("elo", "entero", 1350,
           _t("Elo de Stockfish", "Stockfish Elo"),
           _t("Fuerza Elo asignada a Stockfish cuando se usa como motor rival.",
              "Elo rating assigned to Stockfish when used as opponent engine."),
           min=500, max=3000),
    opcion("apertura", "entero", 0,
           _t("Apertura aleatoria", "Random opening"),
           _t("Número de medias jugadas al azar con que empieza la partida (0 por defecto: posición inicial estándar).",
              "Number of random half-moves with which the game starts (0 by default: standard initial position)."),
           min=0, max=20),
]


class MundoAjedrez(Mundo):
    nombre = "ajedrez"
    perfil = Perfil(
        frecuencia_ms=100.0,
        amplitud=120,
        memoria="ligera",
        duerme=False,
        hogar=False,
        peso_experiencia=0.15,
        vitales_propios=True,
        rasgos_declarados=("peligro", "nutritivo"),
    )
    MATERIAL_INICIAL = 39.0
    MAX_JUGADAS = 300   # contrato 2: jugadas propias tras las que acaba la partida (tablas) y se agota la necesidad del tiempo

    def __init__(self, dificultad: Any = 2, color: str = "blancas", stockfish: str = "", elo: Any = 1350,
                 semilla: Optional[int] = None, apertura: Any = 0, contrato: Any = 1, **_):
        self.contrato = int(contrato)
        if self.contrato == 2:
            self.perfil = replace(self.perfil, necesidades=(*self.perfil.necesidades, Necesidad("tiempo", ("tiempo",), 95.0)))
        self.dificultad = int(dificultad)
        self.color = chess.BLACK if str(color).lower().startswith("n") else chess.WHITE
        self.ruta_stockfish = stockfish
        self.elo = int(elo)
        self.apertura = int(apertura)
        self.azar = Azar(semilla)
        self.motor: Optional[chess.engine.SimpleEngine] = None
        self.tablero = chess.Board()
        self.rival = RivalLocal(self.dificultad, semilla)
        self.resultado = ""
        self.jugadas = 0

    @classmethod
    def opciones(cls) -> List[Dict[str, Any]]:
        return copy.deepcopy(OPCIONES)

    # --- ciclo de vida -------------------------------------------------------
    def reiniciar(self, semilla: Optional[int]) -> None:
        self.azar = Azar(semilla)
        self.tablero = chess.Board()
        self.rival = RivalLocal(self.dificultad, semilla)
        self.resultado, self.jugadas = "", 0
        if self.ruta_stockfish and self.motor is None:
            self.motor = chess.engine.SimpleEngine.popen_uci(self.ruta_stockfish)
            self.motor.configure({"UCI_LimitStrength": True, "UCI_Elo": self.elo})
        for _ in range(self.apertura):
            if self.tablero.is_game_over():
                break
            jugadas_legales = list(self.tablero.legal_moves)
            if not jugadas_legales:
                break
            jugada = self.azar.eleccion(jugadas_legales)
            self.tablero.push(jugada)
        if self.tablero.turn != self.color:
            self._turno_rival()

    def cerrar(self) -> None:
        if self.motor is not None:
            self.motor.quit()
            self.motor = None

    def _turno_rival(self) -> None:
        if self.tablero.is_game_over():
            return
        if self.motor is not None:
            jugada = self.motor.play(self.tablero, chess.engine.Limit(time=0.05)).move
        else:
            jugada = self.rival.jugar(self.tablero)
        if jugada is not None:
            self.tablero.push(jugada)

    def _vitalidad(self) -> float:
        """Solo el mate mata: refleja el material propio y no llega a 0."""
        return max(5.0, 100.0 * material(self.tablero, self.color) / self.MATERIAL_INICIAL)

    def _tiempo(self) -> float:
        """Contrato 2: la necesidad del tiempo; la meta (ganar) la sacia."""
        return 100.0 if self.resultado == "VICTORIA" else 50.0 * max(0.0, 1.0 - self.jugadas / self.MAX_JUGADAS)

    # --- percepción ----------------------------------------------------------
    def _clase(self, m: chess.Move) -> str:
        t = self.tablero
        if t.is_castling(m):
            return "enroque"
        if t.is_capture(m):
            victima = t.piece_at(m.to_square)
            return f"captura_{NOMBRE[victima.piece_type] if victima else 'peon'}"
        if t.gives_check(m):
            return "jaque"
        return NOMBRE[_pieza(t, m.from_square).piece_type]

    def _posicional(self, m: chess.Move, ventaja: float) -> float:
        """Valor posicional de una jugada (sin material). Lo calcula el sensor del mundo.

        Siempre: centro, desarrollo, enroque y coronación. Además, según el balance de material:
        - con ventaja (3 o más): jaque, quitar casillas al rey rival, avanzar peones y no repetir;
        - en desventaja (3 o más): repetir posición vale (buscar tablas).
        """
        t = self.tablero
        pieza = _pieza(t, m.from_square)
        destino = m.to_square
        centro = 1.0 - (abs(3.5 - chess.square_file(destino)) + abs(3.5 - chess.square_rank(destino))) / 7.0
        valor = 0.1 * centro
        if pieza.piece_type in (chess.KNIGHT, chess.BISHOP) and chess.square_rank(m.from_square) in (0, 7):
            valor += 0.1          # desarrollo
        if t.is_castling(m):
            valor += 0.25
        if m.promotion:
            valor += 0.6
        if abs(ventaja) < 3:
            return valor
        rey_antes = self._casillas_rey_rival()
        t.push(m)
        repite = t.can_claim_draw() or t.is_repetition(2)
        jaque = t.is_check()
        rey_despues = self._casillas_rey_rival(tras_jugada=True)
        t.pop()
        if ventaja >= 3:
            valor += 0.15 if jaque else 0.0
            valor += 0.05 * max(0, rey_antes - rey_despues)            # encerrar al rey
            if pieza.piece_type == chess.PAWN:
                avance = chess.square_rank(destino) if self.color == chess.WHITE else 7 - chess.square_rank(destino)
                valor += 0.03 * avance
            if repite:
                valor -= 0.4                                          # con ventaja, no regalar tablas
        elif repite:
            valor += 0.4                                              # en desventaja, las tablas valen
        return max(0.0, valor)

    def _casillas_rey_rival(self, tras_jugada: bool = False) -> int:
        """Casillas a las que puede moverse el rey rival (cuántas le quedan)."""
        t = self.tablero
        rival = not self.color
        rey = t.king(rival)
        if rey is None:
            return 0
        return len([c for c in chess.SquareSet(chess.BB_KING_ATTACKS[rey])
                    if not t.is_attacked_by(self.color, c) and ((p := t.piece_at(c)) is None or p.color != rival)])

    def observar(self) -> Observacion:
        t = self.tablero
        entidades: List[Entidad] = []
        mio = material(t, self.color)
        ventaja = mio - material(t, not self.color)
        for m in t.legal_moves:
            victima = t.piece_at(m.to_square)
            ganancia = PUNTOS[victima.piece_type] if t.is_capture(m) and victima else (1.0 if t.is_capture(m) else 0.0)
            t.push(m)
            mate = t.is_checkmate()
            riesgo = 0.0 if mate else perdida_inmediata(t)
            t.pop()
            nutritivo = 1.0 if mate else min(1.0, ganancia / 9.0 + self._posicional(m, ventaja))
            peligro = 1.0 if riesgo >= 99 else min(1.0, riesgo / 9.0)
            rasgos = {"lugar": 1.0, "proximidad": 1.0, "nutritivo": nutritivo, "peligro": peligro}
            entidades.append(Entidad(m.uci(), self._clase(m), rasgos, {"jugada": m.uci()}))
        for casilla, pieza in t.piece_map().items():
            if pieza.color == self.color and t.is_attacked_by(not self.color, casilla) and not t.is_attacked_by(self.color, casilla):
                entidades.append(Entidad(f"amenaza_{chess.square_name(casilla)}", f"{NOMBRE[pieza.piece_type]}_atacado",
                                         {"proximidad": 1.0, "peligro": min(1.0, PUNTOS[pieza.piece_type] / 9.0 + 0.2)}))
        if t.is_check():
            entidades.append(Entidad("jaque_recibido", "jaque_recibido", {"proximidad": 1.0, "peligro": 0.9, "agente": 1.0}))
        suyo = material(t, not self.color)
        vitales = {  # solo el mate mata: la vitalidad refleja el material propio, la alimentación el balance
            "vitalidad": self._vitalidad(),
            "alimentacion": max(0.0, min(100.0, 60.0 + 5.0 * (mio - suyo))),
            "energia": 100.0, "descanso": 100.0, **({"tiempo": self._tiempo()} if self.contrato == 2 else {}),
        }
        return Observacion(ubicacion=t.fen().split(" ")[0], entidades=entidades, vitales=vitales, mensaje=f"material {mio:.0f}-{suyo:.0f}")

    # --- acción --------------------------------------------------------------
    def verbos(self) -> Set[Verbo]:
        return {Verbo.MOVER}

    def ejecutar(self, verbo: Verbo, objetivo: str, datos: Dict[str, Any]) -> Efecto:
        t = self.tablero
        try:
            m = chess.Move.from_uci(objetivo)
        except ValueError:
            return Efecto(False, mensaje="jugada no válida")
        if verbo != Verbo.MOVER or m not in t.legal_moves:
            return Efecto(False, mensaje="jugada ilegal")
        mio, suyo = material(t, self.color), material(t, not self.color)
        vitalidad, tiempo = self._vitalidad(), self._tiempo()
        t.push(m)
        self.jugadas += 1
        self._turno_rival()
        tope = self.contrato == 2 and self.jugadas >= self.MAX_JUGADAS and not t.is_game_over()
        ganado = suyo - material(t, not self.color)
        perdido = mio - material(t, self.color)
        delta = {}
        if ganado:
            delta["alimentacion"] = 6.0 * ganado
        if perdido:
            delta["vitalidad"] = -6.0 * perdido if self.contrato == 1 else self._vitalidad() - vitalidad
        if t.is_game_over() or tope:
            r = "1/2-1/2" if tope else t.result(claim_draw=True)   # el tope acaba en tablas
            gano = (r == "1-0") == (self.color == chess.WHITE) and r != "1/2-1/2"
            self.resultado = "TABLAS" if r == "1/2-1/2" else ("VICTORIA" if gano else "DERROTA")
            if self.resultado == "DERROTA":
                return Efecto(True, delta, causa="jaque_mate", muerte=True, mensaje="jaque mate recibido")
            if self.contrato == 2:
                delta["tiempo"] = self._tiempo() - tiempo
            return Efecto(True, delta, mensaje=self.resultado.lower())
        return Efecto(True, delta)

    def terminado(self) -> bool:
        return bool(self.resultado) or self.tablero.can_claim_draw()

    def puntuacion(self) -> Dict[str, Any]:
        resultado = self.resultado or ("TABLAS" if self.tablero.can_claim_draw() else "SIN TERMINAR")
        return {"resultado": resultado, "jugadas": self.jugadas,
                "material": [material(self.tablero, self.color), material(self.tablero, not self.color)]}

    def vista(self) -> str:
        ultima = self.tablero.peek().uci() if self.tablero.move_stack else "—"
        return f"{self.tablero}\núltima: {ultima} · jugadas de IdA: {self.jugadas}"

    def escena(self) -> Dict[str, Any]:
        piezas = []
        for sq, p in sorted(self.tablero.piece_map().items()):
            piezas.append({
                "clase": NOMBRE[p.piece_type],
                "color": "blanco" if p.color == chess.WHITE else "negro",
                "x": chess.square_file(sq),
                "y": 7 - chess.square_rank(sq),
            })
        marcas = []
        if self.tablero.move_stack:
            ult = self.tablero.peek()
            marcas.append({"clase": "ultima", "x": chess.square_file(ult.from_square), "y": 7 - chess.square_rank(ult.from_square)})
            marcas.append({"clase": "ultima", "x": chess.square_file(ult.to_square), "y": 7 - chess.square_rank(ult.to_square)})
        return {
            "tipo": "tablero",
            "ancho": 8,
            "alto": 8,
            "piezas": piezas,
            "yo": {"color": "blanco" if self.color == chess.WHITE else "negro"},
            "turno": "blanco" if self.tablero.turn == chess.WHITE else "negro",
            "marcas": marcas,
            "inventario": {},
            "extra": {
                "fen": self.tablero.fen(),
                "resultado": self.resultado,
                "jugadas": self.jugadas,
            },
        }
