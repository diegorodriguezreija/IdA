"""Modos de exploración con rumbo persistente y sin repetir (fase 3, subpaso 3.1).

Diseño: ``datos/evaluacion/fase3_exploracion/DISENO.md`` (secciones B.1 y B.4).
Selector general de modo (M0–M4) que modula el desplazamiento exploratorio tanto en
``Explorar`` (mundos con ``Verbo.ESPERAR``) como en ``SeguirEnMovimiento`` (mundos sin
``Verbo.ESPERAR``), sin nombrar mundos ni clases (D20) y sin crear Componentes ni
estrategias nuevos (D18).

Con ``MODOS_EXPLORACION = False``, el módulo no altera ninguna decisión (equivalencia
exacta con ``main``).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple
from weakref import WeakKeyDictionary

from ida.nucleo.arquitectura import Contexto
from ida.nucleo.memoria import Memoria
from ida.nucleo.pieza import Pieza
from ida.nucleo.vocabulario import Verbo
from ida.s1.sentir.valoracion import Valoracion
from ida.sistemas.motivacion import CALMA_HAMBRE, CALMA_PELIGRO, UMBRAL_NECESIDAD, peligro_presente

# Interruptor de ablación (DISENO.md, B.5)
MODOS_EXPLORACION: bool = True

# Umbrales reutilizados de IdA (D18, 0 parámetros nuevos):
# - M0 (seguridad): peligro >= CALMA_PELIGRO (0,3, motivacion.py)
# - M1 -> M3: urgencia >= UMBRAL_NECESIDAD (0,3, motivacion.py)
# - M3 -> M4: urgencia > CALMA_HAMBRE (0,6, motivacion.py)
# - Inhibición de retorno: int(Valoracion.OLVIDO_NOVEDAD) (50, valoracion.py)
# - Radio M1 (patrulla): round(Perfil.escala.alcance_gradiente / 2) (8)
# - Radio M2 (ARS): Perfil.escala.margen_lugar (3)
U_MODO_MEDIO: float = UMBRAL_NECESIDAD
U_MODO_ALTO: float = CALMA_HAMBRE
VENTANA_RECIENTES: int = int(Valoracion.OLVIDO_NOVEDAD)

# Parámetros nuevos del subpaso 3.1 (fijados antes de medir; justificados en DISENO_3_1.md)
W_ARS: int = 12                         # latidos de búsqueda local tras hallazgo (M2)
L_BUCLE: int = 25                       # pasos de excursión antes de girar en M3
P_GIRO_M1: float = 0.35                 # probabilidad de giro en patrulla local (M1)
P_GIRO_M2: float = 0.75                 # probabilidad de giro en búsqueda restringida (M2/ARS)
P_GIRO_M3: float = 0.15                 # probabilidad de cambio de rumbo en M3
P_GIRO_M4: float = 0.05                 # probabilidad de cambio de rumbo en M4

Pos2D = Tuple[int, int]


@dataclass
class _EstadoExploracion:
    """Estado efímero por vida para persistencia de rumbo, ancla y hallazgo reciente."""

    ultimo_latido: int = -1
    ancla: Optional[Pos2D] = None
    ultimo_hallazgo: int = -10**9
    pos_hallazgo: Optional[Pos2D] = None
    rumbo: Optional[Pos2D] = None
    pasos_bucle: int = 0
    ultima_pos: Optional[Pos2D] = None
    visitadas: Dict[Pos2D, int] = field(default_factory=dict)


_ESTADOS: WeakKeyDictionary[Memoria, _EstadoExploracion] = WeakKeyDictionary()


def _pos2d(ctx: Contexto, ubicacion: str) -> Optional[Pos2D]:
    p = ctx.espacio.posicion(ubicacion)
    if isinstance(p, tuple) and len(p) == 2 and all(isinstance(v, (int, float)) for v in p):
        return (int(p[0]), int(p[1]))
    return None


def _distancia(ctx: Contexto, a: Pos2D, b: Pos2D) -> float:
    """Distancia espacial delegada al cuerpo (C1)."""
    d = ctx.espacio.distancia(a, b)
    if d is not None:
        return float(d)
    return float(abs(a[0] - b[0]) + abs(a[1] - b[1]))


def _estado(ctx: Contexto) -> _EstadoExploracion:
    est = _ESTADOS.get(ctx.memoria)
    if est is None or ctx.latido < est.ultimo_latido:
        est = _EstadoExploracion()
        _ESTADOS[ctx.memoria] = est
    return est


def _hubo_hallazgo(ctx: Contexto) -> bool:
    """Detecta un hallazgo reciente de forma general (sin nombrar mundos ni clases):
    subida de una constante de necesidad con ``rasgo`` (p. ej. comer/beber) o ``COGER``
    con éxito y objeto obtenido en el latido anterior."""
    constantes_rasgo = {k for n in ctx.perfil.necesidades if n.rasgo for k in n.constantes}
    prev = ctx.onda.ei("Accion").get("Accion")
    if prev is not None:
        c = prev.carga
        delta = c.get("delta") or {}
        if any(float(delta.get(k, 0.0)) > 0.0 for k in constantes_rasgo):
            return True
        if c.get("exito") and c.get("verbo") == Verbo.COGER and c.get("obtenido"):
            return True
    for k, p in ctx.onda.ev("Interocepcion").items():
        if k in constantes_rasgo and float(p.carga.get("delta", 0.0)) > 0.0:
            return True
    return False


def _actualizar_estado(ctx: Contexto, aqui: Pos2D) -> _EstadoExploracion:
    est = _estado(ctx)
    if est.ultimo_latido == ctx.latido:
        return est
    est.ultimo_latido = ctx.latido
    if est.ancla is None:
        est.ancla = aqui
    if ctx.perfil.hogar and ctx.memoria.activa:
        h = ctx.memoria.hogar()
        if h:
            ph = _pos2d(ctx, h)
            if ph is not None:
                est.ancla = ph
    if est.ultima_pos is not None and est.ultima_pos != aqui:
        dx = aqui[0] - est.ultima_pos[0]
        dy = aqui[1] - est.ultima_pos[1]
        if abs(dx) + abs(dy) == 1:
            est.rumbo = (dx, dy)
            est.pasos_bucle += 1
    est.ultima_pos = aqui
    est.visitadas[aqui] = ctx.latido
    if _hubo_hallazgo(ctx):
        est.ultimo_hallazgo = ctx.latido
        est.pos_hallazgo = aqui
        est.ancla = aqui
        est.pasos_bucle = 0
    return est


def modo_actual(ctx: Contexto, urgencia: float, est: _EstadoExploracion) -> str:
    """Devuelve el modo de exploración vigente: ``M0``, ``M1``, ``M2``, ``M3`` o ``M4``."""
    if ctx.soma.dormido or peligro_presente(ctx) >= CALMA_PELIGRO:
        return "M0"
    if ctx.latido - est.ultimo_hallazgo <= W_ARS:
        return "M2"
    if urgencia < U_MODO_MEDIO:
        return "M1"
    if urgencia <= U_MODO_ALTO + 1e-9:
        return "M3"
    return "M4"


def _recencia(est: _EstadoExploracion, pos: Pos2D, latido: int) -> int:
    ult = est.visitadas.get(pos)
    return 10**6 if ult is None else max(0, latido - ult)


def _elegir_m1(
    ctx: Contexto,
    est: _EstadoExploracion,
    aqui: Pos2D,
    opciones: List[Tuple[Pieza, Pos2D, Pos2D]],
) -> Pieza:
    """M1 (patrulla local): mantenerse dentro de ``R_PATRULLA`` del ancla y evitar repetir."""
    ancla = est.ancla or aqui
    r_patrulla = max(3, int(round(ctx.perfil.escala.alcance_gradiente / 2.0)))
    if _distancia(ctx, aqui, ancla) >= r_patrulla:
        d_min = min(_distancia(ctx, pos, ancla) for _, pos, _ in opciones)
        acercan = [op for op in opciones if _distancia(ctx, op[1], ancla) == d_min]
        mejor_rec = max(_recencia(est, pos, ctx.latido) for _, pos, _ in acercan)
        top = [p for p, pos, _ in acercan if _recencia(est, pos, ctx.latido) == mejor_rec]
        return top[0] if len(top) == 1 else ctx.azar.eleccion(top)
    dentro = [op for op in opciones if _distancia(ctx, op[1], ancla) <= r_patrulla] or opciones
    # En patrulla, girar con frecuencia y preferir casillas menos recientes
    sin_repetir = [op for op in dentro if _recencia(est, op[1], ctx.latido) > 4] or dentro
    if est.rumbo is not None and ctx.azar.probabilidad(P_GIRO_M1):
        giros = [op for op in sin_repetir if op[2] != est.rumbo]
        if giros:
            sin_repetir = giros
    mejor_rec = max(_recencia(est, pos, ctx.latido) for _, pos, _ in sin_repetir)
    top = [p for p, pos, _ in sin_repetir if _recencia(est, pos, ctx.latido) == mejor_rec]
    return top[0] if len(top) == 1 else ctx.azar.eleccion(top)


def _elegir_m2(
    ctx: Contexto,
    est: _EstadoExploracion,
    aqui: Pos2D,
    opciones: List[Tuple[Pieza, Pos2D, Pos2D]],
) -> Pieza:
    """M2 (ARS): giros cerrados alrededor del punto de hallazgo."""
    centro = est.pos_hallazgo or est.ancla or aqui
    r_ars = max(2, int(ctx.perfil.escala.margen_lugar))
    cerca = [op for op in opciones if _distancia(ctx, op[1], centro) <= r_ars]
    if not cerca:
        d_min = min(_distancia(ctx, pos, centro) for _, pos, _ in opciones)
        cerca = [op for op in opciones if _distancia(ctx, op[1], centro) == d_min]
    if est.rumbo is not None:
        # Favorecer giros de 90 grados (o vuelta si no queda otra) frente a seguir recto
        giros = [op for op in cerca if op[2] != est.rumbo]
        if giros and ctx.azar.probabilidad(P_GIRO_M2):
            cerca = giros
    mejor_rec = max(_recencia(est, pos, ctx.latido) for _, pos, _ in cerca)
    top = [p for p, pos, _ in cerca if _recencia(est, pos, ctx.latido) == mejor_rec]
    return top[0] if len(top) == 1 else ctx.azar.eleccion(top)


def _elegir_persistente(
    ctx: Contexto,
    est: _EstadoExploracion,
    aqui: Pos2D,
    opciones: List[Tuple[Pieza, Pos2D, Pos2D]],
    *,
    p_giro: float,
    bucle: bool,
    frontera_id: Optional[str],
) -> Pieza:
    """M3 (bucle con rumbo persistente) y M4 (dispersión casi recta)."""
    ancla = est.ancla or aqui
    if bucle and est.pasos_bucle >= L_BUCLE:
        est.pasos_bucle = 0
        if est.rumbo is not None:
            rx, ry = est.rumbo
            rotados = [(-ry, rx), (ry, -rx)]
            candidatos_rot = [op for op in opciones if op[2] in rotados]
            if candidatos_rot:
                elegido = ctx.azar.eleccion(candidatos_rot)
                est.rumbo = elegido[2]
                return elegido[0]

    # Si no toca girar, mantener el rumbo si sigue libre y no fue visitado justo ahora
    if est.rumbo is not None and not ctx.azar.probabilidad(p_giro):
        recto = [op for op in opciones if op[2] == est.rumbo]
        if recto and _recencia(est, recto[0][1], ctx.latido) > 2:
            return recto[0][0]

    # Evitar dar media vuelta si hay otras salidas
    opuesto = (-est.rumbo[0], -est.rumbo[1]) if est.rumbo is not None else None
    sin_vuelta = [op for op in opciones if op[2] != opuesto] or opciones

    # Preferir casillas no visitadas recientemente (inhibición de retorno real)
    nuevas = [op for op in sin_vuelta if _recencia(est, op[1], ctx.latido) > VENTANA_RECIENTES]
    pool = nuevas or sin_vuelta

    if not bucle:
        # M4 (dispersión): alejarse del ancla y maximizar terreno nuevo
        d_max = max(_distancia(ctx, pos, ancla) for _, pos, _ in pool)
        lejos = [op for op in pool if _distancia(ctx, op[1], ancla) == d_max]
        mejor_rec = max(_recencia(est, pos, ctx.latido) for _, pos, _ in lejos)
        top = [op for op in lejos if _recencia(est, op[1], ctx.latido) == mejor_rec]
        elegido = top[0] if len(top) == 1 else ctx.azar.eleccion(top)
        est.rumbo = elegido[2]
        return elegido[0]

    # M3: si la frontera del mapa coincide con un candidato no repetido, seguirla; si no, elegir el más nuevo
    if frontera_id is not None:
        front = [op for op in pool if op[0].id == frontera_id]
        if front:
            est.rumbo = front[0][2]
            return front[0][0]
    mejor_rec = max(_recencia(est, pos, ctx.latido) for _, pos, _ in pool)
    top = [op for op in pool if _recencia(est, op[1], ctx.latido) == mejor_rec]
    elegido = top[0] if len(top) == 1 else ctx.azar.eleccion(top)
    est.rumbo = elegido[2]
    return elegido[0]


def elegir_paso_modo(
    ctx: Contexto,
    candidatos: Sequence[Pieza],
    urgencia: float,
    *,
    usar_frontera: bool = True,
) -> Tuple[Optional[Pieza], Optional[str]]:
    """Elige el siguiente lugar según el modo de exploración vigente (M0–M4).

    Devuelve ``(pieza, modo)``, o ``(None, None)`` si el interruptor está apagado o el
    mundo no tiene posiciones 2D (dejando intacta la conducta de ``main``).
    """
    if not MODOS_EXPLORACION:
        return None, None
    aqui = _pos2d(ctx, ctx.ubicacion())
    if aqui is None:
        return None, None
    seguros = [l for l in candidatos if l.rasgo("peligro") < 0.5]
    opciones: List[Tuple[Pieza, Pos2D, Pos2D]] = []
    for l in seguros:
        pos = _pos2d(ctx, l.id)
        if pos is None:
            continue
        dx, dy = pos[0] - aqui[0], pos[1] - aqui[1]
        if abs(dx) + abs(dy) == 1:
            opciones.append((l, pos, (dx, dy)))
    if not opciones:
        return None, None

    est = _actualizar_estado(ctx, aqui)
    modo = modo_actual(ctx, urgencia, est)
    ctx.onda.notas["modo_exploracion"] = modo
    if modo == "M0":
        return None, "M0"
    if modo == "M1":
        return _elegir_m1(ctx, est, aqui, opciones), "M1"
    if modo == "M2":
        return _elegir_m2(ctx, est, aqui, opciones), "M2"
    frontera = ctx.espacio.ir_a_la_frontera(ctx) if (usar_frontera and ctx.con_experiencia) else None
    if modo == "M3":
        return _elegir_persistente(ctx, est, aqui, opciones, p_giro=P_GIRO_M3, bucle=True, frontera_id=frontera), "M3"
    return _elegir_persistente(ctx, est, aqui, opciones, p_giro=P_GIRO_M4, bucle=False, frontera_id=frontera), "M4"
