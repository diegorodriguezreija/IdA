"""Repertorio (D23, núcleo v2): los actos que el cuerpo cuadrícula puede hacer en este latido, todos, sin filtrar por si
«sirven», y los rasgos de la situación con los que se aprende su valor.

Una sola pieza ``Repertorio`` por latido, en ``CORE.Sentir`` (exenta), después de los sensores del Core: lee solo piezas
(la ``Propiocepcion`` «yo» y las ``Exterocepcion``) y lo que el cuerpo recuerda de esta vida. Cada acto lleva su verbo,
su objetivo y su clase, listos para el Motor:

- **recorrer**, siempre: un paso hacia la casilla libre no pisada más cercana que toque alguna casilla nunca vista (si no
  queda ninguna, hacia la no pisada más cercana) el 80 % de las veces (``RECORRER_NUEVO``); el resto, a una casilla
  vecina al azar. La curiosidad busca información, no movimiento (encargo 70);
- **ir hacia** cada clase de cosa percibida o recordada en esta vida: un paso del camino más corto;
- **alejarse** de cada clase con el rasgo ``agente``;
- **tocar**, y los actos del cuerpo sobre una cosa (coger, usar, abrir, golpear: los que el Motor sabe hacer con las
  primitivas del mundo, ``MotorCuadricula.actos_sobre_cosa``), por cada clase contigua; **coger** lo que hay debajo
  del cuerpo si el cuerpo puede (locomoción directa);
- **comer** cada clase contigua, si el mundo tiene ese verbo, sin filtrar por si alimenta (encargo 70);
- **soltar**, si lleva algo; con un cuerpo de giro (encargo 77), solo si sabe de una casilla contigua libre a la que
  girarse y soltar quepa en una Actuación, y con ella de destino (``datos["destino"]``; ``donde_soltar``);
  **esperar** y **dormir**, si el mundo tiene esa acción. Dormido, el Tribunal sigue el ciclo de sueño del Core
  (encargo 70).

Un acto se ofrece solo si el mundo tiene su verbo. Su clave (``clave``, p. ej. «ir:llave») es lo que se valora; la
posición nunca entra en ella.

Rasgos: uno constante («sesgo»), las clases percibidas o recordadas («veo:»), las contiguas («junto:»), la de debajo
(«bajo:»), las necesidades del Perfil que aprietan («siento:», su ``deficit`` pasa de ``APRIETA``; encargo 70) y lo que se
lleva («llevo:»). Nunca posiciones. ``firma`` (la posición, los rasgos percibidos y lo que se lleva; sin «siento:», que no
se percibe fuera) dice si un acto cambió algo; ``contexto`` (lo contiguo y lo que se lleva) es con lo que se cuenta la
novedad.

Lo que se recuerda en esta vida (el mapa de casillas, las cosas vistas y dónde, lo pisado) es del cuerpo, que nace con
cada vida. Qué casillas son libres lo aprende de los lugares que percibe: una clase de casilla por la que el mundo ofrece
lugar es transitable; una casilla contigua a la vista que no se ofrece como lugar está bloqueada mientras no se ofrezca.

El peligro (encargo 70): con el daño por clase que S1 aprende (la sección «peligro» de la Memoria), recorrer, ir y los
pasos al azar no pisan las casillas de una clase inmóvil con daño de ``DANO_EVITAR`` o más, y recorrer e ir evitan las
contiguas a un agente que haya hecho daño si hay otro camino. Los actos se siguen ofreciendo. Para que S1 sepa qué causó
un daño, cada acto lleva la cosa que había en su casilla de destino (``hacia``: clase y si es agente) y la pieza lleva la
clase de debajo (``bajo``) y las clases agente a ``CERCA_AGENTE`` casillas o menos (``cerca``: el alcance del cuerpo más
lo que se mueve un agente en un paso; encargo 70-B).

Con ``Perfil.proactiva_s3`` (D29), el daño es el que aprende ``Amenaza`` en el núcleo actual (``dano_aprendido``), y el
cuerpo recuerda además los datos de cada cosa vista, que entrega en su ``Terreno``.
"""

from collections import deque
from typing import Any, Deque, Dict, List, Optional, Set, Tuple

