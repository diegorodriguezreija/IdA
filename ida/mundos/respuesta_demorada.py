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

**Los sucesos interpuestos** (fase 2, paso 3; ``datos/evaluacion/fase2_paso3/DISENO.md``, B.2). Una ampliación que solo
existe con ``celdas_sucesos``; sin ella, el horario, los sorteos y el registro son los de antes.
- Las celdas pasan a ser (carga, demora, sucesos sí o no). Con sucesos, tras la muestra hay recogidas forzadas de otra
  clase (X), de una en una y cada una tras un traslado al inicio: las posiciones salen sin repetir y en orden sorteado, y
  ``sucesos`` = (valiosas, vacías) dice cuántas alimentan. A la vista son iguales. Cada una tiene la ventana de k = 1. El
  ensayo vale con ``min_valiosos`` recogidas valiosas o más; si ya no puede llegar, se anula.
- La demora se cuenta desde la última recogida de la muestra y acaba, además, al menos ``demora_tras_sucesos`` pasos
  después del último suceso.
- Mantenimiento: entre la muestra y la respuesta, sin ningún operando presente, la alimentación se fija en
  ``nivel_fijado`` en el primer paso y después cada ``mantenimiento`` pasos (0: nunca).
- ``previos_x`` ensayos previos de solo muestra de la clase X, barajados con los de W. No cuentan como «ensayo anterior»
  para la interferencia proactiva, que es de la clase W.
- Toda fijación espera si en el paso hubo un COMER cualquiera, también sin efecto (F2-10): ``elegir``, o el mundo, que
  lo avisa con ``avanzar(comer=True)``.
