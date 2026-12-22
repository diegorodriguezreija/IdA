"""Evaluación oficial de Crafter para IdA (Hafner, 2021).

Ejecuta episodios sucesivos bajo un linaje continuo hasta acumular N pasos (--pasos).
Calcula la Crafter Score oficial, la tasa de éxito por logro, la puntuación de la primera vida,
el intervalo de confianza del 95 % por remuestreo de episodios (bootstrap) y el desglose de causas de muerte.
Nota: la Score por semilla se calcula con tasas redondeadas a dos decimales; ``resumen_m7.py`` no redondea las
tasas antes de agregar.

Reproducibilidad: el Core corta un latido que pasa de ``Perfil.frecuencia_ms`` en tiempo de reloj (guillotina); con la
máquina cargada (varias evaluaciones a la vez) se cortan latidos que solos no se cortarían y la vida cambia. El JSON
guarda los latidos cortados (``latidos_cortados`` y por episodio) y el resumen los imprime. ``--verificar-determinismo N``
ejecuta dos veces los primeros N pasos y falla si las decisiones difieren.

``--plazo-logico OPS`` cambia el plazo de reloj de la guillotina por uno lógico (deuda 13): el latido se mide en
operaciones (llamadas a ``Onda.control_vital``) a razón de OPS operaciones por milisegundo de plazo, y la misma semilla
da la misma vida aunque la máquina esté cargada. Sin la opción, la guillotina sigue cortando por reloj.

Semillas: las de validación ya gastadas (41 y 42; ``docs/PUERTAS_CONDUCTA.md``, apartado 5) se rechazan salvo con
``--semilla-gastada``.

El JSON guarda por episodio (``por_episodio``) los pasos, los latidos, la causa de muerte y los logros, para la
comparación pareada de ``resumen_evaluacion.py --pareada``.

Causas (B7). ``causa_muerte`` y ``causas_muerte`` son «lo que pasó»: lo peligroso en contacto en el daño mortal, del canal
de diagnóstico del adaptador (``causa_diagnostico()``, que el organismo no lee), o si no, la necesidad agotada (como la
daba el Core hasta v52). ``causa_creida`` y ``causas_creidas`` son la del Core: lo que cree IdA (la atribución de
``Amenaza``). ``atribucion`` cuenta, por cada daño, el par «diagnóstico->clase con más crédito» (``ninguna`` si no hay) y,
por clase del diagnóstico, el crédito medio que recibió esa clase.

Contabilidad (P0). Un latido ejecuta hasta ``max_sinergia`` primitivas del cuerpo y cada primitiva es un ``env.step``
(``ida/mundos/crafter/adaptador.py``, ``_paso``). Por defecto (``--contar entorno``) el presupuesto cuenta pasos del
entorno (el contador ``t`` del adaptador, sumado por episodio) y el último episodio se lanza con
``longitud = min(--longitud, pasos que quedan)`` en el propio ``crafter.Env``. El entorno solo se comprueba entre
latidos: si la primera primitiva de una sinergia agota la longitud, la segunda se ejecuta igual, así que un episodio
puede durar ``longitud + max_sinergia - 1`` pasos y el total pasar del presupuesto en ``max_sinergia - 1`` (1 con el
cuerpo de Crafter). Ese paso se cuenta: el JSON da los pasos que el entorno ejecutó de verdad.
``--contar latidos`` es la contabilidad anterior (la de los datos guardados hasta v5): el presupuesto y ``pasos``
cuentan latidos y el entorno se lanza siempre con ``--longitud``. El JSON dice cuál se usó (``contabilidad``).

Constantes por sistema (O22, ``ida/telemetria/constantes.py``). Cada episodio guarda las suyas (``constantes`` en
``por_episodio`` y en ``--parcial``) y el JSON da la media por episodio de cada una con su IC 95 % (``constantes``).
Solo leen: no cambian la vida. ``--sin-constantes`` no las calcula (para medir su coste).

Diagnósticos del aprovechamiento (fase 2, paso 0b, §6.4 de ``datos/evaluacion/fase2_paso0b/DISENO.md``). Solo leen
(no cambian la vida); explican el mecanismo pero no sustituyen a la medida (la duración de la vida y la Score). Cada
episodio guarda ``diagnosticos``, ``vivencia`` y ``fraccion_hambre`` en ``por_episodio``, y el JSON da su agregado
(``diagnosticos``). ``--sin-diagnosticos`` no los calcula. Ver ``DiagnosticosCrafter``.

Uso:
    python herramientas/evaluar_crafter.py --pasos 10000 --semilla 31
    python herramientas/evaluar_crafter.py --verificar-determinismo 2000 --semilla 31 --sin-herencia --sin-estrategias-propias
    python herramientas/evaluar_crafter.py --pasos 100000 --semilla 31 --vista oficial
    python herramientas/evaluar_crafter.py --pasos 100000 --semilla 31 --sin-estrategias-propias
    python herramientas/evaluar_crafter.py --pasos 100000 --semilla 31 --plazo-logico 6
    python herramientas/evaluar_crafter.py --pasos 3000 --semilla 31 --contar latidos
"""

import argparse
import math
import re
import os
import random
import shutil
import statistics
import sys
import tempfile
import time
from typing import Any, Dict, List, Optional, Tuple

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from herramientas.metadatos_ejecucion import metadatos_ejecucion  # noqa: E402
from ida.nucleo.azar import Azar  # noqa: E402
from ida.core.latido import Organismo  # noqa: E402
from ida.nucleo.linaje import Arquetipo, Linaje  # noqa: E402
from ida.nucleo.memoria import Memoria  # noqa: E402
from ida.nucleo.mundo import Alta, Registro  # noqa: E402
from ida.nucleo.persistencia import Persistencia  # noqa: E402
from ida.nucleo.vocabulario import Verbo  # noqa: E402
from ida.mundos import cargar  # noqa: E402
from ida.sistemas import crear_sistemas  # noqa: E402
from ida.telemetria.constantes import Constantes, resumir  # noqa: E402
sys.path.append(os.path.dirname(os.path.abspath(__file__)))   # datos_json (política de datos), junto a esta herramienta
from datos_json import escribir_episodios  # noqa: E402
import evidencia_linaje  # noqa: E402

PERFILES = {
    "Equilibrado": {"apertura": 0.50, "responsabilidad": 0.50, "neuroticismo": 0.50, "extraversion": 0.50, "umbral_miedo": 0.60},
    "Osado": {"apertura": 0.85, "responsabilidad": 0.50, "neuroticismo": 0.20, "extraversion": 0.80, "umbral_miedo": 0.40},
    "Prudente": {"apertura": 0.25, "responsabilidad": 0.70, "neuroticismo": 0.75, "extraversion": 0.30, "umbral_miedo": 0.75},
    "Reactivo": {"apertura": 0.50, "responsabilidad": 0.20, "neuroticismo": 0.80, "extraversion": 0.50, "umbral_miedo": 0.50},
}

