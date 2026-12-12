"""Requisito (D7, S3 · Interpretar, general): requisitos de las acciones, intentos fallidos y metas del manual.

Es el dueño de la sección «requisitos» de la Memoria: lo único que escribe en ella. Aprende del efecto de la acción
anterior (``aprender``, fase «efecto» de D6) en el mismo punto del latido en que antes lo hacía ``Organismo._aprender``,
con lo que había justo antes de actuar (``marcar_elegibilidad``, la traza de elegibilidad de D6, donde estaba
``Organismo._antes_accion``). No tiene barridos (``activo`` es False): no cobra ni cuenta operaciones en el latido.
«Delante» y «cerca» los da el cuerpo en la pieza ``Propiocepcion`` «yo» (``cuerpo["delante"]``) y las
``Exterocepcion``; la posición relativa de lo cercano, el espacio del cuerpo (``Contexto.espacio``, D10).
"""

import math
from dataclasses import dataclass, field
from typing import Any, Dict, Hashable, List, Optional, Set, Tuple, cast

from ida.nucleo.arquitectura import Componente, Contexto
from ida.nucleo.memoria import Memoria, Seccion
from ida.nucleo.memoria.proposiciones import Proposicion
from ida.nucleo.mundo import SIN_ESPACIO, Cuerpo, Perfil
from ida.nucleo.onda import Onda
from ida.nucleo.pieza import Pieza, acotar
from ida.nucleo.vocabulario import Verbo
from ida.s3.comun import _cosas, delante

# D7: los tipos de la sección «requisitos», de su dueño (antes en ``ida/nucleo/memoria.py``)
@dataclass
class RequisitoAccion:
    """Precondiciones y efecto de una acción sobre un objetivo (paso 2 de la fase de generalización).

    «Para que ``verbo`` sobre ``objetivo`` tenga efecto hace falta llevar ``requiere_inventario`` y tener
    cerca ``requiere_cerca``; su efecto en el inventario es ``efecto``». En ``requiere_inventario``,
    ``None`` es «al menos uno, cantidad desconocida». Las claves de inventario son las que percibe el
    individuo. Entra del manual del mundo (``fuente`` = «manual», con confianza de autoridad) o se
    descubre con la experiencia (``fuente`` = «experiencia»); la experiencia mueve cantidades y confianza.
    """

    verbo: Verbo
    objetivo: str
    requiere_inventario: Dict[str, Optional[int]] = field(default_factory=dict)
    requiere_cerca: Set[str] = field(default_factory=set)
    efecto: Dict[str, int] = field(default_factory=dict)
    fuente: str = "manual"
    confianza: float = 0.8
    exitos: int = 0
    fallos: int = 0
    heredado: bool = False
    por_vivir: bool = False  # paso 3 (R3/R4): heredado y aún sin un éxito vivido en esta vida (sin manual que lo declare)
    refutado: bool = False   # paso 3 (R4): heredado, por vivir, y ha fallado en esta vida cumpliendo lo que pide
    descartado: Set[str] = field(default_factory=set)   # paso 3: lo que pedía llevar cuando quedó refutado
    aparece: Set[str] = field(default_factory=set)          # clases que la acción deja cerca (colocar)
    requiere_delante: Set[str] = field(default_factory=set)  # clases de delante con las que ha funcionado
    delante_fallido: Set[str] = field(default_factory=set)   # clases de delante con las que solo ha fallado
    cerca_ok: Dict[str, Set[Hashable]] = field(default_factory=dict)       # relaciones (del cuerpo) desde las que ha funcionado
    cerca_fallida: Dict[str, Set[Hashable]] = field(default_factory=dict)  # desde las que ha fallado (lo demás, presente)

    def cerca_basta(self, clase: str, rel: Hashable, espacio: "Cuerpo") -> bool:
        """Si ``clase`` en esa posición relativa (``rel``, la da el cuerpo) cuenta como cerca: si ya ha funcionado desde
        ahí, sí; si ha fallado, no; y hasta ``espacio.radio_prueba`` (por la magnitud de ``rel``) se prueba antes de
        acercarse. Cada posición relativa se aprende por separado."""
        if rel in self.cerca_ok.get(clase, set()):
            return True
        if rel in self.cerca_fallida.get(clase, set()):
            return False
        return espacio.magnitud(rel) <= espacio.radio_prueba

    def ajustar_confianza(self, paso: float) -> None:
        """Sube (``paso`` > 0) o baja la confianza en el requisito, acotada a [0, 1]."""
        self.confianza = acotar(self.confianza + paso)

    @property
    def tasa(self) -> float:
        """Fracción de éxitos entre los intentos que cumplían lo creído (1 sin intentos)."""
        total = self.exitos + self.fallos
        return self.exitos / total if total else 1.0

    def cumple_inventario(self, inventario: Dict[str, float]) -> bool:
        return all(inventario.get(k, 0.0) >= (n if n is not None else 1) for k, n in self.requiere_inventario.items())

    def cumple(self, inventario: Dict[str, float], cerca: Set[str]) -> bool:
        """Lo que se cree necesario está presente (con ``None``, al menos uno)."""
        return (all(inventario.get(k, 0.0) >= (n if n is not None else 1) for k, n in self.requiere_inventario.items())
                and self.requiere_cerca <= cerca)

    def a_dict(self) -> Dict[str, Any]:
        return {"verbo": self.verbo.name, "objetivo": self.objetivo, "requiere_inventario": dict(self.requiere_inventario),
                "requiere_cerca": sorted(self.requiere_cerca), "efecto": dict(self.efecto), "fuente": self.fuente,
                "confianza": round(self.confianza, 3), "exitos": self.exitos, "fallos": self.fallos,
                "aparece": sorted(self.aparece), "requiere_delante": sorted(self.requiere_delante)}