"""

import random
from typing import Any, Callable, Dict, List, Optional, Sequence, Set, Tuple

INTERVALO, TRASLADO_MUESTRA, MUESTRA, DEMORA, TRASLADO_RESPUESTA, RESPUESTA, CIERRE, FIN = (
    "intervalo", "traslado_muestra", "muestra", "demora", "traslado_respuesta", "respuesta", "cierre", "fin")
TRASLADO_SUCESO, SUCESO = "traslado_suceso", "suceso"      # solo con sucesos interpuestos (fase 2, paso 3)
CLASE_W, CLASE_X = "W", "X"                                 # el operando de la prueba y el de los sucesos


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
                 nivel_fijado: float = 50.0, traslado: bool = False, cota_traslado: int = 0,
                 celdas_sucesos: Optional[Sequence[Sequence[int]]] = None, sucesos: Sequence[int] = (5, 4),
                 min_valiosos: int = 4, demora_tras_sucesos: int = 4, mantenimiento: int = 0,
                 previos_x: int = 0) -> None:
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
        # fase 2, paso 3: (carga, demora, con sucesos) por celda; None, el aparato del paso 0b
        self.celdas_sucesos = None if celdas_sucesos is None else [
            (int(k), int(d), bool(x)) for k, d, x in celdas_sucesos]
        self.n_valiosos, self.n_vacios = int(sucesos[0]), int(sucesos[1])
        if self.n_valiosos + self.n_vacios > self.n:
            raise ValueError("hay más sucesos que posiciones")
        self.min_valiosos, self.demora_tras_sucesos = int(min_valiosos), int(demora_tras_sucesos)
        self.mantenimiento = int(mantenimiento) if celdas_sucesos is not None else 0
        self.previos_x = int(previos_x)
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
        if self.celdas_sucesos is not None:
            s = (self.n_valiosos + self.n_vacios) * (tr + self.ventana(1)) + self.demora_tras_sucesos
            bloque = sum(imax + tr + self.ventana(k) + (max(d, s) if x else d) + 1 + tr + self.ventana(k) + 1
                         for k, d, x in self.celdas_sucesos)
            return (self.previos + self.previos_x) * previo + self.bloques * bloque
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
        if self.celdas_sucesos is not None:
            self._plan_sucesos(plan, rng)
        for _ in range(self.bloques if self.celdas_sucesos is None else 0):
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
        self._comer_en_paso = False
        self._i_suceso = 0
        self._proximo_mantenimiento: Optional[int] = None
        self.abierta: Optional[Callable[[Dict[str, Any]], None]] = None   # aviso al abrirse cada respuesta (quien mide)
        self._empezar_ensayo()

    def _plan_sucesos(self, plan: List[Dict[str, Any]], rng: random.Random) -> None:
        """El horario con sucesos interpuestos: los previos de W y de X barajados, y los bloques con sus celdas."""
        mazo_x = Mazo(self.n, rng)
        for p in plan:
            p["clase"] = CLASE_W
        plan += [{"previo": True, "k": 1, "d": 0, "cebadas": mazo_x.repartir(1), "clase": CLASE_X}
                 for _ in range(self.previos_x)]
        rng.shuffle(plan)
        mazos: Dict[int, Mazo] = {}
        for _ in range(self.bloques):
            orden = list(self.celdas_sucesos or [])
            rng.shuffle(orden)
            for k, d, x in orden:
                p = {"previo": False, "k": k, "d": d, "cebadas": mazos.setdefault(k, Mazo(self.n, rng)).repartir(k),
                     "clase": CLASE_W, "con_sucesos": x, "sucesos": []}
                if x:
                    valen = [True] * self.n_valiosos + [False] * self.n_vacios
                    rng.shuffle(valen)
                    p["sucesos"] = list(zip(rng.sample(range(self.n), len(valen)), valen, strict=True))
                plan.append(p)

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
        if self.celdas_sucesos is not None:
            self._fila.update(clase=p["clase"], con_sucesos=bool(p.get("con_sucesos")), sucesos=[], fin_sucesos=None,
                              valiosos=None, mantenimientos=[])
        self._i_suceso, self._proximo_mantenimiento = 0, None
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
        return self.fase in (TRASLADO_MUESTRA, TRASLADO_RESPUESTA, TRASLADO_SUCESO)

    def clase_presente(self) -> str:
        """La clase de los operandos presentes: «X» en un suceso interpuesto o en un previo de X; si no, «W»."""
        return CLASE_X if self.fase == SUCESO or (self._fila or {}).get("clase") == CLASE_X else CLASE_W

    # --- acción -------------------------------------------------------------------------------------------------------
    def elegir(self, pos: int) -> bool:
        """Un COMER sobre la W de ``pos`` (durante el paso en curso, antes de ``avanzar``). Devuelve si alimentó."""
        if pos not in self._presentes or self._fila is None:
            return False
        fila = self._fila
        lat = self.pasos - self._inicio
        self._presentes.discard(pos)
        self._comer_en_paso = True
        if self.fase == SUCESO:
            valioso = bool(self.plan[self.i]["sucesos"][self._i_suceso][1])
            fila["sucesos"][-1].update(comida=True, latencia=lat, t=self.pasos)
            if valioso:
                self.nivel = min(100.0, self.nivel + self.racion)
                self._comida_en_paso = True
            return valioso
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

    def avanzar(self, en_inicio: bool = True, comer: bool = False) -> None:
        """Un paso de tiempo, después del acto: gasto y transiciones del horario. ``en_inicio``: si el agente está en el
        inicio y mirando al norte (lo dice el mundo; sin traslado no se usa). ``comer``: si el acto en curso incluye un
        COMER, sobre lo que sea (lo dice el mundo; solo se usa con sucesos interpuestos)."""
        if self.fase == FIN:
            return
        self.pasos += 1
        self.nivel = max(0.0, self.nivel - self.gasto)
        for _ in range(8):                         # fases de duración 0 encadenadas en el mismo paso
            if not self._transicion(en_inicio, comer):
                break
        self._mantener(comer)
        self._comida_en_paso = self._comer_en_paso = False

    def _espera(self, comer: bool) -> bool:
        """Si una fijación debe esperar al paso siguiente: en este paso se comió o, con sucesos interpuestos, hubo un
        COMER cualquiera (F2-10)."""
        return self._comida_en_paso or (self.celdas_sucesos is not None and (comer or self._comer_en_paso))

    def _mantener(self, comer: bool) -> None:
        """El mantenimiento de la alimentación entre la muestra y la respuesta, sin operandos presentes."""
        if not self.mantenimiento or self.fase not in (TRASLADO_SUCESO, DEMORA) or self._proximo_mantenimiento is None:
            return
        if self.pasos < self._proximo_mantenimiento or self._espera(comer):
            return
        self._fila_activa()["mantenimientos"].append({"t": self.pasos, "antes": round(self.nivel, 4)})
        self.nivel = self.nivel_fijado
        self._proximo_mantenimiento = self.pasos + self.mantenimiento

    def _transicion(self, en_inicio: bool, comer: bool = False) -> bool:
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
                self._anotar_previas(fila)
                self._proximo_mantenimiento = self.pasos + 1
                if fila["previo"]:
                    self.fase = CIERRE
                elif fila.get("con_sucesos"):
                    self._siguiente_suceso()
                else:
                    self.fase, self._inicio = DEMORA, self.pasos
                return True
            if dt >= self.ventana(fila["k"]):
                fila["anulado"] = True
                fila["dur_muestra"] = dt
                self._anotar_previas(fila)
                self._presentes = set()
                self.fase = CIERRE
                return True
            return False
        if self.fase == TRASLADO_SUCESO and en_inicio:
            self.fase, self._inicio = SUCESO, self.pasos
            pos, valioso = self.plan[self.i]["sucesos"][self._i_suceso]
            fila["sucesos"].append({"pos": pos, "valioso": valioso, "comida": False, "inicio": self.pasos})
            self._presentes = {pos}
            return True
        if self.fase == SUCESO:
            if not fila["sucesos"][-1]["comida"] and dt < self.ventana(1):
                return False
            self._presentes = set()
            self._i_suceso += 1
            fila["valiosos"] = sum(1 for s in fila["sucesos"] if s["valioso"] and s["comida"])
            faltan = sum(1 for _, v in self.plan[self.i]["sucesos"][self._i_suceso:] if v)
            if fila["valiosos"] + faltan < self.min_valiosos:
                fila["anulado"] = True
                self.fase = CIERRE
            elif self._i_suceso < len(self.plan[self.i]["sucesos"]):
                self._siguiente_suceso()
            else:
                fila["fin_sucesos"] = self.pasos
                self.fase, self._inicio = DEMORA, self.pasos
            return True
        if self.fase == DEMORA and self._fin_demora(fila, dt):
            if self._espera(comer):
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
        if self.fase == CIERRE and not self._espera(comer):
            self._empezar_ensayo()
            return True
        return False

    def _siguiente_suceso(self) -> None:
        self.fase, self._inicio = TRASLADO_SUCESO, self.pasos

    def _fin_demora(self, fila: Dict[str, Any], dt: int) -> bool:
        if fila.get("fin_sucesos") is None:
            return bool(dt >= fila["d"])
        return bool(self.pasos - fila["fin_muestra"] >= fila["d"] and dt >= self.demora_tras_sucesos)

    def _anotar_previas(self, fila: Dict[str, Any]) -> None:
        if fila.get("clase") != CLASE_X:          # la interferencia proactiva es de la clase W
            self._previas = [r["pos"] for r in fila["recogidas"]]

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
