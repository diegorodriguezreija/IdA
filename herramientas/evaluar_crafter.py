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

            def anotar(o: Any, onda: Any, ep: int = g + 1, estado: Dict[str, Any] = estado,
                       atribucion_ep: Dict[str, Any] = atribucion_ep, const_ep: Optional[Constantes] = const_ep) -> None:
                if const_ep is not None:
                    const_ep.latir(o, onda)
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
                          **({"constantes": ep["constantes"]} if "constantes" in ep else {})} for ep in episodios],
    }
    if constantes:
        res["constantes"] = resumir([ep["constantes"] for ep in episodios])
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
    )
    imprimir_informe(res)
    if args.salida:

        real = escribir_episodios(args.salida, res, indent=2)
        print(f"Guardado en {real}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