CONTABILIDADES = ("entorno", "latidos")   # qué cuenta el presupuesto: pasos del entorno (P0) o latidos (datos hasta v5)
# Semillas de validación que ya decidieron (PUERTAS_CONDUCTA.md, apartado 5): no vuelven a decidir.
GASTADAS = (41, 42)


def es_de_paquete(objeto: Any, paquete: str) -> bool:
    """Si la clase de ``objeto`` está definida en ``paquete`` o en un submódulo suyo."""
    modulo = type(objeto).__module__
    return modulo == paquete or modulo.startswith(paquete + ".")


def sin_piezas_de(registro: Registro, paquete: str) -> Registro:
    """El registro sin los Componentes ni las estrategias cuya clase es de ``paquete`` (``añade`` y ``sustituye``; sin un
    sustituto del mundo queda el general). Conserva el cuerpo y los opcionales generales que nombra el mundo."""
    def filtrar(altas: Dict[str, Alta]) -> Dict[str, Alta]:
        return {k: Alta(añade=[x for x in a.añade if not es_de_paquete(x, paquete)],
                        sustituye={n: s for n, s in a.sustituye.items() if not es_de_paquete(s, paquete)})
                for k, a in altas.items()}
    return Registro(componentes=filtrar(registro.componentes), estrategias=filtrar(registro.estrategias),
                    cuerpo=registro.cuerpo, opcionales=list(registro.opcionales))


def _anotar_atribucion(atribucion: Dict[str, Any], diagnostico: str, reparto: Any) -> None:
    """B7: un daño. ``diagnostico``: lo que pasó (``ninguna`` si nada peligroso en contacto); ``reparto``: el crédito por
    clase que dejó ``Amenaza`` (``onda.notas["atribucion"]``) o nada. Cuenta el par «diagnóstico->clase con más crédito» y
    el crédito que recibió la clase del diagnóstico."""
    rep = reparto if isinstance(reparto, dict) else {}
    creida = str(max(sorted(rep.items()), key=lambda kv: kv[1])[0]) if rep else "ninguna"
    clave = f"{diagnostico}->{creida}"
    atribucion["pares"][clave] = atribucion["pares"].get(clave, 0) + 1
    s, n = atribucion["credito"].get(diagnostico, (0.0, 0))
    acierto = (1.0 if not rep else 0.0) if diagnostico == "ninguna" else float(rep.get(diagnostico, 0.0))
    atribucion["credito"][diagnostico] = (s + acierto, n + 1)


# --------------------------------------------------------------------------------------------- diagnósticos (§6.4)
NECESIDADES_DIAG = ("hambre", "sed")       # las de ``Perfil.necesidades`` de Crafter que se diagnostican
UMBRAL_ALTA = 0.5                          # déficit (Necesidad.deficit) desde el que la necesidad es «alta»
MOTIVOS_RECORDADOS = (                     # los motivos de una ida a un recurso recordado (§6.4, diagnóstico 3)
    ("recordado", re.compile(r"volver a (.+?) \(recordado\)")),        # ida/s3/comun.py (acercarse_a_clase)
    ("mapa", re.compile(r"volver a (.+?) \(mapa, \d+ pasos\)")),        # ida/s3/comun.py (por el mapa)
    ("orientacion", re.compile(r"orientación: recordar (.+)$")),           # ida/s2/reaccionar/estrategias/recordar_comida.py
)
VENTANA_CONSUMO = 5                        # latidos tras una ida en los que su consumo todavía cuenta
CONSTRUIDOS = {"table": "mesa", "furnace": "horno"}
LOGRO_CONSTRUIDO = {"mesa": "place_table", "horno": "place_furnace"}
VISTA_RX, VISTA_RY = 4, 3                  # la vista de Crafter de día (9 × 7 casillas del mapa): lejos = fuera de ella


def _media(xs: List[float]) -> Optional[float]:
    return round(sum(xs) / len(xs), 3) if xs else None


def _mediana(xs: List[float]) -> Optional[float]:
    return round(float(statistics.median(xs)), 3) if xs else None


