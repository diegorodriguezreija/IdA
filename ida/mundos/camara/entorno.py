"""La caja de la cámara operante (fase 1, bloque 1; ``docs/LABORATORIO_ANIMAL.md``, sección 8): el mecanismo físico, sin
nada de IdA. Python puro, sin dependencias.

**Qué hay.** Unas pocas cosas al alcance, cada una en una ranura fija (0, 1, 2…): el **dispensador** (comer de él
alimenta en las fases que alimentan) y objetos inertes de control (por defecto, una **palanca** que no hace nada y una
**luz**). Ninguna lleva un rasgo que valore: la caja solo dice qué hay en cada ranura.

**Qué se puede hacer.** Una primitiva por paso: ``morder_<r>``, ``empujar_<r>`` o ``agarrar_<r>`` sobre la ranura ``r``,
o ``esperar``. Nada se puede coger (todo está fijo) y empujar no hace nada. Solo morder el dispensador durante una ventana
es una respuesta.

**Ensayos discretos** (como el comedero del laboratorio de MiniGrid). El dispensador solo está durante ventanas de
duración fija; entre ventanas, su ranura está vacía. Cada ventana es UNA oportunidad: la primera respuesta la cierra (el
dispensador se retira hasta la ventana siguiente, como una palanca retráctil) y el horario no depende de lo que se haga.
La pausa es un tramo sin ventanas. Lo que no se ve no responde: sin dispensador a la vista no hay nada que morder, y no
hay estados ocultos (sin aviso: la caja no tiene un tramo en el que el dispensador se vea y no responda).

**La regla de la Actuación.** Una respuesta solo cuenta si el dispensador ya estaba a la vista al EMPEZAR la Actuación
(``empezar_actuacion``): la decisión se tomó viéndolo. Con una primitiva por Actuación, la regla no se activa nunca; se
escribe para que valga igual que en el laboratorio de MiniGrid.

**El azar de cada vida** (fase 1, bloque 1, iteración 2). Con una semilla (``reiniciar(semilla)``), cada vida sortea,
en este orden y con ``random.Random(semilla)``: el intervalo de cada ensayo (intervalo variable, entero uniforme en
``intervalo_variable`` = [mín, máx], con la misma media que ``intervalo``), la ranura de cada cosa (``ranuras_al_azar``:
una permutación de las ranuras ocupadas) y la alimentación inicial (uniforme en ``nivel_inicial_rango``). El número de
ensayos es el mismo en todas las condiciones, así que la vida k de cada condición sortea lo mismo (emparejamiento). Sin
semilla, o sin esas claves, la caja es la fija de antes.

**El hambre.** ``nivel`` (la alimentación, en [0, 100]) empieza en ``nivel_inicial``, baja ``gasto`` en cada paso y sube
``racion`` con cada respuesta en una fase que alimenta. Una fase con ``nivel`` fija la alimentación en ese valor al
empezar (``fijaciones``; la prueba de extinción la fija al empezar D, igual en todas las condiciones). La vida dura lo que el horario.

El registro de ensayos (``ensayos``) y los hitos (primer contacto con el dispensador) son para medir: el organismo no los
lee.
"""

import random
from typing import Any, Dict, List, Optional, Sequence, Tuple

ESPERAR = "esperar"
ACTOS = ("morder", "empujar", "agarrar")   # sobre una ranura
RESPUESTA = "morder"


def programa(fases: Sequence[Dict[str, Any]], ventana: int, intervalo: int,
             intervalos: Optional[Sequence[int]] = None) -> Tuple[List[Dict[str, Any]], int]:
    """El horario: (ventanas, duración total en pasos). Cada fase es una pausa (``{"fase", "pausa": pasos}``) o un bloque
    de ensayos (``{"fase", "ensayos": n, "alimenta": bool}``). Cada ensayo es un intervalo sin dispensador de ``intervalo``
    pasos (o el de su número en ``intervalos``, si se da: intervalo variable) seguido de una ventana de ``ventana`` pasos,
    de ``inicio`` (incluido) a ``inicio + ventana``."""
    t, ventanas, n = 0, [], 0
    for f in fases:
        if "pausa" in f:
            t += int(f["pausa"])
            continue
        for i in range(int(f["ensayos"])):
            t += int(intervalos[n]) if intervalos is not None else intervalo
            n += 1
            ventanas.append({"fase": str(f["fase"]), "ensayo": n, "ensayo_fase": i + 1, "inicio": t,
                             "alimenta": bool(f["alimenta"])})
            t += ventana
    return ventanas, t


