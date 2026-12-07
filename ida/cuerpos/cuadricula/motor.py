"""Motor del cuerpo cuadrícula (D9): capa motora, una biblioteca (no un Componente).

Traduce la intención decidida a las primitivas del mundo leyendo piezas:
- posición y orientación propias, de la ``Propiocepcion`` «yo» (``ubicacion`` y ``cuerpo["orientacion"]``);
- posición del objetivo, en este orden: las coordenadas de su id (``<clase>_<x>_<y>``); la pieza ``Exterocepcion`` con
  ese id (``datos["pos"]``). Si no está en ninguno, no hay primitivas.

Locomoción (parámetro del cuerpo ``locomocion``, G1):

- ``directa`` (Crafter, la de la fase A): MOVER a una vecina → [mover hacia ella]; COMER, ATACAR o COGER a una vecina →
  [girar hacia ella si no la mira] + [do] (girar contra lo que ocupa la casilla no mueve); USAR → [receta] si está
  disponible; DORMIR → [sleep]; el resto → [noop].
- ``giro`` (un cuerpo orientado, como el de un vehículo: MiniGrid): el cuerpo solo gira a izquierda o derecha sin
  moverse y avanza hacia donde mira. MOVER a una vecina → [los giros que hagan falta] + [avanzar]; COMER, ATACAR, COGER o
  USAR sobre una vecina → [los giros] + [la primitiva de ese verbo]; SOLTAR → [la de soltar] (delante). Los nombres de
  las primitivas los declara el mundo al registrar el cuerpo (``primitivas``: «izquierda», «derecha», «avanzar» y un
  verbo por cada interacción), porque son las suyas: en MiniGrid, coger es ``pickup`` y llegar a la meta es avanzar
  sobre ella. Un verbo sin primitiva declarada no tiene traducción.

Sin precondición (no es vecina, receta o primitiva no disponible) → [] y el mundo no se toca.

Sinergias: como mucho ``max_sinergia`` primitivas por Actuación (parámetro del cuerpo); lo que no cabe se deja para
otra Actuación (con giro, los giros hechos ya no hacen falta la vez siguiente).

El éxito se juzga comparando lo pretendido con lo medido en bruto (``Efecto.medidas``): sin primitivas, fracaso; COMER
solo es éxito si sube la comida o la bebida (un golpe que aún no abate a la presa es un intento en curso); COGER, si algo
nuevo entra en el inventario (de las claves que el mundo mide como ``objetos``); con giro, MOVER solo si el cuerpo avanzó
(``medidas["avance"]``, propiocepción del mundo); el resto, éxito. Que alimente se mide con ``delta["alimentacion"]``
(constante del Soma).
"""

from typing import Any, Dict, List, Optional

from ida.nucleo.arquitectura import Contexto
from ida.nucleo.mundo import Efecto, Motor
from ida.nucleo.pieza import Pieza
from ida.nucleo.vocabulario import Verbo
from ida.cuerpos.cuadricula.geometria import Pos, pos_de

MOVIMIENTOS: Dict[Pos, str] = {(-1, 0): "move_left", (1, 0): "move_right", (0, -1): "move_up", (0, 1): "move_down"}
INTERACTUAR = "do"
DORMIR = "sleep"
NADA = "noop"

LOCOMOCIONES = ("directa", "giro")
IZQUIERDA, DERECHA, AVANZAR = "izquierda", "derecha", "avanzar"   # claves de ``primitivas`` con giro
INTERACCIONES = (Verbo.COMER, Verbo.ATACAR, Verbo.COGER, Verbo.USAR)


def _par(v: Any) -> Optional[Pos]:
    return (int(v[0]), int(v[1])) if isinstance(v, (list, tuple)) and len(v) == 2 else None


def a_la_derecha(cara: Pos) -> Pos:
    """Rumbo tras girar a la derecha (x a la derecha, y hacia abajo: este → sur)."""
    return (-cara[1], cara[0])


def a_la_izquierda(cara: Pos) -> Pos:
    """Rumbo tras girar a la izquierda (este → norte)."""
    return (cara[1], -cara[0])


