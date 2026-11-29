"""Hechos de la vida (O5): se deducen comparando el estado al final de cada latido con el del latido anterior.

No se toca el motor: el deductor solo lee el organismo (como el observador) y guarda una instantánea pequeña de lo que
compara. Los hechos no llevan frases: tipo y parámetros (catálogo v1 en ``ida/telemetria/esquema.py``, ``HECHOS``); la
interfaz forma la frase en el idioma elegido.

Lo que se compara:

- ``nace``: el primer latido de un organismo nuevo. Lo que el individuo ya trae al nacer (manual, herencia) es la
  línea de partida: no se cuenta como aprendido.
- ``primera_vez``: la primera acción con éxito de cada (verbo, clase) en la vida.
- ``aprende``: una proposición nueva, que pasa a demostrada o que vuelve a hipótesis desde refutada
  (``saber: proposicion``); o un requisito de acción nuevo, que cambia lo que pide o produce, o que se ve cumplirse por
  primera vez (``saber: requisito``, sección «requisitos» de la memoria, si el mundo la monta).
- ``duda`` / ``refuta``: una proposición demostrada que vuelve a hipótesis / una que pasa a refutada.
- ``peligro``: cada ``aprende`` de una proposición «hace daño», con el daño esperado de un encuentro si la sección
  «peligros» lo estima.
- ``sorpresa``: cada pieza ``Sorpresa`` del latido: la de la expectativa (con lo esperado, que es la expectativa que
  quedó anotada al final del latido anterior, y lo obtenido) o la del modelo de transiciones (F1, con su error).
- ``logro``: cada logro nuevo de la puntuación del mundo (si la puntuación tiene una lista ``logros``).
- ``estrategia``: una estrategia que entra en las activas (``inicio``) o sale (``fin``, con su estado final).
- ``duerme`` / ``despierta``: cambios del sueño del cuerpo (``despierta`` lleva el motivo que anota el Core).
- ``muere``: el latido en que la vitalidad llega a cero, con la causa que da el Core.
- ``olvida``: lo que estaba en el latido anterior y ya no está (hoy solo lo quita ``Memoria.consolidar`` al dormir):
  proposiciones, requisitos y recuerdos agregados (verbo × clase), cada uno con su estado y su fuente al olvidarse, y
  las aristas del mapa olvidadas, solo como contador. Se deduce comparando las dos instantáneas: no se llama a nada que
  olvide.

La fuente de cada proposición (``Fuentes``): ``herencia`` (marca de herencia), ``biblioteca`` (tiene autoridad y una
lectura ``leido`` de la biblioteca la afirmó o la negó en esta vida, según el registro de lecturas de la memoria), ``manual``
(tiene autoridad que no viene de la biblioteca, o ya la tenía al nacer) y ``experiencia`` (confirmaciones o
refutaciones propias, más allá de las que pone la herencia; o ninguna otra fuente). ``fuentes`` son todas, en ese
orden, y ``fuente`` (la principal) es la primera: sin biblioteca, la misma regla de antes (herencia, manual,
experiencia).
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set, Tuple

from ida.nucleo.biblioteca import EstadoLectura, Veredicto
from ida.nucleo.memoria.proposiciones import Proposicion
from ida.nucleo.onda import Onda
from ida.nucleo.vocabulario import Relacion

Firma = Tuple[Any, ...]
Clave = Tuple[str, str]            # (sujeto, nombre de la relación) o (verbo, clase)
ORDEN_FUENTES = ("herencia", "biblioteca", "manual", "experiencia")   # ``fuente`` es la primera de ``fuentes``
VEREDICTOS_DE_AUTORIDAD = frozenset({Veredicto.AFIRMA.value, Veredicto.NIEGA.value})   # los que cambian ``c_aut``


@dataclass
class _Instantanea:
    saber: Dict[Tuple[str, str], str] = field(default_factory=dict)        # (sujeto, relación) -> estado
    requisitos: Dict[Tuple[str, str], Firma] = field(default_factory=dict)  # (verbo, objetivo) -> firma
    logros: Set[str] = field(default_factory=set)
    estrategias: Dict[str, Any] = field(default_factory=dict)              # id -> pieza (para leer su estado al salir)
    dormido: bool = False
    expectativa: Optional[Tuple[str, str, float]] = None                   # (verbo, clase, esperado)
    # C10, para ``olvida``: cómo era cada saber (lo olvidado ya no se puede leer en la memoria)
    detalle: Dict[Clave, Dict[str, Any]] = field(default_factory=dict)      # (sujeto, relación) -> estado, fuente...
    fuente_req: Dict[Clave, str] = field(default_factory=dict)              # (verbo, objetivo) -> fuente
    recuerdos: Dict[Clave, Tuple[int, float, str]] = field(default_factory=dict)   # (verbo, clase) -> n, media, fuente
    aristas: Set[Tuple[str, str]] = field(default_factory=set)              # (origen, destino) del mapa


def autoridad(p: Any) -> bool:
    """Si la proposición tiene testimonio de autoridad (``c_aut``): del manual o de la biblioteca."""
    return p.c_aut is not None and p.w_aut > 0.0


def leidas(org: Any) -> Set[Clave]:
    """Las proposiciones que la biblioteca contestó en esta vida: las claves de la respuesta de cada lectura ``leido``
    del registro de lecturas de la memoria (``Memoria.lecturas``, ``RegistroLectura.respuesta``, que escribe ``Estudio``
    al aplicar la autoridad de la biblioteca) con veredicto ``afirma`` o ``niega``: con ``no_sabe`` o ``invalido``,
    ``Proposicion.aplicar_autoridad`` no cambia nada. Solo lee."""
    claves: Set[Clave] = set()
    for reg in list(getattr(org.memoria, "lecturas", None) or []):
        if reg.estado != EstadoLectura.LEIDO or not reg.respuesta:
            continue
        for k, v in reg.respuesta.items():
            if not isinstance(v, dict) or v.get("veredicto") not in VEREDICTOS_DE_AUTORIDAD:
                continue
            sujeto, _, relacion = str(k).rpartition(":")
            claves.add((sujeto, relacion))
    return claves


class Fuentes:
    """De qué fuentes viene cada saber de una vida. Una por organismo (va con su ``Deductor``).

    Guarda la línea de partida (lo que el individuo trae al nacer): las proposiciones con autoridad (el manual, también
    las heredadas que la conservan) y los recuerdos agregados heredados, por objeto. Así una proposición del manual que
    después lee en la biblioteca lleva las dos fuentes, y una que se olvida y vuelve a nacer de la experiencia ya no es
    del manual. Solo lee."""

    def __init__(self) -> None:
        self._iniciada = False
        self._manual: Dict[Clave, Any] = {}       # (sujeto, relación) -> la proposición con autoridad al nacer
        self._recuerdos: Dict[Clave, Any] = {}    # (verbo, clase) -> el recuerdo heredado

    def calcular(self, org: Any) -> Dict[Clave, Tuple[str, ...]]:
        """Las fuentes de cada proposición de la memoria, en el orden de ``ORDEN_FUENTES``."""
        mem = org.memoria
        leid = leidas(org)
        if not self._iniciada:
            self._iniciada = True
            self._manual = {(p.sujeto, p.relacion.name): p for p in mem.saber.values()
                            if autoridad(p) and (p.sujeto, p.relacion.name) not in leid}
            self._recuerdos = {(str(getattr(v, "value", v)), str(c)): r for (v, c), r in mem.registros.items()}
        return {(p.sujeto, p.relacion.name): self._de(p, leid) for p in mem.saber.values()}

    def _de(self, p: Any, leid: Set[Clave]) -> Tuple[str, ...]:
        clave = (p.sujeto, p.relacion.name)
        fuentes: List[str] = []
        if p.heredada:
            fuentes.append("herencia")
        if autoridad(p):
            if clave in leid:
                fuentes.append("biblioteca")
            if clave not in leid or self._manual.get(clave) is p:
                fuentes.append("manual")
        base = Proposicion.CONFIRMACIONES_MINIMAS - 1 if p.heredada else 0   # las que pone la herencia (``heredar``)
        if p.confirmaciones > base or p.refutaciones > 0 or not fuentes:
            fuentes.append("experiencia")
        return tuple(fuentes)

    def recuerdo(self, clave: Clave, r: Any) -> str:
        """La fuente de un recuerdo agregado (verbo × clase): ``herencia`` si es el heredado al nacer, si no
        ``experiencia``."""
        return "herencia" if self._recuerdos.get(clave) is r else "experiencia"


def _requisitos(org: Any) -> Dict[Tuple[str, str], Any]:
    mem = org.memoria
    if not mem.tiene_seccion("requisitos"):
        return {}
    reqs = getattr(mem.seccion("requisitos"), "requisitos", None)
    if not isinstance(reqs, dict):
        return {}
    return {(str(getattr(v, "value", v)), str(o)): r for (v, o), r in reqs.items()}


def requisito(clave: Tuple[str, str], r: Any) -> Dict[str, Any]:
    """Un requisito de acción en la forma del hecho ``aprende`` de requisito (sin ``tipo`` ni ``saber``)."""
    return {"verbo": clave[0], "clase": clave[1], "requiere": dict(r.requiere_inventario), "cerca": sorted(r.requiere_cerca),
            "efecto": dict(r.efecto), "confirmado": r.exitos >= 1, "fuente": str(r.fuente), "confianza": round(float(r.confianza), 3)}


def requisitos(org: Any) -> List[Dict[str, Any]]:
    """Todos los requisitos de acción de la memoria (del manual y de la experiencia), en un orden estable."""
    return [requisito(k, r) for k, r in sorted(_requisitos(org).items())]


def fuente(fuentes: Tuple[str, ...]) -> str:
    """La fuente principal: la primera de ``fuentes`` (``herencia``, ``biblioteca``, ``manual`` o ``experiencia``)."""
    return fuentes[0] if fuentes else "experiencia"


def _firma(r: Any) -> Firma:
    return (tuple(sorted(r.requiere_inventario.items())), tuple(sorted(r.requiere_cerca)), tuple(sorted(r.efecto.items())),
            r.exitos >= 1)


def _dano(org: Any, clase: str) -> Optional[float]:
    """Daño esperado de un encuentro con ``clase``, si la sección «peligros» lo estima (consulta sin efectos)."""
    mem = org.memoria
    if not mem.tiene_seccion("peligros"):
        return None
    estimar = getattr(mem.seccion("peligros"), "dano_propio", None)
    if estimar is None:
        return None
    return round(float(estimar(clase, True)), 3)


class Deductor:
    """Deduce los hechos de una vida, latido a latido. Uno por organismo."""

    def __init__(self) -> None:
        self._previo: Optional[_Instantanea] = None
        self._acciones: Set[Tuple[str, str]] = set()
        self.fuentes = Fuentes()
        self._fuentes: Dict[Clave, Tuple[str, ...]] = {}   # las del registro en curso (``mapa_fuentes``)

    def mapa_fuentes(self, org: Any) -> Dict[Clave, Tuple[str, ...]]:
        """Las fuentes de cada proposición ahora (``Fuentes.calcular``). El observador lo pide al empezar cada registro
        y los hechos de ese registro usan las mismas."""
        self._fuentes = self.fuentes.calcular(org)
        return self._fuentes

    def fuentes_de(self, p: Any) -> Tuple[str, ...]:
        """Las fuentes de una proposición en el registro en curso."""
        f = self._fuentes.get((p.sujeto, p.relacion.name))
        return f if f is not None else self.fuentes._de(p, set())

    def _instantanea(self, org: Any, onda: Onda, logros: List[str]) -> _Instantanea:
        mem = org.memoria
        exp = mem.expectativa
        reqs = _requisitos(org)
        detalle: Dict[Clave, Dict[str, Any]] = {}
        for p in mem.saber.values():
            fuentes = self.fuentes_de(p)
            detalle[(p.sujeto, p.relacion.name)] = {"estado": p.estado(onda.ciclo).name.lower(), "fuente": fuente(fuentes),
                                                    "fuentes": list(fuentes), "confianza": round(float(p.confianza), 3)}
        recuerdos: Dict[Clave, Tuple[int, float, str]] = {}
        for (v, c), reg in mem.registros.items():
            clave = (str(getattr(v, "value", v)), str(c))
            recuerdos[clave] = (int(reg.n), round(float(reg.media), 3), self.fuentes.recuerdo(clave, reg))
        return _Instantanea(
            saber={k: d["estado"] for k, d in detalle.items()},
            requisitos={k: _firma(r) for k, r in reqs.items()},
            logros=set(logros),
            estrategias=dict(onda.estrategias),
            dormido=bool(org.soma.dormido),
            expectativa=(str(exp.verbo.value), str(exp.clase), float(exp.esperado)) if exp is not None else None,
            detalle=detalle,
            fuente_req={k: str(r.fuente) for k, r in reqs.items()},
            recuerdos=recuerdos,
            aristas={(str(o), str(d)) for o, vecinos in mem.mapa.items() for d in vecinos},
        )

    def deducir(self, org: Any, onda: Onda, registro: Dict[str, Any]) -> List[Dict[str, Any]]:
        if not self.fuentes._iniciada:
            self.mapa_fuentes(org)
        logros: List[str] = registro["score"]["logros"]
        ahora = self._instantanea(org, onda, logros)
        previo, self._previo = self._previo, ahora
        hechos: List[Dict[str, Any]] = []
        if previo is None:
            hechos.append({"tipo": "nace", "individuo": registro["individuo"], "generacion": registro["generacion"],
                           "heredados": int(org.memoria.heredados)})
            previo = ahora   # lo que trae al nacer es la línea de partida
        self._accion(registro.get("accion"), hechos)
        self._saber(org, onda, previo, ahora, hechos)
        self._requisitos(org, previo, ahora, hechos)
        self._olvida(previo, ahora, hechos)
        self._sorpresas(onda, previo, hechos)
        hechos.extend({"tipo": "logro", "nombre": n} for n in logros if n not in previo.logros)
        self._estrategias(previo, ahora, hechos)
        if ahora.dormido and not previo.dormido:
            hechos.append({"tipo": "duerme"})
        elif previo.dormido and not ahora.dormido:
            hechos.append({"tipo": "despierta", "motivo": str(onda.notas.get("despierta", "") or "")})
        if not org.soma.esta_vivo:
            hechos.append({"tipo": "muere", "causa": str(org._causa_de_muerte(onda)), "latidos": int(onda.ciclo),
                           "puntuacion": registro["score"]["puntuacion"]})
        return hechos

    def _accion(self, accion: Optional[Dict[str, Any]], hechos: List[Dict[str, Any]]) -> None:
        if not accion or accion.get("exito") is not True or not accion.get("clase"):
            return
        clave = (accion["verbo"], accion["clase"])
        if clave not in self._acciones:
            self._acciones.add(clave)
            hechos.append({"tipo": "primera_vez", "verbo": clave[0], "clase": clave[1]})

    def _saber(self, org: Any, onda: Onda, previo: _Instantanea, ahora: _Instantanea, hechos: List[Dict[str, Any]]) -> None:
        for (sujeto, rel), estado in ahora.saber.items():
            antes = previo.saber.get((sujeto, rel))
            if antes == estado:
                continue
            p = org.memoria.saber.get((sujeto, Relacion[rel]))
            if p is None:
                continue
            confianza = round(float(p.confianza), 3)
            if antes is None or estado == "demostrada" or (antes == "refutada" and estado == "hipotesis"):
                fuentes = self.fuentes_de(p)
                hechos.append({"tipo": "aprende", "saber": "proposicion", "clase": sujeto, "relacion": rel, "estado": estado,
                               "fuente": fuente(fuentes), "fuentes": list(fuentes), "confianza": confianza})
                if rel == Relacion.PELIGROSO.name:
                    hechos.append({"tipo": "peligro", "clase": sujeto, "estado": estado, "dano": _dano(org, sujeto),
                                   "confianza": confianza})
            elif estado == "refutada":
                hechos.append({"tipo": "refuta", "clase": sujeto, "relacion": rel, "confianza": confianza})
            else:   # de demostrada a hipótesis
                hechos.append({"tipo": "duda", "clase": sujeto, "relacion": rel, "confianza": confianza})

    @staticmethod
    def _requisitos(org: Any, previo: _Instantanea, ahora: _Instantanea, hechos: List[Dict[str, Any]]) -> None:
        cambiados = [k for k, f in ahora.requisitos.items() if previo.requisitos.get(k) != f]
        if not cambiados:
            return
        reqs = _requisitos(org)
        for clave in cambiados:
            hechos.append({"tipo": "aprende", "saber": "requisito", **requisito(clave, reqs[clave])})

    @staticmethod
    def _olvida(previo: _Instantanea, ahora: _Instantanea, hechos: List[Dict[str, Any]]) -> None:
        """Un hecho ``olvida`` con todo lo que estaba en el latido anterior y ya no está, tal como era entonces."""
        saberes: List[Dict[str, Any]] = []
        for (sujeto, rel), d in sorted(previo.detalle.items()):
            if (sujeto, rel) not in ahora.detalle:
                saberes.append({"saber": "proposicion", "clase": sujeto, "relacion": rel, **d})
        for (verbo, clase), firma in sorted(previo.requisitos.items()):
            if (verbo, clase) not in ahora.requisitos:
                saberes.append({"saber": "requisito", "verbo": verbo, "clase": clase, "confirmado": bool(firma[3]),
                                "fuente": previo.fuente_req.get((verbo, clase), "")})
        for (verbo, clase), (n, media, origen) in sorted(previo.recuerdos.items()):
            if (verbo, clase) not in ahora.recuerdos:
                saberes.append({"saber": "recuerdo", "verbo": verbo, "clase": clase, "n": n, "media": media, "fuente": origen})
        aristas = len(previo.aristas - ahora.aristas)
        if saberes or aristas:
            hechos.append({"tipo": "olvida", "saberes": saberes, "aristas": aristas})

    def cierre(self, org: Any, onda: Onda, registro: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Los hechos de lo aprendido al morir (``Organismo._aprender_de_la_muerte``, después del último latido): solo lo
        que cambió en la memoria (``aprende``, ``peligro``, ``duda``, ``refuta``). Nada de ``muere``, sorpresas, logros ni
        estrategias: eso ya salió en el último latido."""
        ahora = self._instantanea(org, onda, registro["score"]["logros"])
        previo, self._previo = self._previo, ahora
        if previo is None:
            return []
        hechos: List[Dict[str, Any]] = []
        self._saber(org, onda, previo, ahora, hechos)
        self._requisitos(org, previo, ahora, hechos)
        return hechos

    @staticmethod
    def _sorpresas(onda: Onda, previo: _Instantanea, hechos: List[Dict[str, Any]]) -> None:
        for p in onda.ev("Sorpresa").values():
            c = p.carga
            if "rpe" in c:
                h: Dict[str, Any] = {"tipo": "sorpresa", "origen": "expectativa", "clase": "", "rpe": float(c["rpe"])}
                if previo.expectativa is not None:
                    verbo, clase, esperado = previo.expectativa
                    h.update({"verbo": verbo, "clase": clase, "esperado": round(esperado, 3),
                              "obtenido": round(esperado + float(c["rpe"]), 3)})
                hechos.append(h)
            elif "error" in c:
                hechos.append({"tipo": "sorpresa", "origen": "modelo", "sistema": str(c.get("sistema", "")),
                               "clase": str(c.get("clase", "")), "error": round(float(c["error"]), 4)})

    @staticmethod
    def _estrategias(previo: _Instantanea, ahora: _Instantanea, hechos: List[Dict[str, Any]]) -> None:
        for pid, p in ahora.estrategias.items():
            if pid not in previo.estrategias:
                hechos.append({"tipo": "estrategia", "sistema": p.sistema, "nombre": str(p.carga.get("nombre", "")), "cambio": "inicio"})
        for pid, p in previo.estrategias.items():
            if pid not in ahora.estrategias:
                hechos.append({"tipo": "estrategia", "sistema": p.sistema, "nombre": str(p.carga.get("nombre", "")), "cambio": "fin",
                               "estado": str(p.carga.get("estado", "") or "")})
