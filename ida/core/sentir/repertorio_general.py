"""RepertorioGeneral (D23, núcleo v2, encargo 80): los actos del cuerpo por defecto, donde el cuerpo no ofrece los suyos.

Una sola pieza ``Repertorio`` por latido, en ``CORE.Sentir`` (exenta), después de los sensores del Core. Lee solo piezas:
la ``Propiocepcion`` «yo» (la ubicación y lo que se lleva) y las ``Exterocepcion`` (cada entidad percibida con sus rasgos
``lugar``, ``proximidad`` y ``agente``). Una sola tabla para todos los mundos; un acto solo se ofrece si el mundo tiene su
verbo:

- **MOVER** a cada entidad con el rasgo ``lugar``, nunca a la del sitio donde ya está (igual a la ubicación de la
  Propiocepción). Clave ``mover:<clase>:<relación>``, sin posiciones. Las relaciones se excluyen entre sí y se miran en
  este orden: ``mismo`` (el último destino elegido), ``volver`` (el último lugar distinto del actual, aunque después haya
  esperado o comido), ``conocido`` (visitado en esta vida) y ``nuevo``. Si varios destinos tienen la misma clave, uno al
  azar (``ctx.azar``).
- **COMER, ATACAR, COGER y USAR** a cada cosa con ``proximidad`` 1 que no es un lugar. Clave ``<verbo>:<clase>``; si hay
  varias de esa clase, una al azar.
- **SOLTAR**, si el cuerpo lleva algo en la mano (``cargando`` de la Propiocepción).
- **DORMIR y ESPERAR**, siempre.

Rasgos, con el mismo significado que en la cuadrícula: ``sesgo``; ``veo:X`` por cada clase de cosa percibida; ``junto:X``
(``proximidad`` 1 y no es un lugar); ``siento:`` (las necesidades del Perfil cuyo ``deficit`` pasa de ``APRIETA``) y
``llevo:X``. Además, el rastro: ``sube:X`` o ``baja:X`` si la proximidad de la cosa más próxima de la clase X ha subido o
bajado desde el latido anterior (si X aparece, ``sube:X``; si desaparece, ``baja:X``). Un lugar no cuenta como cosa: no da
``veo:``, ``junto:`` ni rastro.

Campos de la pieza: ``firma`` (la ubicación y los rasgos sin ``siento:``, ``sube:`` ni ``baja:``: el rastro no es un
efecto del acto); ``contexto`` (lo contiguo y lo que se lleva); ``bajo`` vacío (el cuerpo por defecto no sabe qué hay
debajo); ``cerca`` (las clases con el rasgo ``agente`` cuya proximidad llega a ``Perfil.escala.proximidad_agente``: las
que pueden dañar al cuerpo al acabar el paso, contando un paso del cuerpo y otro del agente); y en cada acto ``hacia``: la
cosa a la que se dirige (clase y si es agente). En MOVER, la clase del lugar de destino, solo si ``cerca`` está vacío: si
hay un agente cerca, el daño es suyo y no del terreno.

No lee los rasgos valorados que puede calcular un adaptador. Los identificadores de las entidades y la ubicación solo se
comparan por igualdad o pertenencia. Lo que recuerda (lo visitado, de dónde viene, el último destino y la proximidad del
latido anterior) es de esta vida.

Innato: la tabla, las relaciones y el rastro. Se apagan con «relaciones» (MOVER queda como ``mover:<clase>``, con destino
al azar) y con «rastro» (sin ``sube:`` ni ``baja:``) en ``Perfil.nucleo_sin``; «aprender» no los apaga.

Rasgo del arquetipo que lo modula: ninguno.
"""

from typing import Any, Dict, List, Optional, Set, Tuple

from ida.nucleo.arquitectura import Componente, Contexto
from ida.nucleo.vocabulario import Verbo

SOBRE_COSA = (Verbo.COMER, Verbo.ATACAR, Verbo.COGER, Verbo.USAR)
SIEMPRE = (Verbo.DORMIR, Verbo.ESPERAR)
NOMBRE = {Verbo.MOVER: "mover", Verbo.COMER: "comer", Verbo.ATACAR: "atacar", Verbo.COGER: "coger", Verbo.USAR: "usar",
          Verbo.SOLTAR: "soltar", Verbo.DORMIR: "dormir", Verbo.ESPERAR: "esperar"}
RELACIONES = "relaciones"   # ablación: MOVER sin relación
RASTRO = "rastro"           # ablación: sin sube/baja
AL_ALCANCE = 1.0 - 1e-9     # proximidad 1: contiguo


