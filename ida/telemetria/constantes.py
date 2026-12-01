"""Constantes por sistema (O22): unas pocas cifras por vida que dicen si cada sistema cumple su objetivo.

Como las constantes vitales de un médico: sirven para diagnosticar y para que una mejora de Score muestre su efecto
dentro del organismo (D18: la mejora se atribuye al sistema cuyo objetivo sirve). **Medir no es optimizar:** ninguna
pieza de ``ida/`` que decida lee estas cifras; si algún día modulan la Onda, será otra decisión con su D propia.

Solo lectura (O3). ``Constantes(org)`` toma la línea de partida al nacer; ``latir(org, onda)`` acumula al final de cada
latido (se engancha en ``al_latir``, como la anotación de ``herramientas/evaluar_crafter.py``); ``cerrar(org)``, después
de ``Organismo.vivir`` (incluido lo que se aprende al morir), da el diccionario de la vida. No toca piezas, la memoria ni
el cuerpo, y no necesita el observador del registro del latido. Vale en cualquier mundo: si un dato no existe en un mundo
(un Componente no montado, un mecanismo apagado, ningún caso en la vida), la constante es ``None``, no 0.

Constantes (las unidades, en ``UNIDADES``):

- **Core** (integra y llega a tiempo), sobre los latidos despiertos (los que ejecutan S1, S2 y S3: sin la fase
  ``dormir``):
  ``core.cortados``, % con guillotina (``Onda.guillotina``; hoy solo la salta el plazo, porque ``control_vital`` se llama
  siempre con coste 0); ``core.amplitud_agotada``, % en que se rechazó alguna pieza por falta de amplitud
  (``Onda.amplitud_agotada``); ``core.uso_plazo``, media de ``ms_cognicion`` / plazo del latido, en % (margen hasta la
  guillotina; con plazo lógico, en operaciones).
- **S1** (sobrevive), sobre todos los latidos:
  ``s1.confort``, % con todas las necesidades declaradas (``Perfil.necesidades``) en su zona de confort (déficit 0);
  ``s1.deficit_max``, media del mayor déficit de cada latido, en %; ``s1.dano_100``, vitalidad perdida (escala 0-100)
  por cada 100 latidos, de las bajadas de ``Soma.vitalidad`` entre latidos (cualquier causa); ``s1.muerte_necesidad``,
  si la vida acabó por una necesidad agotada según la causa del Core (``Organismo.causa_muerte``, una necesidad
  declarada que no es la salud).
- **S2** (valora y extrapola lo que gusta y lo que no):
  ``s2.rpe_medio``, media de |RPE| de las expectativas de valor: la ``Expectativa`` que anota la memoria al actuar
  (``Memoria.proyectar``, la media de lo vivido con ese verbo y esa clase) frente al balance que la memoria aprende
  del efecto en el latido siguiente (``Proposiciones.aprender``; el incremento de ``Registro.suma``); en unidades de
  balance. ``s2.rpe_tendencia``, |RPE| medio de la segunda mitad de la vida menos el de la primera (por el latido de la
  acción; negativo: predice mejor). ``s2.signo_primera``, % de acierto del signo en la primera interacción con cada
  clase: la primera acción de la vida con COMER, ATACAR, COGER o USAR sobre una clase cuyo balance tiene signo
  (|balance| ≥ 0,25, el margen de ``Proposiciones``); el valor esperado es la valencia de S2 para ese objeto en el
  latido de la acción (pieza ``Valor`` cuyo id es el objetivo de la acción; si no la hay, la media de las ``Valor`` de
  esa clase). Acierta si la valencia tiene el mismo signo que el balance (valencia 0 no acierta); sin pieza ``Valor``
  la interacción no cuenta.
- **S3** (razona y construye lógica formal):
  ``s3.acierto_modelo``, aciertos / (aciertos + sorpresas) del modelo de transiciones (F1, sorpresas de origen
  «modelo»; ``None`` sin ``Perfil.mecanismos.expectativa``); ``s3.acierto_requisitos``, éxitos / (éxitos + fallos)
  de los requisitos de acción (sección «requisitos»): un fallo es intentar con lo que se cree necesario y no tener
  efecto; ``s3.estrategias_completadas``, estrategias de S3 cerradas como completadas / (completadas + agotadas);
  ``s3.demostradas`` y ``s3.refutadas``, proposiciones en ese estado al final de la vida.
"""

from typing import Any, Dict, List, Optional, Set, Tuple

from ida.nucleo.estrategia import ACTIVA, AGOTADA, COMPLETADA
from ida.nucleo.memoria.proposiciones import _signo
from ida.nucleo.soma import VITALES
from ida.nucleo.vocabulario import EstadoSaber, Verbo

