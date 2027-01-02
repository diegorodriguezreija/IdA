"""La sección «efectos» de la Memoria (D29, encargo 103): qué provoca cada acto y en qué condiciones. Su dueño es
``Prevision`` (S3 · Interpretar), el único que la escribe.

**Qué guarda.** Por acto (tipo y clase de la cosa) y por contexto (lo que se lleva, si la cosa estaba cerrada al paso y si
sus datos coinciden con los de lo que se lleva): los intentos, cuántas veces salió cada efecto y, por necesidad, las veces
en que podía aliviarse.

**Condiciones** (``sabe``). Un efecto se da por incondicional mientras los fallos no pasen de ``RUIDO``. Si pasan, se busca
qué tienen en común los éxitos (``ACUERDO``) y separa los fallos; como mucho ``MAX_CONDICIONES``. La coincidencia de datos
solo se mira si lo demás no basta.

**Herencia.** Pasa al linaje aunque no esté demostrado (excepción de D29 a la barrera del legado), con cada contexto topado a
``TOPE_HEREDADO`` y su proporción intacta: lo heredado orienta y unas pocas pruebas propias lo corrigen.
"""

import math
from typing import Any, Dict, FrozenSet, Iterable, List, Optional, Tuple

from ida.nucleo.memoria.proposiciones import Proposicion
from ida.nucleo.memoria.secciones import Seccion

SECCION = "efectos"

Acto = Tuple[str, str]                                          # (tipo, clase de la cosa o "")
Efecto = Tuple[str, str]                                        # (qué, de qué clase o necesidad, o "")
Contexto = Tuple[FrozenSet[str], bool, Optional[bool]]          # (lo que se lleva, cerrada, coincide con lo que se lleva)
Saber = Tuple[float, Tuple[str, ...]]                           # (probabilidad, condiciones)

GANA, PIERDE, ALIVIA, APARECE = "gana", "pierde", "alivia", "aparece"
MANOS_LIBRES: Efecto = ("manos_libres", "")
PASO: Efecto = ("paso", "")
DESAPARECE: Efecto = ("desaparece", "")

# Condiciones, como texto: su orden alfabético desempata
ABIERTO, CERRADO, DISTINTO, IGUAL, LLEVO = "abierto", "cerrado", "distinto", "igual", "llevo:"


class Cuenta:
    """Lo vivido con un acto en un contexto."""

    __slots__ = ("intentos", "efectos", "ocasiones")

    def __init__(self) -> None:
        self.intentos = 0.0
        self.efectos: Dict[Efecto, float] = {}
        self.ocasiones: Dict[str, float] = {}     # necesidad -> intentos en que podía aliviarse

    def pruebas(self) -> float:
        return max([self.intentos, *self.ocasiones.values()])


def condiciones_de(cx: Contexto) -> FrozenSet[str]:
    llevo, cerrada, igual = cx
    return frozenset([LLEVO + x for x in llevo] + ([] if llevo else [LLEVO]) + [CERRADO if cerrada else ABIERTO]
                     + ([] if igual is None else [IGUAL if igual else DISTINTO]))