class DiagnosticosCrafter:
    """Los cuatro diagnósticos de §6.4 de una vida. Solo leen: la Interocepción y la pieza ``Accion`` de cada latido (lo
    que IdA ya registra) y, para interpretar, la posición del jugador y las mesas y hornos del mapa del motor.

    1. **Recorrido para beber o comer** (por necesidad: hambre con la constante «comida», sed con «agua»). Una búsqueda
       empieza en el primer latido con déficit > 0 que no es de consumo y acaba en el siguiente consumo (la constante
       sube). Se guardan los pasos del entorno y las casillas recorridas de cada búsqueda; las abiertas al morir, aparte.
    2. **Tiempo con sed o hambre altas**: % de latidos y de pasos del entorno con déficit ≥ ``UMBRAL_ALTA``.
    3. **Idas directas a un recurso recordado**: tramos de latidos seguidos cuya acción lleva uno de los motivos de
       ``MOTIVOS_RECORDADOS`` hacia la misma clase; acaba en consumo si en el tramo o en los ``VENTANA_CONSUMO`` latidos
       siguientes hay una acción que no es MOVER sobre esa clase con efecto (delta, algo obtenido o un logro).
    4. **Vueltas a una mesa o un horno ya construidos**: el jugador vuelve a quedar junto (distancia de Chebyshev ≤ 1, la
       de fabricar) a una mesa o un horno después de haberlos tenido todos fuera de la vista de día; con uso si en la
       vuelta hay un USAR con efecto."""

    REGISTRAR_RECINTO: bool = False   # encargo 55: diagnóstico de Recinto en modo solo lectura

    def __init__(self, org: Any, m: Any, registrar_recinto: Optional[bool] = None) -> None:
        self.m = m
        self.registrar_recinto = self.REGISTRAR_RECINTO if registrar_recinto is None else bool(registrar_recinto)
        self.nec = {n.nombre: n for n in org.perfil.necesidades if n.nombre in NECESIDADES_DIAG}
        self.latidos = 0
        self.pasos_ant = int(m.t)
        self.pos_ant = self._pos()
        self.previo: Dict[str, Optional[float]] = dict.fromkeys(self.nec)
        self.busqueda: Dict[str, Optional[List[int]]] = dict.fromkeys(self.nec)   # [pasos, casillas]
        self.busquedas: Dict[str, List[List[int]]] = {n: [] for n in self.nec}
        self.alta_latidos = dict.fromkeys(self.nec, 0)
        self.alta_pasos = dict.fromkeys(self.nec, 0)
        self.pasos_total = 0
        self.ida: Optional[Dict[str, Any]] = None
        self.idas: List[Dict[str, Any]] = []
        self.cerca: Dict[str, bool] = dict.fromkeys(CONSTRUIDOS.values(), False)
        self.lejos: Dict[str, bool] = dict.fromkeys(CONSTRUIDOS.values(), False)
        self.vuelta: Dict[str, bool] = dict.fromkeys(CONSTRUIDOS.values(), False)
        self.vueltas = dict.fromkeys(CONSTRUIDOS.values(), 0)
        self.vueltas_uso = dict.fromkeys(CONSTRUIDOS.values(), 0)
        # Diagnóstico de Recinto (solo lectura, encargo 55)
        self._rec_primer_plan: Optional[int] = None
        self._rec_atardecer_visto: bool = False
        self._rec_piedras_150: Optional[int] = None
        self._rec_sitio_15_atardecer: Optional[bool] = None
        self._rec_dentro_prev: bool = False
        self._rec_ultimo_pendiente: Optional[int] = None
        self._rec_salidas: List[Dict[str, Any]] = []

    def _pos(self) -> Tuple[int, int]:
        p = self.m.jugador.pos
        return int(p[0]), int(p[1])

    def _construidos(self, pos: Tuple[int, int]) -> Dict[str, Tuple[bool, bool]]:
        """Por clase (mesa, horno): (alguno junto, alguno en la vista de día)."""
        w = self.m.env._world
        salida = dict.fromkeys(CONSTRUIDOS.values(), (False, False))
        px, py = pos
        for x in range(px - VISTA_RX, px + VISTA_RX + 1):
            for y in range(py - VISTA_RY, py + VISTA_RY + 1):
                if not (0 <= x < w.area[0] and 0 <= y < w.area[1]):
                    continue
                c = CONSTRUIDOS.get(str(w[(x, y)][0]))
                if c is not None:
                    junto = max(abs(x - px), abs(y - py)) <= 1
                    salida[c] = (salida[c][0] or junto, True)
        return salida

    def latir(self, org: Any, onda: Any) -> None:
        self.latidos += 1
        pasos = int(self.m.t) - self.pasos_ant
        self.pasos_ant = int(self.m.t)
        self.pasos_total += pasos
        pos = self._pos()
        movido = int(pos != self.pos_ant)
        self.pos_ant = pos
        valores = {n: float(pz.carga["valor"]) for n, pz in onda.ev("Interocepcion").items()
                   if isinstance(pz.carga.get("valor"), (int, float))}
        for nombre, nec in self.nec.items():
            d = nec.deficit(valores)
            v = min((valores[c] for c in nec.constantes if c in valores), default=None)
            sube = v is not None and self.previo[nombre] is not None and v > float(self.previo[nombre])  # type: ignore[arg-type]
            self.previo[nombre] = v
            b = self.busqueda[nombre]
            if b is not None:
                b[0] += pasos
                b[1] += movido
                if sube:
                    self.busquedas[nombre].append(b)
                    self.busqueda[nombre] = None
            elif d is not None and d > 0.0 and not sube:
                self.busqueda[nombre] = [0, 0]
            if d is not None and d >= UMBRAL_ALTA:
                self.alta_latidos[nombre] += 1
                self.alta_pasos[nombre] += pasos
        a = onda.reactiva.ef.get("Accion", {}).get("Accion")
        self._idas(a, pasos)
        self._vueltas(a, pos)
        if self.registrar_recinto:
            self._recinto(onda)

    @staticmethod
    def _coords_objetivo(objetivo: str) -> Optional[Tuple[int, int]]:
        m = re.search(r"_(-?\d+)_(-?\d+)$", objetivo)
        if m is None:
            return None
        return (int(m.group(1)), int(m.group(2)))

    def _apertura_real(self, carga: Dict[str, Any], a_win: Any) -> Optional[str]:
        """Devuelve ``"romper_pared"`` o ``"salir_hueco"`` si ``a_win`` es una apertura real del recinto en este
        latido (estando ``dentro == True``); ``None`` en caso contrario."""
        if not bool(carga.get("dentro", False)) or a_win is None or not bool(a_win.carga.get("exito", True)):
            return None
        verbo = a_win.carga.get("verbo")
        objetivo = str(a_win.carga.get("objetivo", ""))
        interior = {
            (int(p[0]), int(p[1]))
            for p in (carga.get("interior") or ())
            if isinstance(p, (list, tuple)) and len(p) == 2
        }
        if verbo in (Verbo.COGER, "coger"):
            abrir_objs = {
                str(op.get("objetivo", ""))
                for op in (carga.get("abrir") or ())
                if isinstance(op, dict) and op.get("verbo") in (Verbo.COGER, "coger") and op.get("objetivo")
            }
            if objetivo and objetivo in abrir_objs:
                return "romper_pared"
            coords = self._coords_objetivo(objetivo)
            if coords is not None and interior and coords not in interior:
                if any(abs(coords[0] - ix) + abs(coords[1] - iy) == 1 for ix, iy in interior):
                    return "romper_pared"
            return None
        if verbo in (Verbo.MOVER, "mover") and interior:
            pos = self._pos()
            if pos not in interior:
                return "salir_hueco"
        return None

    def _recinto(self, onda: Any) -> None:
        """Registro de solo lectura del estado de ``Recinto`` y aperturas reales (encargos 55 y 62)."""
        t = int(self.m.t)
        r = onda.ef("Recinto").get("recinto")
        carga = r.carga if r is not None else {}
        dentro = bool(carga.get("dentro", False)) if r is not None else False
        coste = carga.get("coste")
        requiere = carga.get("requiere") or {}
        if self._rec_primer_plan is None and (carga.get("accion") is not None or bool(requiere)):
            self._rec_primer_plan = t
        if not self._rec_atardecer_visto and t >= 150:
            self._rec_atardecer_visto = True
            inv = getattr(getattr(self.m, "jugador", None), "inventory", {}) or {}
            self._rec_piedras_150 = int(inv.get("stone", 0))
            self._rec_sitio_15_atardecer = coste is not None and float(coste) <= 15.0
        if r is None:
            return
        if dentro:
            self._rec_ultimo_pendiente = 0
        elif requiere:
            self._rec_ultimo_pendiente = sum(int(v) for v in requiere.values())
        elif coste is not None:
            self._rec_ultimo_pendiente = max(1, int(round(float(coste))))
        a_win = onda.reactiva.ef.get("Accion", {}).get("Accion")
        tipo_apertura = self._apertura_real(carga, a_win)
        if tipo_apertura is not None:
            amb = onda.ev("Ambiente").get("ambiente")
            luz = float(amb.carga["luz"]) if (amb is not None and "luz" in amb.carga) else None
            al = onda.ev("Supervivencia").get("alarma")
            peligro = float(al.carga["peligro"]) if al is not None else 0.0
            origen = (a_win.carga.get("origen") or {}) if a_win is not None else {}
            estrategia = str(origen.get("estrategia", "")) if isinstance(origen, dict) else ""
            motivo = str(a_win.carga.get("motivo", "")) if a_win is not None else ""
            imp_ef = onda.ef("Impulso")
            defs_fuera = [
                float(p.carga.get("deficit", p.carga.get("intensidad", 0.0)))
                for n, p in imp_ef.items()
                if p.carga.get("rasgo") and n != "cobijo"
            ]
            deficit_max = max(defs_fuera) if defs_fuera else 0.0
            self._rec_salidas.append({
                "paso": t,
                "tipo": tipo_apertura,
                "luz": round(luz, 4) if luz is not None else None,
                "peligro_exterior": round(peligro, 4),
                "deficit_max": round(deficit_max, 4),
                "estrategia": estrategia,
                "motivo": motivo,
            })
        self._rec_dentro_prev = dentro

    def _idas(self, a: Any, pasos: int) -> None:
        motivo = str(a.carga.get("motivo", "")) if a is not None else ""
        hallado = None
        for tipo, rx in MOTIVOS_RECORDADOS:
            r = rx.search(motivo)
            if r:
                hallado = (tipo, r.group(1).strip())
                break
        ida = self.ida
        if hallado is not None and ida is not None and ida["clase"] == hallado[1] and ida["tras"] == 0:
            ida["latidos"] += 1
            ida["pasos"] += pasos
            ida["tipos"].add(hallado[0])
            return
        if ida is not None and a is not None and not ida["consumo"]:
            verbo = getattr(a.carga.get("verbo"), "value", str(a.carga.get("verbo", "")))
            efecto = bool(a.carga.get("delta")) or bool(a.carga.get("obtenido")) or str(a.carga.get("mensaje", "")).startswith("logro")
            if verbo != "MOVER" and a.carga.get("clase") == ida["clase"] and efecto:
                ida["consumo"] = True
        if ida is not None:
            if hallado is not None or ida["consumo"] or ida["tras"] >= VENTANA_CONSUMO:
                self.idas.append(ida)
                self.ida = None
            else:
                ida["tras"] += 1
        if hallado is not None and self.ida is None:
            self.ida = {"clase": hallado[1], "tipos": {hallado[0]}, "latidos": 1, "pasos": pasos, "consumo": False, "tras": 0}

    def _vueltas(self, a: Any, pos: Tuple[int, int]) -> None:
        if not any(k in self.m.logros() for k in ("place_table", "place_furnace")):
            return
        estado = self._construidos(pos)
        uso = a is not None and getattr(a.carga.get("verbo"), "value", "") == "USAR" and (
            bool(a.carga.get("obtenido")) or str(a.carga.get("mensaje", "")).startswith("logro"))
        for c, (junto, a_la_vista) in estado.items():
            if junto and not self.cerca[c] and self.lejos[c]:
                self.vueltas[c] += 1
                self.vuelta[c] = True
                self.lejos[c] = False
            if junto and self.vuelta[c] and uso:
                self.vueltas_uso[c] += 1
                self.vuelta[c] = False
            if not junto:
                self.vuelta[c] = False
            if not a_la_vista:
                self.lejos[c] = True
            self.cerca[c] = junto

    def cerrar(self) -> Dict[str, Any]:
        if self.ida is not None:
            self.idas.append(self.ida)
            self.ida = None
        rec = {n: {"busquedas": len(bs), "pasos": [b[0] for b in bs], "casillas": [b[1] for b in bs],
                   "abierta_al_final": self.busqueda[n] is not None} for n, bs in self.busquedas.items()}
        alta = {n: {"latidos_pct": round(100.0 * self.alta_latidos[n] / self.latidos, 2) if self.latidos else None,
                    "pasos_pct": round(100.0 * self.alta_pasos[n] / self.pasos_total, 2) if self.pasos_total else None}
                for n in self.nec}
        idas: Dict[str, Dict[str, Any]] = {}
        for i in self.idas:
            x = idas.setdefault(i["clase"], {"idas": 0, "con_consumo": 0, "pasos": [], "por_tipo": {}})
            x["idas"] += 1
            x["con_consumo"] += int(i["consumo"])
            x["pasos"].append(i["pasos"])
            for t in sorted(i["tipos"]):
                x["por_tipo"][t] = x["por_tipo"].get(t, 0) + 1
        salida: Dict[str, Any] = {
            "recorrido": rec,
            "necesidad_alta": alta,
            "idas_recordadas": dict(sorted(idas.items())),
            "vueltas_construidos": {c: {"vueltas": self.vueltas[c], "con_uso": self.vueltas_uso[c]} for c in self.vueltas},
        }
        if self.registrar_recinto:
            t_fin = int(self.m.t)
            salidas = [{**s, "pasos_hasta_fin": t_fin - int(s["paso"])} for s in self._rec_salidas]
            salida["recinto"] = {
                "primer_plan_paso": self._rec_primer_plan,
                "piedras_paso_150": self._rec_piedras_150,
                "sitio_valido_15_al_atardecer": self._rec_sitio_15_atardecer,
                "accesos_por_cerrar_al_morir": self._rec_ultimo_pendiente,
                "salidas_recinto": salidas,
            }
        return salida