CLAVES: Tuple[str, ...] = (
    "core.cortados", "core.amplitud_agotada", "core.uso_plazo",
    "s1.confort", "s1.deficit_max", "s1.dano_100", "s1.muerte_necesidad",
    "s2.rpe_medio", "s2.rpe_tendencia", "s2.signo_primera",
    "s3.acierto_modelo", "s3.acierto_requisitos", "s3.estrategias_completadas", "s3.demostradas", "s3.refutadas",
)
UNIDADES: Dict[str, str] = {
    "core.cortados": "% latidos despiertos", "core.amplitud_agotada": "% latidos despiertos", "core.uso_plazo": "% del plazo",
    "s1.confort": "% latidos", "s1.deficit_max": "%", "s1.dano_100": "vitalidad / 100 latidos",
    "s1.muerte_necesidad": "% vidas",
    "s2.rpe_medio": "balance", "s2.rpe_tendencia": "balance", "s2.signo_primera": "% clases",
    "s3.acierto_modelo": "%", "s3.acierto_requisitos": "%", "s3.estrategias_completadas": "%",
    "s3.demostradas": "proposiciones", "s3.refutadas": "proposiciones",
}
INTERACCIONES = frozenset({Verbo.COMER, Verbo.ATACAR, Verbo.COGER, Verbo.USAR})   # actuar sobre una clase
SIN_APRENDIZAJE = frozenset({Verbo.ACECHAR, Verbo.LEER})   # el Core no aprende de ellos (``Organismo._aprender``)
MARGEN_SIGNO = 0.25          # el de ``Proposiciones`` (``_signo``): un balance menor no tiene signo


def _pct(num: float, den: float) -> Optional[float]:
    return 100.0 * num / den if den else None


def _requisitos(org: Any) -> Dict[Tuple[Any, str], Tuple[int, int]]:
    """(éxitos, fallos) de cada requisito de acción, o {} si el mundo no monta la sección «requisitos»."""
    mem = org.memoria
    if not hasattr(mem, "tiene_seccion") or not mem.tiene_seccion("requisitos"):
        return {}
    reqs = getattr(mem.seccion("requisitos"), "requisitos", None)
    if not isinstance(reqs, dict):
        return {}
    return {k: (int(r.exitos), int(r.fallos)) for k, r in reqs.items()}


