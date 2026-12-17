"""El cuerpo de la cámara operante (D10): un cuerpo sin espacio ni locomoción, que alcanza lo que tiene delante.

No da posiciones ni distancias (``Cuerpo`` por defecto: todo lo que percibe está ``junto``). Su capa motora (D9),
``MotorCamara``, traduce la intención decidida a una primitiva de la cámara, sin compartir código con el Motor de
cuadrícula:

- COMER, USAR y COGER sobre una cosa → ``morder_<r>``, ``empujar_<r>`` o ``agarrar_<r>``, con ``r`` la ranura en bruto de
  la cosa (``datos["ranura"]`` de su pieza ``Exterocepcion``). Una primitiva por Actuación.
- Lo demás (o una cosa sin ranura) → [] y el mundo no se toca.

**El juicio** (fase 1, paso 1; ``Motor.juicio``), en tres resultados, con lo medido en bruto por la cámara
(``Efecto.medidas``): NO EJECUTADA si no hubo primitiva, si la del verbo no llegó a ejecutarse o si lo que había en la
ranura al ejecutarla no era la clase de la intención; CON EFECTO si subió alguna constante vital, cambió el inventario o
cambió lo que había en la ranura; SIN EFECTO en el resto. La regla es la misma que la del cuerpo de cuadrícula, escrita
aquí para este cuerpo (el informe propone si debería vivir en la base).
"""

from typing import Any, Dict, List, Optional

from ida.nucleo.arquitectura import Contexto
from ida.nucleo.mundo import CON_EFECTO, NO_EJECUTADA, SIN_EFECTO, Cuerpo, Efecto, Motor
from ida.nucleo.pieza import Pieza
from ida.nucleo.vocabulario import Verbo

ACTO_DEL_VERBO: Dict[Verbo, str] = {Verbo.COMER: "morder", Verbo.USAR: "empujar", Verbo.COGER: "agarrar"}


class MotorCamara(Motor):
    """Una primitiva por Actuación: el acto del verbo sobre la ranura de la cosa."""

    @staticmethod
    def ranura(objetivo: str, ctx: Contexto) -> Optional[int]:
        e = ctx.onda.ev("Exterocepcion").get(objetivo)
        r = (e.carga.get("datos") or {}).get("ranura") if e is not None else None
        return int(r) if isinstance(r, int) and not isinstance(r, bool) else None

    def primitivas(self, intencion: Pieza, ctx: Contexto, disponibles: List[str]) -> List[str]:
        acto = ACTO_DEL_VERBO.get(intencion.carga["verbo"])
        r = self.ranura(str(intencion.carga.get("objetivo", "")), ctx) if acto is not None else None
        if acto is None or r is None:
            return []
        p = f"{acto}_{r}"
        return [p] if p in disponibles else []

    def actua_sobre_cosa(self, verbo: Verbo) -> bool:
        return verbo in ACTO_DEL_VERBO

    def juzgar(self, intencion: Pieza, primitivas: List[str], efecto: Efecto) -> bool:
        """Sin primitiva, fracaso; COMER solo es éxito si sube la alimentación; COGER, si algo entra en el inventario."""
        if not primitivas:
            return False
        verbo = intencion.carga["verbo"]
        if verbo == Verbo.COMER and not efecto.delta.get("alimentacion", 0.0) > 0.0:
            return False
        if verbo == Verbo.COGER:
            antes = efecto.medidas.get("inventario_antes") or {}
            despues = efecto.medidas.get("inventario_despues") or {}
            return any(float(despues.get(k, 0)) > float(antes.get(k, 0)) for k in despues)
        return True

    def juicio(self, intencion: Pieza, primitivas: List[str], efecto: Efecto) -> Optional[str]:
        verbo = intencion.carga["verbo"]
        acto = ACTO_DEL_VERBO.get(verbo)
        if acto is None:
            return None
        m = efecto.medidas
        hechas = primitivas[: int(m.get("ejecutadas", len(primitivas)))]
        if not hechas or not hechas[-1].startswith(acto + "_"):
            return NO_EJECUTADA
        clase = str(intencion.carga.get("clase") or "")
        if clase and "en_ranura_antes" in m and m["en_ranura_antes"] != clase:
            return NO_EJECUTADA
        vital = any(float(v) > 0.0 for v in efecto.delta.values())
        inventario = (m.get("inventario_antes") or {}) != (m.get("inventario_despues") or {})
        cosa = "en_ranura_antes" in m and "en_ranura_despues" in m and m["en_ranura_antes"] != m["en_ranura_despues"]
        return CON_EFECTO if (vital or inventario or cosa) else SIN_EFECTO


class CuerpoCamara(Cuerpo):
    """Sin espacio (``con_espacio`` False), sin Componentes ni sección de memoria propios; solo su Motor."""

    nombre = "camara"

    def __init__(self) -> None:
        self._motor = MotorCamara()

    def motor(self) -> Optional[Motor]:
        return self._motor

    def ubicacion_de(self, entidad: Any, ubicacion: str) -> Optional[str]:
        """Fase 2, paso 0b (D22): el «dónde» de una cosa de la cámara es su ranura (``datos["ranura"]``), como
        ``<ubicación>_ranura_<r>``, distinto de la ubicación propia (``actuador.sobre_que``). Con todo a proximidad 1,
        ``Localizacion`` no lo llama (lo cercano se anota en la ubicación propia): la conducta no cambia."""
        ranura = (getattr(entidad, "carga", None) or {}).get("datos", {}).get("ranura")
        if ranura is None:
            return None
        return f"{ubicacion}_ranura_{int(ranura)}"
