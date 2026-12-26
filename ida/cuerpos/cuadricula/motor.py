"""Motor del cuerpo cuadrícula (D9): capa motora, una biblioteca (no un Componente).

Traduce la intención decidida a las primitivas del mundo leyendo piezas:
- posición y orientación propias, de la ``Propiocepcion`` «yo» (``ubicacion`` y ``cuerpo["orientacion"]``);
- posición del objetivo, en este orden: las coordenadas de su id (``<clase>_<x>_<y>``); la pieza ``Exterocepcion`` con
  ese id (``datos["pos"]``). Si no está en ninguno, no hay primitivas.

Locomoción (parámetro del cuerpo ``locomocion``, G1):

- ``directa`` (Crafter, la de la fase A): MOVER a una vecina → [mover hacia ella]; COMER, ATACAR o COGER a una vecina →
  [girar hacia ella si no la mira] + [do] (girar contra lo que ocupa la casilla no mueve); COGER lo que está en la propia
  casilla → [do] (D23: lo que hay debajo del cuerpo); USAR → [receta] si está disponible; DORMIR → [sleep]; el resto →
  [noop].
- ``giro`` (un cuerpo orientado, como el de un vehículo: MiniGrid): el cuerpo solo gira a izquierda o derecha sin
  moverse y avanza hacia donde mira. MOVER a una vecina → [los giros que hagan falta] + [avanzar]; COMER, ATACAR, COGER o
  USAR sobre una vecina → [los giros] + [la primitiva de ese verbo]; SOLTAR → [la de soltar] (delante) o, si la
  intención trae ``datos["destino"]`` (una vecina; encargo 77), [los giros] + [la de soltar], solo si todo cabe en una
  Actuación (si no, [] y no se hace nada). Los nombres de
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

El juicio del efecto (fase 1, paso 1; ``juicio``): COMER, COGER y USAR se juzgan además en tres resultados, no
ejecutada, ejecutada sin efecto y ejecutada con efecto, que aprende la memoria (``Efecto.juicio``). ``exito`` no cambia:
otros lo leen como «la acción salió» (``MapaLocal``).
"""

from typing import Any, Dict, List, Optional, Set, Tuple

