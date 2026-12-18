"""Memoria de trabajo (D6, fase «general»; D7, dueño de la sección «activo»; fase 2, paso 2).

Mantiene lo activo: por el id de la pieza que lo evocó, el efecto valioso reciente (``ida/nucleo/memoria/activo.py``).
No juzga el efecto: lee el juicio que el Core acaba de hacer en ``Memoria.aprender`` (``ctx.extra["aprendizaje"]``, las
clases a las que aplicó ``valioso()``, ``sin_valor()`` y la confirmación de PELIGROSO). Corre en la fase «general», que
el Core recorre después de ``_aprender`` en cada latido, también dormido. Con la Acción anterior (su ``objetivo``, el id
de la pieza, y su ``clase``):
- efecto valioso sobre esa clase, sin daño: entrada nueva o refresco (pasa a ser la más reciente); con el almacén lleno,
  sale la menos reciente;
- efecto nulo sobre esa clase (``sin_valor``): borra la entrada de esa pieza;
- dormido: vacía el almacén (la memoria de trabajo no sobrevive al sueño; lo que deba sobrevivir es lo consolidado);
- una pieza que se ve con otra clase que la que evocó su entrada: la borra (``Valoracion`` ya no la aplica);
- iteración de diseño 2 (DISENO, H.5 y H.11), el borrado reaferente: ver la pieza de una entrada la marca con su posición
  (``datos["pos"]``); una entrada marcada cuya posición está en el campo visual (``espacio.percibidas``) sin su pieza se
  borra. Registrar o refrescar quita la marca: que desaparezca lo que uno acaba de comer lo causa la propia acción, y no
  borra (reaferencia: von Holst y Mittelstaedt, 1950; la copia eferente de ``Anticipacion``, DISENO_COMPONENTES).

Quién la lee: ``Valoracion`` (S1 · Sentir), en el ``nutritivo`` de cada cosa: v + (1 − v)·a (solo NUTRITIVO en este
paso). En los mundos que entregan ``nutritivo`` hecho (``Perfil.rasgos_declarados``) se guarda y no se lee.

Capacidad: ``Regulacion.AMPLITUD_ACCION`` (4; D14), atada a propósito: una sola constante del foco (Cowan, 2001) que
gobierna el foco de la etapa de Actuar y la capacidad de la memoria de trabajo (``docs/PENDIENTES.md``, F2-3).

Biología: la actividad persistente de la corteza prefrontal que mantiene durante la demora lo recién relevante
(Funahashi, Bruce y Goldman-Rakic, 1989); lo mantenido sesga la competición entre estímulos a su favor (Desimone y Duncan,
1995). Rasgo del arquetipo que la modula: ninguno. Ablación: ``ACTIVA`` = False (no registra nada; la conducta es la de
antes del paso). Diseño: ``datos/evaluacion/fase2_paso2/DISENO.md``, partes C y F.
"""

from typing import Any, List, Optional, Tuple, cast

from ida.core.regulacion import Regulacion
from ida.nucleo.arquitectura import Componente, Contexto
from ida.nucleo.memoria.activo import Activo
from ida.nucleo.mundo import Perfil
from ida.nucleo.onda import Onda
from ida.nucleo.pieza import Pieza
from ida.nucleo.vocabulario import Relacion

SECCION = "activo"


class MemoriaTrabajo(Componente):
    tipo = "MemoriaTrabajo"
    fase_plasticidad = "general"   # D6: tras el juicio del efecto del Core (``_aprender``), en cada latido, también dormido

    ACTIVA = True
    CAPACIDAD = Regulacion.AMPLITUD_ACCION

    def activo(self, onda: Onda) -> bool:
        return False   # sin barridos: solo su gancho ``aprender``

    def seccion_memoria(self, perfil: Perfil) -> Optional[Tuple[str, Any]]:
        """D7: es el dueño de la sección «activo»."""
        return SECCION, Activo(self.CAPACIDAD)

    @staticmethod
    def _reaferente(ctx: Contexto, almacen: Activo, percibidas: List[Pieza]) -> None:
        """El borrado reaferente: marca las entradas cuya pieza se ve (con su posición) y borra las marcadas cuya
        posición está en el campo visual sin su pieza. Sin espacio o sin campo visual, solo marca."""
        for p in percibidas:
            pos = p.carga.get("datos", {}).get("pos")
            almacen.ver(p.id, tuple(pos) if isinstance(pos, (list, tuple)) else None)
        espacio = ctx.espacio
        yo = ctx.onda.ev("Propiocepcion").get("yo")
        if not espacio.con_espacio or yo is None:
            return
        campo = espacio.percibidas(yo.carga.get("cuerpo"))
        if campo:
            for id in almacen.ausentes(campo, {p.id for p in percibidas}):
                almacen.borrar(id)

    def aprender(self, ctx: Contexto) -> None:
        if not self.ACTIVA or not ctx.memoria.tiene_seccion(SECCION):
            return
        almacen = cast(Activo, ctx.memoria.seccion_propia(SECCION, self.__class__.__name__))
        if ctx.soma.dormido:
            almacen.vaciar()
            return
        if len(almacen):   # regla b): una pieza vista con otra clase que la de su entrada
            percibidas = list(ctx.onda.ev("Exterocepcion").values())
            vistas = {p.id: str(p.carga.get("clase", "")) for p in percibidas}
            for id in almacen.de_otra_clase(vistas):
                almacen.borrar(id)
            self._reaferente(ctx, almacen, percibidas)
        ap = ctx.extra.get("aprendizaje")
        previa = ctx.onda.ei("Accion").get("Accion")
        if ap is None or previa is None:
            return
        objetivo, clase = str(previa.carga.get("objetivo") or ""), str(previa.carga.get("clase") or "")
        if not objetivo or not clase:
            return
        if any(c == clase for c, _ in ap.sin_valor):
            almacen.borrar(objetivo)
        elif any(c == clase for c, _ in ap.valiosos) and clase not in ap.peligrosos:
            almacen.registrar(objetivo, clase, Relacion.NUTRITIVO, ctx.latido)