def fijaciones(fases: Sequence[Dict[str, Any]], ventana: int, intervalo: int,
               intervalos: Optional[Sequence[int]] = None) -> Dict[int, Any]:
    """Instante (pasos dados) -> alimentación fijada (float, o dict constante -> float si la fase declara ``niveles``):
    las fases con ``nivel`` o ``niveles`` fijan las necesidades al empezar (antes de su primer intervalo). Es la
    privación controlada del experimentador: la misma en todas las condiciones."""
    t, n = 0, 0
    salida: Dict[int, Any] = {}
    for f in fases:
        if "niveles" in f:
            salida[t] = {str(k): float(v) for k, v in dict(f["niveles"]).items()}
        elif "nivel" in f:
            salida[t] = float(f["nivel"])
        if "pausa" in f:
            t += int(f["pausa"])
            continue
        for _ in range(int(f["ensayos"])):
            t += (int(intervalos[n]) if intervalos is not None else intervalo) + ventana
            n += 1
    return salida


def ensayos_totales(fases: Sequence[Dict[str, Any]]) -> int:
    return sum(int(f["ensayos"]) for f in fases if "pausa" not in f)


def primitivas(ranuras: int) -> List[str]:
    """Las primitivas de una caja con ``ranuras`` ranuras, en orden fijo."""
    return [f"{a}_{r}" for a in ACTOS for r in range(ranuras)] + [ESPERAR]