class Constantes:
    """El acumulador de una vida. Ver el docstring del módulo."""

    def __init__(self, org: Any) -> None:
        mem = org.memoria
        self._necesidades = tuple(org.perfil.necesidades)
        self._agotables = {n.nombre for n in self._necesidades if "vitalidad" not in n.constantes}
        self._f1 = bool(getattr(org.perfil.mecanismos, "expectativa", False))
        self._con_requisitos = hasattr(mem, "tiene_seccion") and mem.tiene_seccion("requisitos")
        # Core
        self.latidos = 0
        self.despiertos = 0
        self.cortados = 0
        self.agotada = 0
        self.uso_plazo = 0.0
        # S1
        self.con_necesidades = 0
        self.confort = 0
        self.deficit_max = 0.0
        self.dano = 0.0
        self._vitalidad: Optional[float] = None
        # S2: la acción del latido anterior, a la espera de lo que la memoria aprenda de ella
        self._pendiente: Optional[Tuple[Verbo, str, int, float, Optional[float], bool, Optional[float], int]] = None
        self._rpe: List[Tuple[int, float]] = []         # (latido de la acción, |RPE|)
        self._resueltas: Set[str] = set()              # clases con su primera interacción con signo ya vista
        self.primeras = 0
        self.primeras_ok = 0
        # S3
        self._aciertos = int(getattr(mem, "aciertos", 0))
        self._fallos = int(getattr(mem, "fallos", 0))
        self.modelo_ok = 0
        self.modelo_fallo = 0
        self._req = _requisitos(org)
        self.req_ok = 0
        self.req_fallo = 0
        self.completadas = 0
        self.agotadas = 0
        self._cerrado: Optional[Dict[str, Any]] = None

    # --- por latido -------------------------------------------------------------------------------------------------
    def latir(self, org: Any, onda: Any) -> None:
        """Acumula lo de un latido (al final del latido, después de actuar). Solo lee."""
        self.latidos += 1
        self._core(onda)
        self._s1(org, onda)
        validadas = self._resolver(org)
        self._modelo(org, onda, validadas)
        self._anotar_accion(org, onda)
        self._s3(org, onda)

    def _core(self, onda: Any) -> None:
        if any(f[0] == "dormir" for f in onda.fases):
            return
        self.despiertos += 1
        self.cortados += bool(onda.guillotina)
        self.agotada += bool(onda.amplitud_agotada)
        ms = onda.notas.get("ms_cognicion")
        if isinstance(ms, (int, float)) and onda.frecuencia_ms > 0:
            self.uso_plazo += float(ms) / float(onda.frecuencia_ms)

    def _s1(self, org: Any, onda: Any) -> None:
        valores = {n: float(p.carga["valor"]) for n, p in onda.ev("Interocepcion").items()
                   if isinstance(p.carga.get("valor"), (int, float))}
        valores.update({n: float(getattr(org.soma, n)) for n in VITALES})
        deficits = [d for n in self._necesidades for d in [n.deficit(valores)] if d is not None]
        if deficits:
            self.con_necesidades += 1
            self.confort += all(d <= 0.0 for d in deficits)
            self.deficit_max += max(deficits)
        vit = float(org.soma.vitalidad)
        if self._vitalidad is not None and vit < self._vitalidad:
            self.dano += self._vitalidad - vit
        self._vitalidad = vit

    def _resolver(self, org: Any) -> int:
        """Lo que la memoria aprendió de la acción pendiente (``Registro`` de su verbo y su clase): el |RPE| si había
        expectativa y la primera interacción con signo. Devuelve 1 si validó una expectativa (para separar las del
        modelo F1 en los contadores de la memoria) y 0 si no."""
        p, self._pendiente = self._pendiente, None
        if p is None:
            return 0
        verbo, clase, n0, s0, esperado, interaccion, valencia, latido = p
        r = org.memoria.registros.get((verbo, clase))
        if r is None or int(r.n) != n0 + 1:
            return 0
        balance = float(r.suma) - s0
        if interaccion and clase not in self._resueltas and abs(balance) >= MARGEN_SIGNO:
            self._resueltas.add(clase)
            if valencia is not None:
                self.primeras += 1
                signo_valencia = (valencia > 0.0) - (valencia < 0.0)          # 0 si la valencia es 0: no acierta
                self.primeras_ok += signo_valencia == _signo(balance, MARGEN_SIGNO)
        if esperado is None:
            return 0
        self._rpe.append((latido, abs(balance - esperado)))
        return 1

    def _modelo(self, org: Any, onda: Any, validadas: int) -> None:
        """S3, F1: los contadores ``aciertos`` y ``fallos`` de la memoria juntan las expectativas de valor (una por
        latido como mucho, ya contada en ``validadas``) y el modelo de transiciones. Las sorpresas del modelo son las
        piezas ``Sorpresa`` con ``error``; sus aciertos, el resto del incremento."""
        mem = org.memoria
        a, f = int(getattr(mem, "aciertos", 0)), int(getattr(mem, "fallos", 0))
        total = (a - self._aciertos) + (f - self._fallos)
        self._aciertos, self._fallos = a, f
        if not self._f1:
            return
        fallos_modelo = sum(1 for s in onda.ev("Sorpresa").values() if "error" in s.carga)
        self.modelo_fallo += fallos_modelo
        self.modelo_ok += max(0, total - validadas - fallos_modelo)

    def _anotar_accion(self, org: Any, onda: Any) -> None:
        ej = onda.reactiva.ef.get("Accion", {}).get("Accion")
        if ej is None or not getattr(org, "con_experiencia", True):
            return
        verbo, clase = ej.carga.get("verbo"), str(ej.carga.get("clase", "") or "")
        if not clase or not isinstance(verbo, Verbo) or verbo in SIN_APRENDIZAJE:
            return
        mem = org.memoria
        r = mem.registros.get((verbo, clase))
        exp = getattr(mem, "expectativa", None)
        esperado = (float(exp.esperado) if exp is not None and exp.latido == onda.ciclo and exp.verbo == verbo
                    and exp.clase == clase else None)
        interaccion = verbo in INTERACCIONES and clase not in self._resueltas
        valencia = self._valencia(onda, ej, clase) if interaccion else None
        self._pendiente = (verbo, clase, int(r.n) if r else 0, float(r.suma) if r else 0.0, esperado, interaccion, valencia,
                           int(onda.ciclo))

    @staticmethod
    def _valencia(onda: Any, ej: Any, clase: str) -> Optional[float]:
        valores = onda.ev("Valor")
        propia = valores.get(str(ej.carga.get("objetivo", "")))
        if propia is not None and isinstance(propia.carga.get("valencia"), (int, float)):
            return float(propia.carga["valencia"])
        de_clase = [float(v.carga["valencia"]) for v in valores.values()
                    if v.carga.get("clase") == clase and isinstance(v.carga.get("valencia"), (int, float))]
        return sum(de_clase) / len(de_clase) if de_clase else None

    def _s3(self, org: Any, onda: Any) -> None:
        if self._con_requisitos:
            ahora = _requisitos(org)
            for k, (e, f) in ahora.items():
                e0, f0 = self._req.get(k, (0, 0))
                self.req_ok += max(0, e - e0)
                self.req_fallo += max(0, f - f0)
            self._req = ahora
        vistas: Set[str] = set()
        for p in onda.ef("Estrategia").values():
            estado = p.carga.get("estado")
            if p.sistema != "S3" or estado == ACTIVA or p.id in vistas:
                continue
            vistas.add(p.id)
            self.completadas += estado == COMPLETADA
            self.agotadas += estado == AGOTADA

    # --- cierre de la vida ------------------------------------------------------------------------------------------
    def cerrar(self, org: Any) -> Dict[str, Any]:
        """Las constantes de la vida (después de ``Organismo.vivir``: incluye lo aprendido al morir). Idempotente."""
        if self._cerrado is not None:
            return self._cerrado
        self._resolver(org)   # la acción del último latido (al morir, ``_aprender_de_la_muerte``)
        r: Dict[str, Any] = dict.fromkeys(CLAVES)
        if self.despiertos:
            r["core.cortados"] = _pct(self.cortados, self.despiertos)
            r["core.amplitud_agotada"] = _pct(self.agotada, self.despiertos)
            r["core.uso_plazo"] = _pct(self.uso_plazo, self.despiertos)
        if self.con_necesidades:
            r["s1.confort"] = _pct(self.confort, self.con_necesidades)
            r["s1.deficit_max"] = _pct(self.deficit_max, self.con_necesidades)
        if self.latidos:
            r["s1.dano_100"] = 100.0 * self.dano / self.latidos
            vivo = bool(org.soma.esta_vivo)
            r["s1.muerte_necesidad"] = (not vivo) and str(getattr(org, "causa_muerte", "") or "") in self._agotables
        if self._rpe:
            r["s2.rpe_medio"] = sum(e for _, e in self._rpe) / len(self._rpe)
            mitad = self.latidos / 2.0
            prim = [e for lat, e in self._rpe if lat <= mitad]
            seg = [e for lat, e in self._rpe if lat > mitad]
            if prim and seg:
                r["s2.rpe_tendencia"] = sum(seg) / len(seg) - sum(prim) / len(prim)
        r["s2.signo_primera"] = _pct(self.primeras_ok, self.primeras)
        if self._f1:
            r["s3.acierto_modelo"] = _pct(self.modelo_ok, self.modelo_ok + self.modelo_fallo)
        if self._con_requisitos:
            r["s3.acierto_requisitos"] = _pct(self.req_ok, self.req_ok + self.req_fallo)
        r["s3.estrategias_completadas"] = _pct(self.completadas, self.completadas + self.agotadas)
        saber = getattr(org.memoria, "saber", None)
        if isinstance(saber, dict):
            estados = [p.estado(org.ciclo) for p in saber.values()]
            r["s3.demostradas"] = sum(1 for e in estados if e == EstadoSaber.DEMOSTRADA)
            r["s3.refutadas"] = sum(1 for e in estados if e == EstadoSaber.REFUTADA)
        self._cerrado = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}
        return self._cerrado