class MotorCuadricula(Motor):
    def __init__(self, max_sinergia: int = 2, locomocion: str = "directa", primitivas: Optional[Dict[str, str]] = None) -> None:
        super().__init__()
        if locomocion not in LOCOMOCIONES:
            raise ValueError(f"Locomoción desconocida: {locomocion!r} (se admite {', '.join(LOCOMOCIONES)})")
        self.max_sinergia = int(max_sinergia)
        self.locomocion = locomocion
        # G4a: con locomoción por giro, en un entorno dinámico ``MOVER`` con giro ejecuta solo el giro y observa antes de
        # avanzar (lazo cerrado); un giro puro cuenta como éxito. Lo deduce el cuerpo de su locomoción; con locomoción
        # directa no aplica (no hay giro).
        self.observar_al_girar = locomocion == "giro"
        self.nombres = {str(k): str(v) for k, v in (primitivas or {}).items()}
        if locomocion == "giro":
            faltan = [k for k in (IZQUIERDA, DERECHA, AVANZAR) if k not in self.nombres]
            if faltan:
                raise ValueError(f"La locomoción por giro necesita las primitivas {faltan}")

    @staticmethod
    def posicion(objetivo: str, ctx: Contexto) -> Optional[Pos]:
        """Posición del objetivo: coordenadas del id o ``datos["pos"]`` de su pieza Exterocepcion."""
        p = pos_de(objetivo)
        if p is not None:
            return p
        e = ctx.onda.ev("Exterocepcion").get(objetivo)
        return _par((e.carga.get("datos") or {}).get("pos")) if e is not None else None

    def primitivas(self, intencion: Pieza, ctx: Contexto, disponibles: List[str]) -> List[str]:
        if self.locomocion == "giro":
            return self._por_giro(intencion, ctx, disponibles)[: self.max_sinergia]
        verbo, objetivo = intencion.carga["verbo"], str(intencion.carga.get("objetivo", ""))
        if verbo in (Verbo.MOVER, Verbo.COMER, Verbo.ATACAR, Verbo.COGER):
            yo = ctx.onda.ev("Propiocepcion").get("yo")
            aqui = pos_de(yo.carga.get("ubicacion")) if yo is not None else None
            destino = self.posicion(objetivo, ctx)
            if aqui is None or destino is None or abs(destino[0] - aqui[0]) + abs(destino[1] - aqui[1]) != 1:
                return []
            direccion = (destino[0] - aqui[0], destino[1] - aqui[1])
            if verbo == Verbo.MOVER:
                secuencia = [MOVIMIENTOS[direccion]]
            else:
                cara = _par(((yo.carga.get("cuerpo") or {}) if yo is not None else {}).get("orientacion"))
                secuencia = ([] if cara == direccion else [MOVIMIENTOS[direccion]]) + [INTERACTUAR]
        elif verbo == Verbo.USAR:
            receta = (intencion.carga.get("datos") or {}).get("receta") or objetivo
            secuencia = [receta] if receta in disponibles else []
        elif verbo == Verbo.DORMIR:
            secuencia = [DORMIR]
        else:
            secuencia = [NADA]
        return secuencia[: self.max_sinergia]

    def giros(self, cara: Pos, direccion: Pos) -> Optional[List[str]]:
        """Primitivas de giro para pasar de mirar a ``cara`` a mirar a ``direccion`` (vecinas), o None si no es un rumbo."""
        if cara == direccion:
            return []
        if a_la_derecha(cara) == direccion:
            return [self.nombres[DERECHA]]
        if a_la_izquierda(cara) == direccion:
            return [self.nombres[IZQUIERDA]]
        if (-cara[0], -cara[1]) == direccion:
            return [self.nombres[DERECHA], self.nombres[DERECHA]]
        return None

    def _por_giro(self, intencion: Pieza, ctx: Contexto, disponibles: List[str]) -> List[str]:
        verbo, objetivo = intencion.carga["verbo"], str(intencion.carga.get("objetivo", ""))
        if verbo == Verbo.SOLTAR:
            soltar = self.nombres.get(Verbo.SOLTAR.value)
            return [soltar] if soltar in disponibles else []
        if verbo == Verbo.MOVER:
            final = self.nombres[AVANZAR]
        elif verbo in INTERACCIONES and verbo.value in self.nombres:
            final = self.nombres[verbo.value]
        else:
            return []
        yo = ctx.onda.ev("Propiocepcion").get("yo")
        if yo is None:
            return []
        aqui = pos_de(yo.carga.get("ubicacion"))
        cara = _par((yo.carga.get("cuerpo") or {}).get("orientacion"))
        destino = self.posicion(objetivo, ctx)
        if aqui is None or cara is None or destino is None or abs(destino[0] - aqui[0]) + abs(destino[1] - aqui[1]) != 1:
            return []
        giros = self.giros(cara, (destino[0] - aqui[0], destino[1] - aqui[1]))
        if giros is None:
            return []
        if self.observar_al_girar and verbo == Verbo.MOVER and giros:
            dinamico = (
                bool(getattr(ctx.memoria.seccion("cuadricula"), "dinamico", False))
                if getattr(ctx, "memoria", None) is not None and ctx.memoria.tiene_seccion("cuadricula")
                else False
            )
            secuencia = giros if dinamico else giros + [final]
        else:
            secuencia = giros + [final]
        return secuencia if all(p in disponibles for p in secuencia) else []

    def actua_sobre_cosa(self, verbo: Verbo) -> bool:
        """G3-b: con giro, los verbos de interacción con primitiva declarada; directa, los que se hacen con [do] (USAR es
        una receta, sin acto sobre una cosa)."""
        if self.locomocion == "giro":
            return verbo in INTERACCIONES and verbo.value in self.nombres
        return verbo in (Verbo.COMER, Verbo.ATACAR, Verbo.COGER)

    def juzgar(self, intencion: Pieza, primitivas: List[str], efecto: Efecto) -> bool:
        if not primitivas:
            return False
        verbo = intencion.carga["verbo"]
        if verbo == Verbo.COMER and not efecto.delta.get("alimentacion", 0.0) > 0.0:
            return False
        antes = efecto.medidas.get("inventario_antes") or {}
        despues = efecto.medidas.get("inventario_despues") or {}
        if verbo == Verbo.COGER and not any(despues.get(k, 0) > antes.get(k, 0) for k in efecto.medidas.get("objetos") or ()):
            return False
        if self.locomocion == "giro" and verbo == Verbo.MOVER:
            if self.observar_al_girar and self.nombres[AVANZAR] not in primitivas:
                return True
            if not efecto.medidas.get("avance"):
                return False
        return True