@dataclass
class Meta:
    """Paso 5 (5.0): una meta declarada por el manual del mundo: hacer ``verbo`` sobre ``objetivo`` con efecto.
    ``necesidad`` (G3): la necesidad de S1 que el manual dice que sacia conseguirla, si la declara."""

    verbo: Verbo
    objetivo: str
    id: str = ""
    conseguida: bool = False
    necesidad: Optional[str] = None


Situacion = Tuple[Dict[str, float], Set[str], Optional[str], Dict[str, Hashable]]


class Requisitos(Seccion):
    """Sección «requisitos» de la Memoria (D7): requisitos de las acciones e intentos fallidos (paso 2), metas del manual,
    bloqueo por fallos seguidos y objetos ya tenidos (paso 5), y lo que estorba a cada acción (G3-a).

    **Lo que estorba (G3-a, inhibición condicionada).** Además de lo que hace falta llevar, se aprende lo que impide la
    acción: un objeto que se llevaba en todos los fallos sin causa conocida de (verbo, objetivo), al menos
    ``FALLOS_BLOQUEO``, y que nunca se llevaba en ningún éxito del mismo verbo (sobre cualquier objetivo). Es un
    contraste entre las veces que el verbo funcionó y las que falla: lo que solo está en los fallos predice el fracaso
    (inhibidor condicionado, Rescorla, 1969). Un éxito del verbo llevándolo lo descarta. Se aprende de la experiencia
    propia; el manual no lo declara.

    **El efecto sobre la cosa (G3-b).** Una acción que no cambia el inventario también tiene efecto si cambia la cosa
    sobre la que se hizo (``Requisito._cambio``: cambia lo que se percibe en su sitio, como una puerta que se abre y deja
    paso). Cuenta para el requisito y para la meta. Solo para USAR y COGER, y solo con el sitio a la vista.
    """

    orden_legado = 1     # D7: su parte va la primera tras lo del Core (la forma de antes)
    # Paso 3 de la fase 1 (R3 y R4): la herencia como previo que se desvanece. Un requisito heredado que esta vida aún no
    # ha visto funcionar (``por_vivir``; lo que declara el manual es un previo D19 y no cuenta como heredado):
    # - R3: no cierra la curiosidad. Su incertidumbre es la de un par sin requisito (los intentos y su contexto, M6-1b) y
    #   no cuenta en ``conocidos`` (M6-2) hasta el primer éxito vivido. Orienta: entre lo que hay por probar, lo que el
    #   legado dice que funciona con lo que se lleva va primero (``por_probar``), hasta que falla cumpliéndolo
    #   (``refutado``). Es el aprendizaje guiado por el instinto: lo heredado dice qué probar antes, no que ya se sabe
    #   (Gould y Marler, 1987).
    # - Iteración 3: lo que falla es el medio, no el fin. Al quedar refutado se descarta lo que pedía llevar
    #   (``descartado``), y la acción sigue orientando, pero solo con algo en la mano con lo que aún no se ha probado.
    #   Lo que se lleva y pedía un requisito refutado se suelta para probar (``PerseguirMetas._soltar_para_probar``).
    # - Al primer éxito vivido, de lo que pedía llevar queda solo lo que se llevaba (lo demás era del linaje y no hizo
    #   falta) y la inducción por diferencia hace el resto con los intentos de esta vida.
    # - R4: el legado lo transmite con la mitad de sus éxitos (hacia abajo); sin ninguno, no pasa. Lo no vivido baja en
    #   cada generación y nunca sube; lo vivido pasa como hoy.
    # Apagado (``False``), la conducta es la de main (ablación ``sin_previo``).
    HERENCIA_COMO_PREVIO = True
    PASO_CONFIANZA_REQUISITO = 0.1
    MAX_INTENTOS = 50           # intentos fallidos recordados por (verbo, objetivo); se olvidan los más antiguos
    FALLOS_BLOQUEO = 3          # paso 5: fallos seguidos sin ningún éxito que bloquean una acción

    def __init__(self) -> None:
        self.requisitos: Dict[Tuple[Verbo, str], RequisitoAccion] = {}
        self.intentos: Dict[Tuple[Verbo, str], List[Dict[str, float]]] = {}
        self.claves_inventario: Optional[Set[str]] = None   # si el manual las declara, solo esas cuentan como objetos
        self.metas: Dict[Tuple[Verbo, str], Meta] = {}
        self.fallos_seguidos: Dict[Tuple[Verbo, str], int] = {}
        self._tenidos: Set[str] = set()
        self._tenidos_iniciado = False
        self.estorbos: Dict[Tuple[Verbo, str], Set[str]] = {}   # G3-a: objetos cuya presencia impide (verbo, objetivo)
        self.llevado_en_exito: Dict[Verbo, Set[str]] = {}       # G3-a: objetos llevados en algún éxito de cada verbo
        self.contextos: Dict[Tuple[Verbo, str], Set[Optional[str]]] = {}   # M6-1b: lo que se llevaba en los intentos fallidos

    # --- sección de la Memoria (D7) ---------------------------------------------
    def aplicar_manual(self, manual: Dict[str, Any]) -> None:
        """El inventario que declara el manual, sus metas (sin conseguir) y sus requisitos (fuente «manual»). Un requisito
        repetido (mismo verbo y objetivo) completa al anterior: fija cantidades desconocidas y suma lo que falte."""
        if not self.activa or not manual:
            return
        if manual.get("inventario") is not None:
            self.claves_inventario = {str(k) for k in manual["inventario"]}
        for h in manual.get("hechos", []):
            tipo = h.get("tipo")
            if tipo == "meta":
                clave_m = (Verbo[h["verbo"]], str(h.get("objetivo", "")))
                necesidad = str(h["necesidad"]) if h.get("necesidad") else None
                self.metas.setdefault(clave_m, Meta(clave_m[0], clave_m[1], str(h.get("id", "")), necesidad=necesidad))
            elif tipo == "requisito":
                clave = (Verbo[h["verbo"]], str(h["objetivo"]))
                inv = {str(k): (None if v is None else int(v)) for k, v in (h.get("requiere_inventario") or {}).items()}
                cerca = {str(c) for c in h.get("requiere_cerca") or []}
                efecto = {str(k): int(v) for k, v in (h.get("efecto") or {}).items()}
                aparece = {str(c) for c in h.get("aparece") or []}
                r = self.requisitos.get(clave)
                if r is None:
                    self.requisitos[clave] = RequisitoAccion(clave[0], clave[1], inv, cerca, efecto, fuente="manual",
                                                             confianza=Memoria.CONFIANZA_MANUAL, aparece=aparece)
                else:
                    for k, v in inv.items():
                        previo = r.requiere_inventario.get(k)
                        r.requiere_inventario[k] = v if previo is None else (previo if v is None else max(previo, v))
                    r.requiere_cerca |= cerca
                    r.efecto.update(efecto)
                    r.aparece |= aparece

    def legado(self, ahora: int) -> Dict[str, Any]:
        """Los requisitos que la experiencia ha visto cumplirse al menos una vez. R4 (``HERENCIA_COMO_PREVIO``): uno
        heredado que esta vida no ha visto funcionar pasa con la mitad de sus éxitos (hacia abajo), o no pasa."""
        requisitos = []
        for r in self.requisitos.values():
            d = r.a_dict()
            if self.HERENCIA_COMO_PREVIO and r.por_vivir:
                d["exitos"] = r.exitos // 2
            if int(d["exitos"]) >= 1:
                requisitos.append(d)
        return {"requisitos": requisitos} if requisitos else {}

    def heredar(self, legado: Dict[str, Any], tasa: float = 1.0) -> int:
        """Con ``tasa`` < 1 (bloque E, E7) solo pasa esa fracción: los de más éxitos (redondeo hacia arriba)."""
        if not self.activa:
            return 0
        requisitos = list(legado.get("requisitos", []))
        if tasa < 1.0:
            k = math.ceil(max(0.0, tasa) * len(requisitos))
            requisitos = sorted(requisitos, key=lambda d: -float(d["exitos"]))[:k]
        n = 0
        for d in requisitos:   # lo heredado sustituye a lo del manual: la experiencia del linaje lo ha corregido
            fuente = str(d.get("fuente", "experiencia"))
            previo = self.requisitos.get((Verbo[d["verbo"]], str(d["objetivo"])))
            # Paso 3: lo que el manual declara (en el linaje o en esta vida) es un previo D19 y no cuenta como heredado
            no_vivido = fuente != "manual" and (previo is None or previo.fuente != "manual")
            req = RequisitoAccion(
                Verbo[d["verbo"]], str(d["objetivo"]),
                {str(k): (None if v is None else int(v)) for k, v in d.get("requiere_inventario", {}).items()},
                {str(c) for c in d.get("requiere_cerca", [])},
                {str(k): int(v) for k, v in d.get("efecto", {}).items()},
                fuente=fuente, confianza=float(d.get("confianza", 0.5)) * 0.8,
                exitos=max(1, int(d.get("exitos", 1)) // 2), fallos=int(d.get("fallos", 0)) // 2, heredado=True,
                por_vivir=no_vivido,
            )
            self.requisitos[(req.verbo, req.objetivo)] = req
            n += 1
        return n

    def objetos(self, inventario: Dict[str, float]) -> Dict[str, float]:
        """Las claves del inventario que son objetos (todas, si el manual no lo declara)."""
        if self.claves_inventario is None:
            return {k: float(v) for k, v in inventario.items()}
        return {k: float(v) for k, v in inventario.items() if k in self.claves_inventario}

    def bloqueada(self, verbo: Verbo, objetivo: str) -> bool:
        """Paso 5 (5.2 b): una acción que nunca ha funcionado y ha fallado ``FALLOS_BLOQUEO`` veces seguidas
        no se vuelve a intentar hasta que el inventario gane un tipo de objeto nuevo. Una acción cuyo efecto
        puede salir (``puede_salir``) no se bloquea: si es probabilística, fallar seguido no dice que no
        funcione; lo que dicen los fallos lo recoge su coste (``tasa_estimada``)."""
        if self.puede_salir(verbo, objetivo):
            return False
        return self.fallos_seguidos.get((verbo, objetivo), 0) >= self.FALLOS_BLOQUEO

    def declarada(self, verbo: Verbo, objetivo: str) -> bool:
        """El manual declara la acción: es una de sus metas o tiene un requisito suyo (fuente «manual»)."""
        r = self.requisitos.get((verbo, objetivo))
        return (verbo, objetivo) in self.metas or (r is not None and r.fuente == "manual")

    def puede_salir(self, verbo: Verbo, objetivo: str) -> bool:
        """Según la experiencia (algún éxito) o el manual (``declarada``), el efecto de la acción puede salir,
        aunque sea con poca probabilidad."""
        r = self.requisitos.get((verbo, objetivo))
        return (r is not None and r.exitos > 0) or self.declarada(verbo, objetivo)

    def tasa_estimada(self, verbo: Verbo, objetivo: str) -> float:
        """Tasa de éxito estimada: (éxitos + w) / (éxitos + fallos + w), con w = ``PESO_MANUAL`` si el manual
        declara la acción (su declaración pesa como un éxito propio, como sus proposiciones) y 0 si no. Los
        fallos son los del requisito o, sin requisito aún, los intentos fallidos recordados (hasta
        ``MAX_INTENTOS``). 1 sin intentos."""
        clave = (verbo, objetivo)
        r = self.requisitos.get(clave)
        exitos = r.exitos if r is not None else 0
        fallos = r.fallos if r is not None else len(self.intentos.get(clave, []))
        w = Memoria.PESO_MANUAL if self.declarada(verbo, objetivo) else 0.0
        total = exitos + fallos + w
        return (exitos + w) / total if total > 0 else 1.0

    VERBOS_INCERTIDUMBRE = (Verbo.COGER, Verbo.USAR)   # M6-1: los verbos cuyo efecto aprende la sección

    def incertidumbre(self, verbo: Any, clase: str, contexto: Optional[str] = None) -> Optional[float]:
        """M6-1: de COGER y USAR, 0 si se conoce un requisito (del manual, previo D19; heredado; o de un efecto visto) o
        hay intentos fallidos (lo que estorba, G3-a, se aprende de ellos); 1 si no se ha probado. De los demás, None.
        R3 (``HERENCIA_COMO_PREVIO``): un requisito heredado que esta vida no ha visto funcionar no cuenta como sabido.

        **M6-1b, contexto de los intentos fallidos.** Un intento sin efecto se recuerda con lo que se llevaba
        (``contexto``, la clase de lo que se carga). Con otra cosa en la mano, el par vuelve a tener incertidumbre 1: lo
        que no funcionó con las manos vacías puede funcionar llevando algo (aprendizaje dependiente del contexto)."""
        if verbo not in self.VERBOS_INCERTIDUMBRE or not clase:
            return None
        clave = (verbo, clase)
        r = self.requisitos.get(clave)
        if r is not None and not (self.HERENCIA_COMO_PREVIO and r.por_vivir):
            return 0.0
        if clave in self.intentos:     # M6-1b: probado sin efecto, pero quizá con otra cosa en la mano
            probados = self.contextos.get(clave)
            return 0.0 if probados is None or contexto in probados else 1.0
        return 1.0

    def conocidos(self) -> int:
        """M6-2: los requisitos conocidos y, de cada par probado sin efecto, los contextos en que se probó."""
        vividos = (sum(not r.por_vivir for r in self.requisitos.values()) if self.HERENCIA_COMO_PREVIO
                   else len(self.requisitos))   # R3: lo heredado aún sin éxito vivido no cuenta como conocido
        return vividos + sum(len(self.contextos.get(k) or {None}) for k in self.intentos)

    def orienta(self, verbo: Verbo, objetivo: str, inventario: Dict[str, float], contexto: Optional[str] = None) -> bool:
        """R3 (``HERENCIA_COMO_PREVIO``): si lo heredado dice que (verbo, objetivo) funciona y esta vida aún no lo ha visto
        funcionar: con lo que se lleva, si no ha fallado cumpliéndolo; si ha fallado (``refutado``), solo con un
        ``contexto`` (lo que se lleva) con el que aún no se ha probado: lo que falló fue el medio."""
        r = self.requisitos.get((verbo, objetivo))
        if not (self.HERENCIA_COMO_PREVIO and r is not None and r.por_vivir):
            return False
        if r.refutado:
            return contexto is not None and contexto not in self.contextos.get((verbo, objetivo), set())
        return r.cumple_inventario(self.objetos(inventario))

    def llevado_por_refutado(self, contexto: Optional[str]) -> bool:
        """Paso 3: si lo que se lleva (``contexto``) lo pedía un requisito heredado que esta vida ha refutado."""
        return (self.HERENCIA_COMO_PREVIO and contexto is not None
                and any(r.refutado and r.por_vivir and contexto in r.descartado for r in self.requisitos.values()))

    def estorba(self, verbo: Verbo, objetivo: str, inventario: Dict[str, float]) -> Set[str]:
        """G3-a: lo que se lleva y se ha aprendido que impide (verbo, objetivo)."""
        return {k for k in self.estorbos.get((verbo, objetivo), set()) if inventario.get(k, 0.0) >= 1}

    def _contrastar(self, clave: Tuple[Verbo, str], r: Optional[RequisitoAccion]) -> None:
        """G3-a: tras un fallo, lo que se llevaba en todos los fallos sin causa conocida (al menos ``FALLOS_BLOQUEO``) y en
        ningún éxito del verbo (que ha tenido alguno) pasa a estorbar a la acción."""
        exitos = self.llevado_en_exito.get(clave[0])
        if exitos is None:
            return
        fallidos = [f for f in self.intentos.get(clave, []) if r is None or r.cumple_inventario(f)]
        if len(fallidos) < self.FALLOS_BLOQUEO:
            return
        comunes = {k for k in fallidos[0] if all(f.get(k, 0.0) >= 1 for f in fallidos)}
        estorba = comunes - exitos - (set(r.requiere_inventario) if r is not None else set())
        if estorba:
            self.estorbos[clave] = estorba

    def aprender_requisito(
        self,
        verbo: Verbo,
        objetivo: str,
        inv_antes: Dict[str, float],
        inv_despues: Dict[str, float],
        cerca: Set[str],
        exito: bool,
        cerca_despues: Optional[Set[str]] = None,
        delante: Optional[str] = None,
        distancias: Optional[Dict[str, Hashable]] = None,
        espacio: Cuerpo = SIN_ESPACIO,
        cambio: bool = False,
        contexto: Optional[str] = None,
    ) -> None:
        """Tras una acción con objetivo: contrasta el inventario de antes y de después.

        - Hay efecto si la acción tuvo éxito **y** el inventario cambió o, G3-b, cambió la cosa sobre la que se actuó
          (``cambio``: lo que se percibe en su sitio, como una puerta que se abre). Lo consumido fija la cantidad exacta;
          un requisito que no se conocía se descubre (fuente «experiencia»). Lo que aparece cerca y antes no
          estaba queda en ``aparece``. Si antes había fallado, lo que hay ahora y faltaba en todos los fallos
          se induce como requisito (5.2 a) y esos intentos se olvidan.
        - Sin efecto, el intento se recuerda. Si se creía cumplir el requisito, alguna cantidad desconocida
          es mayor: sube a lo que había + 1, salvo las que ya fijó lo consumido en un éxito.
        - ``delante``: la clase de lo que había delante; las clases donde funcionó forman ``requiere_delante``
          y aquellas donde solo ha fallado, ``delante_fallido`` (5.2 d).
        - Ganar un tipo de objeto que no se tenía desbloquea todas las acciones bloqueadas (5.2 b).
        - G3-a: con éxito, lo que se llevaba deja de estorbar a ese verbo; con fallo, se contrasta (``_contrastar``).
        - Un requisito descubierto por un primer éxito sin fallos previos solo registra el efecto: los requisitos
          de inventario los añade la inducción por diferencia.
        - ``distancias`` (clase → posición relativa que da el cuerpo, ``espacio``, hasta su ``radio_prueba``): con
          éxito, la posición relativa queda como válida para cada requisito de cercanía; con fallo y el inventario
          cumplido, como fallida si está más lejos que lo contiguo (salvo si ya funcionó desde ahí).
        - Inducción por diferencia: solo cuentan los fallos que no explica ya un requisito conocido (con el
          inventario del fallo por debajo de una cantidad conocida o estimada, el fallo ya tiene causa).
        - ``delante`` solo cuenta para USAR (COGER y COMER se orientan hacia su objetivo antes de actuar).
        - M6-1b: ``contexto`` (lo que se llevaba) queda con el intento fallido; un éxito lo olvida con los intentos.
        """
        if not self.activa or not objetivo:
            return
        if verbo != Verbo.USAR:
            delante = None
        distancias = distancias or {}
        antes_obj, despues_obj = self.objetos(inv_antes), self.objetos(inv_despues)
        claves = sorted(set(antes_obj) | set(despues_obj))
        antes = {k: antes_obj.get(k, 0.0) for k in claves}
        delta = {k: int(round(despues_obj.get(k, 0.0) - antes[k])) for k in claves}
        delta = {k: d for k, d in delta.items() if d}
        nuevos = {k for k, v in despues_obj.items() if v >= 1} - self._tenidos - {k for k, v in antes_obj.items() if v >= 1}
        if nuevos and self._tenidos_iniciado:
            self.fallos_seguidos.clear()          # novedad: se vuelve a probar lo bloqueado
        self._tenidos |= {k for k, v in antes_obj.items() if v >= 1} | nuevos
        self._tenidos_iniciado = True
        clave = (verbo, objetivo)
        r = self.requisitos.get(clave)
        if exito and (delta or cambio):
            llevado = {k for k, v in antes.items() if v >= 1}       # G3-a: llevarlo no impide este verbo
            self.llevado_en_exito.setdefault(verbo, set()).update(llevado)
            for k_e in [k_e for k_e in self.estorbos if k_e[0] == verbo]:
                self.estorbos[k_e] -= llevado
                if not self.estorbos[k_e]:
                    del self.estorbos[k_e]
            nuevo = r is None
            if r is None:
                r = self.requisitos[clave] = RequisitoAccion(verbo, objetivo, {}, set(), fuente="experiencia")
            elif r.por_vivir:              # paso 3: el primer éxito vivido de lo heredado
                if self.HERENCIA_COMO_PREVIO:   # de lo que pedía llevar, queda lo que se llevaba
                    r.requiere_inventario = {k: (n if n is None or antes.get(k, 0.0) >= n else int(antes[k]))
                                             for k, n in r.requiere_inventario.items() if antes.get(k, 0.0) >= 1}
                r.por_vivir = r.refutado = False
            r.exitos += 1
            r.efecto = dict(delta)
            for k, d in delta.items():
                if d < 0 and not nuevo:
                    r.requiere_inventario[k] = -d   # lo consumido es la cantidad exacta (corrige estimaciones por fallos)
            if cerca_despues is not None:
                r.aparece |= set(cerca_despues) - set(cerca)
            for c in r.requiere_cerca:
                if c in distancias:
                    r.cerca_ok.setdefault(c, set()).add(distancias[c])
                    r.cerca_fallida.get(c, set()).discard(distancias[c])
            if delante:
                r.requiere_delante.add(delante)
                r.delante_fallido.discard(delante)
            self.contextos.pop(clave, None)
            fallidos = [f for f in self.intentos.pop(clave, []) if r.cumple_inventario(f)]   # sin causa conocida
            if fallidos:                          # 5.2 a: inducción por diferencia
                for k, v in antes.items():
                    if v >= 1 and k not in r.requiere_inventario and all(f.get(k, 0.0) < 1 for f in fallidos):
                        r.requiere_inventario[k] = 1
            self.fallos_seguidos.pop(clave, None)
            r.ajustar_confianza(self.PASO_CONFIANZA_REQUISITO)
            return
        lista = self.intentos.setdefault(clave, [])
        lista.append({k: v for k, v in antes.items() if v})
        self.contextos.setdefault(clave, set()).add(contexto)
        del lista[: max(0, len(lista) - self.MAX_INTENTOS)]
        self.fallos_seguidos[clave] = self.fallos_seguidos.get(clave, 0) + 1
        self._contrastar(clave, r)
        if r is not None and r.cumple_inventario(antes):
            contiguo = espacio.magnitud(espacio.junto)
            for c in r.requiere_cerca:
                dc = distancias.get(c)
                if dc is not None and espacio.magnitud(dc) > contiguo and dc not in r.cerca_ok.get(c, set()):
                    r.cerca_fallida.setdefault(c, set()).add(dc)
        if r is not None and delante and delante not in r.requiere_delante:
            r.delante_fallido.add(delante)
        if r is not None and r.cumple(antes, cerca):
            if r.por_vivir and self.HERENCIA_COMO_PREVIO:   # R3: falla cumpliendo lo que dice el legado: el medio era falso
                r.refutado = True
                r.descartado |= set(r.requiere_inventario)
                r.requiere_inventario = {}
                r.fallos += 1
                r.ajustar_confianza(-self.PASO_CONFIANZA_REQUISITO)
                return
            r.fallos += 1
            for k, n in list(r.requiere_inventario.items()):
                if r.efecto.get(k, 0) < 0:
                    continue
                if n is None or n <= antes.get(k, 0.0):
                    r.requiere_inventario[k] = int(antes.get(k, 0.0)) + 1
            r.ajustar_confianza(-self.PASO_CONFIANZA_REQUISITO)

    def registrar_meta(
        self,
        verbo: Verbo,
        objetivo: str,
        exito: bool,
        inv_antes: Optional[Dict[str, float]],
        inv_despues: Optional[Dict[str, float]],
        delta_vitales: Dict[str, float],
        cambio: bool = False,
    ) -> bool:
        """Paso 5 (5.0): una meta se consigue con el primer ``Efecto`` con éxito de su verbo sobre su objetivo
        que además cambia algo: el inventario de objetos, alguna constante vital que sube (beber, comer,
        descansar) o, G3-b, la cosa sobre la que se actuó (``cambio``). Devuelve si se ha conseguido ahora."""
        meta = self.metas.get((verbo, objetivo))
        if meta is None or meta.conseguida or not exito:
            return False
        cambio_inv = inv_antes is not None and inv_despues is not None and self.objetos(inv_antes) != self.objetos(inv_despues)
        if cambio_inv or cambio or any(float(v) > 0.0 for v in delta_vitales.values()):
            meta.conseguida = True
            return True
        return False

def situacion_inventario(ctx: Contexto) -> Optional[Situacion]:
    """Inventario percibido, clases al alcance (no lugares) y clase de lo que hay delante (``cuerpo["delante"]``,
    si el mundo lo da), si el mundo da inventario. Para los requisitos y las metas. Lee piezas (D4): la
    ``Propiocepcion`` «yo» y las ``Exterocepcion``."""
    yo = ctx.onda.ev("Propiocepcion").get("yo")
    if yo is None or yo.carga.get("inventario") is None:
        return None
    piezas = list(ctx.onda.ev("Exterocepcion").values())
    cerca = {e.clase for e in piezas if e.rasgo("lugar") < 0.5 and e.rasgo("proximidad") >= 0.9}
    delante = (yo.carga.get("cuerpo") or {}).get("delante")
    return (dict(yo.carga["inventario"]), cerca,
            (str(delante.get("clase")) if isinstance(delante, dict) and delante.get("clase") else None),
            distancias(ctx.espacio, str(yo.carga.get("ubicacion") or ""), piezas))


def cargando(ctx: Contexto) -> Optional[str]:
    """M6-1b: la clase de lo que se lleva (``cargando`` de la ``Propiocepcion`` «yo»), o None."""
    yo = ctx.onda.ev("Propiocepcion").get("yo")
    llevado = yo.carga.get("cargando") if yo is not None else None
    return str(llevado) if llevado else None


def temida(ctx: Contexto, clase: str) -> bool:
    """F1-10 (``Proposicion.MIEDO_PREPARADO``): lo que la memoria cree peligroso (``Memoria.peligrosa``, el mismo criterio
    con que el primer contacto de Alimentarse no prueba lo peligroso) no se prueba por curiosidad, venga de lo vivido, de
    lo heredado o del manual. El miedo inhibe la aproximación exploratoria (Öhman y Mineka, 2001)."""
    return Proposicion.MIEDO_PREPARADO and bool(clase) and ctx.memoria.peligrosa(clase)


def a_la_vista(ctx: Contexto) -> List[Tuple[Verbo, str]]:
    """M6b: los pares (verbo, clase) que se podrían probar sobre las cosas a la vista: lo de delante primero y después
    por cercanía, con los verbos cuyo efecto aprende la sección (``Requisitos.VERBOS_INCERTIDUMBRE``) que el mundo admite y
    el cuerpo sabe hacer sobre una cosa (``Motor.actua_sobre_cosa``). F1-10: sin lo que se teme (``temida``)."""
    cuerpo = getattr(ctx, "cuerpo", None)
    motor = cuerpo.motor() if cuerpo is not None else None
    verbos = [v for v in Requisitos.VERBOS_INCERTIDUMBRE if v in ctx.verbos and (motor is None or motor.actua_sobre_cosa(v))]
    d = delante(ctx)
    clases = [str(d["clase"])] if d is not None else []
    clases += [p.clase for p in sorted(_cosas(ctx), key=lambda q: (-q.rasgo("proximidad"), q.id))]
    return [(v, c) for c in dict.fromkeys(clases) if not temida(ctx, c) for v in verbos]


def por_probar(ctx: Contexto) -> List[Tuple[Verbo, str]]:
    """M6b: los pares de ``a_la_vista`` cuyo efecto, con lo que se lleva, la memoria no sabe (``Memoria.incertidumbre``).
    R3 (``Requisitos.HERENCIA_COMO_PREVIO``): primero los que lo heredado dice que funcionan con lo que se lleva
    (``Requisitos.orienta``); en lo demás, el orden de ``a_la_vista``."""
    contexto = cargando(ctx)
    pares = [(v, c) for v, c in a_la_vista(ctx) if ctx.memoria.incertidumbre(v, c, contexto) > 0.0]
    req = ctx.memoria.seccion("requisitos") if ctx.memoria.tiene_seccion("requisitos") else None
    if not isinstance(req, Requisitos) or not req.HERENCIA_COMO_PREVIO or len(pares) < 2:
        return pares
    situacion = situacion_inventario(ctx)
    inventario = situacion[0] if situacion is not None else {}
    return sorted(pares, key=lambda par: not req.orienta(par[0], par[1], inventario, contexto))


def firmas(ctx: Contexto) -> Tuple[Dict[str, Hashable], Dict[Hashable, Tuple[Tuple[str, bool], ...]]]:
    """G3-b: dónde está cada cosa percibida (su posición, ``datos["pos"]``, o su id si no la tiene) y lo que se percibe en
    cada sitio: (clase, es lugar) de las piezas ``Exterocepcion`` que hay en él. Para ver si una acción cambió la cosa
    sobre la que se hizo."""
    sitio: Dict[str, Hashable] = {}
    hay: Dict[Hashable, List[Tuple[str, bool]]] = {}
    for p in ctx.onda.ev("Exterocepcion").values():
        pos = (p.carga.get("datos") or {}).get("pos")
        clave: Hashable = (int(pos[0]), int(pos[1])) if isinstance(pos, (list, tuple)) and len(pos) == 2 else p.id
        if p.rasgo("lugar") < 0.5:
            sitio[p.id] = clave
        hay.setdefault(clave, []).append((p.clase, p.rasgo("lugar") >= 0.5))
    return sitio, {k: tuple(sorted(v)) for k, v in hay.items()}


def distancias(espacio: Cuerpo, ubicacion: str, piezas: List[Pieza]) -> Dict[str, Hashable]:
    """Posición relativa (``espacio.relacion``) de la instancia más cercana de cada clase, hasta ``espacio.radio_prueba``
    (entre dos, la primera por ``espacio.orden``). Con posiciones (la del individuo, ``espacio.posicion``, y
    ``datos["pos"]``) la da el cuerpo; sin ellas, lo que está al alcance (proximidad ≥ 0,9) cuenta como ``espacio.junto``."""
    aqui = espacio.posicion(ubicacion)
    dist: Dict[str, Hashable] = {}
    for e in piezas:
        if e.rasgo("lugar") >= 0.5:
            continue
        pos = (e.carga.get("datos") or {}).get("pos")
        d: Optional[Hashable] = None
        if aqui is not None and isinstance(pos, (list, tuple)) and len(pos) == 2:
            d = espacio.relacion(aqui, (int(pos[0]), int(pos[1])))
        elif e.rasgo("proximidad") >= 0.9:
            d = espacio.junto
        if d is None:
            continue
        previo = dist.get(e.clase)
        if espacio.magnitud(d) <= espacio.radio_prueba and (previo is None or espacio.orden(d) < espacio.orden(previo)):
            dist[e.clase] = d
    return dist


class Requisito(Componente):
    """Componente general de S3 · Interpretar (D7): aprende requisitos, intentos y metas del efecto de cada acción."""

    tipo = "Requisito"
    fase_plasticidad = "efecto"   # D6: aprende del efecto, en ``Organismo._aprender``, donde se aprendían requisitos y metas

    def __init__(self, nombre: Optional[str] = None) -> None:
        super().__init__(nombre)
        self._antes: Optional[Situacion] = None   # inventario, cerca, delante y desplazamientos antes de actuar
        self._firmas: Optional[Tuple[Dict[str, Hashable], Dict[Hashable, Tuple[Tuple[str, bool], ...]]]] = None   # G3-b
        self._cargando: Optional[str] = None      # M6-1b: lo que se llevaba antes de actuar

    def activo(self, onda: Onda) -> bool:
        return False   # sin barridos: no cobra ni cuenta operaciones en el latido

    def seccion_memoria(self, perfil: Perfil) -> Optional[Tuple[str, Any]]:
        """D7: es el dueño de la sección «requisitos»."""
        return "requisitos", Requisitos()

    def marcar_elegibilidad(self, ctx: Contexto) -> None:
        self._antes = situacion_inventario(ctx)   # D6, traza de elegibilidad: lo que había antes de actuar (requisitos)
        self._firmas = firmas(ctx) if self._antes is not None else None   # G3-b: lo que había en el sitio de cada cosa
        self._cargando = cargando(ctx)            # M6-1b: el contexto del intento

    def aprender(self, ctx: Contexto) -> None:
        """Tras una acción, con experiencia (lo llama el Core): contrasta el inventario de antes y de después para sus
        requisitos (USAR y COGER) y, si el manual declara metas, si la acción consiguió alguna (paso 5)."""
        previa = ctx.onda.ei("Accion").get("Accion")
        if previa is None:
            return
        c = previa.carga
        req = cast(Requisitos, ctx.memoria.seccion_propia("requisitos", type(self).__name__))
        ahora_inv = situacion_inventario(ctx)
        objetivo = str(c.get("clase") or c.get("objetivo") or "")
        antes = self._antes
        cambio = (c["verbo"] in (Verbo.USAR, Verbo.COGER) and bool(c.get("exito"))
                  and self._cambio(ctx, str(c.get("objetivo") or "")))
        if c["verbo"] in (Verbo.USAR, Verbo.COGER) and antes is not None and ahora_inv is not None:
            req.aprender_requisito(c["verbo"], objetivo, antes[0], ahora_inv[0], antes[1], bool(c.get("exito")),
                                   cerca_despues=ahora_inv[1], delante=antes[2], distancias=antes[3], espacio=ctx.espacio,
                                   cambio=cambio, contexto=self._cargando)
        if req.metas:   # paso 5: metas del manual (solo si el mundo las declara)
            req.registrar_meta(c["verbo"], objetivo, bool(c.get("exito")), antes[0] if antes is not None else None,
                               ahora_inv[0] if ahora_inv is not None else None, dict(c.get("delta", {})), cambio=cambio)

    def _cambio(self, ctx: Contexto, objetivo: str) -> bool:
        """G3-b: si cambió lo que se percibe en el sitio de la cosa sobre la que se actuó (``objetivo``, su id). Solo con
        el sitio aún a la vista: lo que deja de verse no cuenta como cambio."""
        if self._firmas is None or objetivo not in self._firmas[0]:
            return False
        clave = self._firmas[0][objetivo]
        despues = firmas(ctx)[1]
        return clave in despues and despues[clave] != self._firmas[1].get(clave)