from ida.nucleo.arquitectura import Contexto
from ida.nucleo.mundo import CON_EFECTO, NO_EJECUTADA, SIN_EFECTO, Efecto, Motor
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
            if verbo == Verbo.COGER and aqui is not None and destino == aqui:
                return [INTERACTUAR]   # D23: coger lo que hay debajo del cuerpo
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
            if soltar not in disponibles:
                return []
            donde = _par((intencion.carga.get("datos") or {}).get("destino"))
            if donde is None:
                return [soltar]   # sin destino, delante, como siempre
            secuencia = self._hacia(donde, ctx)
            if secuencia is None:
                return []
            secuencia = secuencia + [soltar]
            # Encargo 77: soltar es un solo acto; si los giros y soltar no caben en una Actuación, no se hace nada (no se
            # deja girado sin soltar). El Repertorio no ofrece esos destinos (``cabe_en_un_acto``).
            if len(secuencia) > self.max_sinergia or not all(p in disponibles for p in secuencia):
                return []
            return secuencia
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

    def _hacia(self, destino: Pos, ctx: Contexto) -> Optional[List[str]]:
        """Encargo 77: los giros para mirar a ``destino`` (vecina), según la ``Propiocepcion`` «yo»; None si no es vecina o
        no se sabe dónde se está o adónde se mira."""
        yo = ctx.onda.ev("Propiocepcion").get("yo")
        if yo is None:
            return None
        aqui = pos_de(yo.carga.get("ubicacion"))
        cara = _par((yo.carga.get("cuerpo") or {}).get("orientacion"))
        if aqui is None or cara is None or abs(destino[0] - aqui[0]) + abs(destino[1] - aqui[1]) != 1:
            return None
        return self.giros(cara, (destino[0] - aqui[0], destino[1] - aqui[1]))

    @property
    def suelta_donde_mira(self) -> bool:
        """Encargo 77 (D23, habilidad del cuerpo): con giro, soltar deja lo que se lleva en la casilla a la que se mira,
        así que el cuerpo puede girarse antes hacia una casilla libre. Con locomoción directa, no aplica."""
        return self.locomocion == "giro" and Verbo.SOLTAR.value in self.nombres

    def cabe_en_un_acto(self, cara: Pos, direccion: Pos) -> bool:
        """Encargo 77: si girarse hacia ``direccion`` y soltar caben en una Actuación (``max_sinergia``)."""
        giros = self.giros(cara, direccion)
        return giros is not None and len(giros) + 1 <= self.max_sinergia

    @property
    def coge_debajo(self) -> bool:
        """D23: si el cuerpo puede coger lo que está en su propia casilla (con locomoción directa, [do] sobre ella)."""
        return self.locomocion == "directa"

    def actos_sobre_cosa(self) -> List[Tuple[str, Verbo, Dict[str, Any]]]:
        """D23 (``Repertorio``): los actos que el cuerpo sabe hacer sobre una cosa vecina con las primitivas del mundo
        (``disponibles``, copia del montaje), como (nombre, verbo, datos). Tocarla (MOVER hacia ella) no está aquí: lo
        ofrece siempre el repertorio. Directa: coger ([do]). Giro: coger y usar, si el mundo declara su primitiva."""
        actos: List[Tuple[str, Verbo, Dict[str, Any]]] = []
        for nombre, verbo in (("coger", Verbo.COGER), ("usar", Verbo.USAR)):
            final = self.primitiva_del_verbo(verbo)
            if final is not None and (self.disponibles is None or final in self.disponibles):
                actos.append((nombre, verbo, {}))
        return actos

    def propias(self) -> Set[str]:
        """Encargo 85: las primitivas que este cuerpo ya sabe para qué son. Directa: moverse, interactuar, dormir y no hacer
        nada. Giro: las que declara el mundo al registrar el cuerpo (``primitivas``)."""
        if self.locomocion == "giro":
            return set(self.nombres.values())
        return {*MOVIMIENTOS.values(), INTERACTUAR, DORMIR, NADA}

    def recetas(self) -> List[str]:
        """Encargo 85: las recetas, las primitivas del mundo que este cuerpo no conoce (``propias``), en cualquier
        locomoción. El cuerpo las ejecuta con USAR (``datos["receta"]``) y no sabe qué hacen: cada nombre es un símbolo
        cerrado, que solo se compara por igualdad o pertenencia. Cuándo es posible una receta no lo sabe: lo descubre
        haciéndola."""
        if not self.disponibles:
            return []
        propias = self.propias()
        return sorted(p for p in self.disponibles if p not in propias)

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

    def primitiva_del_verbo(self, verbo: Verbo) -> Optional[str]:
        """La primitiva con la que el verbo actúa sobre la cosa: con giro, la que declara el mundo para ese verbo; directa,
        [do] para COMER, ATACAR y COGER. None si el verbo no actúa sobre una cosa de delante (USAR directa es una receta)."""
        if self.locomocion == "giro":
            return self.nombres.get(verbo.value) if verbo in INTERACCIONES else None
        return INTERACTUAR if verbo in (Verbo.COMER, Verbo.ATACAR, Verbo.COGER) else None

    def juicio(self, intencion: Pieza, primitivas: List[str], efecto: Efecto) -> Optional[str]:
        """Fase 1, paso 1: el juicio del efecto de COMER, COGER y USAR, en tres resultados (``JUICIOS``); los demás
        verbos, None (no se juzgan). Con lo medido en bruto (``Efecto.medidas``):

        - ``ejecutadas``: cuántas primitivas llegó a ejecutar el mundo (todas, si no lo dice);
        - ``delante_antes`` y ``delante_despues``: lo de delante (en bruto, con su ``clase``) justo antes de la última
          primitiva ejecutada y después de ella (None: nada delante). Si el mundo no lo mide, no se comprueba.

        NO EJECUTADA: no hubo primitivas, la del verbo no llegó a ejecutarse (sinergia cortada o fin del episodio) o, si
        el mundo lo mide, lo que había delante al ejecutarla no era la clase de la intención (la cosa se movió o
        desapareció). SIN EFECTO: se ejecutó sobre la cosa y no cambió nada observable. CON EFECTO: subió alguna
        constante vital (``delta`` > 0; las bajadas son el gasto que corre solo), cambió el inventario (las claves que el
        mundo mide como ``objetos``) o cambió la cosa de delante (la idea de cambio de ``requisito.py``: una puerta que se
        abre, algo que desaparece o cambia de estado). Qué efecto cuenta como evidencia de cada relación lo decide
        ``Proposiciones.aprender``."""
        verbo = intencion.carga["verbo"]
        if verbo not in (Verbo.COMER, Verbo.COGER, Verbo.USAR):
            return None
        m = efecto.medidas
        hechas = primitivas[: int(m.get("ejecutadas", len(primitivas)))]
        final = self.primitiva_del_verbo(verbo)
        if not hechas or (final is not None and hechas[-1] != final):
            return NO_EJECUTADA
        clase = str(intencion.carga.get("clase") or "")
        if final is not None and clase and "delante_antes" in m and (m["delante_antes"] or {}).get("clase") != clase:
            return NO_EJECUTADA
        antes = m.get("inventario_antes") or {}
        despues = m.get("inventario_despues") or {}
        vital = any(float(v) > 0.0 for v in efecto.delta.values())
        inventario = any(despues.get(k, 0) != antes.get(k, 0) for k in m.get("objetos") or ())
        cosa = "delante_antes" in m and "delante_despues" in m and m["delante_antes"] != m["delante_despues"]
        return CON_EFECTO if (vital or inventario or cosa) else SIN_EFECTO