def resumir(por_vida: List[Dict[str, Any]], z: float = 1.96) -> Dict[str, Dict[str, Any]]:
    """Media por vida de cada constante con su IC 95 % normal (media ± z·sd/√n), sobre las vidas en que no es ``None``.
    Las booleanas (``s1.muerte_necesidad``) cuentan como 100 (sí) o 0 (no). ``n``: vidas con dato."""
    res: Dict[str, Dict[str, Any]] = {}
    for k in CLAVES:
        xs = [valor_numerico(c.get(k)) for c in por_vida if isinstance(c, dict)]
        vals = [x for x in xs if x is not None]
        if not vals:
            res[k] = {"media": None, "ic_95": None, "n": 0, "unidad": UNIDADES[k]}
            continue
        n = len(vals)
        m = sum(vals) / n
        sd = (sum((x - m) ** 2 for x in vals) / (n - 1)) ** 0.5 if n > 1 else 0.0
        h = z * sd / n ** 0.5
        res[k] = {"media": round(m, 4), "ic_95": [round(m - h, 4), round(m + h, 4)], "n": n, "unidad": UNIDADES[k]}
    return res


def valor_numerico(v: Any) -> Optional[float]:
    """Una constante como número (las booleanas, 100 o 0), o ``None``."""
    if v is None:
        return None
    if isinstance(v, bool):
        return 100.0 if v else 0.0
    if isinstance(v, (int, float)):
        return float(v)
    return None