from ida.nucleo.arquitectura import Componente, Contexto
from ida.nucleo.mundo import Motor
from ida.nucleo.vocabulario import Verbo
from ida.sistemas.piezas import dano_aprendido
from ida.cuerpos.cuadricula.geometria import Pos, _manhattan, pos_de

DIRECCIONES: Tuple[Pos, ...] = ((0, -1), (0, 1), (-1, 0), (1, 0))
NO_COMPARAN = ("pos", "rel", "estado", "por_ver", "clase_casilla")   # datos de dónde está o cómo está una cosa, no de cuál es (D29)
SECCION_PELIGRO = "peligro"   # la sección de S1 con el daño aprendido por clase (encargo 70); se lee, no se escribe


def _par(v: Any) -> Optional[Pos]:
    return (int(v[0]), int(v[1])) if isinstance(v, (list, tuple)) and len(v) == 2 else None


def _id(nombre: str, p: Pos) -> str:
    """Identificador ``<nombre>_x_y`` (la convención de posición de los mundos de cuadrícula)."""
    return f"{nombre}_{p[0]}_{p[1]}"


class Repertorio(Componente):
    tipo = "Repertorio"
    RECORRER_NUEVO = 0.8   # fracción de los pasos de recorrer que van hacia lo no pisado (encargo 68)
    DANO_EVITAR = 0.5      # daño aprendido desde el que no se pisa una clase inmóvil (encargo 70)
    APRIETA = 0.5          # déficit desde el que una necesidad del Perfil es un rasgo («siento:») (encargo 70)
    ALCANCE_CUERPO = 1     # casillas a las que el cuerpo alcanza (y le alcanzan) en un paso (encargo 70-B)
    PASO_AGENTE = 1        # casillas que se mueve un agente en un paso del mundo (encargo 70-B)
    CERCA_AGENTE = ALCANCE_CUERPO + PASO_AGENTE   # a qué distancia (de Chebyshev) un agente pudo causar el daño

    def __init__(self, motor: Optional[Motor] = None) -> None:
        super().__init__()
        self.motor = motor
        self.mapa: Dict[Pos, str] = {}                 # clase de cada casilla vista en esta vida
        self.cosas: Dict[Pos, Tuple[str, bool]] = {}   # cosa recordada en cada casilla: (clase, agente)
        self.pisado: Set[Pos] = set()
        self.pasables: Set[str] = set()                # clases de casilla por las que el mundo ha ofrecido lugar
        self.bloqueadas: Set[Pos] = set()              # contiguas a la vista que no se ofrecían como lugar
        self.malas: Set[Pos] = set()                   # casillas de una clase inmóvil peligrosa (encargo 70)
        self.datos: Dict[Pos, Dict[str, Any]] = {}     # D29: los datos comparables de lo último visto en cada casilla

    # --- lo que el cuerpo sabe de esta vida ------------------------------------------------------------------------
    def _recordar(self, ctx: Contexto, aqui: Pos, casillas: Dict[Pos, str]) -> Optional[str]:
        """Actualiza el mapa, las cosas, lo pisado y lo transitable con lo percibido; devuelve la clase de debajo."""
        self.mapa.update(casillas)
        for p in casillas:                 # lo que se ve ahora sustituye a lo recordado en esas casillas
            self.cosas.pop(p, None)
        lugares: Set[Pos] = set()
        bajo: Optional[str] = None
        for e in ctx.onda.ev("Exterocepcion").values():
            datos = e.carga.get("datos") or {}
            pos = _par(datos.get("pos"))
            if pos is None:
                continue
            if ctx.perfil.proactiva_s3 and e.rasgo("lugar") < 0.5:
                self.datos[pos] = {k: v for k, v in datos.items() if k not in NO_COMPARAN and isinstance(v, (str, int))}
            if e.rasgo("lugar") >= 0.5:
                if not datos.get("por_ver"):
                    lugares.add(pos)
            elif pos == aqui:
                bajo = e.clase if bajo is None else min(bajo, e.clase)
            elif e.clase:
                self.cosas[pos] = (e.clase, e.rasgo("agente") >= 0.5)
        self.cosas.pop(aqui, None)
        self.pisado.add(aqui)
        for p in lugares:
            if p in self.mapa:
                self.pasables.add(self.mapa[p])
        for d in DIRECCIONES:
            p = (aqui[0] + d[0], aqui[1] + d[1])
            if p in lugares:
                self.bloqueadas.discard(p)
            elif p in casillas:
                self.bloqueadas.add(p)
        return bajo

    def _libres(self, aqui: Pos) -> Set[Pos]:
        return {p for p, c in self.mapa.items() if c in self.pasables and p not in self.bloqueadas} | {aqui}

    @staticmethod
    def _orden(ctx: Contexto) -> List[Pos]:
        """Las cuatro direcciones en orden al azar (desempate entre caminos igual de cortos)."""
        claves = [ctx.azar.uniforme() for _ in DIRECCIONES]
        return [d for _, d in sorted(zip(claves, DIRECCIONES, strict=True))]

    def _paso_hacia(self, ctx: Contexto, aqui: Pos, metas: Set[Pos], bloqueo: Set[Pos], libres: Set[Pos]) -> Optional[Pos]:
        """La primera casilla del camino más corto (búsqueda en anchura por lo libre) hasta una meta, o None."""
        orden = self._orden(ctx)
        previa: Dict[Pos, Optional[Pos]] = {aqui: None}
        cola: Deque[Pos] = deque([aqui])
        while cola:
            p = cola.popleft()
            if p in metas and p != aqui:
                while previa[p] != aqui:
                    p = previa[p]   # type: ignore[assignment]
                return p
            for d in orden:
                n = (p[0] + d[0], p[1] + d[1])
                if n in previa:
                    continue
                if n not in metas and (n not in libres or n in bloqueo):
                    continue
                previa[n] = p
                cola.append(n)
        return None

    def por_recorrer(self, libres: Set[Pos], agentes: Set[Pos]) -> Set[Pos]:
        """Las metas de recorrer: las casillas libres no pisadas que tocan alguna casilla nunca vista (encargo 70); si no
        queda ninguna, todas las libres no pisadas. Nunca donde hay un agente."""
        nuevas = {p for p in libres if p not in self.pisado and p not in agentes}
        return {p for p in nuevas if any((p[0] + d[0], p[1] + d[1]) not in self.mapa for d in DIRECCIONES)} or nuevas

    def _camino(self, ctx: Contexto, aqui: Pos, metas: Set[Pos], agentes: Set[Pos], libres: Set[Pos],
                rodean: Set[Pos]) -> Optional[Pos]:
        """El paso del camino más corto que evita lo contiguo a un agente que ha hecho daño (``rodean``); si no lo hay,
        el que solo evita a los agentes."""
        paso = self._paso_hacia(ctx, aqui, metas, agentes | rodean, libres) if rodean else None
        return paso or self._paso_hacia(ctx, aqui, metas, agentes, libres)

    @classmethod
    def _aprietan(cls, ctx: Contexto) -> List[str]:
        """Las necesidades del Perfil que aprietan (encargo 70): su ``deficit``, con los valores de la ``Interocepcion``,
        pasa de ``APRIETA``."""
        valores = {n: float(p.carga.get("valor", 0.0)) for n, p in ctx.onda.ev("Interocepcion").items()}
        return [n.nombre for n in ctx.perfil.necesidades for d in [n.deficit(valores)] if d is not None and d > cls.APRIETA]

    @staticmethod
    def _danos(ctx: Contexto) -> Dict[str, float]:
        """El daño aprendido por clase (la sección «peligro» de S1, si está montada)."""
        if not ctx.memoria.tiene_seccion(SECCION_PELIGRO):
            return {}
        return dict(getattr(ctx.memoria.seccion(SECCION_PELIGRO), "dano", {}) or {})

    def _al_azar(self, ctx: Contexto, aqui: Pos) -> Pos:
        """Una casilla vecina al azar; si es de una clase inmóvil peligrosa (``malas``), otra que no lo sea."""
        d = ctx.azar.eleccion(DIRECCIONES)
        p = (aqui[0] + d[0], aqui[1] + d[1])
        if p in self.malas:
            otras = [q for q in ((aqui[0] + e[0], aqui[1] + e[1]) for e in DIRECCIONES) if q not in self.malas]
            if otras:
                p = ctx.azar.eleccion(otras)
        return p

    def sabe_libre(self, p: Pos) -> bool:
        """Encargo 77: una casilla que el cuerpo sabe libre: vista alguna vez, de una clase por la que el mundo ofrece
        lugar, no bloqueada, sin cosa recordada y sin peligro conocido (``malas``)."""
        return (p in self.mapa and self.mapa[p] in self.pasables and p not in self.bloqueadas and p not in self.cosas
                and p not in self.malas)

    def donde_soltar(self, aqui: Pos, cara: Optional[Pos]) -> Optional[Pos]:
        """Encargo 77 (habilidad del cuerpo, no aprendida): la casilla contigua donde soltar lo que se lleva con un cuerpo
        de giro. Entre las que sabe libres y a las que girarse y soltar cabe en una Actuación, la que pide menos giros;
        a igualdad, delante, derecha, izquierda, detrás (en el marco del cuerpo: no gasta azar). None si no hay ninguna."""
        if cara is None or self.motor is None:
            return None
        orden = [cara, (-cara[1], cara[0]), (cara[1], -cara[0]), (-cara[0], -cara[1])]   # delante, derecha, izquierda, detrás
        validas = [d for d in orden if self.sabe_libre((aqui[0] + d[0], aqui[1] + d[1]))
                   and self.motor.cabe_en_un_acto(cara, d)]   # type: ignore[attr-defined]
        if not validas:
            return None
        d = min(validas, key=lambda e: len(self.motor.giros(cara, e)))   # type: ignore[union-attr, attr-defined]
        return (aqui[0] + d[0], aqui[1] + d[1])

    # --- la pieza ----------------------------------------------------------------------------------------------------
    def reactiva(self, ctx: Contexto) -> None:
        yo = ctx.onda.ev("Propiocepcion").get("yo")
        aqui = pos_de(yo.carga.get("ubicacion")) if yo is not None else None
        if yo is None or aqui is None:
            return
        cuerpo = yo.carga.get("cuerpo") or {}
        casillas: Dict[Pos, str] = {}
        for k, v in (cuerpo.get("casillas") or {}).items():
            p = _par(k)
            if p is not None:
                casillas[p] = str(v)
        bajo = self._recordar(ctx, aqui, casillas)
        vecinas = [(aqui[0] + d[0], aqui[1] + d[1]) for d in DIRECCIONES]
        clases = sorted({c for c, _ in self.cosas.values()})
        agentes_cl = sorted({c for c, g in self.cosas.values() if g})
        junto = sorted({self.cosas[p][0] for p in vecinas if p in self.cosas})
        inventario = yo.carga.get("inventario") or {}
        # Encargo 86 (arreglo 3): «llevo:» solo de lo que el mundo mide como objetos (las constantes del cuerpo que un mundo
        # cuente en el inventario no son cosas que se llevan). Si el mundo no lo ha medido (o no lo mide), no se puede saber
        # y cuenta todo, como antes: en un mundo que sí lo mide, solo el primer latido de la vida, antes del primer efecto.
        objetos = getattr(self.motor, "objetos", None) if self.motor is not None else None
        llevo = sorted(str(k) for k, v in inventario.items() if float(v) > 0 and (objetos is None or str(k) in objetos))
        rasgos = (["sesgo"] + [f"veo:{c}" for c in clases] + [f"junto:{c}" for c in junto]
                  + ([f"bajo:{bajo}"] if bajo else []) + [f"siento:{n}" for n in self._aprietan(ctx)]
                  + [f"llevo:{k}" for k in llevo])

        actos: List[Dict[str, Any]] = []
        vistos: Set[str] = set()

        def ofrecer(clave: str, verbo: Verbo, objetivo: str, clase: str = "", destino: Optional[Pos] = None,
                    datos: Optional[Dict[str, Any]] = None) -> None:
            if verbo in ctx.verbos and clave not in vistos:
                vistos.add(clave)
                cosa = self.cosas.get(destino) if destino is not None else None
                actos.append({"clave": clave, "verbo": verbo, "objetivo": objetivo, "clase": clase, "datos": dict(datos or {}),
                              "hacia": [cosa[0], cosa[1]] if cosa is not None else None})

        # El peligro (encargo 70): no se pisan las casillas de una clase inmóvil con daño de DANO_EVITAR o más, y se evitan
        # las contiguas a un agente que haya hecho daño si hay otro camino
        dano = (dano_aprendido(ctx, [*clases, *(e.clase for e in ctx.onda.ev("Exterocepcion").values())])
                if ctx.perfil.proactiva_s3 else self._danos(ctx))
        self.malas = {p for p, (k, g) in self.cosas.items() if not g and dano.get(k, 0.0) >= self.DANO_EVITAR}
        rodean = {(p[0] + i, p[1] + j) for p, (k, g) in self.cosas.items() if g and dano.get(k, 0.0) > 0.0
                  for i in (-1, 0, 1) for j in (-1, 0, 1)}
        libres = self._libres(aqui) - self.malas
        agentes = {p for p, (_, g) in self.cosas.items() if g}
        nuevas = self.por_recorrer(libres, agentes)
        paso = self._camino(ctx, aqui, nuevas, agentes, libres, rodean) if nuevas and ctx.azar.probabilidad(self.RECORRER_NUEVO) else None
        paso = paso or self._al_azar(ctx, aqui)
        ofrecer("recorrer", Verbo.MOVER, _id("celda", paso), destino=paso)
        for c in clases:
            metas = {p for p, (k, _) in self.cosas.items() if k == c} - self.malas
            paso = (self._camino(ctx, aqui, metas, agentes, libres, rodean) if metas else None) or self._al_azar(ctx, aqui)
            ofrecer(f"ir:{c}", Verbo.MOVER, _id("celda", paso), c, destino=paso)
        for c in agentes_cl:
            de = [p for p, (k, _) in self.cosas.items() if k == c]
            opciones = [p for p in vecinas if p in libres and p not in agentes]
            if opciones:
                lejos = max(min(_manhattan(p, q) for q in de) for p in opciones)
                paso = ctx.azar.eleccion([p for p in opciones if min(_manhattan(p, q) for q in de) == lejos])
            else:
                paso = self._al_azar(ctx, aqui)
            ofrecer(f"alejarse:{c}", Verbo.MOVER, _id("celda", paso), c, destino=paso)
        sobre_cosa = self.motor.actos_sobre_cosa() if self.motor is not None and hasattr(self.motor, "actos_sobre_cosa") else []
        for c in junto:
            donde = ctx.azar.eleccion([p for p in vecinas if p in self.cosas and self.cosas[p][0] == c])
            ofrecer(f"tocar:{c}", Verbo.MOVER, _id(c, donde), c, destino=donde)
            ofrecer(f"comer:{c}", Verbo.COMER, _id(c, donde), c, destino=donde)   # encargo 70: sin filtrar por si alimenta
            for nombre, verbo, datos in sobre_cosa:
                ofrecer(f"{nombre}:{c}", verbo, _id(c, donde), c, destino=donde, datos=datos)
        if bajo and self.motor is not None and getattr(self.motor, "coge_debajo", False):
            ofrecer(f"coger:{bajo}", Verbo.COGER, _id(bajo, aqui), bajo)
        if llevo and self.motor is not None and getattr(self.motor, "suelta_donde_mira", False):
            sitio = self.donde_soltar(aqui, _par(cuerpo.get("orientacion")))
            if sitio is not None:   # encargo 77: con giro, solo si sabe de una casilla libre a su alcance
                ofrecer("soltar", Verbo.SOLTAR, "", destino=sitio, datos={"destino": list(sitio)})
        elif llevo:
            ofrecer("soltar", Verbo.SOLTAR, "")
        ofrecer("esperar", Verbo.ESPERAR, "")
        ofrecer("dormir", Verbo.DORMIR, "")   # encargo 70; dormido, sigue el ciclo de sueño del Core
        cerca = sorted({k for p, (k, g) in self.cosas.items()
                        if g and max(abs(p[0] - aqui[0]), abs(p[1] - aqui[1])) <= self.CERCA_AGENTE})

        carga = {"actos": actos, "rasgos": rasgos, "firma": [list(aqui), [r for r in rasgos if not r.startswith("siento:")]],
                 "contexto": [r for r in rasgos if r.startswith(("junto:", "llevo:"))], "bajo": bajo or "", "cerca": cerca}
        self.percibir(ctx, self.pieza(ctx, "repertorio", arousal=0.0, carga=carga))
