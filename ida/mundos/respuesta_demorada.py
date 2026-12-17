"""El protocolo de la respuesta demorada (fase 2, paso 0b; ``datos/evaluacion/fase2_paso0b/DISENO.md``, §2 y 0bis):
la parte común a los dos mundos (el laboratorio de MiniGrid y la cámara operante), sin nada de IdA. Python puro.

Es un instrumento de medida del experimentador, como el horario de ensayos discretos de la extinción: decide cuándo hay
operandos W, en qué posiciones y cuánto alimenta comer de ellos. El mundo pone y quita las W según ``presentes()``,
avisa de cada COMER sobre una W (``elegir``) y de cada paso de tiempo (``avanzar``). El organismo no lee nada de aquí.

**El ensayo** (fase forzada del laberinto radial; Olton y Samuelson, 1976, ver el diseño, §1.4):

1. **Intervalo** sin W (``intervalo`` pasos, fijo o sorteado en [mín, máx]). Al empezar el ensayo, la alimentación se
   fija en ``nivel_fijado`` (el de la especificación: 50 en la iteración 1, 20 desde la 2), y se registra la de antes.
2. **Traslado** (solo si el mundo lo pide, ``traslado``: el laboratorio): el agente vuelve al inicio, mirando al norte.
   Lo hace el mundo; el protocolo espera a que ``avanzar(en_inicio=True)``.
3. **Muestra** (recogida forzada): k W en k de las N posiciones. Cada COMER sobre una W da la ración y retira solo esa
   W. Termina con la última recogida; si al acabar la ventana (``a·k + b`` pasos) falta alguna, se retiran las que
   queden y el ensayo se **anula** (sin respuesta).
4. **Demora** de D pasos desde la última recogida, sin W.
5. **Traslado** al inicio (laboratorio).
6. **Respuesta**: la alimentación se fija de nuevo en ``nivel_fijado``; W en las N posiciones (las k cebadas son las de la muestra).
   Como mucho k elecciones sin reposición: cada COMER sobre una W la retira; si es cebada (acierto) da la ración; si no
   (error), nada. Termina con la k-ésima elección o al acabar la ventana (``a·k + b`` pasos).

**El horario de la vida:** ``previos`` ensayos de solo muestra (carga 1, demora 0, sin respuesta) y después ``bloques``
bloques con las celdas (carga, demora) permutadas al azar en cada bloque. Las posiciones cebadas salen de un mazo por
carga (y otro para los previos): en cada vida y carga, cada posición sale el mismo número de veces, ±1.

**El registro** (``ensayos``, una fila por ensayo; diseño §2.1): celda, posiciones cebadas, las del ensayo anterior (donde
se comió en su muestra, para la interferencia proactiva), cada recogida (posición, latencia y orden), duración de la
muestra, anulación, las fijaciones de la alimentación (antes y después), cada elección (posición, acierto, latencia), m,
H, la racha R, errores, racha censurada, omisión, demora efectiva por posición y el valor de W (lo rellena quien mide,
no el mundo). El tiempo se cuenta en pasos del mundo (``pasos``: pasos dados).

**Una fijación nunca cae en el paso de una comida.** Empezar un ensayo y abrir la respuesta fijan la alimentación; si
coincidieran con el paso de un COMER que alimentó (la k-ésima elección cierra el ensayo; con demora 0 sin traslado, la
última recogida abre la respuesta), el efecto percibido de ese COMER no sería la ración sino la fijación (con carga 6 y
cinco aciertos, una bajada). Por eso esas transiciones esperan al paso siguiente (fase ``cierre`` entre ensayos): con
demora 0 y sin traslado (la cámara), la respuesta se abre 1 paso después de la última recogida (``demora_real``).
"""

import random
from typing import Any, Callable, Dict, List, Optional, Sequence, Set, Tuple

INTERVALO, TRASLADO_MUESTRA, MUESTRA, DEMORA, TRASLADO_RESPUESTA, RESPUESTA, CIERRE, FIN = (
    "intervalo", "traslado_muestra", "muestra", "demora", "traslado_respuesta", "respuesta", "cierre", "fin")