class Caja:
    """La caja: horario, dispensador, objetos inertes y hambre."""

    def __init__(self, fases: Sequence[Dict[str, Any]] = ({"fase": "A", "ensayos": 4, "alimenta": True},),
                 ventana: int = 4, intervalo: int = 4, dispensador: Optional[Dict[str, Any]] = None,
                 inertes: Optional[Sequence[Dict[str, Any]]] = None, ranuras: int = 3,
                 nivel_inicial: float = 60.0, gasto: float = 0.04, racion: float = 0.32,
                 intervalo_variable: Optional[Sequence[int]] = None, ranuras_al_azar: bool = False,
                 nivel_inicial_rango: Optional[Sequence[float]] = None,
                 fuentes: Optional[Sequence[Dict[str, Any]]] = None,
                 necesidades: Optional[Sequence[Dict[str, Any]]] = None,
                 eleccion: Optional[Dict[str, Any]] = None) -> None:
        self.fases = [dict(f) for f in fases]
        self.ventana, self.intervalo = int(ventana), int(intervalo)
        self.intervalo_variable = (int(intervalo_variable[0]), int(intervalo_variable[1])) if intervalo_variable else None
        if self.intervalo_variable is not None:
            lo, hi = self.intervalo_variable
            if not 1 <= lo <= hi or (lo + hi) != 2 * self.intervalo:
                raise ValueError(f"intervalo_variable {self.intervalo_variable}: debe tener la media de intervalo ({self.intervalo})")
        self.ranuras_al_azar = bool(ranuras_al_azar)
        self.nivel_inicial_rango = (float(nivel_inicial_rango[0]), float(nivel_inicial_rango[1])) if nivel_inicial_rango else None
        self.eleccion = bool(eleccion)
        self.combinacion_eleccion: Optional[int] = None
        self.clases_eleccion: Tuple[str, str] = ("cuenco", "pomo")
        self.clase_activo: str = "cuenco"
        self.clase_inerte: str = "pomo"
        self.fuentes: List[Dict[str, Any]] = []
        self.necesidades: Optional[List[Dict[str, Any]]] = None
        self._constante_de: Dict[str, str] = {}
        self.inertes: List[Dict[str, Any]] = []
        if eleccion:
            clases = list(eleccion["clases"])
            if len(clases) != 2 or clases[0] == clases[1]:
                raise ValueError(f"eleccion requiere 2 clases distintas: {eleccion}")
            self.clases_eleccion = (str(clases[0]), str(clases[1]))
            self.fuentes = [{"clase": self.clases_eleccion[0], "ranura": 0}]
            self.dispensador = dict(self.fuentes[0])
            self.ranuras = 2
        else:
            self.fuentes = ([dict(x) for x in fuentes] if fuentes is not None else
                            [dict(dispensador or {"clase": "dispensador", "ranura": 1})])
            self.dispensador = dict(self.fuentes[0])
            self.necesidades = [dict(x) for x in necesidades] if necesidades is not None else None
            if self.necesidades is not None:
                por_nombre = {str(n["nombre"]): str(n["constante"]) for n in self.necesidades}
                for f in self.fuentes:
                    nec = str(f.get("necesidad", ""))
                    if nec in por_nombre:
                        self._constante_de[str(f["clase"])] = por_nombre[nec]
            self.inertes = [dict(o) for o in (inertes if inertes is not None else
                                              ({"clase": "palanca", "ranura": 0}, {"clase": "luz", "ranura": 2}))]
            self.ranuras = int(ranuras)
            ocupadas = [int(f["ranura"]) for f in self.fuentes] + [int(o["ranura"]) for o in self.inertes]
            if len(set(ocupadas)) != len(ocupadas) or not all(0 <= r < self.ranuras for r in ocupadas):
                raise ValueError(f"ranuras repetidas o fuera de 0..{self.ranuras - 1}: {ocupadas}")
        self.nivel_inicial, self.gasto, self.racion = float(nivel_inicial), float(gasto), float(racion)
        self.nivel: float = self.nivel_inicial
        self.niveles: Dict[str, float] = {}
        self._saciadas: set[str] = set()
        self.reiniciar()

    def _aplicar_fijacion(self, t: int) -> None:
        fij = self._fijar.get(t)
        if fij is None:
            return
        if isinstance(fij, dict) and self.necesidades is not None:
            self._saciadas = {k for k, v in fij.items() if float(v) >= 100.0}
            for k, v in fij.items():
                if k in self.niveles:
                    self.niveles[k] = float(v)
            self.nivel = min(self.niveles.values()) if self.niveles else self.nivel
        elif isinstance(fij, (int, float)):
            self.nivel = float(fij)

    def reiniciar(self, semilla: Optional[int] = None) -> None:
        """Una vida nueva. Con ``semilla``, sortea su horario, su disposición y su alimentación inicial (ver el módulo)."""
        intervalos: Optional[List[int]] = None
        inicial = self.nivel_inicial
        if self.eleccion:
            rng = random.Random(semilla) if semilla is not None else None
            if rng is not None and self.intervalo_variable is not None:
                intervalos = [rng.randint(*self.intervalo_variable) for _ in range(ensayos_totales(self.fases))]
            comb = int(self.combinacion_eleccion) if self.combinacion_eleccion is not None else (
                rng.randrange(4) if rng is not None else 0)
            papel, lado = (comb // 2) % 2, comb % 2
            self.clase_activo = self.clases_eleccion[papel]
            self.clase_inerte = self.clases_eleccion[1 - papel]
            self.disposicion = {self.clase_activo: lado, self.clase_inerte: 1 - lado}
            if rng is not None and self.nivel_inicial_rango is not None:
                inicial = round(rng.uniform(*self.nivel_inicial_rango), 4)
        else:
            self.disposicion = {str(f["clase"]): int(f["ranura"]) for f in self.fuentes}
            self.disposicion.update({str(o["clase"]): int(o["ranura"]) for o in self.inertes})
            if semilla is not None:
                rng = random.Random(semilla)
                if self.intervalo_variable is not None:
                    intervalos = [rng.randint(*self.intervalo_variable) for _ in range(ensayos_totales(self.fases))]
                if self.ranuras_al_azar:
                    clases = list(self.disposicion)
                    sitios = [self.disposicion[c] for c in clases]
                    rng.shuffle(sitios)
                    self.disposicion = dict(zip(clases, sitios, strict=True))
                if self.nivel_inicial_rango is not None:
                    inicial = round(rng.uniform(*self.nivel_inicial_rango), 4)
        self.intervalos = intervalos
        self.ventanas, self.duracion = programa(self.fases, self.ventana, self.intervalo, intervalos)
        self._fijar = fijaciones(self.fases, self.ventana, self.intervalo, intervalos)
        self.nivel_al_nacer = inicial
        self.pasos = 0
        self._saciadas = set()
        if self.necesidades is not None:
            self.niveles = {str(n["constante"]): float(n.get("nivel_inicial", inicial)) for n in self.necesidades}
            self.nivel = min(self.niveles.values()) if self.niveles else inicial
        else:
            self.niveles = {}
            self.nivel = inicial
        self._aplicar_fijacion(0)
        self.ensayos: List[Dict[str, Any]] = []
        self._abierta: Optional[Dict[str, Any]] = None
        self._presente = False
        self._visto_al_empezar = False
        self.hitos: Dict[str, Any] = {"primer_contacto": None, "actos": {}}
        if self.eleccion:
            self.hitos["primer_contacto_objetos"] = {"activo": None, "inerte": None}
        self._actualizar()

    # --- horario --------------------------------------------------------------
    def _ventana_en(self, t: int) -> Optional[Dict[str, Any]]:
        for v in self.ventanas:
            if v["inicio"] <= t < v["inicio"] + self.ventana:
                return v
            if v["inicio"] > t:
                break
        return None

    def _actualizar(self) -> None:
        """Pone o quita las fuentes (o los dos objetos en ``eleccion``) según el horario en el instante ``t``."""
        v = self._ventana_en(self.pasos)
        if v is not None and (self._abierta is None or self._abierta["ensayo"] != v["ensayo"]):
            if self.eleccion:
                fila: Dict[str, Any] = {
                    "fase": v["fase"], "ensayo": v["ensayo"], "ensayo_fase": v["ensayo_fase"], "inicio": v["inicio"],
                    "alimenta": v["alimenta"], "respondio": False, "respondio_inerte": False, "objeto": "ninguno",
                    "clase_activo": self.clase_activo, "clase_inerte": self.clase_inerte, "clase_respuesta": None,
                    "latencia": None, "alimentacion_inicio": round(self.nivel, 4), "alimentacion_respuesta": None,
                    "actos_activo": 0, "actos_inerte": 0,
                }
            else:
                fila = {"fase": v["fase"], "ensayo": v["ensayo"], "ensayo_fase": v["ensayo_fase"], "inicio": v["inicio"],
                        "alimenta": v["alimenta"], "respondio": False, "fuente": None, "latencia": None,
                        "alimentacion_inicio": round(self.nivel, 4), "alimentacion_respuesta": None,
                        "actos_dispensador": 0, "actos_control": 0,
                        "respuestas_inertes": {str(o["clase"]): False for o in self.inertes}}
                if self.niveles:
                    fila["niveles_inicio"] = {k: round(val, 4) for k, val in self.niveles.items()}
            self.ensayos.append(fila)
            self._abierta = fila
            self._presente = True
        elif v is None:
            self._abierta = None
            self._presente = False

    def terminado(self) -> bool:
        return self.pasos >= self.duracion

    # --- lo que hay -----------------------------------------------------------
    def en_ranura(self, r: int) -> Optional[str]:
        """La clase de lo que hay en la ranura ``r`` ahora, o None."""
        if self.eleccion:
            if not self._presente:
                return None
            for clase, sitio in self.disposicion.items():
                if sitio == r:
                    return clase
            return None
        if self._presente:
            for f in self.fuentes:
                if self.disposicion[str(f["clase"])] == r:
                    return str(f["clase"])
        for o in self.inertes:
            if self.disposicion[str(o["clase"])] == r:
                return str(o["clase"])
        return None

    def a_la_vista(self) -> List[Tuple[int, str]]:
        """(ranura, clase) de cada cosa al alcance, por ranura."""
        return [(r, c) for r in range(self.ranuras) for c in [self.en_ranura(r)] if c is not None]

    # --- acción ---------------------------------------------------------------
    def empezar_actuacion(self) -> None:
        """Principio de una Actuación: si el dispensador estaba a la vista (la regla de la Actuación)."""
        self._visto_al_empezar = self._presente

    def actuar(self, primitiva: str) -> Optional[str]:
        """Una primitiva: un paso de tiempo. Devuelve lo que hay en la ranura justo después del acto, antes de que corra el
        reloj (None con ``esperar`` o si queda vacía): lo que cambia el acto, no el horario."""
        despues = None
        if primitiva != ESPERAR:
            acto, _, r = primitiva.rpartition("_")
            if acto not in ACTOS or not r.isdigit() or not 0 <= int(r) < self.ranuras:
                raise ValueError(f"primitiva desconocida: {primitiva}")
            self._sobre(acto, int(r))
            despues = self.en_ranura(int(r))
        self.pasos += 1
        if self.necesidades is not None:
            for k in self.niveles:
                if k not in self._saciadas:
                    self.niveles[k] = max(0.0, self.niveles[k] - self.gasto)
            self.nivel = min(self.niveles.values()) if self.niveles else self.nivel
        else:
            self.nivel = max(0.0, self.nivel - self.gasto)
        self._aplicar_fijacion(self.pasos)
        abierta = self._abierta
        self._actualizar()
        cerrada = abierta is not None and (abierta["objeto"] != "ninguno" if self.eleccion else abierta["respondio"])
        if cerrada and self._abierta is abierta:
            self._presente = False        # ya respondido: sigue retirado hasta que cierre la ventana
        return despues

    def _sobre(self, acto: str, r: int) -> None:
        clase = self.en_ranura(r)
        if clase is None:
            return
        fila = self._abierta
        if self.eleccion:
            if self._presente:
                es_activo = clase == self.clase_activo
                papel = "activo" if es_activo else "inerte"
                hito = {"paso": self.pasos, "nivel": round(self.nivel, 4), "acto": acto, "clase": clase}
                if self.hitos["primer_contacto_objetos"][papel] is None:
                    self.hitos["primer_contacto_objetos"][papel] = hito
                if self.hitos["primer_contacto"] is None:
                    self.hitos["primer_contacto"] = dict(hito)
                if fila is not None:
                    fila["actos_activo" if es_activo else "actos_inerte"] += 1
                    if acto == RESPUESTA and fila["objeto"] == "ninguno" and self._visto_al_empezar:
                        fila["objeto"] = papel
                        fila["respondio"] = es_activo
                        fila["respondio_inerte"] = not es_activo
                        fila["clase_respuesta"] = clase
                        fila["latencia"] = int(self.pasos - fila["inicio"])
                        fila["alimentacion_respuesta"] = round(self.nivel, 4)
                        if es_activo and fila["alimenta"]:
                            self.nivel = min(100.0, self.nivel + self.racion)
                        self._presente = False    # ambos retirados hasta la ventana siguiente
            clave = f"{acto} {clase}"
            self.hitos["actos"][clave] = self.hitos["actos"].get(clave, 0) + 1
            return
        es_fuente = any(str(f["clase"]) == clase for f in self.fuentes)
        if es_fuente and self._presente:
            if self.hitos["primer_contacto"] is None:
                hito = {"paso": self.pasos, "nivel": round(self.nivel, 4), "acto": acto}
                if len(self.fuentes) > 1:
                    hito["clase"] = clase
                self.hitos["primer_contacto"] = hito
            if fila is not None:
                fila["actos_dispensador"] += 1
            if acto == RESPUESTA and fila is not None and not fila["respondio"] and self._visto_al_empezar:
                fila["respondio"] = True
                fila["fuente"] = clase
                fila["latencia"] = int(self.pasos - fila["inicio"])
                fila["alimentacion_respuesta"] = round(self.nivel, 4)
                if fila["alimenta"]:
                    const = self._constante_de.get(clase)
                    if const is not None and const in self.niveles:
                        self.niveles[const] = min(100.0, self.niveles[const] + self.racion)
                        self.nivel = min(self.niveles.values())
                    else:
                        self.nivel = min(100.0, self.nivel + self.racion)
                self._presente = False    # retirado hasta la ventana siguiente
        else:
            if fila is not None:
                fila["actos_control"] += 1
                if acto == RESPUESTA and clase in fila["respuestas_inertes"]:
                    fila["respuestas_inertes"][clase] = True
        clave = f"{acto} {clase}"
        self.hitos["actos"][clave] = self.hitos["actos"].get(clave, 0) + 1