def agregar_diagnosticos(eps: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Agregado de los diagnósticos por episodio (solo los episodios con ``diagnosticos``)."""
    eps = [e for e in eps if e.get("diagnosticos")]
    if not eps:
        return {}
    rec: Dict[str, Any] = {}
    for n in NECESIDADES_DIAG:
        pasos = [x for e in eps for x in e["diagnosticos"]["recorrido"].get(n, {}).get("pasos", [])]
        cas = [x for e in eps for x in e["diagnosticos"]["recorrido"].get(n, {}).get("casillas", [])]
        rec[n] = {"busquedas": len(pasos), "pasos_media": _media(pasos), "pasos_mediana": _mediana(pasos),
                  "casillas_media": _media(cas), "casillas_mediana": _mediana(cas),
                  "abiertas_al_final": sum(1 for e in eps if e["diagnosticos"]["recorrido"].get(n, {}).get("abierta_al_final"))}
    alta = {n: {k: _media([e["diagnosticos"]["necesidad_alta"][n][k] for e in eps
                            if e["diagnosticos"]["necesidad_alta"].get(n, {}).get(k) is not None])
                for k in ("latidos_pct", "pasos_pct")} for n in NECESIDADES_DIAG}
    idas: Dict[str, Any] = {}
    for e in eps:
        for c, x in e["diagnosticos"]["idas_recordadas"].items():
            y = idas.setdefault(c, {"idas": 0, "con_consumo": 0, "pasos": [], "por_tipo": {}})
            y["idas"] += x["idas"]
            y["con_consumo"] += x["con_consumo"]
            y["pasos"].extend(x["pasos"])
            for t, k in x["por_tipo"].items():
                y["por_tipo"][t] = y["por_tipo"].get(t, 0) + k
    for y in idas.values():
        y["pasos_media"] = _media(y.pop("pasos"))
    vueltas = {c: {"vueltas": sum(e["diagnosticos"]["vueltas_construidos"][c]["vueltas"] for e in eps),
                   "con_uso": sum(e["diagnosticos"]["vueltas_construidos"][c]["con_uso"] for e in eps),
                   "episodios_con_construido": sum(1 for e in eps if LOGRO_CONSTRUIDO[c] in e.get("logros", ()))}
               for c in CONSTRUIDOS.values()}
    return {"episodios": len(eps), "recorrido": rec, "necesidad_alta_media_por_episodio": alta,
            "idas_recordadas": dict(sorted(idas.items())), "vueltas_construidos": vueltas,
            "umbral_alta": UMBRAL_ALTA, "ventana_consumo": VENTANA_CONSUMO}


def calcular_crafter_score(tasas_exito: Dict[str, float]) -> float:
    """Calcula Crafter Score = exp(mean(ln(1 + s_i))) - 1 con s_i en %."""
    if not tasas_exito:
        return 0.0
    suma_ln = sum(math.log(1.0 + max(0.0, s)) for s in tasas_exito.values())
    media_ln = suma_ln / len(tasas_exito)
    return float(math.exp(media_ln) - 1.0)


def bootstrap_ci(
    episodios: List[Dict[str, Any]],
    logros: List[str],
    n_boot: int = 2000,
    alpha: float = 0.05,
    semilla: int = 42,
) -> Tuple[float, float]:
    """Intervalo de confianza empírico para la Crafter Score por remuestreo de episodios con reemplazo."""
    n = len(episodios)
    if n <= 1:
        s = calcular_crafter_score(
            {logro: 100.0 if any(logro in ep["logros"] for ep in episodios) else 0.0 for logro in logros}
        )
        return (s, s)

    rnd = random.Random(semilla)
    scores: List[float] = []
    logros_set = set(logros)

    for _ in range(n_boot):
        muestra = [rnd.choice(episodios) for _ in range(n)]
        tasas = {}
        for l in logros_set:
            exitos = sum(1 for ep in muestra if l in ep["logros"])
            tasas[l] = (exitos / n) * 100.0
        scores.append(calcular_crafter_score(tasas))

    scores.sort()
    idx_inf = int((alpha / 2.0) * n_boot)
    idx_sup = int((1.0 - alpha / 2.0) * n_boot)
    idx_sup = min(idx_sup, n_boot - 1)
    return (scores[idx_inf], scores[idx_sup])


def evaluar(
    pasos_objetivo: int,
    semilla_base: int,
    perfil: str = "Equilibrado",
    vista: str = "oficial",
    longitud_episodio: int = 10000,
    sin_estrategias_propias: bool = False,
    sin_herencia: bool = False,
    manual: str = "estricto",
    quiet: bool = False,
    mecanismos: Optional[List[str]] = None,
    traza: Optional[List[Tuple[int, int, str, str]]] = None,
    plazo_logico: Optional[float] = None,
    legado_salida: Optional[str] = None,
    contar: str = "entorno",
    piezas_de_mundo: bool = True,
    parcial: Optional[str] = None,
    constantes: bool = True,
    diagnosticos: bool = True,
) -> Dict[str, Any]:
    """``traza``: si se da, se le añade (episodio, latido, verbo, objetivo) de cada acción ejecutada.
    ``plazo_logico``: operaciones por ms de plazo (guillotina lógica); ``None`` = plazo de reloj.
    ``contar``: ``entorno`` (el presupuesto son pasos del entorno) o ``latidos`` (la contabilidad anterior).
    ``piezas_de_mundo``: False quita solo los Componentes y estrategias definidos en el paquete del mundo
    (``ida.mundos.crafter``) y conserva el cuerpo y los opcionales generales; ``sin_estrategias_propias`` quita además
    los opcionales (deja solo el cuerpo).
    ``constantes``: calcula las constantes por sistema de cada episodio (O22, solo lectura)."""
    if contar not in CONTABILIDADES:
        raise ValueError(f"contabilidad desconocida: {contar!r} (se admite {', '.join(CONTABILIDADES)})")
    if sin_estrategias_propias and not piezas_de_mundo:
        raise ValueError("sin_estrategias_propias ya quita las piezas de mundo: usa solo una de las dos opciones")
    contar_entorno = contar == "entorno"
    import crafter.constants

    logros_oficiales = sorted(crafter.constants.achievements)

    clase_crafter = cargar("crafter")
    registro_original = clase_crafter.registro
    if sin_estrategias_propias:
        clase_crafter.registro = lambda self: Registro(cuerpo=registro_original(self).cuerpo)   # conserva el cuerpo (D10)
    elif not piezas_de_mundo:
        paquete_mundo = clase_crafter.__module__.rsplit(".", 1)[0]    # ida.mundos.crafter (el adaptador vive en él)
        clase_crafter.registro = lambda self: sin_piezas_de(registro_original(self), paquete_mundo)
    perfil_original = clase_crafter.perfil
    if mecanismos:      # interruptores de Perfil.mecanismos (bloques E y F)
        from dataclasses import replace
        clase_crafter.perfil = replace(perfil_original, mecanismos=replace(perfil_original.mecanismos, **dict.fromkeys(mecanismos, True)))

    temp_dir = tempfile.mkdtemp(prefix="ida_eval_crafter_")
    m = clase_crafter(vista=vista, longitud=longitud_episodio, manual=manual)

    azar = Azar(semilla_base)
    linaje = Linaje(os.path.join(temp_dir, "linaje.json"))
    persistencia = Persistencia(os.path.join(temp_dir, "memoria.db"))

    pasos_acumulados = 0          # lo que cuenta el presupuesto: pasos del entorno o latidos, según ``contar``
    pasos_entorno = 0             # env.step ejecutados (contador del adaptador)
    latidos = 0
    episodios: List[Dict[str, Any]] = []
    atribucion: Dict[str, Any] = {"pares": {}, "credito": {}}   # B7: atribución de Amenaza frente al diagnóstico
    t_inicio = time.perf_counter()
    g = 0
    vivencia: Optional[Dict[str, float]] = None
    p_params = PERFILES.get(perfil, PERFILES["Equilibrado"])
    legados: Optional[List[Dict[str, Any]]] = [] if legado_salida else None
    evidencias: List[List[Dict[str, Any]]] = []
    f_parcial = None
    if parcial:
        import json as _json_parcial

        os.makedirs(os.path.dirname(os.path.abspath(parcial)), exist_ok=True)
        f_parcial = open(parcial, "w", encoding="utf-8")

    try:
        while pasos_acumulados < pasos_objetivo:
            azar_g = azar.derivar(g + 1)
            if sin_herencia:
                arq = Arquetipo(linaje="Crafter", **p_params)
                legado_a_heredar = {}
            else:
                padre = linaje.ultimo_arquetipo()
                if padre:
                    arq = padre.mutar(azar_g, vivencia)
                else:
                    arq = Arquetipo(linaje="Crafter", **p_params)
                legado_a_heredar = linaje.legado() or {}

            memoria = Memoria(m.perfil.memoria)
            memoria.aplicar_manual(m.manual())       # paso 2: el manual del mundo, antes de heredar (también sin herencia)
            if legado_a_heredar:
                memoria.heredar(legado_a_heredar, m.perfil.mecanismos.tasa_herencia)

            pasos_restantes = pasos_objetivo - pasos_acumulados
            if contar_entorno:
                # el propio entorno corta el último episodio en lo que queda de presupuesto. Cada latido da al menos un
                # paso del entorno, así que el tope de latidos no corta antes que el entorno.
                longitud_env = min(longitud_episodio, pasos_restantes)
                max_latidos_ep = longitud_env
            else:
                longitud_env = longitud_episodio
                max_latidos_ep = min(longitud_episodio, pasos_restantes)

            m.reiniciar(azar_g.semilla, longitud=longitud_env)
            org = Organismo(m, crear_sistemas(), arq, memoria, azar_g, con_experiencia=True)
            org.ops_por_ms = plazo_logico
            persistencia.nueva_vida()
            org.al_dormir = lambda o: persistencia.volcar(o.memoria, o.arquetipo.id, o.ciclo)

            t0_ep = time.perf_counter()
            estado: Dict[str, Any] = {"pendiente": None, "onda": None}
            atribucion_ep: Dict[str, Any] = {"pares": {}, "credito": {}}
            const_ep = Constantes(org) if constantes else None
            diag_ep = DiagnosticosCrafter(org, m) if diagnosticos else None

            def anotar(o: Any, onda: Any, ep: int = g + 1, estado: Dict[str, Any] = estado,
                       atribucion_ep: Dict[str, Any] = atribucion_ep, const_ep: Optional[Constantes] = const_ep,
                       diag_ep: Optional[DiagnosticosCrafter] = diag_ep) -> None:
                if const_ep is not None:
                    const_ep.latir(o, onda)
                if diag_ep is not None:
                    diag_ep.latir(o, onda)
                a = onda.reactiva.ef.get("Accion", {}).get("Accion")
                if traza is not None:
                    traza.append((ep, o.ciclo, str(getattr(a.carga.get("verbo"), "value", "")) if a else "",
                                  str(a.carga.get("objetivo", "")) if a else ""))
                pendiente = estado["pendiente"]     # (diagnóstico) del daño de la acción del latido anterior
                if pendiente is not None:
                    _anotar_atribucion(atribucion, pendiente, onda.notas.get("atribucion"))
                    _anotar_atribucion(atribucion_ep, pendiente, onda.notas.get("atribucion"))
                danada = a is not None and float(a.carga.get("delta", {}).get("vitalidad", 0.0)) < 0.0
                estado["pendiente"] = (m.causa_diagnostico() or "ninguna") if danada else None
                estado["onda"] = onda
            vividos = org.vivir(max_latidos_ep, al_latir=anotar)
            t_ep = time.perf_counter() - t0_ep
            pasos_ep = int(m.t)       # env.step de este episodio (el adaptador lo pone a 0 al reiniciar)
            pasos_entorno += pasos_ep
            latidos += vividos
            pasos_acumulados += pasos_ep if contar_entorno else vividos

            persistencia.volcar(memoria, arq.id, org.ciclo)

            total = max(1, vividos)
            vivencia = {
                "fraccion_miedo": org.contadores["miedo"] / total,
                "fraccion_calma": org.contadores["calma"] / total,
                "fraccion_hambre": org.contadores["hambre"] / total,
            }

            # Un episodio que llega a longitud_episodio (10000) o que sigue vivo abre vida nueva sin causa de muerte.
            # B7: «lo que pasó» (diagnóstico del adaptador o necesidad agotada) y lo que cree IdA (la del Core).
            causa_creida = org.causa_muerte if not org.soma.esta_vivo else None
            causa_muerte = None
            if not org.soma.esta_vivo:
                diagnostico = m.causa_diagnostico() if estado["pendiente"] is not None else None
                causa_muerte = diagnostico or org._necesidad_agotada(estado["onda"])
            logros_ep = set(m.logros())

            resumen = {
                "latidos": vividos,
                "vivo": org.soma.esta_vivo,
                "causa_muerte": causa_creida,
                "puntuacion": m.puntuacion(),
                "guillotinas": org.contadores["guillotinas"],
            }
            legado_ep = memoria.legado(org.ciclo)
            linaje.registrar(arq, resumen, legado_ep)
            if legados is not None:
                legados.append(legado_ep)
                evidencias.append(evidencia_linaje.evidencia(memoria))   # paso 3, criterio 3c

            ep_info = {
                "episodio": g + 1,
                "semilla": azar_g.semilla,
                "pasos": pasos_ep if contar_entorno else vividos,
                "pasos_entorno": pasos_ep,
                "latidos": vividos,
                "vivo": org.soma.esta_vivo,
                "causa_muerte": causa_muerte,
                "causa_creida": causa_creida,
                "logros": logros_ep,
                "recompensa": round(float(m.recompensa_diagnostico()), 6),
                "t_segundos": t_ep,
                "latidos_cortados": org.contadores["guillotinas"],
            }
            if const_ep is not None:
                ep_info["constantes"] = const_ep.cerrar(org)     # después de vivir: incluye lo aprendido al morir
            if diag_ep is not None:                              # fase 2, paso 0b (§6.4): solo leen
                ep_info["diagnosticos"] = diag_ep.cerrar()
                ep_info["vivencia"] = {k: round(v, 6) for k, v in vivencia.items()}
                ep_info["fraccion_hambre"] = round(vivencia["fraccion_hambre"], 6)
            episodios.append(ep_info)

            if f_parcial is not None:
                linea_parcial = {
                    **ep_info,
                    "logros": sorted(logros_ep),
                    "semilla_base": semilla_base,
                    "contabilidad": contar,
                    "atribucion": {
                        "pares": dict(sorted(atribucion_ep["pares"].items())),
                        "credito": {c: [s, n] for c, (s, n) in sorted(atribucion_ep["credito"].items())},
                    },
                }
                f_parcial.write(_json_parcial.dumps(linea_parcial, ensure_ascii=False) + "\n")
                f_parcial.flush()

            if not quiet:
                estado = "vivo" if org.soma.esta_vivo else f"muerto ({causa_muerte or 'desconocida'})"
                unidad = "pasos del entorno" if contar_entorno else "latidos"
                print(
                    f"Episodio {g + 1:3d} (semilla {azar_g.semilla:6d}): {ep_info['pasos']:5d} {unidad} "
                    f"({pasos_acumulados:6d}/{pasos_objetivo}; {vividos} latidos, {pasos_ep} pasos del entorno), "
                    f"{len(logros_ep):2d} logros, {estado} · {t_ep:.1f}s"
                )

            g += 1
    finally:
        if f_parcial is not None:
            f_parcial.close()
        m.cerrar()
        persistencia.cerrar()
        clase_crafter.registro = registro_original
        clase_crafter.perfil = perfil_original
        shutil.rmtree(temp_dir, ignore_errors=True)

    t_total = time.perf_counter() - t_inicio
    ms_por_paso = (t_total * 1000.0) / max(1, pasos_acumulados)   # por la unidad que cuenta el presupuesto
    ms_por_latido = (t_total * 1000.0) / max(1, latidos)

    # Tasas de éxito por logro
    n_ep = len(episodios)
    tasas_exito: Dict[str, float] = {}
    for l in logros_oficiales:
        count = sum(1 for ep in episodios if l in ep["logros"])
        tasas_exito[l] = round((count / n_ep) * 100.0, 2)

    score_total = calcular_crafter_score(tasas_exito)
    ci_inf, ci_sup = bootstrap_ci(episodios, logros_oficiales, n_boot=2000, semilla=semilla_base)
    recompensas = [ep["recompensa"] for ep in episodios]
    recompensa_media = statistics.mean(recompensas) if recompensas else 0.0
    recompensa_std = statistics.stdev(recompensas) if len(recompensas) > 1 else 0.0

    # Desglose de causas de muerte / finalización
    causas_conteo: Dict[str, int] = {}
    for ep in episodios:
        c = ep["causa_muerte"] if ep["causa_muerte"] is not None else ("cortado por presupuesto" if ep["vivo"] else "desconocida")
        causas_conteo[c] = causas_conteo.get(c, 0) + 1
    creidas_conteo: Dict[str, int] = {}
    for ep in episodios:
        c = ep["causa_creida"] if ep["causa_creida"] is not None else ("cortado por presupuesto" if ep["vivo"] else "desconocida")
        creidas_conteo[c] = creidas_conteo.get(c, 0) + 1

    if legado_salida and legados is not None:
        import json

        os.makedirs(os.path.dirname(os.path.abspath(legado_salida)), exist_ok=True)
        with open(legado_salida, "w", encoding="utf-8") as f:
            json.dump(legados, f, indent=2)
        with open(os.path.splitext(legado_salida)[0] + ".evidencia.json", "w", encoding="utf-8") as f:
            json.dump(evidencias, f, indent=1)   # paso 3: la evidencia de cada vida, junto a su legado

    res: Dict[str, Any] = {
        **metadatos_ejecucion(RAIZ, ("numpy", "crafter")),
        "contabilidad": contar,
        "pasos": pasos_acumulados,
        "pasos_entorno": pasos_entorno,
        "latidos": latidos,
        "primitivas_por_latido": round(pasos_entorno / max(1, latidos), 4),
        "episodios": n_ep,
        "tiempo_segundos": round(t_total, 2),
        "ms_por_paso": round(ms_por_paso, 2),
        "ms_por_latido": round(ms_por_latido, 2),
        "score": round(score_total, 2),
        "score_ci_95": (round(ci_inf, 2), round(ci_sup, 2)),
        "recompensa_media": round(recompensa_media, 4),
        "recompensa_std": round(recompensa_std, 4),
        "tasas_logros": tasas_exito,
        "causas_muerte": causas_conteo,
        "causas_creidas": creidas_conteo,
        "atribucion": {"pares": dict(sorted(atribucion["pares"].items())),
                       "credito_medio": {c: round(s / n, 4) for c, (s, n) in sorted(atribucion["credito"].items())}},
        "perfil": perfil,
        "semilla_base": semilla_base,
        "vista": vista,
        "sin_estrategias_propias": sin_estrategias_propias,
        "piezas_de_mundo": piezas_de_mundo and not sin_estrategias_propias,
        "sin_herencia": sin_herencia,
        "manual": manual,
        "mecanismos": sorted(mecanismos or []),
        "latidos_cortados": sum(ep["latidos_cortados"] for ep in episodios),
        "latidos_cortados_por_episodio": [ep["latidos_cortados"] for ep in episodios],
        "plazo_logico": plazo_logico,
        "por_episodio": [{"pasos": ep["pasos"], "pasos_entorno": ep["pasos_entorno"], "latidos": ep["latidos"],
                          "causa_muerte": ep["causa_muerte"], "causa_creida": ep["causa_creida"], "vivo": ep["vivo"],
                          "recompensa": ep["recompensa"], "logros": sorted(ep["logros"]),
                          **({"constantes": ep["constantes"]} if "constantes" in ep else {}),
                          **({k: ep[k] for k in ("diagnosticos", "vivencia", "fraccion_hambre")} if "diagnosticos" in ep else {})}
                         for ep in episodios],
    }
    if constantes:
        res["constantes"] = resumir([ep["constantes"] for ep in episodios])
    if diagnosticos:
        res["diagnosticos"] = agregar_diagnosticos([{**ep, "logros": sorted(ep["logros"])} for ep in episodios])
    return res


def imprimir_informe(res: Dict[str, Any]) -> None:
    print("\n" + "=" * 65)
    print(" EVALUACIÓN OFICIAL CRAFTER · IdA")
    print("=" * 65)
    if res["sin_estrategias_propias"]:
        config_estr = "SIN estrategias propias ni opcionales (suelo)"
    elif not res.get("piezas_de_mundo", True):
        config_estr = "SIN piezas de mundo (con los opcionales generales)"
    else:
        config_estr = "CON estrategias propias"
    herencia_str = "SIN herencia" if res["sin_herencia"] else "CON linaje"
    print(f"Configuración: Perfil {res['perfil']} · Vista {res['vista']} · {config_estr} · {herencia_str}")
    print(f"Mecanismos:    {', '.join(res.get('mecanismos') or []) or 'ninguno'}")
    if res.get("contabilidad", "latidos") == "entorno":
        print(f"Presupuesto:   {res['pasos']} pasos del entorno en {res['episodios']} episodios (semilla base {res['semilla_base']}); "
              f"{res['latidos']} latidos, {res['primitivas_por_latido']:.4f} primitivas por latido")
        print(f"Rendimiento:   {res['tiempo_segundos']:.1f} s total ({res['ms_por_paso']:.2f} ms por paso del entorno, "
              f"{res['ms_por_latido']:.2f} ms por latido)")
    else:
        print(f"Presupuesto:   {res['pasos']} latidos en {res['episodios']} episodios (semilla base {res['semilla_base']}; "
              f"contabilidad antigua); {res['pasos_entorno']} pasos del entorno")
        print(f"Rendimiento:   {res['tiempo_segundos']:.1f} s total ({res['ms_por_paso']:.2f} ms por latido)")
    cortados = res.get("latidos_cortados", 0)
    con_cortes = sum(1 for n in res.get("latidos_cortados_por_episodio", []) if n)
    plazo = f"plazo lógico, {res['plazo_logico']:g} operaciones/ms" if res.get("plazo_logico") else "plazo de reloj"
    print(f"Guillotina:    {plazo}; {cortados} latidos cortados en {con_cortes} episodios"
          + ("" if not cortados or res.get("plazo_logico") else "  ⚠ resultado no reproducible: repetir sin otros procesos"))
    print("-" * 65)
    etiqueta_score = "Score sin herencia" if res["sin_herencia"] else "Score con linaje"
    print(f"{etiqueta_score:<24}: {res['score']:.2f} %  (IC 95 %: [{res['score_ci_95'][0]:.2f}, {res['score_ci_95'][1]:.2f}] %)")
    if "recompensa_media" in res:
        print(f"{'Reward por episodio':<24}: {res['recompensa_media']:.4f} ± {res['recompensa_std']:.4f}")
    print("-" * 65)
    print("Tasa de éxito por logro (22 oficiales):")
    for logro, tasa in sorted(res["tasas_logros"].items(), key=lambda x: (-x[1], x[0])):
        barra = "█" * int(tasa // 5)
        print(f"  {logro:<22} {tasa:6.2f} %  {barra}")
    print("-" * 65)
    print("Causas de muerte / finalización:")
    for causa, n in sorted(res["causas_muerte"].items(), key=lambda x: -x[1]):
        pct = (n / res["episodios"]) * 100.0
        print(f"  {causa:<22} {n:4d} episodios ({pct:5.1f} %)")
    if res.get("constantes"):
        print("-" * 65)
        print("Constantes por sistema (O22; media por episodio, IC 95 %):")
        for clave, c in res["constantes"].items():
            if c["media"] is None:
                print(f"  {clave:<28} sin datos")
            else:
                print(f"  {clave:<28} {c['media']:9.3f}  [{c['ic_95'][0]:.3f}, {c['ic_95'][1]:.3f}]  {c['unidad']} (n = {c['n']})")
    print("=" * 65 + "\n")


def verificar_determinismo(args: argparse.Namespace) -> int:
    """Dos ejecuciones de los primeros N pasos (en la unidad de ``--contar``): deben dar la misma secuencia de acciones
    (episodio, latido, verbo, objetivo). Devuelve 0 si coinciden y 1 si no, con el primer latido distinto y los latidos
    cortados de cada ejecución."""
    trazas: List[List[Tuple[int, int, str, str]]] = []
    cortados: List[int] = []
    for _ in range(2):
        traza: List[Tuple[int, int, str, str]] = []
        res = evaluar(args.verificar_determinismo, args.semilla, perfil=args.perfil, vista=args.vista, longitud_episodio=args.longitud,
                      sin_estrategias_propias=args.sin_estrategias_propias, sin_herencia=args.sin_herencia, manual=args.manual,
                      quiet=True, mecanismos=args.mecanismos, traza=traza, plazo_logico=args.plazo_logico, contar=args.contar,
                      piezas_de_mundo=not getattr(args, "sin_piezas_de_mundo", False))
        trazas.append(traza)
        cortados.append(int(res["latidos_cortados"]))
    a, b = trazas
    distinto = next((i for i, (x, y) in enumerate(zip(a, b, strict=False)) if x != y), None)
    if distinto is None and len(a) != len(b):
        distinto = min(len(a), len(b))
    unidad = "pasos del entorno" if args.contar == "entorno" else "latidos"
    print(f"Determinismo ({args.verificar_determinismo} {unidad}, semilla {args.semilla}): {len(a)} y {len(b)} acciones; "
          f"latidos cortados {cortados[0]} y {cortados[1]}")
    if distinto is None:
        print("OK: las dos ejecuciones coinciden.")
        return 0
    x = a[distinto] if distinto < len(a) else None
    y = b[distinto] if distinto < len(b) else None
    print(f"DIFIEREN en la acción {distinto}: {x} frente a {y}")
    return 1


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pasos", type=int, default=10000,
                        help="Presupuesto total: pasos del entorno (o latidos con --contar latidos)")
    parser.add_argument("--contar", type=str, default="entorno", choices=list(CONTABILIDADES),
                        help="Qué cuenta el presupuesto: pasos del entorno (defecto) o latidos (contabilidad de los datos hasta v5)")
    parser.add_argument("--semilla", type=int, default=31, help="Semilla base inicial")
    parser.add_argument("--perfil", type=str, default="Equilibrado", choices=list(PERFILES.keys()), help="Perfil psicológico")
    parser.add_argument("--vista", type=str, default="oficial", choices=["oficial", "cuadrada"], help="Tipo de vista")
    parser.add_argument("--longitud", type=int, default=10000, help="Límite de pasos por episodio (oficial = 10000)")
    parser.add_argument("--sin-estrategias-propias", action="store_true", help="Evalúa el suelo (sin estrategias propias de Crafter)")
    parser.add_argument("--sin-piezas-de-mundo", action="store_true",
                        help="Quita solo los Componentes y estrategias de ida/mundos/crafter/; conserva los opcionales generales")
    parser.add_argument("--sin-herencia", action="store_true", help="Cada episodio empieza sin legado (sin herencia entre vidas)")
    parser.add_argument("--manual", type=str, default="estricto", choices=["estricto", "ampliado"],
                        help="Manual declarativo de Crafter (paso 2)")
    parser.add_argument("--salida", type=str, default=None, help="Ruta de archivo JSON donde guardar el resultado")
    parser.add_argument("--parcial", type=str, default=None,
                        help="Ruta de archivo JSONL donde volcar cada episodio al terminar (con flush)")
    parser.add_argument("--legado-salida", type=str, default=None, help="Ruta de archivo JSON donde guardar la lista de legados de cada vida")
    parser.add_argument("--quiet", action="store_true", help="Silencia el registro por episodio")
    parser.add_argument("--mecanismos", nargs="*", default=[],
                        help="Interruptores de Perfil.mecanismos que se encienden (bloques E y F)")
    parser.add_argument("--plazo-logico", type=float, default=None, metavar="OPS",
                        help="Guillotina lógica: OPS operaciones (llamadas a control_vital) por ms de plazo, en vez de reloj")
    parser.add_argument("--sin-constantes", action="store_true",
                        help="No calcula las constantes por sistema (O22); para medir su coste")
    parser.add_argument("--sin-diagnosticos", action="store_true",
                        help="No calcula los diagnósticos del aprovechamiento (fase 2, paso 0b, §6.4)")
    parser.add_argument("--verificar-determinismo", type=int, default=None, metavar="N",
                        help="Ejecuta dos veces los primeros N pasos con la misma configuración y falla si las decisiones difieren")
    parser.add_argument("--semilla-gastada", action="store_true",
                        help="Admite una semilla de validación ya gastada (41 y 42), que no vuelve a decidir: "
                             "ver docs/PUERTAS_CONDUCTA.md, apartado 5")
    args = parser.parse_args(argv)
    if args.semilla in GASTADAS and not args.semilla_gastada:
        parser.error(f"la semilla {args.semilla} es de validación y ya está gastada (no vuelve a decidir; "
                     "docs/PUERTAS_CONDUCTA.md, apartado 5). Para usarla sin que decida: --semilla-gastada")
    if args.verificar_determinismo is not None:
        return verificar_determinismo(args)

    res = evaluar(
        pasos_objetivo=args.pasos,
        semilla_base=args.semilla,
        perfil=args.perfil,
        vista=args.vista,
        longitud_episodio=args.longitud,
        sin_estrategias_propias=args.sin_estrategias_propias,
        sin_herencia=args.sin_herencia,
        manual=args.manual,
        quiet=args.quiet,
        mecanismos=args.mecanismos,
        plazo_logico=args.plazo_logico,
        legado_salida=args.legado_salida,
        contar=args.contar,
        piezas_de_mundo=not args.sin_piezas_de_mundo,
        parcial=args.parcial,
        constantes=not args.sin_constantes,
        diagnosticos=not args.sin_diagnosticos,
    )
    imprimir_informe(res)
    if args.salida:

        real = escribir_episodios(args.salida, res, indent=2)
        print(f"Guardado en {real}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