def celdas(demora_larga: int) -> List[Tuple[int, int]]:
    """Las 6 celdas (carga, demora) de cada bloque (diseño §2.1)."""
    return [(1, 0), (1, 4), (1, int(demora_larga)), (2, 4), (4, 4), (6, 4)]


class Mazo:
    """Posiciones equilibradas: se reparten de un mazo de las N posiciones barajado, que se rehace al agotarse. Las k de un
    ensayo son distintas: si el mazo se agota a mitad, el nuevo se baraja y se toman las primeras que aún no estén."""

    def __init__(self, n: int, rng: random.Random) -> None:
        self.n, self.rng = n, rng
        self.cartas: List[int] = []

    def repartir(self, k: int) -> List[int]:
        mano: List[int] = []
        while len(mano) < k:
            if not self.cartas:
                self.cartas = list(range(self.n))
                self.rng.shuffle(self.cartas)
            libre = next((i for i, c in enumerate(self.cartas) if c not in mano), None)
            if libre is None:                      # quedan solo cartas repetidas en este mazo: se descartan
                self.cartas = []
                continue
            mano.append(self.cartas.pop(libre))
        return mano


class Protocolo:
    """La máquina de estados del ensayo y su registro. ``ventana`` = (a, b): ventana de muestra y de respuesta de
    ``a·k + b`` pasos (condición 0a). ``intervalo``: pasos fijos o (mín, máx) sorteado por ensayo."""

    def __init__(self, n: int = 9, demora_larga: int = 48, ventana: Sequence[int] = (12, 8),
                 intervalo: Any = 4, previos: int = 8, bloques: int = 4, racion: float = 0.32, gasto: float = 0.04,
                 nivel_fijado: float = 50.0, traslado: bool = False, cota_traslado: int = 0) -> None:
        self.n = int(n)
        self.demora_larga = int(demora_larga)
        self.ventana_a, self.ventana_b = int(ventana[0]), int(ventana[1])
        self.intervalo = (int(intervalo[0]), int(intervalo[1])) if isinstance(intervalo, (list, tuple)) else (
            int(intervalo), int(intervalo))
        self.previos, self.bloques = int(previos), int(bloques)
        self.racion, self.gasto, self.nivel_fijado = float(racion), float(gasto), float(nivel_fijado)
        self.traslado = bool(traslado)
        self.cota_traslado = int(cota_traslado)
        self.celdas = celdas(self.demora_larga)
        self.reiniciar(None)

    # --- horario ------------------------------------------------------------------------------------------------------
    def ventana(self, k: int) -> int:
        return self.ventana_a * int(k) + self.ventana_b

    def cota_pasos(self) -> int:
        """La duración máxima de una vida en pasos (condición 0a): todas las ventanas agotadas, intervalos máximos, dos
        traslados por ensayo (uno en los previos) de ``cota_traslado`` pasos como mucho, y un paso de espera por cada
        transición aplazada (el ``cierre`` y la apertura de la respuesta tras una comida)."""
        imax = self.intervalo[1]
        tr = self.cota_traslado if self.traslado else 0
        previo = imax + tr + self.ventana(1) + 1                      # + 1: el paso de ``cierre``
        bloque = sum(imax + tr + self.ventana(k) + d + 1 + tr + self.ventana(k) + 1 for k, d in self.celdas)
        return self.previos * previo + self.bloques * bloque

    def reiniciar(self, semilla: Optional[int]) -> None:
        """Una vida nueva: sortea con ``random.Random(semilla)`` el orden de las celdas de cada bloque, las posiciones
        (un mazo por carga y otro para los previos) y los intervalos."""
        rng = random.Random(semilla)
        plan: List[Dict[str, Any]] = []
        mazo_previos = Mazo(self.n, rng)
        mazos: Dict[int, Mazo] = {}
        for _ in range(self.previos):
            plan.append({"previo": True, "k": 1, "d": 0, "cebadas": mazo_previos.repartir(1)})
        for _ in range(self.bloques):
            orden = list(self.celdas)
            rng.shuffle(orden)
            for k, d in orden:
                mazo = mazos.setdefault(k, Mazo(self.n, rng))
                plan.append({"previo": False, "k": k, "d": d, "cebadas": mazo.repartir(k)})
        for p in plan:
            p["intervalo"] = rng.randint(*self.intervalo)
        self.plan = plan
        self.pasos = 0
        self.nivel = self.nivel_fijado
        self.nivel_al_nacer = self.nivel
        self.ensayos: List[Dict[str, Any]] = []
        self.i = -1
        self.fase = INTERVALO
        self._inicio = 0
        self._presentes: Set[int] = set()
        self._previas: List[int] = []
        self._fila: Optional[Dict[str, Any]] = None
        self._comida_en_paso = False
        self.abierta: Optional[Callable[[Dict[str, Any]], None]] = None   # aviso al abrirse cada respuesta (quien mide)
        self._empezar_ensayo()

    @property
    def fila(self) -> Optional[Dict[str, Any]]:
        """La fila del ensayo en curso (None al terminar)."""
        return self._fila

    def _fijar(self, clave: str) -> None:
        self._fila_activa()[clave] = {"antes": round(self.nivel, 4), "despues": self.nivel_fijado}
        self.nivel = self.nivel_fijado

    def _fila_activa(self) -> Dict[str, Any]:
        assert self._fila is not None
        return self._fila

    def _empezar_ensayo(self) -> None:
        self.i += 1
        self._presentes = set()
        if self.i >= len(self.plan):
            self.fase, self._fila = FIN, None
            return
        p = self.plan[self.i]
        self._fila = {
            "ensayo": self.i + 1, "previo": p["previo"], "k": p["k"], "d": p["d"], "cebadas": list(p["cebadas"]),
            "previas": list(self._previas), "intervalo": p["intervalo"], "inicio": self.pasos,
            "recogidas": [], "anulado": False, "inicio_muestra": None, "fin_muestra": None, "dur_muestra": None,
            "inicio_respuesta": None, "elecciones": [], "m": None, "H": None, "R": None, "errores": None,
            "censurada": None, "omision": None, "fin_respuesta": None, "demora_efectiva": None,
            "demora_real": None, "valor_W": None,
        }
        self.ensayos.append(self._fila)
        self._fijar("fijacion_ensayo")
        self.fase, self._inicio = INTERVALO, self.pasos

    # --- lo que hay ---------------------------------------------------------------------------------------------------
    def presentes(self) -> Set[int]:
        """Las posiciones con W ahora."""
        return set(self._presentes)

    def terminado(self) -> bool:
        return self.fase == FIN

    def en_traslado(self) -> bool:
        return self.fase in (TRASLADO_MUESTRA, TRASLADO_RESPUESTA)

    # --- acción -------------------------------------------------------------------------------------------------------
    def elegir(self, pos: int) -> bool:
        """Un COMER sobre la W de ``pos`` (durante el paso en curso, antes de ``avanzar``). Devuelve si alimentó."""
        if pos not in self._presentes or self._fila is None:
            return False
        fila = self._fila
        lat = self.pasos - self._inicio
        self._presentes.discard(pos)
        if self.fase == MUESTRA:
            fila["recogidas"].append({"pos": pos, "latencia": lat, "t": self.pasos})
            self.nivel = min(100.0, self.nivel + self.racion)
            self._comida_en_paso = True
            return True
        if self.fase == RESPUESTA:
            acierto = pos in fila["cebadas"]
            fila["elecciones"].append({"pos": pos, "acierto": acierto, "latencia": lat, "t": self.pasos})
            if acierto:
                self.nivel = min(100.0, self.nivel + self.racion)
                self._comida_en_paso = True
            return acierto
        return False

    def avanzar(self, en_inicio: bool = True) -> None:
        """Un paso de tiempo, después del acto: gasto y transiciones del horario. ``en_inicio``: si el agente está en el
        inicio y mirando al norte (lo dice el mundo; sin traslado no se usa)."""
        if self.fase == FIN:
            return
        self.pasos += 1
        self.nivel = max(0.0, self.nivel - self.gasto)
        for _ in range(8):                         # fases de duración 0 encadenadas en el mismo paso
            if not self._transicion(en_inicio):
                break
        self._comida_en_paso = False

    def _transicion(self, en_inicio: bool) -> bool:
        fila = self._fila
        if fila is None:
            return False
        dt = self.pasos - self._inicio
        if self.fase == INTERVALO and dt >= fila["intervalo"]:
            if self.traslado:
                self.fase, self._inicio = TRASLADO_MUESTRA, self.pasos
            else:
                self._abrir_muestra()
            return True
        if self.fase == TRASLADO_MUESTRA and en_inicio:
            fila["traslado_muestra"] = dt
            self._abrir_muestra()
            return True
        if self.fase == MUESTRA:
            if len(fila["recogidas"]) == fila["k"]:
                fila["fin_muestra"] = self.pasos
                fila["dur_muestra"] = self.pasos - fila["inicio_muestra"]
                self._previas = [r["pos"] for r in fila["recogidas"]]
                if fila["previo"]:
                    self.fase = CIERRE
                else:
                    self.fase, self._inicio = DEMORA, self.pasos
                return True
            if dt >= self.ventana(fila["k"]):
                fila["anulado"] = True
                fila["dur_muestra"] = dt
                self._previas = [r["pos"] for r in fila["recogidas"]]
                self._presentes = set()
                self.fase = CIERRE
                return True
            return False
        if self.fase == DEMORA and dt >= fila["d"]:
            if self._comida_en_paso:
                return False
            if self.traslado:
                self.fase, self._inicio = TRASLADO_RESPUESTA, self.pasos
            else:
                self._abrir_respuesta()
            return True
        if self.fase == TRASLADO_RESPUESTA and en_inicio:
            fila["traslado_respuesta"] = dt
            self._abrir_respuesta()
            return True
        if self.fase == RESPUESTA:
            if len(fila["elecciones"]) >= fila["k"] or dt >= self.ventana(fila["k"]):
                self._cerrar_respuesta(completa=len(fila["elecciones"]) >= fila["k"])
                self.fase = CIERRE
                return True
            return False
        if self.fase == CIERRE and not self._comida_en_paso:
            self._empezar_ensayo()
            return True
        return False

    def _abrir_muestra(self) -> None:
        fila = self._fila_activa()
        self.fase, self._inicio = MUESTRA, self.pasos
        fila["inicio_muestra"] = self.pasos
        self._presentes = set(fila["cebadas"])

    def _abrir_respuesta(self) -> None:
        fila = self._fila_activa()
        self._fijar("fijacion_respuesta")
        self.fase, self._inicio = RESPUESTA, self.pasos
        fila["inicio_respuesta"] = self.pasos
        fila["demora_real"] = self.pasos - fila["fin_muestra"]
        self._presentes = set(range(self.n))
        if self.abierta is not None:
            self.abierta(fila)

    def _cerrar_respuesta(self, completa: bool) -> None:
        fila = self._fila_activa()
        el = fila["elecciones"]
        m = len(el)
        H = sum(1 for e in el if e["acierto"])
        R = next((j for j, e in enumerate(el) if not e["acierto"]), m)
        errores = m - H
        fila.update(m=m, H=H, R=R, errores=errores, omision=m == 0,
                    censurada=m >= 1 and errores == 0 and m < fila["k"],
                    fin_respuesta="completa" if completa else "ventana")
        if m:
            t1 = el[0]["t"]
            fila["demora_efectiva"] = {str(r["pos"]): t1 - r["t"] for r in fila["recogidas"]}
        self._presentes = set()
