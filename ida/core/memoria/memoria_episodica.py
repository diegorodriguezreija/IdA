"""Memoria episódica (D6, fase «general»; D7, dueño de la sección «episodios»; fase 2, paso 3).

Registra cada suceso (``ida/nucleo/memoria/episodios.py``): la acción anterior sobre una pieza (su ``objetivo`` y su
``clase``) y cómo salió, con el juicio que el Core acaba de hacer en ``Memoria.aprender`` (``ctx.extra["aprendizaje"]``), sin
repetirlo: ``dañino`` si confirmó PELIGROSO, ``valioso`` si fue ``valioso()`` y ``nulo`` si fue ``sin_valor()``. Una acción
que el Core no juzga no deja episodio. Corre después de ``_aprender``, en cada latido:
- antes de registrar, actualiza las marcas de «vuelto a ver» con lo percibido (``datos["pos"]``) y el campo visual
  (``espacio.percibidas``). La posición del episodio es la que tenía la pieza en el latido anterior, al decidir;
- caducan los sucesos de más de 150 latidos;
- dormido no percibe ni registra, pero los episodios **se conservan**: lo que vacía el sueño es la memoria de trabajo.

No copia nada de la memoria de trabajo: las dos leen el mismo juicio. Si copiara, heredaría sus desplazamientos.

Quién la lee: ``Valoracion`` (S1 · Sentir), para el orden entre candidatos y nunca para el umbral: v + (1 − v)·a, con a el
máximo de la activación de trabajo y de la episódica.

Biología: memoria de un solo ensayo de qué, dónde y cuándo (Clayton y Dickinson, 1998, arrendajos); el «cuándo» es aquí solo
recencia. La competición entre recuerdos de una misma clave es la sobrecarga de la clave (Watkins y Watkins, 1975). Rasgo del
arquetipo que la modula: ninguno. Sin parámetros nuevos (150 latidos y 256 sucesos ya existían). Ablación: ``ACTIVA`` = False
(no registra nada; la conducta es la de antes del paso). Diseño: ``datos/evaluacion/fase2_paso3/DISENO.md``.
"""

from typing import Any, Dict, Optional, Tuple, cast

from ida.nucleo.arquitectura import Componente, Contexto
from ida.nucleo.memoria.episodios import DANINO, NULO, VALIOSO, Episodio, Episodios
from ida.nucleo.mundo import Perfil
from ida.nucleo.onda import Onda
from ida.nucleo.vocabulario import Relacion

SECCION = "episodios"


class MemoriaEpisodica(Componente):
    tipo = "MemoriaEpisodica"
    fase_plasticidad = "general"   # D6: tras el juicio del efecto del Core (``_aprender``), en cada latido, también dormido

    ACTIVA = True
    MEMORIA_POR_NECESIDAD = True   # fase 3: guarda qué necesidades subieron y filtra valoración/recordar por necesidad

    def __init__(self) -> None:
        super().__init__()
        self._antes: Dict[str, Tuple[str, Any]] = {}   # lo percibido en el latido anterior: id -> (clase, posición)

    def activo(self, onda: Onda) -> bool:
        return False   # sin barridos: solo su gancho ``aprender``

    def seccion_memoria(self, perfil: Perfil) -> Optional[Tuple[str, Any]]:
        """D7: es el dueño de la sección «episodios»."""
        return SECCION, Episodios()

    def aprender(self, ctx: Contexto) -> None:
        if not self.ACTIVA or not ctx.memoria.tiene_seccion(SECCION):
            return
        almacen = cast(Episodios, ctx.memoria.seccion_propia(SECCION, self.__class__.__name__))
        almacen.caducar(ctx.latido)
        if ctx.soma.dormido:
            self._antes = {}
            return
        ahora: Dict[str, Tuple[str, Any]] = {}
        for p in ctx.onda.ev("Exterocepcion").values():
            pos = p.carga.get("datos", {}).get("pos")
            ahora[p.id] = (str(p.carga.get("clase", "")), tuple(pos) if isinstance(pos, (list, tuple)) else None)
        if len(almacen):
            yo = ctx.onda.ev("Propiocepcion").get("yo")
            campo = ctx.espacio.percibidas(yo.carga.get("cuerpo")) if ctx.espacio.con_espacio and yo is not None else None
            almacen.ver(ahora, campo or ())
        antes, self._antes = self._antes, ahora
        ap = ctx.extra.get("aprendizaje")
        previa = ctx.onda.ei("Accion").get("Accion")
        if ap is None or previa is None:
            return
        objetivo, clase = str(previa.carga.get("objetivo") or ""), str(previa.carga.get("clase") or "")
        if not objetivo or not clase:
            return
        if clase in ap.peligrosos:
            resultado = DANINO
        elif any(c == clase for c, _ in ap.sin_valor):
            resultado = NULO
        elif any(c == clase for c, _ in ap.valiosos):
            resultado = VALIOSO
        else:
            return
        pos = antes.get(objetivo, ahora.get(objetivo, (clase, None)))[1]
        necs = tuple(ap.subieron) if self.MEMORIA_POR_NECESIDAD else ()
        almacen.registrar(Episodio(objetivo, clase, previa.carga.get("verbo"), Relacion.NUTRITIVO, pos, ctx.latido, resultado, necs))
