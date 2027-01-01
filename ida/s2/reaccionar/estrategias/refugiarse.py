"""Estrategia Refugiarse para S2."""

from typing import Optional, Tuple

from ida.nucleo.arquitectura import Contexto
from ida.nucleo.estrategia import Definicion, Propuesta
from ida.nucleo.memoria.susto import susto_de
from ida.nucleo.pieza import Pieza, acotar
from ida.nucleo.vocabulario import Verbo
from ida.s1.comun import _posicion, hacia_menos_riesgo
from ida.s1.interpretar.apetencia import intensidades
from ida.s2.comun import CANSANCIO, SEGURIDAD, _peligro
from ida.sistemas.piezas import lugares


class Refugiarse(Definicion):
    """Cansancio y Seguridad (antes ``Hogar``): el refugio que se valora, el hogar recordado. Volver a
    él con cansancio o peligro (≥ 0,4), por la vista o por la ruta del hipocampo, y descansar allí;
    con mucho cansancio y en calma también se descansa sin hogar (decisión 10).

    D24 (``Perfil.no_acostarse_con_necesidad``): no se acuesta si otra necesidad que algo del mundo satisface (con
    ``rasgo``) tiene más déficit que el cansancio. El sueño ineludible del Core no pasa por aquí y no cambia. Biología: el
    hambre retrasa el sueño (orexina; Yamanaka y colaboradores, 2003).

    D26 (``Perfil.dormir_a_salvo``): con el recuerdo del último susto (sección «susto», de ``Supervivencia``),
    - a salvo (ni reciente ni cercano, y sin peligro) se acuesta ya con cansancio ≥ 0,4 (``_a_salvo``);
    - si quiere dormir y el susto es reciente o su sitio está cerca, antes se aleja de allí (paso «apartarse», ``_salida``);
      si ningún paso lo aleja, no se aparta;
    - con un susto reciente no se acuesta, salvo con poca vitalidad (``Susto.quita_el_sueño``).

    D27 (``Perfil.riesgo_del_sitio``): si se acostaría aquí, antes va a un suelo cercano con mucho menos riesgo, si lo hay
    (paso «a mejor sitio», ``_mejor_sitio``), salvo con cansancio ≥ ``SIN_ESPERA``. Con hogar, solo en él, como siempre."""

    nombre = "refugiarse"
    impulsos = (CANSANCIO, SEGURIDAD)
    prioridad = 10
    SIN_ESPERA = 0.85   # el cansancio con el que ya duerme fuera del hogar (decisión 10) y, con D27, donde esté

    @staticmethod
    def _estado(ctx: Contexto) -> Tuple[float, float, Optional[str], str]:
        hogar = ctx.memoria.hogar() if ctx.perfil.hogar else None
        aqui = ctx.ubicacion()
        return _peligro(ctx), ctx.soma.cansancio(), hogar, aqui

    def _puerta(self, ctx: Contexto) -> Optional[Pieza]:
        peligro, cansancio, hogar, aqui = self._estado(ctx)
        if not (hogar and hogar != aqui and (cansancio >= 0.4 or peligro >= 0.4)):
            return None
        puerta = next((lugar for lugar in lugares(ctx) if lugar.id == hogar), None)
        if puerta is None and ctx.con_experiencia:
            salto = ctx.memoria.ruta(aqui, hogar)
            if salto:
                # El retorno por memoria espacial no debe pisar la huida si el lugar implica peligro
                umbral_p = 0.2 if peligro >= 0.4 else 0.8
                puerta = next((lugar for lugar in lugares(ctx) if lugar.id == salto and lugar.rasgo("peligro") < umbral_p), None)
        return puerta

    def _descansar(self, ctx: Contexto, impulso: str) -> bool:
        return self._se_acostaria(ctx, impulso) and self._mejor_sitio(ctx, impulso) is None

    def _mejor_sitio(self, ctx: Contexto, impulso: str) -> Optional[Pieza]:
        """D27: si se acostaría aquí, el lugar sin peligro que lleva a un suelo con mucho menos riesgo, o None."""
        _, cansancio, hogar, _ = self._estado(ctx)
        if hogar is not None or cansancio >= self.SIN_ESPERA or not self._se_acostaria(ctx, impulso):
            return None
        lugar = hacia_menos_riesgo(ctx)
        return lugar if lugar is not None and lugar.rasgo("peligro") < 0.5 else None

    def _se_acostaria(self, ctx: Contexto, impulso: str) -> bool:
        susto = susto_de(ctx.memoria)
        if susto is None:
            return self._con_sueño(ctx, impulso)
        if susto.quita_el_sueño(ctx.latido, ctx.soma.vitalidad):
            return False
        return self._a_salvo(ctx, impulso) or (self._con_sueño(ctx, impulso) and self._salida(ctx) is None)

    def _a_salvo(self, ctx: Contexto, impulso: str) -> bool:
        """D26: cansancio ≥ 0,4 sin peligro y sin un susto reciente ni cercano. Con hogar, solo en él, como siempre."""
        susto = susto_de(ctx.memoria)
        peligro, cansancio, hogar, aqui = self._estado(ctx)
        if susto is None or impulso != CANSANCIO or cansancio < 0.4 or peligro >= 0.3 or hogar not in (None, aqui):
            return False
        if susto.reciente(ctx.latido) or susto.cerca(ctx.espacio, ctx.espacio.posicion(aqui)):
            return False
        return not (ctx.perfil.no_acostarse_con_necesidad and self._otra_aprieta_mas(ctx))

    @staticmethod
    def _salida(ctx: Contexto) -> Optional[Pieza]:
        """D26: con un susto reciente o cercano, el lugar contiguo y sin peligro que más aleja de su sitio, o None."""
        susto, espacio = susto_de(ctx.memoria), ctx.espacio
        aqui = espacio.posicion(ctx.ubicacion())
        if susto is None or aqui is None or susto.lugar is None:
            return None
        if not (susto.reciente(ctx.latido) or susto.cerca(espacio, aqui)):
            return None
        mejor, lejos = None, espacio.distancia(aqui, susto.lugar)
        for lugar in lugares(ctx):
            pos = _posicion(ctx, lugar.id)
            if pos is None or lugar.rasgo("peligro") >= 0.5 or espacio.distancia(aqui, pos) != 1:
                continue
            d = espacio.distancia(pos, susto.lugar)
            if d is not None and lejos is not None and d > lejos:
                mejor, lejos = lugar, d
        return mejor

    def _apartarse(self, ctx: Contexto, impulso: str) -> bool:
        return self._salida(ctx) is not None and self._con_sueño(ctx, impulso)

    def _con_sueño(self, ctx: Contexto, impulso: str) -> bool:
        peligro, cansancio, hogar, aqui = self._estado(ctx)
        if not (impulso == CANSANCIO and cansancio >= 0.6 and peligro < 0.3 and (hogar is None or hogar == aqui or cansancio >= self.SIN_ESPERA)):
            return False
        return not (ctx.perfil.no_acostarse_con_necesidad and self._otra_aprieta_mas(ctx))

    @staticmethod
    def _otra_aprieta_mas(ctx: Contexto) -> bool:
        """D24: si una necesidad con ``rasgo`` tiene más déficit que el cansancio (los dos, de la interocepción)."""
        deficit = intensidades(ctx)
        cansancio = deficit.get(CANSANCIO, 0.0)
        return any(n.rasgo and deficit.get(n.nombre, 0.0) > cansancio for n in ctx.perfil.necesidades)

    def elegible(self, ctx: Contexto, impulso: str, intensidad: float) -> bool:
        return ctx.perfil.duerme and (self._apartarse(ctx, impulso) or self._se_acostaria(ctx, impulso) or self._puerta(ctx) is not None)

    def paso(self, ctx: Contexto, estrategia: Pieza) -> str:
        if self._apartarse(ctx, estrategia.carga["impulso"]):
            return "apartarse"
        if self._mejor_sitio(ctx, estrategia.carga["impulso"]) is not None:
            return "a mejor sitio"
        return "descansar" if self._descansar(ctx, estrategia.carga["impulso"]) else "volver"

    def actuar(self, ctx: Contexto, estrategia: Pieza) -> Optional[Propuesta]:
        peligro, cansancio, hogar, aqui = self._estado(ctx)
        if estrategia.carga.get("paso") == "descansar":
            return Propuesta(Verbo.DORMIR, aqui, acotar(0.4 + 0.5 * cansancio), 0.8,
                             "cansancio: dormir" + (" en el hogar" if hogar == aqui else ""))
        if estrategia.carga.get("paso") == "apartarse":
            salida = self._salida(ctx)
            if salida is None:
                return None
            return Propuesta(Verbo.MOVER, salida.id, acotar(0.4 + 0.5 * cansancio), 0.8, "alejarse antes de dormir", clase=salida.clase)
        if estrategia.carga.get("paso") == "a mejor sitio":
            sitio = self._mejor_sitio(ctx, estrategia.carga["impulso"])
            if sitio is None:
                return None
            return Propuesta(Verbo.MOVER, sitio.id, acotar(0.4 + 0.5 * cansancio), 0.8, "dormir en un suelo con menos riesgo", clase=sitio.clase)
        puerta = self._puerta(ctx)
        if puerta is None:
            return None
        return Propuesta(Verbo.MOVER, puerta.id, acotar(0.3 + 0.5 * max(cansancio, peligro * 0.7)), 0.7, "volver al hogar", clase=puerta.clase)
