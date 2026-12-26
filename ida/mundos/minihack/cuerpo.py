"""El cuerpo de MiniHack: el cuerpo cuadrícula de Crafter (locomoción directa) con un acto más, USAR sobre una cosa.

Con locomoción directa, el motor del cuerpo cuadrícula (``ida/cuerpos/cuadricula/motor.py``) solo traduce USAR como
receta (una primitiva con el nombre del objetivo), y ``actua_sobre_cosa(USAR)`` es False. En KeyRoom hay que usar la llave
sobre la puerta: MiniHack ofrece una sola primitiva para eso, ``apply``, y su propio ``step``
(``minihack/envs/keyroom.py``, ``MiniHackKeyDoor.step``) elige la llave del inventario, la dirección de la puerta cerrada
vecina y confirma. Aquí, sin tocar la base, el motor traduce USAR sobre una cosa vecina como los otros actos sobre una cosa
de la locomoción directa: [mirar hacia ella si no la mira] + [apply]. Es un coste declarado de la prueba de generalidad
(el motor de la cuadrícula no tenía este acto con locomoción directa). No es un Componente ni decide nada: traduce.

Con el contrato 2 (regla 7 del adaptador, encargo 68), USAR con un acto en ``datos["acto"]`` es ese acto hacia la cosa
vecina: «abrir» → ``open_<dir>`` y «golpear» → ``kick_<dir>``, una primitiva con la dirección (el adaptador contesta
si el juego la pregunta), sin girarse antes. Sin acto, ``apply`` como siempre.

Solo se monta donde el mundo tiene ``apply`` (KeyRoom) o algún acto dirigido; en las demás tareas el cuerpo es el
cuadrícula de siempre.
"""

from typing import Any, Dict, List, Optional, Set, Tuple

from ida.cuerpos.cuadricula import Cuadricula
from ida.cuerpos.cuadricula.geometria import pos_de
from ida.cuerpos.cuadricula.motor import MOVIMIENTOS, MotorCuadricula, _par
from ida.nucleo.arquitectura import Contexto
from ida.nucleo.pieza import Pieza
from ida.nucleo.vocabulario import Verbo

APLICAR = "apply"
ACTOS = {"abrir": "open", "golpear": "kick"}   # acto de USAR (``datos["acto"]``) -> prefijo de la primitiva dirigida
DIRECCION = {d: nombre.split("_", 1)[1] for d, nombre in MOVIMIENTOS.items()}   # (dx, dy) -> up, down, left, right


class MotorMiniHack(MotorCuadricula):
    """Locomoción directa más USAR sobre una cosa vecina = [mirar hacia ella si no la mira] + [apply]."""

    def __init__(self, max_sinergia: int = 2) -> None:
        super().__init__(max_sinergia, "directa")

    def primitivas(self, intencion: Pieza, ctx: Contexto, disponibles: List[str]) -> List[str]:
        if intencion.carga["verbo"] != Verbo.USAR:
            return super().primitivas(intencion, ctx, disponibles)
        acto = (intencion.carga.get("datos") or {}).get("acto")
        if acto is not None and acto not in ACTOS:
            return []
        if acto is None and APLICAR not in disponibles:
            return []
        yo = ctx.onda.ev("Propiocepcion").get("yo")
        aqui = pos_de(yo.carga.get("ubicacion")) if yo is not None else None
        destino = self.posicion(str(intencion.carga.get("objetivo", "")), ctx)
        if yo is None or aqui is None or destino is None or abs(destino[0] - aqui[0]) + abs(destino[1] - aqui[1]) != 1:
            return []
        direccion = (destino[0] - aqui[0], destino[1] - aqui[1])
        if acto is not None:
            dirigida = f"{ACTOS[acto]}_{DIRECCION[direccion]}"
            return [dirigida] if dirigida in disponibles else []
        cara = _par((yo.carga.get("cuerpo") or {}).get("orientacion"))
        secuencia = ([] if cara == direccion else [MOVIMIENTOS[direccion]]) + [APLICAR]
        return secuencia[: self.max_sinergia]

    def propias(self) -> Set[str]:
        """Aplicar, abrir y golpear son actos de este cuerpo, no recetas."""
        return super().propias() | {APLICAR} | {f"{a}_{d}" for a in ACTOS.values() for d in DIRECCION.values()}

    def actua_sobre_cosa(self, verbo: Verbo) -> bool:
        return verbo == Verbo.USAR or super().actua_sobre_cosa(verbo)

    def actos_sobre_cosa(self) -> List[Tuple[str, Verbo, Dict[str, Any]]]:
        """D23: los de la cuadrícula directa (coger; usar si la tarea trae ``apply``, ``primitiva_del_verbo``) y, con
        las primitivas que trae la tarea, abrir (``open_<dir>``) y golpear (``kick_<dir>``)."""
        actos = super().actos_sobre_cosa()
        hay = self.disponibles or []
        for acto, prefijo in ACTOS.items():
            if any(p.startswith(prefijo + "_") for p in hay):
                actos.append((acto, Verbo.USAR, {"acto": acto}))
        return actos

    def primitiva_del_verbo(self, verbo: Verbo) -> Optional[str]:
        return APLICAR if verbo == Verbo.USAR else super().primitiva_del_verbo(verbo)


class CuerpoMiniHack(Cuadricula):
    """El cuerpo cuadrícula con ``MotorMiniHack`` (solo en las tareas con ``apply``)."""

    def __init__(self, max_sinergia: int = 2) -> None:
        super().__init__(max_sinergia=max_sinergia)
        self._motor = MotorMiniHack(max_sinergia)