class Efectos(Seccion):
    RUIDO = 0.1                              # fracción de fallos que aún no pide una condición
    ACUERDO = 0.9                            # en qué fracción de los éxitos debe estar una condición
    MAX_CONDICIONES = 3
    TOPE_HEREDADO = Proposicion.CONFIRMACIONES_MINIMAS   # lo heredado pesa, por contexto, como mucho esto

    def __init__(self) -> None:
        self.actos: Dict[Acto, Dict[Contexto, Cuenta]] = {}
        self._sabido: Dict[Tuple[Acto, Efecto], Optional[Saber]] = {}

    def _cuenta(self, acto: Acto, cx: Contexto) -> Cuenta:
        return self.actos.setdefault(acto, {}).setdefault(cx, Cuenta())

    def anotar(self, acto: Acto, cx: Contexto, efectos: Iterable[Efecto], ocasiones: Iterable[str], parcial: bool = False) -> None:
        """Un intento. ``parcial``: el último de la vida, del que solo se ve si alivió; no cuenta para los demás efectos."""
        c = self._cuenta(acto, cx)
        c.intentos += 0 if parcial else 1
        for e in efectos:
            c.efectos[e] = c.efectos.get(e, 0.0) + 1
        for n in ocasiones:
            c.ocasiones[n] = c.ocasiones.get(n, 0.0) + 1
        self._sabido.clear()

    def sabe(self, acto: Acto, efecto: Efecto) -> Optional[Saber]:
        """Con qué probabilidad ``acto`` provoca ``efecto`` y en qué condiciones, o None si nunca lo ha provocado."""
        clave = (acto, efecto)
        if clave not in self._sabido:
            self._sabido[clave] = self._inducir(acto, efecto)
        return self._sabido[clave]

    def _inducir(self, acto: Acto, efecto: Efecto) -> Optional[Saber]:
        casos: List[Tuple[FrozenSet[str], float, float]] = []     # (condiciones, éxitos, fallos)
        for cx, c in self.actos.get(acto, {}).items():
            n = c.ocasiones.get(efecto[1], 0.0) if efecto[0] == ALIVIA else c.intentos
            s = min(n, c.efectos.get(efecto, 0.0))
            if n > 0:
                casos.append((condiciones_de(cx), s, n - s))
        if sum(s for _, s, _ in casos) <= 0:
            return None
        conds: Tuple[str, ...] = ()
        while True:
            exitos, fallos = sum(s for _, s, _ in casos), sum(f for _, _, f in casos)
            if len(conds) >= self.MAX_CONDICIONES or fallos <= self.RUIDO * (exitos + fallos):
                break
            libres = sorted({x for ls, _, _ in casos for x in ls} - set(conds))
            mejor = (self._separa(casos, [x for x in libres if x not in (IGUAL, DISTINTO)], exitos, fallos)
                     or self._separa(casos, [x for x in libres if x in (IGUAL, DISTINTO)], exitos, fallos))
            if mejor is None:
                break
            conds += (mejor,)
            casos = [c for c in casos if mejor in c[0]]
        return (exitos + 0.5) / (exitos + fallos + 1.0), conds

    def _separa(self, casos: List[Tuple[FrozenSet[str], float, float]], opciones: List[str], exitos: float,
                fallos: float) -> Optional[str]:
        """La condición presente en casi todos los éxitos y con menos fallos, si quita alguno; o None."""
        validas = []
        for x in opciones:
            s, f = sum(c[1] for c in casos if x in c[0]), sum(c[2] for c in casos if x in c[0])
            if s >= self.ACUERDO * exitos and f < fallos * (1.0 - self.RUIDO):
                validas.append((f / (f + s), x))
        return min(validas)[1] if validas else None

    def contextos(self) -> int:
        return sum(len(t) for t in self.actos.values())

    # --- linaje ---------------------------------------------------------------------------------------------------------
    def legado(self, ahora: int) -> Dict[str, Any]:
        """Una fila por contexto, en el orden en que se vivieron (desempata entre planes igual de buenos)."""
        filas = [[tipo, clase, sorted(cx[0]), cx[1], cx[2], c.intentos, [[*e, n] for e, n in c.efectos.items()],
                  [[k, n] for k, n in c.ocasiones.items()]]
                 for (tipo, clase), t in self.actos.items() for cx, c in t.items()]
        return {SECCION: filas} if filas else {}

    def heredar(self, legado: Dict[str, Any], tasa: float = 1.0) -> int:
        if not self.activa:
            return 0
        filas = list(legado.get(SECCION) or [])
        if tasa < 1.0:      # los contextos más probados, en su orden
            mejores = sorted(range(len(filas)), key=lambda i: (-float(filas[i][5]), i))[:math.ceil(max(0.0, tasa) * len(filas))]
            filas = [filas[i] for i in sorted(mejores)]
        for tipo, clase, llevo, cerrada, igual, intentos, efectos, ocasiones in filas:
            c = self._cuenta((str(tipo), str(clase)), (frozenset(llevo), bool(cerrada), None if igual is None else bool(igual)))
            k = min(1.0, self.TOPE_HEREDADO / max([1e-9, float(intentos), *(float(n) for _, n in ocasiones)]))
            c.intentos = float(intentos) * k
            c.efectos = {(str(a), str(b)): float(n) * k for a, b, n in efectos}
            c.ocasiones = {str(a): float(n) * k for a, n in ocasiones}
        self._sabido.clear()
        return len(filas)
