"""Localización (D6, fase «vista»): la memoria de lo visto, dónde está cada clase (``Memoria.donde``).

Antes vivía en ``Organismo._aprender`` (paso 4, B1; fase 2, paso 0: se mueve sin cambiar la conducta). El Core recorre la
fase «vista» dentro de ``_aprender``, con experiencia, justo después de registrar la transición entre ubicaciones y antes
de la fase «cuerpo». Con la ubicación propia conocida:
- lo que está al alcance (proximidad de al menos 0,9), aquí;
- lo que se ve lejos, donde el cuerpo sabe que está (``Cuerpo.ubicacion_de``), la instancia más próxima de cada clase; lo
  que está al alcance manda sobre lo lejano de su clase. Sin cuerpo que lo sepa, solo lo que está al alcance;
- tras un éxito de COGER, COMER o USAR en el latido anterior, lo obtenido (o la clase sobre la que se actuó), aquí.
Los lugares (rasgo «lugar») no se anotan.

Orden: hasta la fase 2, paso 0, lo obtenido tras un éxito se anotaba después de la fase «cuerpo»; ahora, con todo lo
demás, antes de ella (una sola fase por Componente). Eso solo es equivalente mientras ningún Componente de cuerpo (fase
«cuerpo») lea o escriba ``Memoria.donde``. Si alguno llega a hacerlo, este orden cambia la conducta y hay que revisarlo.

Biología: la memoria de la posición de los objetos (corteza perirrinal y parahipocampal con el hipocampo; Postma y
colaboradores, 2008). Rasgo del arquetipo que la modula: ninguno (paso sin cambio de conducta).

D24 (``Perfil.formas_de_buscar``): es además el dueño de la sección «pistas» (``pistas.py``): cada ``CADA`` latidos, despierto,
cuenta qué terreno tiene cerca lo que sacia cada necesidad. Sin el interruptor la sección no existe y no cuenta nada.
"""

from typing import Any, Dict, Optional, Set, Tuple, cast

from ida.core.memoria.pistas import SECCION, Pistas
from ida.nucleo.arquitectura import Componente, Contexto
from ida.nucleo.mundo import Perfil
from ida.nucleo.onda import Onda
from ida.nucleo.vocabulario import Verbo


class Localizacion(Componente):
    tipo = "Localizacion"
    fase_plasticidad = "vista"   # D6: en ``Organismo._aprender``, con experiencia, antes de la fase «cuerpo»

    def activo(self, onda: Onda) -> bool:
        return False   # sin barridos: solo su gancho ``aprender``

    def seccion_memoria(self, perfil: Perfil) -> Optional[Tuple[str, Any]]:
        """D7 y D24: es el dueño de la sección «pistas», que solo existe con las formas de buscar."""
        return (SECCION, Pistas()) if perfil.formas_de_buscar else None

    def aprender(self, ctx: Contexto) -> None:
        if ctx.memoria.tiene_seccion(SECCION) and not ctx.soma.dormido and ctx.latido % Pistas.CADA == 0:
            cast(Pistas, ctx.memoria.seccion_propia(SECCION, type(self).__name__)).contar(ctx)
        ubicacion = ctx.ubicacion()
        if not ubicacion:
            return
        memoria = ctx.memoria
        cerca: Set[str] = set()
        lejos: Dict[str, Tuple[float, str]] = {}
        for e in ctx.onda.ev("Exterocepcion").values():
            if e.rasgo("lugar") >= 0.5:
                continue
            if e.rasgo("proximidad") >= 0.9:
                memoria.registrar_donde(e.clase, ubicacion, ctx.latido)
                cerca.add(e.clase)
                continue
            donde = ctx.espacio.ubicacion_de(e, ubicacion)
            if donde and e.rasgo("proximidad") > lejos.get(e.clase, (-1.0, ""))[0]:
                lejos[e.clase] = (e.rasgo("proximidad"), donde)
        for clase, (_, donde) in lejos.items():
            if clase not in cerca:
                memoria.registrar_donde(clase, donde, ctx.latido)
        previa = ctx.onda.ei("Accion").get("Accion")
        if previa is None:
            return
        c = previa.carga
        if bool(c.get("exito")) and c["verbo"] in (Verbo.COGER, Verbo.COMER, Verbo.USAR):
            clase_obj = c.get("obtenido") or c.get("clase") or ""
            if clase_obj:
                memoria.registrar_donde(clase_obj, ubicacion, ctx.latido)