class RepertorioGeneral(Componente):
    tipo = "Repertorio"
    APRIETA = 0.5   # déficit desde el que una necesidad es un rasgo («siento:»), como en la cuadrícula

    def __init__(self) -> None:
        super().__init__()
        self.visitados: Set[str] = set()
        self.aqui: Optional[str] = None
        self.vengo: Optional[str] = None          # el último lugar distinto del actual
        self.elegido: Optional[str] = None        # el último destino elegido de MOVER
        self.ofrecidos: Dict[str, str] = {}       # clave de MOVER -> destino, del latido anterior
        self.cercania: Optional[Dict[str, float]] = None   # proximidad de la cosa más próxima de cada clase, del latido anterior

    # --- lo que el cuerpo recuerda de esta vida -------------------------------------------------------------------------
    def _situar(self, ctx: Contexto, aqui: str) -> None:
        if self.aqui is not None and self.aqui != aqui:
            self.vengo = self.aqui
        self.aqui = aqui
        self.visitados.add(aqui)
        previa = ctx.onda.ei("Accion").get("Accion")
        acto = (previa.carga.get("origen") or {}).get("acto") if previa is not None else None
        if acto is not None and acto in self.ofrecidos:
            self.elegido = self.ofrecidos[acto]

    def relacion(self, destino: str) -> str:
        if destino == self.elegido:
            return "mismo"
        if destino == self.vengo:
            return "volver"
        return "conocido" if destino in self.visitados else "nuevo"

    def _rastro(self, cercania: Dict[str, float]) -> List[str]:
        antes, self.cercania = self.cercania, cercania
        if antes is None:
            return []
        rastro = []
        for c in sorted(set(antes) | set(cercania)):
            cambio = cercania.get(c, -1.0) - antes.get(c, -1.0)
            if cambio > 1e-9:
                rastro.append(f"sube:{c}")
            elif cambio < -1e-9:
                rastro.append(f"baja:{c}")
        return rastro

    def _aprietan(self, ctx: Contexto) -> List[str]:
        valores = {n: float(p.carga.get("valor", 0.0)) for n, p in ctx.onda.ev("Interocepcion").items()}
        return [n.nombre for n in ctx.perfil.necesidades for d in [n.deficit(valores)] if d is not None and d > self.APRIETA]

    # --- la pieza ---------------------------------------------------------------------------------------------------------
    def reactiva(self, ctx: Contexto) -> None:
        yo = ctx.onda.ev("Propiocepcion").get("yo")
        aqui = yo.carga.get("ubicacion") if yo is not None else None
        if yo is None or not aqui:
            return
        self._situar(ctx, aqui)
        sin = set(ctx.perfil.nucleo_sin)
        lugares: List[Any] = []
        cosas: List[Any] = []
        for e in ctx.onda.ev("Exterocepcion").values():
            (lugares if e.rasgo("lugar") >= 0.5 else cosas).append(e)
        junto_a = [e for e in cosas if e.rasgo("proximidad") >= AL_ALCANCE]
        cercania: Dict[str, float] = {}
        for e in cosas:
            if e.clase:
                cercania[e.clase] = max(cercania.get(e.clase, 0.0), e.rasgo("proximidad"))
        alcance = float(ctx.perfil.escala.proximidad_agente)
        cerca = sorted({e.clase for e in cosas if e.clase and e.rasgo("agente") >= 0.5 and e.rasgo("proximidad") >= alcance})
        cargando = yo.carga.get("cargando")
        inventario = yo.carga.get("inventario") or {}
        llevo = {str(k) for k, v in inventario.items() if float(v) > 0} | ({str(cargando)} if cargando else set())

        opciones: Dict[Tuple[str, Verbo], List[Any]] = {}
        if Verbo.MOVER in ctx.verbos:
            for e in lugares:
                if e.id == aqui:
                    continue
                clave = f"mover:{e.clase}" if RELACIONES in sin else f"mover:{e.clase}:{self.relacion(e.id)}"
                opciones.setdefault((clave, Verbo.MOVER), []).append(e)
        for v in SOBRE_COSA:
            if v in ctx.verbos:
                for e in junto_a:
                    if e.clase:
                        opciones.setdefault((f"{NOMBRE[v]}:{e.clase}", v), []).append(e)

        actos: List[Dict[str, Any]] = []
        self.ofrecidos = {}
        for (clave, verbo), destinos in opciones.items():
            e = destinos[0] if len(destinos) == 1 else ctx.azar.eleccion(destinos)
            if verbo == Verbo.MOVER:
                self.ofrecidos[clave] = e.id
                hacia = None if cerca else [e.clase, e.rasgo("agente") >= 0.5]
            else:
                hacia = [e.clase, e.rasgo("agente") >= 0.5]
            actos.append({"clave": clave, "verbo": verbo, "objetivo": e.id, "clase": e.clase, "datos": {}, "hacia": hacia})
        solos = ([Verbo.SOLTAR] if cargando else []) + list(SIEMPRE)
        actos += [{"clave": NOMBRE[v], "verbo": v, "objetivo": "", "clase": "", "datos": {}, "hacia": None}
                  for v in solos if v in ctx.verbos]

        contexto = [f"junto:{c}" for c in sorted({e.clase for e in junto_a if e.clase})] + [f"llevo:{k}" for k in sorted(llevo)]
        percibido = ["sesgo"] + [f"veo:{c}" for c in sorted(cercania)] + contexto
        rastro = self._rastro(cercania)
        rasgos = percibido + [f"siento:{n}" for n in self._aprietan(ctx)] + ([] if RASTRO in sin else rastro)
        carga = {"actos": actos, "rasgos": rasgos, "firma": [aqui, percibido], "contexto": contexto, "bajo": "",
                 "cerca": cerca}
        self.percibir(ctx, self.pieza(ctx, "repertorio", arousal=0.0, carga=carga))
