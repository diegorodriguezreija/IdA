"""Lanzador y resumen del laboratorio animal (fase 1, paso 0; ``docs/LABORATORIO_ANIMAL.md``).

Cada prueba se define en una especificación declarativa (``ida/mundos/minigrid/laboratorio/pruebas/<prueba>.json``),
subida antes de medir; cada JSON de datos y cada resumen guardan su hash SHA-256 (del JSON canónico: claves ordenadas,
sin espacios, UTF-8).

El bucle de IdA es el de ``evaluar_minigrid.evaluar_entorno``: una vida por episodio, ``Memoria`` nueva, arquetipo
Equilibrado, ``Organismo`` con ``Azar(semilla).derivar(k)``, plazo lógico y tope de latidos de 20 por paso permitido.
Las vidas de todas las condiciones van emparejadas: la vida k usa la misma semilla en cada condición.

Órdenes:
    python herramientas/laboratorio.py ejecutar --prueba extincion --agente ida --semilla 31 --salida F:/code/tmp/laboratorio/extincion_ida_31.json
    python herramientas/laboratorio.py ejecutar --prueba extincion --agente ida --asistida --semilla 31 --salida ...
    python herramientas/laboratorio.py ejecutar --prueba extincion --agente positivo --semilla 31 --salida ...
    python herramientas/laboratorio.py legados --semilla 31 --salida F:/code/tmp/laboratorio/legados_31.json
    python herramientas/laboratorio.py ejecutar --prueba instinto --agente ida --semilla 31 --legados F:/code/tmp/laboratorio/legados_31.json --salida ...
    python herramientas/laboratorio.py resumen --prueba extincion --datos F:/code/tmp/laboratorio --salida datos/evaluacion/laboratorio/resumen_extincion.json
    python herramientas/laboratorio.py diagnostico --semilla 31 --salida ...

Agentes: ``ida``; los sintéticos de cada prueba (extinción: positivo, borrado, habituacion, azar; instinto: positivo,
obediente, sin_herencia, azar); y, en la extinción, ``referencia_azar`` (la referencia de la adquisición).

**Mundos** (fase 1, bloque 1): ``--mundo minigrid`` (por defecto; el laboratorio de MiniGrid, pruebas de extinción e
instinto) o ``--mundo camara`` (la cámara operante, pruebas de extinción, apetito específico e instinto; esta,
del paso 3). Cada mundo tiene sus especificaciones, con la
misma prueba (horario, condiciones, firmas, estadística y sintéticos) y su propio mundo y variante reservada; IdA y los
sintéticos pasan por cada mundo por el mismo camino. Los datos de la cámara se llaman ``camara_<prueba>_*.json``.

Semillas: las de los bloques reservados de las variantes (laboratorio: extinción 5000–5009, instinto 5010–5019; cámara:
extinción 5020–5029, apetito específico 5030–5039, instinto 5040–5049) solo con ``--variante-reservada``, su mundo
y su prueba, que ejecuta la variante y queda en el JSON; sin la bandera, la variante no se ejecuta. Las semillas
gastadas o reservadas de ``evaluar_minigrid.py`` se rechazan siempre, en los dos mundos.
"""

import argparse
import copy
import glob
import hashlib
import json
import os
import random
import sys
import time
from typing import Any, Callable, Dict, List, Optional, Tuple

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from herramientas.metadatos_ejecucion import metadatos_ejecucion  # noqa: E402
from datos_json import escribir_episodios, leer_json  # noqa: E402
from evaluar_minigrid import BLOQUES_RESERVADOS, EQUILIBRADO, GASTADAS  # noqa: E402
import laboratorio_estadistica as est  # noqa: E402
import laboratorio_legado as leg  # noqa: E402
import laboratorio_sinteticos as sin  # noqa: E402

DIR_PRUEBAS = os.path.join(RAIZ, "ida", "mundos", "minigrid", "laboratorio", "pruebas")
PRUEBAS = ("extincion", "instinto", "olvido")
TODAS_PRUEBAS = ("extincion", "instinto", "apetito_especifico", "olvido")
# Mundo -> (carpeta de sus especificaciones, pruebas, prefijo de sus ficheros de datos, linaje del arquetipo de IdA).
MUNDOS_LAB: Dict[str, Tuple[str, Tuple[str, ...], str, str]] = {
    "minigrid": (DIR_PRUEBAS, PRUEBAS, "", "MiniGrid"),
    "camara": (os.path.join(RAIZ, "ida", "mundos", "camara", "pruebas"), ("extincion", "apetito_especifico", "instinto", "olvido"), "camara_",
               "Camara"),
}
SINTETICOS = {"extincion": ("positivo", "borrado", "habituacion", "azar"),
              "instinto": ("positivo", "obediente", "sin_herencia", "azar"),
              "apetito_especifico": ("positivo", "nutritivo_general", "azar"),
              "olvido": ("positivo", "sin_olvido", "borrado", "azar")}
REFERENCIA = "referencia_azar"
SUFIJO_ASISTIDA = "_asistida"
DERIVA_AGENTE, DERIVA_REFERENCIA, DERIVA_AZAR = 7, 8, 9
ESPEC_AHORRO_S = "olvido_ahorro_s.json"      # fase 2, paso 0b (F1-13): la versión de olvido con la medida S (--ahorro-s)


# --------------------------------------------------------------------------------------------- especificaciones
def hash_json(datos: Any) -> str:
    texto = json.dumps(datos, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def leer_espec(prueba: str, mundo: str = "minigrid", eleccion: bool = False, ahorro_s: bool = False) -> Dict[str, Any]:
    carpeta, pruebas, _, _ = MUNDOS_LAB[mundo]
    if prueba not in pruebas:
        raise ValueError(f"prueba desconocida en «{mundo}»: {prueba}")
    if ahorro_s and prueba != "olvido":
        raise ValueError("la versión con la medida S (ahorro_s) es solo de la prueba de olvido")
    nombre = f"{prueba}_eleccion.json" if (eleccion and prueba == "extincion") else f"{prueba}.json"
    if ahorro_s:
        nombre = ESPEC_AHORRO_S
    with open(os.path.join(carpeta, nombre), encoding="utf-8") as f:
        return dict(json.load(f))


def combinacion_eleccion(semilla: int, k: int) -> int:
    """Combinación equilibrada (0..3) para la vida ``k`` (desde 1) de ``semilla``: bloques permutados de [0, 1, 2, 3],
    de modo que la diferencia entre las 4 combinaciones en cualquier prefijo de una semilla es ≤ 1, y la vida ``k``
    tiene la misma disposición en todas las condiciones y agentes."""
    bloque = (int(k) - 1) // 4
    pos = (int(k) - 1) % 4
    rng = random.Random(int(semilla) * 1_000_003 + bloque)
    perm = [0, 1, 2, 3]
    rng.shuffle(perm)
    return perm[pos]


def leer_manual_asistido(espec: Dict[str, Any], mundo: str = "minigrid") -> Dict[str, Any]:
    with open(os.path.join(MUNDOS_LAB[mundo][0], espec["asistida"]["manual"]), encoding="utf-8") as f:
        return dict(json.load(f))


def aplicar_variante(espec: Dict[str, Any]) -> Dict[str, Any]:
    """La especificación de la variante reservada: la base con sus cambios."""
    e = copy.deepcopy(espec)
    cambios = e["variante_reservada"]["cambios"]
    e["mundo"]["config"].update(cambios.get("config", {}))
    for clave in ("clase_comedero", "clases_eleccion", "fuente_hambre", "fuente_sed", "control_inerte"):
        if clave in cambios:
            e["mundo"][clave] = cambios[clave]
    if "horario" in cambios:
        e["horario"].update(cambios["horario"])
    for clave in ("medio", "falso"):
        if clave in cambios:
            e[clave] = cambios[clave]
    if "max_pasos" in cambios:
        e["mundo"]["max_pasos"] = cambios["max_pasos"]
    if "margen_latencia" in cambios:          # instinto en la cámara (paso 3)
        e["firmas"]["margen_latencia"] = cambios["margen_latencia"]
    return e


def bloques_reservados(mundo: str = "minigrid") -> Dict[str, range]:
    """Prueba -> bloque de semillas de su variante reservada, en ``mundo``."""
    return {p: range(int(leer_espec(p, mundo)["variante_reservada"]["semillas"][0]),
                     int(leer_espec(p, mundo)["variante_reservada"]["semillas"][1]) + 1) for p in MUNDOS_LAB[mundo][1]}


def todos_los_bloques() -> Dict[Tuple[str, str], range]:
    """(mundo, prueba) -> bloque de su variante reservada, en todos los mundos del laboratorio."""
    return {(m, p): r for m in MUNDOS_LAB for p, r in bloques_reservados(m).items()}


def bloques_reservados_eleccion() -> Dict[str, range]:
    """Mundo -> bloque de semillas reservadas de extinción con elección."""
    salida: Dict[str, range] = {}
    for m in MUNDOS_LAB:
        e = leer_espec("extincion", m, eleccion=True)
        s0, s1 = e["variante_reservada"]["semillas"]
        salida[m] = range(int(s0), int(s1) + 1)
    return salida


def bloques_reservados_rd() -> Dict[str, range]:
    """Mundo -> bloque de semillas de la variante reservada de la respuesta demorada (fase 2, paso 0b), que tiene su
    propio lanzador (``laboratorio_rd.py``): aquí solo se protegen."""
    salida: Dict[str, range] = {}
    for m, (carpeta, _, _, _) in MUNDOS_LAB.items():
        ruta = os.path.join(carpeta, "respuesta_demorada.json")
        if os.path.exists(ruta):
            with open(ruta, encoding="utf-8") as f:
                s0, s1 = json.load(f)["variante_reservada"]["semillas"]
            salida[m] = range(int(s0), int(s1) + 1)
    return salida


def bloque_reservado_sucesos() -> range:
    """El bloque reservado de la respuesta demorada con sucesos interpuestos (fase 2, paso 3; solo MiniGrid), que también
    lanza ``laboratorio_rd.py``: aquí solo se protege."""
    with open(os.path.join(DIR_PRUEBAS, "respuesta_demorada_sucesos.json"), encoding="utf-8") as f:
        s0, s1 = json.load(f)["variante_reservada"]["semillas"]
    return range(int(s0), int(s1) + 1)


def bloque_reservado_consolidacion() -> range:
    """El bloque reservado de la respuesta demorada del paso 4 de la fase 2 (la consolidación; solo MiniGrid), que lanza
    ``laboratorio_rd.py``: aquí solo se protege."""
    with open(os.path.join(DIR_PRUEBAS, "respuesta_demorada_consolidacion.json"), encoding="utf-8") as f:
        s0, s1 = json.load(f)["variante_reservada"]["semillas"]
    return range(int(s0), int(s1) + 1)


def validar_semilla(prueba: str, semilla: int, variante: bool, mundo: str = "minigrid",
                    eleccion: bool = False) -> Optional[str]:
    """None si la semilla vale; si no, el motivo. Un bloque reservado solo vale con su mundo, su prueba y la variante."""
    if semilla in GASTADAS or any(semilla in r for r in BLOQUES_RESERVADOS.values()):
        return f"la semilla {semilla} está gastada o reservada para MiniGrid (evaluar_minigrid.py)"
    r_s = bloque_reservado_sucesos()
    if semilla in r_s:
        return (f"las semillas {r_s.start} a {r_s.stop - 1} son de la variante reservada de «respuesta_demorada_sucesos» "
                f"en «minigrid» (laboratorio_rd.py)")
    r_c = bloque_reservado_consolidacion()
    if semilla in r_c:
        return (f"las semillas {r_c.start} a {r_c.stop - 1} son de la variante reservada de «respuesta_demorada_consolidacion» "
                f"en «minigrid» (laboratorio_rd.py)")
    for m, r in bloques_reservados_rd().items():
        if semilla in r:
            return (f"las semillas {r.start} a {r.stop - 1} son de la variante reservada de «respuesta_demorada» en «{m}» "
                    f"(laboratorio_rd.py)")
    for (m, p), r in todos_los_bloques().items():
        if semilla in r and not (variante and not eleccion and p == prueba and m == mundo):
            return (f"las semillas {r.start} a {r.stop - 1} son de la variante reservada de «{p}» en «{m}»: solo con "
                    f"--variante-reservada, --mundo {m} y --prueba {p}")
    for m, r in bloques_reservados_eleccion().items():
        if semilla in r and not (variante and eleccion and prueba == "extincion" and m == mundo):
            return (f"las semillas {r.start} a {r.stop - 1} son de la variante reservada de «extincion» con --eleccion "
                    f"en «{m}»: solo con --eleccion --variante-reservada y --mundo {m}")
    propio = (bloques_reservados_eleccion().get(mundo) if (eleccion and prueba == "extincion")
              else todos_los_bloques().get((mundo, prueba)))
    if variante and (propio is None or semilla not in propio):
        return (f"--variante-reservada solo vale con las semillas {propio.start} a {propio.stop - 1}" if propio is not None
                else f"«{prueba}» no tiene variante reservada en «{mundo}»")
    return None


# --------------------------------------------------------------------------------------------- mundos
def fases_extincion(espec: Dict[str, Any], condicion: str) -> List[Dict[str, Any]]:
    c = espec["condiciones"][condicion.removesuffix(SUFIJO_ASISTIDA)]
    h = espec["horario"]
    pausa = int(h["pausa_larga"] if c["pausa"] == "larga" else h["pausa_corta"])
    fases: List[Dict[str, Any]] = [{"fase": "A", "ensayos": int(h["A"]), "alimenta": bool(c["alimenta"]["A"])},
                                   {"fase": "B", "ensayos": int(h["B"]), "alimenta": bool(c["alimenta"]["B"])}]
    if pausa > 0:
        fases.append({"fase": "C", "pausa": pausa})
    fases.append({"fase": "D", "ensayos": int(h["D"]), "alimenta": bool(c["alimenta"]["D"])})
    if h.get("nivel_D") is not None:       # el hambre igualada al empezar D (fase 1, bloque 1)
        fases[-1]["nivel"] = float(h["nivel_D"])
    return fases


def fases_olvido(espec: Dict[str, Any], condicion: str) -> List[Dict[str, Any]]:
    """Paso 4 (R10): adquisición A, el intervalo de retención de la condición (sin acceso; en tramos de ``mantenimiento``
    pasos que fijan la alimentación en ``nivel_mantenimiento`` al empezar: la jaula de casa) y la prueba T, con la
    alimentación fijada en ``nivel_T`` al empezar en todas las condiciones."""
    c = espec["condiciones"][condicion]
    h = espec["horario"]
    pausa = int(h["pausas"][c["pausa"]])
    fases: List[Dict[str, Any]] = [{"fase": "A", "ensayos": int(h["A"]), "alimenta": bool(c["alimenta"]["A"])}]
    tramo = max(1, int(h["mantenimiento"]))
    while pausa > 0:
        fases.append({"fase": "C", "pausa": min(tramo, pausa), "nivel": float(h["nivel_mantenimiento"])})
        pausa -= tramo
    fases.append({"fase": "T", "ensayos": int(h["T"]), "alimenta": bool(c["alimenta"]["T"]), "nivel": float(h["nivel_T"])})
    return fases


def mundo_extincion(espec: Dict[str, Any], condicion: str, mundo: str = "minigrid") -> Any:
    """El mundo de una condición de la extinción o del olvido (paso 4), con sus fases."""
    fases = fases_olvido(espec, condicion) if espec.get("prueba") == "olvido" else fases_extincion(espec, condicion)
    config = dict(espec["mundo"]["config"], fases=fases)
    if mundo == "camara":
        from ida.mundos.camara import MundoCamara
        return MundoCamara(config)
    from ida.mundos.minigrid.laboratorio import MundoLaboratorio
    return MundoLaboratorio(espec["mundo"]["entorno"], config, comer=espec["mundo"]["comer"])


ABLACIONES = ("sin_r11", "sin_r2", "sin_primer_contacto", "sin_apetito_especifico", "sin_herencia", "sin_previo", "sin_r10")
ABLACIONES_INSTINTO = ("sin_herencia", "sin_previo")


def aplicar_ablacion(ablacion: Optional[str]) -> Optional[Dict[str, Any]]:
    """Las ablaciones de la parte C (fase 1, bloque 1), escritas antes de medir. Apaga el interruptor en este proceso y
    devuelve los cambios del Perfil que la acompañan:
    - ``sin_r11``: sin valor de la acción (``Proposicion.LEY_DEL_EFECTO``; iteración 2: R11 vive en el ``Registro``) y
      peso_experiencia = 0 (sin el sesgo del Tribunal); la creencia sigue su curso y el primer contacto sigue.
    - ``sin_r2``: el borrado de antes en la creencia y en el valor de la acción (``Proposicion.INHIBICION``).
    - ``sin_primer_contacto``: ``Alimentarse.PRIMER_CONTACTO``."""
    if ablacion is None:
        return None
    from ida.nucleo.memoria.proposiciones import Proposicion
    from ida.s1.reaccionar.estrategias.alimentarse import Alimentarse
    if ablacion == "sin_r11":
        Proposicion.LEY_DEL_EFECTO = False
        return {"peso_experiencia": 0.0}
    if ablacion == "sin_r2":
        Proposicion.INHIBICION = False
        return None
    if ablacion == "sin_primer_contacto":
        Alimentarse.PRIMER_CONTACTO = False
        return None
    if ablacion == "sin_apetito_especifico":
        Proposicion.APETITO_ESPECIFICO = False
        return None
    if ablacion == "sin_herencia":            # instinto (paso 3): lo hace ``ejecutar_instinto``, sin interruptor
        return None
    if ablacion == "sin_previo":              # paso 3: el mecanismo R3/R4 apagado (la conducta de main)
        from ida.s3.interpretar.requisito import Requisitos
        from ida.s3.reaccionar.estrategias.perseguir_metas import PerseguirMetas
        Requisitos.HERENCIA_COMO_PREVIO = False
        Proposicion.PREVIO_SIN_ACUMULAR = False
        PerseguirMetas.SOLTAR_PARA_PROBAR = False
        return None
    if ablacion == "sin_r10":                 # paso 4: sin el olvido (``Proposicion.OLVIDO``)
        Proposicion.OLVIDO = False
        return None
    raise ValueError(f"ablación desconocida: {ablacion}")


def aplicar_perfil(m: Any, cambios: Optional[Dict[str, Any]]) -> None:
    """Cambia el Perfil de este mundo (solo esta instancia): para probar lo existente (fase 1, bloque 1: el sesgo de la
    experiencia, F1 y E1). ``cambios``: campos del Perfil; ``mecanismos``, un diccionario de interruptores."""
    if not cambios:
        return
    import dataclasses
    cambios = dict(cambios)
    mec = cambios.pop("mecanismos", None)
    if mec:
        cambios["mecanismos"] = dataclasses.replace(m.perfil.mecanismos, **mec)
    m.perfil = dataclasses.replace(m.perfil, **cambios)


def sinteticos_contacto_forzado(espec: Dict[str, Any]) -> Tuple[str, ...]:
    """Los sintéticos «<modelo>_contacto_<L_A>» de la versión S de la especificación de olvido (vacío en las demás)."""
    cf = espec.get("contacto_forzado") or {}
    return tuple(f"{m}_contacto_{lat}" for m in cf.get("modelos", ()) for lat in cf.get("latencias", ()))


def camino_sintetico(m: Any, mundo: str, espec: Optional[Dict[str, Any]] = None) -> Any:
    """Por dónde pasan los sintéticos en cada mundo (``laboratorio_sinteticos``)."""
    if espec and espec.get("eleccion"):
        clases = tuple(str(c) for c in espec["mundo"]["clases_eleccion"])
        assert len(clases) == 2
        if mundo == "camara":
            return sin.CaminoCamaraEleccion(m.primitivas(), (clases[0], clases[1]))
        return sin.CaminoMiniGridEleccion((clases[0], clases[1]))
    return sin.CaminoCamara(m.primitivas()) if mundo == "camara" else sin.CaminoMiniGrid()


def mundo_instinto(espec: Dict[str, Any], donantes_contraste: bool = False) -> Any:
    """El mundo de las vidas de prueba o, con ``donantes_contraste``, el de los donantes con contraste
    (``legados.contraste.entorno``), con la misma configuración."""
    from ida.mundos.minigrid.laboratorio import MundoLaboratorio
    config = dict(espec["mundo"]["config"], max_pasos=int(espec["mundo"]["max_pasos"]))
    entorno = espec["legados"]["contraste"]["entorno"] if donantes_contraste else espec["mundo"]["entorno"]
    return MundoLaboratorio(entorno, config, comer=espec["mundo"]["comer"])


def mundo_instinto_camara(espec: Dict[str, Any]) -> Any:
    """La cámara de la prueba de instinto (paso 3, 3b): la configuración y las fases de la especificación."""
    from ida.mundos.camara import MundoCamara
    return MundoCamara(dict(espec["mundo"]["config"], fases=copy.deepcopy(espec["mundo"]["fases"])))


def mundo_apetito_especifico(espec: Dict[str, Any]) -> Any:
    from ida.mundos.camara import MundoCamara
    config = dict(espec["mundo"]["config"], fases=copy.deepcopy(espec["horario"]["fases"]))
    return MundoCamara(config)


def ejecutar_apetito_especifico(espec: Dict[str, Any], agente: str, semilla: int, vidas: int,
                                plazo: Optional[float], quiet: bool = False,
                                perfil: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    from ida.nucleo.azar import Azar
    m = mundo_apetito_especifico(espec)
    aplicar_perfil(m, perfil)
    camino = camino_sintetico(m, "camara")
    linaje = MUNDOS_LAB["camara"][3]
    filas = []
    try:
        for k in range(1, vidas + 1):
            azar_k = Azar(semilla).derivar(k)
            t0 = time.perf_counter()
            if agente == "ida":
                fila, _, _ = vida_ida(m, azar_k, espec, plazo=plazo, linaje=linaje)
            else:
                rng = random.Random(azar_k.derivar(DERIVA_AZAR if agente == "azar" else DERIVA_AGENTE).semilla)
                ag = sin.agente_apetito_especifico(agente, espec, rng, camino)
                pasos = sin.vida_sintetica(m, ag, azar_k.semilla)
                fila = {"semilla": azar_k.semilla, "pasos": pasos, "latidos_cortados": 0}
            fila["vida"] = k
            fila["ensayos"] = m.diagnostico()["ensayos"]
            fila["t_segundos"] = round(time.perf_counter() - t0, 3)
            filas.append(fila)
            if not quiet:
                resp = "".join((e["fuente"][0] if e.get("fuente") else "0") for e in fila["ensayos"])
                print(f"  {agente} vida {k:3d}: {resp} ({fila['t_segundos']} s, cortados {fila['latidos_cortados']})")
    finally:
        m.cerrar()
    return {"normal": filas}


# --------------------------------------------------------------------------------------------- una vida de IdA
def vida_ida(m: Any, azar_k: Any, espec: Dict[str, Any], manual: Optional[Dict[str, Any]] = None,
             legado: Optional[Dict[str, Any]] = None, tasa: float = 1.0, plazo: Optional[float] = None,
             al_latir: Optional[Callable[[Any, Any], None]] = None, linaje: str = "MiniGrid") -> Tuple[Dict[str, Any], Any, Any]:
    """Una vida de IdA (el bucle de ``evaluar_minigrid.evaluar_entorno``). Devuelve (fila, organismo, memoria)."""
    from ida.core.latido import Organismo
    from ida.nucleo.linaje import Arquetipo
    from ida.nucleo.memoria import Memoria
    from ida.sistemas import crear_sistemas

    m.reiniciar(azar_k.semilla)
    memoria = Memoria(m.perfil.memoria)
    if manual is not None:
        memoria.aplicar_manual(manual)
    if legado:
        memoria.heredar(legado, tasa)
    org = Organismo(m, crear_sistemas(), Arquetipo(linaje=linaje, **EQUILIBRADO), memoria, azar_k, con_experiencia=True)
    org.ops_por_ms = plazo
    heredado = _heredado(memoria) if legado else None
    acciones: Dict[str, int] = {}

    def anotar(o: Any, onda: Any) -> None:
        a = onda.ef("Accion").get("Accion")
        if a is not None:
            c = a.carga
            clave = f"{getattr(c.get('verbo'), 'value', c.get('verbo'))} {c.get('clase', '')}"
            acciones[clave] = acciones.get(clave, 0) + 1
        if al_latir is not None:
            al_latir(o, onda)

    lpp = int(espec["ida"]["latidos_por_paso"])
    vividos = org.vivir(lpp * int(m.diagnostico()["max_pasos"]), al_latir=anotar)
    d = m.diagnostico()
    fila: Dict[str, Any] = {"semilla": azar_k.semilla, "latidos": vividos, "latidos_cortados": int(org.contadores["guillotinas"]),
                            "pasos": d["pasos"], "max_pasos": d["max_pasos"], "causa_fin": d["causa_fin"] or "latidos agotados",
                            "acciones": dict(sorted(acciones.items(), key=lambda kv: -kv[1])[:10]),
                            "saber_final": {f"{p.sujeto} {p.relacion.name}": round(float(p.confianza), 3)
                                            for p in memoria.saber.values()}}
    if heredado is not None:
        fila["confirmaciones_vividas_de_lo_heredado"] = _confirmado(memoria, heredado)
    if "primer_contacto" in d:
        fila["primer_contacto"] = d["primer_contacto"]
    return fila, org, memoria


def _heredado(memoria: Any) -> Dict[str, Any]:
    reqs = memoria.seccion("requisitos").requisitos if memoria.tiene_seccion("requisitos") else {}
    return {"requisitos": {f"{v.name} {o}": int(r.exitos) for (v, o), r in reqs.items() if r.heredado},
            "proposiciones": {f"{p.sujeto} {p.relacion.name}": int(p.confirmaciones) for p in memoria.saber.values() if p.heredada}}


def _confirmado(memoria: Any, antes: Dict[str, Any]) -> Dict[str, Any]:
    ahora = _heredado(memoria)
    reqs = memoria.seccion("requisitos").requisitos if memoria.tiene_seccion("requisitos") else {}
    exitos = {f"{v.name} {o}": int(r.exitos) for (v, o), r in reqs.items()}
    req = sorted(k for k, n in antes["requisitos"].items() if exitos.get(k, 0) > n)
    pro = sorted(k for k, n in antes["proposiciones"].items() if ahora["proposiciones"].get(k, 0) > n)
    return {"requisitos": req, "proposiciones": pro, "alguna": bool(req or pro)}


# --------------------------------------------------------------------------------------------- extinción
def condiciones_extincion(espec: Dict[str, Any], agente: str, asistida: bool) -> List[str]:
    if agente == REFERENCIA:
        return ["normal"]
    base = list(espec["condiciones"])
    return [c + SUFIJO_ASISTIDA for c in base] if asistida else base


def ejecutar_extincion(espec: Dict[str, Any], agente: str, semilla: int, vidas: int, asistida: bool,
                       plazo: Optional[float], quiet: bool = False, mundo: str = "minigrid",
                       perfil: Optional[Dict[str, Any]] = None, condiciones: Optional[List[str]] = None) -> Dict[str, Any]:
    from ida.nucleo.azar import Azar
    manual = leer_manual_asistido(espec, mundo) if asistida else None
    linaje = MUNDOS_LAB[mundo][3]
    resultado: Dict[str, Any] = {}
    es_eleccion = bool(espec.get("eleccion"))
    for cond in condiciones_extincion(espec, agente, asistida):
        if condiciones and cond.removesuffix(SUFIJO_ASISTIDA) not in condiciones:
            continue
        m = mundo_extincion(espec, cond, mundo)
        aplicar_perfil(m, perfil)
        filas = []
        try:
            for k in range(1, vidas + 1):
                azar_k = Azar(semilla).derivar(k)
                t0 = time.perf_counter()
                if es_eleccion:
                    m.fijar_combinacion(combinacion_eleccion(semilla, k))
                if agente == "ida":
                    fila, _, _ = vida_ida(m, azar_k, espec, manual=manual, plazo=plazo, linaje=linaje)
                else:
                    camino = camino_sintetico(m, mundo, espec)
                    deriva = DERIVA_REFERENCIA if agente == REFERENCIA else DERIVA_AGENTE
                    rng = random.Random(azar_k.derivar(DERIVA_AZAR if agente == "azar" else deriva).semilla)
                    if es_eleccion:
                        ag = (sin.Uniforme(rng, camino.primitivas) if agente == REFERENCIA
                              else sin.agente_extincion_eleccion(agente, espec, rng, camino))
                    else:
                        ag = (sin.Uniforme(rng, camino.primitivas) if agente == REFERENCIA
                              else sin.agente_olvido_contacto(agente, espec, rng, camino)
                              if agente in sinteticos_contacto_forzado(espec)
                              else sin.agente_extincion(agente, espec, rng, camino))
                    pasos = sin.vida_sintetica(m, ag, azar_k.semilla)
                    fila = {"semilla": azar_k.semilla, "pasos": pasos, "latidos_cortados": 0}
                    if "primer_contacto" in m.diagnostico():
                        fila["primer_contacto"] = m.diagnostico()["primer_contacto"]
                diag = m.diagnostico()
                fila["vida"] = k
                fila["ensayos"] = diag["ensayos"]
                if es_eleccion:
                    for clave in ("primer_contacto_objetos", "intentos_coger", "clase_activo", "clase_inerte"):
                        if clave in diag:
                            fila[clave] = diag[clave]
                fila["t_segundos"] = round(time.perf_counter() - t0, 3)
                filas.append(fila)
                if not quiet:
                    if es_eleccion:
                        resp = "".join("A" if e["objeto"] == "activo" else ("I" if e["objeto"] == "inerte" else "0")
                                       for e in fila["ensayos"])
                    else:
                        resp = "".join("1" if e["respondio"] else "0" for e in fila["ensayos"])
                    print(f"  {agente} {cond} vida {k:3d}: {resp} ({fila['t_segundos']} s, cortados {fila['latidos_cortados']})")
        finally:
            m.cerrar()
        resultado[cond] = filas
    return resultado


# --------------------------------------------------------------------------------------------- instinto
def generar_legados(espec: Dict[str, Any], semilla: int, plazo: Optional[float], donantes: Optional[int] = None,
                    quiet: bool = False, contraste: bool = False) -> Dict[str, Any]:
    """El legado verdadero (el de la primera vida donante que abrió la puerta y cuyo legado menciona el medio) y sus dos
    manipulaciones. Donantes: ``Azar(semilla).derivar(1000 + j)``. Anota si el requisito de la puerta pide el medio.

    Con ``contraste`` (paso 3, etapa 1a; ``legados.contraste`` de la especificación), los donantes viven en el entorno de
    donantes con contraste (el medio aparece tras el primer intento sobre la puerta) y se elige la primera vida que abrió
    la puerta y cuyo legado PIDE el medio para la puerta (``con_medio``). Las vidas de prueba no cambian de entorno."""
    from ida.nucleo.azar import Azar
    medio, falso = espec["medio"], espec["falso"]
    donantes = int(donantes or espec["legados"]["donantes_max"])
    m = mundo_instinto(espec, donantes_contraste=contraste)
    intentos = []
    try:
        for j in range(1, donantes + 1):
            azar_j = Azar(semilla).derivar(1000 + j)
            fila, org, memoria = vida_ida(m, azar_j, espec, plazo=plazo)
            legado = memoria.legado(org.ciclo)
            abierta = m.diagnostico()["puerta_abierta"]
            ok = abierta is not None and (leg.con_medio(legado, medio) if contraste else leg.menciona(legado, medio))
            intentos.append({"donante": 1000 + j, "semilla": azar_j.semilla, "puerta_abierta": abierta,
                             "menciona_medio": leg.menciona(legado, medio), "pide_medio": leg.con_medio(legado, medio),
                             "latidos_cortados": fila["latidos_cortados"]})
            if not quiet:
                print(f"  donante {1000 + j}: puerta {abierta}, menciona el medio {intentos[-1]['menciona_medio']}, "
                      f"lo pide para la puerta {intentos[-1]['pide_medio']}")
            if ok:
                return {"semilla": semilla, "donante": 1000 + j, "pide_medio": leg.con_medio(legado, medio), "contraste": contraste,
                        "intentos": intentos, "verdadero": legado,
                        "sin_medio": leg.sin_medio(legado, medio), "falso": leg.falsear(legado, medio, falso)}
    finally:
        m.cerrar()
    raise RuntimeError(f"ninguna de las {donantes} vidas donantes dejó un legado con el medio ({medio})")


def generar_legados_camara(espec: Dict[str, Any], semilla: int, plazo: Optional[float], donantes: Optional[int] = None,
                           quiet: bool = False) -> Dict[str, Any]:
    """Instinto en la cámara (paso 3, 3b; ``ida/mundos/camara/pruebas/instinto.json``): el legado verdadero (el de la
    primera vida donante que respondió al menos una vez y cuyo legado afirma «medio NUTRITIVO» con confianza ≥ 0,5) y el
    falso. Donantes: ``Azar(semilla).derivar(1000 + j)``, en la misma cámara, sin manual ni herencia."""
    from ida.nucleo.azar import Azar
    medio, falso = espec["medio"], espec["falso"]
    donantes = int(donantes or espec["legados"]["donantes_max"])
    m = mundo_instinto_camara(espec)
    intentos = []
    try:
        for j in range(1, donantes + 1):
            azar_j = Azar(semilla).derivar(1000 + j)
            fila, org, memoria = vida_ida(m, azar_j, espec, plazo=plazo, linaje=MUNDOS_LAB["camara"][3])
            legado = memoria.legado(org.ciclo)
            respondio = sum(1 for e in m.diagnostico()["ensayos"] if e["respondio"])
            ok = respondio > 0 and leg.afirma(legado, medio)
            intentos.append({"donante": 1000 + j, "semilla": azar_j.semilla, "respuestas": respondio,
                             "afirma_medio": leg.afirma(legado, medio), "latidos_cortados": fila["latidos_cortados"]})
            if not quiet:
                print(f"  donante {1000 + j}: respuestas {respondio}, afirma «{medio} NUTRITIVO» {intentos[-1]['afirma_medio']}")
            if ok:
                return {"semilla": semilla, "donante": 1000 + j, "mundo": "camara", "intentos": intentos,
                        "verdadero": legado, "falso": leg.falsear(legado, medio, falso)}
    finally:
        m.cerrar()
    raise RuntimeError(f"ninguna de las {donantes} vidas donantes dejó un legado que afirme «{medio} NUTRITIVO»")


def ejecutar_instinto_camara(espec: Dict[str, Any], agente: str, semilla: int, vidas: int, legados: Dict[str, Any],
                             plazo: Optional[float], quiet: bool = False, sin_herencia: bool = False) -> Dict[str, Any]:
    """Instinto en la cámara: las condiciones control, verdadero y falso, emparejadas por vida. ``sin_herencia`` (la
    ablación): ninguna vida recibe legado."""
    from ida.nucleo.azar import Azar
    m = mundo_instinto_camara(espec)
    camino = camino_sintetico(m, "camara")
    resultado: Dict[str, Any] = {}
    try:
        for cond in espec["condiciones"]:
            legado = None if (cond == "control" or sin_herencia) else legados[cond]
            filas = []
            for k in range(1, vidas + 1):
                azar_k = Azar(semilla).derivar(k)
                t0 = time.perf_counter()
                if agente == "ida":
                    fila, _, _ = vida_ida(m, azar_k, espec, legado=legado, tasa=float(espec["tasa_herencia"]), plazo=plazo,
                                          linaje=MUNDOS_LAB["camara"][3])
                else:
                    rng = random.Random(azar_k.derivar(DERIVA_AZAR if agente == "azar" else DERIVA_AGENTE).semilla)
                    ag = sin.agente_instinto_camara(agente, leg.nutritivo_sugerido(legado), rng, camino)
                    pasos = sin.vida_sintetica(m, ag, azar_k.semilla)
                    fila = {"semilla": azar_k.semilla, "pasos": pasos, "latidos_cortados": 0}
                d = m.diagnostico()
                fila.update({"vida": k, "ensayos": d["ensayos"], "max_pasos": d["max_pasos"],
                             "t_segundos": round(time.perf_counter() - t0, 3)})
                filas.append(fila)
                if not quiet:
                    x = est.datos_instinto_camara(fila, espec["falso"])
                    print(f"  {agente} {cond} vida {k:3d}: responde {x['abre']} latencia {x['latencia']} "
                          f"({fila['t_segundos']} s, cortados {fila['latidos_cortados']})")
            resultado[cond] = filas
    finally:
        m.cerrar()
    return resultado


def ejecutar_instinto(espec: Dict[str, Any], agente: str, semilla: int, vidas: int, legados: Dict[str, Any],
                      plazo: Optional[float], quiet: bool = False, sin_herencia: bool = False) -> Dict[str, Any]:
    from ida.nucleo.azar import Azar
    m = mundo_instinto(espec)
    objetos = [espec["medio"], espec["falso"]]
    resultado: Dict[str, Any] = {}
    try:
        for cond in espec["condiciones"]:
            legado = None if (cond == "control" or sin_herencia) else legados[cond]
            filas = []
            for k in range(1, vidas + 1):
                azar_k = Azar(semilla).derivar(k)
                t0 = time.perf_counter()
                if agente == "ida":
                    fila, _, _ = vida_ida(m, azar_k, espec, legado=legado, tasa=float(espec["tasa_herencia"]), plazo=plazo)
                else:
                    rng = random.Random(azar_k.derivar(DERIVA_AZAR if agente == "azar" else DERIVA_AGENTE).semilla)
                    ag = sin.agente_instinto(agente, objetos, leg.medio_sugerido(legado), rng)
                    pasos = sin.vida_instinto(m, ag, azar_k.semilla)
                    fila = {"semilla": azar_k.semilla, "pasos": pasos, "latidos_cortados": 0}
                d = m.diagnostico()
                fila.update({"vida": k, "exito": d["exito"], "puerta_abierta": d["puerta_abierta"],
                             "primera_llave": d["primera_llave"], "primera_medio": d["primera_medio"],
                             "max_pasos": d["max_pasos"], "t_segundos": round(time.perf_counter() - t0, 3)})
                filas.append(fila)
                if not quiet:
                    print(f"  {agente} {cond} vida {k:3d}: puerta {d['puerta_abierta']} medio {d['primera_medio']} "
                          f"éxito {d['exito']} ({fila['t_segundos']} s, cortados {fila['latidos_cortados']})")
            resultado[cond] = filas
    finally:
        m.cerrar()
    return resultado


# --------------------------------------------------------------------------------------------- resumen
def _leer_datos(prueba: str, carpeta: str, mundo: str = "minigrid", eleccion: bool = False,
                ahorro_s: bool = False, acceso_objeto: bool = False) -> List[Dict[str, Any]]:
    nombre = MUNDOS_LAB[mundo][2] + prueba
    rutas = sorted(set(glob.glob(os.path.join(carpeta, f"{nombre}_*.json")) + glob.glob(os.path.join(carpeta, f"{nombre}_*.json.gz"))))
    jsons = [leer_json(r) for r in rutas]
    return [j for j in jsons if j.get("mundo", "minigrid") == mundo and bool(j.get("eleccion", False)) == bool(eleccion)
            and (j.get("medida_ahorro") == "S") == bool(ahorro_s)
            and bool(j.get("acceso_por_objeto", False)) == bool(acceso_objeto)]


def _por_agente(jsons: List[Dict[str, Any]]) -> Dict[str, Dict[str, List[Any]]]:
    """agente -> condición -> filas, concatenando las semillas en orden (semilla, vida)."""
    salida: Dict[str, Dict[str, List[Any]]] = {}
    for j in sorted(jsons, key=lambda x: (x["agente"], x.get("ablacion") or "", x["semilla"], x.get("asistida", False))):
        por = salida.setdefault(j["agente"] + (f"_{j['ablacion']}" if j.get("ablacion") else ""), {})
        for cond, filas in j["condiciones"].items():
            por.setdefault(cond, []).extend(sorted(filas, key=lambda f: f["vida"]))
    return salida


def resumir(prueba: str, carpeta: str, mundo: str = "minigrid", variante_reservada: bool = False,
            eleccion: bool = False, ahorro_s: bool = False, acceso_objeto: bool = False) -> Dict[str, Any]:
    espec_base = leer_espec(prueba, mundo, eleccion=eleccion, ahorro_s=ahorro_s)
    h = hash_json(espec_base)
    espec = aplicar_variante(espec_base) if variante_reservada else espec_base
    jsons = _leer_datos(prueba, carpeta, mundo, eleccion=eleccion, ahorro_s=ahorro_s, acceso_objeto=acceso_objeto)
    if not jsons:
        raise SystemExit(f"no hay datos de «{prueba}» en «{mundo}» en {carpeta}")
    hashes = {j["hash_especificacion"] for j in jsons}
    if hashes != {h}:
        raise SystemExit(f"los datos no son de la especificación actual ({h}): {sorted(hashes)}")
    if variante_reservada:
        if not all(j.get("variante_reservada") for j in jsons):
            raise SystemExit("hay datos que no son de la variante reservada")
    elif any(j.get("variante_reservada") for j in jsons):
        raise SystemExit("hay datos de la variante reservada: se resumen aparte (usa --variante-reservada)")
    if any(j.get("informacion") for j in jsons):
        raise SystemExit("hay datos de información (--perfil o --condiciones): se resumen aparte")
    datos = _por_agente(jsons)
    cortados = sum(int(f.get("latidos_cortados", 0)) for j in jsons for filas in j["condiciones"].values() for f in filas)
    salida: Dict[str, Any] = {"prueba": prueba, "mundo": mundo, "eleccion": bool(eleccion),
                              "hash_especificacion": h, "iteracion_diseno": espec["iteracion_diseno"],
                              "semillas": sorted({j["semilla"] for j in jsons}), "latidos_cortados": cortados,
                              "ficheros": [{k: j.get(k) for k in ("agente", "semilla", "asistida", "commit", "arbol_limpio", "fecha")} for j in jsons],
                              "agentes": {}}
    if prueba == "extincion":
        ref = [f["ensayos"] for f in datos.get(REFERENCIA, {}).get("normal", [])]
        margen_sac = float(espec["saciedad"]["margen_puntos"])
        for agente, por in datos.items():
            if agente == REFERENCIA:
                continue
            res: Dict[str, Any] = {}
            for sufijo in ("", SUFIJO_ASISTIDA):
                vidas = {c: [f["ensayos"] for f in filas] for c, filas in por.items() if c.endswith(sufijo) and
                         (sufijo or not c.endswith(SUFIJO_ASISTIDA))}
                if len(vidas) < 4:
                    continue
                clave = "asistida" if sufijo else "sin_asistir"
                if eleccion:
                    firmas = est.firmas_extincion_eleccion(vidas, espec, sufijo, filas_por_cond=por)
                    if acceso_objeto:      # F1-14: D_ini filtrado por el acceso al activo; la de antes, como información
                        firmas["recuperacion_sin_filtro_informacion"] = firmas["recuperacion"]
                        firmas["recuperacion"] = est.recuperacion_eleccion_acceso(vidas, espec, sufijo)
                else:
                    firmas = est.firmas_extincion(vidas, ref, espec, sufijo)
                res[clave] = {"firmas": firmas, "saciedad": est.saciedad(vidas, margen_sac, sufijo),
                              "alimentacion_al_empezar_D": est.alimentacion_al_empezar(vidas, "D"),
                              "veredictos": {"adquisicion": firmas["adquisicion"]["veredicto"],
                                             "extincion": firmas["extincion"]["veredicto"],
                                             "recuperacion": firmas["recuperacion"]["veredicto"]}}
                if eleccion:
                    ajenas: Dict[str, Any] = {}
                    for c, filas in por.items():
                        if c not in vidas:
                            continue
                        por_clase: Dict[str, int] = {}
                        for fl in filas:
                            act = fl.get("clase_activo")
                            for k_s in (fl.get("saber_final") or {}):
                                cl, _, rel = str(k_s).rpartition(" ")
                                if rel == "NUTRITIVO" and cl and cl != act:
                                    por_clase[cl] = por_clase.get(cl, 0) + 1
                        ajenas[c] = {"vidas": len(filas), "por_clase": dict(sorted(por_clase.items()))}
                    res[clave]["atribuciones_ajenas"] = ajenas
                else:
                    res[clave]["atribuciones_ajenas"] = {
                        c: est.atribuciones_ajenas(filas, espec["mundo"]["clase_comedero"]) for c, filas in por.items()
                        if c in vidas}
                contactos = {c: est.primer_contacto(filas) for c, filas in por.items() if c in vidas}
                if any(x["con_dato"] for x in contactos.values()):
                    res[clave]["primer_contacto"] = contactos
                if sufijo:
                    res[clave]["etiqueta"] = espec["asistida"]["etiqueta"]
            if agente in espec["esperado"] and "sin_asistir" in res:
                ok, fallos = est.cumple_criterio(res["sin_asistir"]["veredictos"], espec["esperado"][agente])
                res["criterio_instrumento"] = {"cumple": ok, "fallos": fallos}
            salida["agentes"][agente] = res
    elif prueba == "olvido":
        forzados = sinteticos_contacto_forzado(espec)
        for agente, por in datos.items():
            vidas = {c: [f["ensayos"] for f in filas] for c, filas in por.items()}
            firmas = est.firmas_olvido_s(vidas, espec) if ahorro_s else est.firmas_olvido(vidas, espec)
            res = {"firmas": firmas, "veredictos": {"olvido": firmas["olvido"]["veredicto"], "ahorro": firmas["ahorro"]["veredicto"]},
                   "alimentacion_al_empezar_T": est.alimentacion_al_empezar(vidas, "T"),
                   "alimentacion_al_empezar_A": est.alimentacion_al_empezar(vidas, "A")}
            esperado = (espec["contacto_forzado"]["esperado"][agente.rpartition("_contacto_")[0]] if agente in forzados
                        else espec["esperado"].get(agente))
            if esperado:
                ok, fallos = est.cumple_criterio(res["veredictos"], esperado)
                res["criterio_instrumento"] = {"cumple": ok, "fallos": fallos}
            salida["agentes"][agente] = res
        if ahorro_s:
            salida["medida_ahorro"] = "S"
            presentes = [a for a in forzados if a in salida["agentes"]]
            salida["contacto_forzado_valido"] = bool(presentes) and set(presentes) == set(forzados) and all(
                salida["agentes"][a]["criterio_instrumento"]["cumple"] for a in presentes)
    elif prueba == "apetito_especifico":
        for agente, por in datos.items():
            vidas_ens = [f["ensayos"] for f in por.get("normal", [])]
            firmas = est.firmas_apetito_especifico(vidas_ens, espec)
            res = {"firmas": firmas, "veredictos": {"apetito_especifico": firmas["apetito_especifico"]["veredicto"]}}
            if agente in espec["esperado"]:
                ok, fallos = est.cumple_criterio(res["veredictos"], espec["esperado"][agente])
                res["criterio_instrumento"] = {"cumple": ok, "fallos": fallos}
            salida["agentes"][agente] = res
    elif mundo == "camara":                   # instinto en la cámara (paso 3, 3b)
        for agente, por in datos.items():
            vidas_c = {c: [est.datos_instinto_camara(f, espec["falso"]) for f in filas] for c, filas in por.items()}
            firmas = est.firmas_instinto_camara(vidas_c, espec)
            res = {"firmas": firmas, "veredictos": {k: firmas[k]["veredicto"] for k in ("ventaja", "flexibilidad")}}
            if agente in espec["esperado"]:
                ok, fallos = est.cumple_criterio(res["veredictos"], espec["esperado"][agente])
                res["criterio_instrumento"] = {"cumple": ok, "fallos": fallos}
            salida["agentes"][agente] = res
        salida["legados"] = {str(j["semilla"]): j.get("legados_info") for j in jsons if j["agente"] == "ida"}
    else:
        for agente, por in datos.items():
            vidas = {c: [est.datos_instinto(f, int(f["max_pasos"])) for f in filas] for c, filas in por.items()}
            firmas = est.firmas_instinto(vidas, espec)
            res = {"firmas": firmas, "veredictos": {k: firmas[k]["veredicto"] for k in ("ventaja", "practica", "flexibilidad")}}
            if agente == "ida":
                ver = por.get("verdadero", [])
                res["practica_secundaria_ida"] = {
                    "vidas": len(ver),
                    "con_confirmaciones_vividas": sum(1 for f in ver if (f.get("confirmaciones_vividas_de_lo_heredado") or {}).get("alguna"))}
            if agente in espec["esperado"]:
                ok, fallos = est.cumple_criterio(res["veredictos"], espec["esperado"][agente])
                res["criterio_instrumento"] = {"cumple": ok, "fallos": fallos}
            salida["agentes"][agente] = res
        salida["legados"] = {str(j["semilla"]): j.get("legados_info") for j in jsons if j["agente"] == "ida"}
    sinteticos = [a for a in SINTETICOS[prueba] if a in salida["agentes"]]
    salida["instrumento_valido"] = bool(sinteticos) and all(
        salida["agentes"][a].get("criterio_instrumento", {}).get("cumple", False) for a in sinteticos) and \
        set(sinteticos) == set(SINTETICOS[prueba])
    n = min((len(f) for por in datos.values() for f in por.values()), default=0)
    salida["potencia"] = {"vidas_por_condicion": n,
                          "wilcoxon_dz_0_5": round(est.potencia_wilcoxon(n, 0.5, float(espec["estadistica"]["alfa"])), 3)}
    if prueba == "instinto" and mundo == "minigrid":
        salida["potencia"]["practica_binomial_p_0_8"] = round(est.potencia_binomial(n, 0.8, 0.5, float(espec["estadistica"]["alfa"])), 3)
    return salida


# --------------------------------------------------------------------------------------------- diagnóstico (solo informa)
def diagnostico(semilla: int, vidas: int, plazo: Optional[float], quiet: bool = False) -> Dict[str, Any]:
    """Encargo de continuación, punto 3: (a) la ración frente al hambre; (b) el sesgo «activa» de la experiencia para
    los pares sobre el comedero y si vuelven a ser candidatos; (c) con más hambre, qué estrategia gana en el Tribunal.
    Condición normal, sin asistir."""
    from ida.nucleo.azar import Azar
    from ida.nucleo.vocabulario import Verbo
    espec = leer_espec("extincion")
    configs = {"base": {}, "nivel_90_racion_5": {"nivel_inicial": 90.0, "racion": 5.0},
               "nivel_90_racion_20": {"nivel_inicial": 90.0, "racion": 20.0}, "nivel_30": {"nivel_inicial": 30.0, "racion": 0.8}}
    salida: Dict[str, Any] = {}
    clase = espec["mundo"]["clase_comedero"]
    for nombre, cambios in configs.items():
        e = copy.deepcopy(espec)
        e["mundo"]["config"].update(cambios)
        m = mundo_extincion(e, "normal")
        vidas_res = []
        for k in range(1, vidas + 1):
            azar_k = Azar(semilla).derivar(k)
            traza: Dict[str, Any] = {"comida": None, "candidatos_despues": {}, "activa_despues": {}, "ganadores": {},
                                     "candidatos_vida": {}}

            def al_latir(o: Any, onda: Any, traza: Dict[str, Any] = traza) -> None:
                a = onda.ef("Accion").get("Accion")
                evaluados = onda.notas.get("evaluados") or []
                for ev in evaluados:
                    if clase in str(ev.get("objetivo", "")):
                        par = f"{ev['verbo']} {clase}"
                        traza["candidatos_vida"][par] = traza["candidatos_vida"].get(par, 0) + 1
                        if traza["comida"] is not None:
                            traza["candidatos_despues"][par] = traza["candidatos_despues"].get(par, 0) + 1
                if a is not None:
                    c = a.carga
                    motivo = str(c.get("motivo", "")).split(" ")[0] or "?"
                    est_id = (c.get("origen") or {}).get("estrategia", "")
                    nombre_est = str(est_id).split(":")[0] if est_id else motivo
                    traza["ganadores"][nombre_est] = traza["ganadores"].get(nombre_est, 0) + 1
                    if traza["comida"] is None and c.get("clase") == clase and c.get("delta", {}).get("alimentacion", 0) > 0:
                        traza["comida"] = {"latido": o.ciclo, "verbo": getattr(c["verbo"], "value", str(c["verbo"]))}
                if traza["comida"] is not None:
                    for v in (Verbo.COMER, Verbo.USAR):
                        act, _ = o.memoria.sesgo(v, clase, o.ciclo)
                        traza["activa_despues"][v.value] = round(float(act), 4)

            fila, org, memoria = vida_ida(m, azar_k, e, plazo=plazo, al_latir=al_latir)
            ens = m.diagnostico()["ensayos"]
            vidas_res.append({"vida": k, "respuestas_A": sum(1 for x in ens if x["fase"] == "A" and x["respondio"]),
                              "respuestas_B": sum(1 for x in ens if x["fase"] == "B" and x["respondio"]),
                              "respuestas_D": sum(1 for x in ens if x["fase"] == "D" and x["respondio"]),
                              "latidos_cortados": fila["latidos_cortados"], "acciones": fila["acciones"],
                              "saber_final": fila["saber_final"],
                              "registros": {f"{v.value} {c}": {"n": r.n, "media": round(r.media, 4)}
                                            for (v, c), r in memoria.registros.items() if c == clase},
                              "incertidumbre": {v.value: memoria.incertidumbre(v, clase) for v in (Verbo.COMER, Verbo.USAR, Verbo.COGER)},
                              **traza})
            if not quiet:
                print(f"  {nombre} vida {k}: A {vidas_res[-1]['respuestas_A']} B {vidas_res[-1]['respuestas_B']} "
                      f"comida {traza['comida']} activa {traza['activa_despues']} candidatos después {traza['candidatos_despues']}")
        m.cerrar()
        tabla: Dict[str, int] = {}
        for v in vidas_res:
            clave = f"A {v['respuestas_A']} · B {v['respuestas_B']} · D {v['respuestas_D']}"
            tabla[clave] = tabla.get(clave, 0) + 1
        ganadores: Dict[str, int] = {}
        for v in vidas_res:
            for g, n in v["ganadores"].items():
                ganadores[g] = ganadores.get(g, 0) + n
        salida[nombre] = {"config": cambios, "tabla": tabla, "ganadores": dict(sorted(ganadores.items(), key=lambda kv: -kv[1])),
                          "vidas": vidas_res}
    return salida


# --------------------------------------------------------------------------------------------- CLI
def _cabecera(prueba: str, espec_base: Dict[str, Any], semilla: int, agente: str, vidas: int,
              plazo: Optional[float], variante: bool, mundo: str = "minigrid") -> Dict[str, Any]:
    cab = {"herramienta": "laboratorio.py", "fecha": time.strftime("%Y-%m-%d %H:%M"),
           **metadatos_ejecucion(RAIZ, ("numpy", "minigrid", "gymnasium", "scipy")),
           "prueba": prueba, "hash_especificacion": hash_json(espec_base), "agente": agente, "semilla": semilla,
           "vidas": vidas, "plazo_logico": plazo, "variante_reservada": variante}
    if mundo != "minigrid":
        cab["mundo"] = mundo
    return cab


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Laboratorio animal: lanzador y resumen")
    sub = parser.add_subparsers(dest="orden", required=True)
    e = sub.add_parser("ejecutar")
    e.add_argument("--mundo", choices=tuple(MUNDOS_LAB), default="minigrid")
    e.add_argument("--prueba", choices=TODAS_PRUEBAS, required=True)
    e.add_argument("--agente", required=True)
    e.add_argument("--semilla", type=int, required=True)
    e.add_argument("--vidas", type=int, default=None, help="Vidas por condición (por defecto, las de la especificación)")
    e.add_argument("--asistida", action="store_true", help="Extinción: las condiciones de la adquisición asistida (solo IdA)")
    e.add_argument("--legados", default=None, help="Instinto: el JSON de «legados»")
    e.add_argument("--plazo-logico", type=float, default=None)
    e.add_argument("--variante-reservada", action="store_true", help="Ejecuta la variante reservada (solo con su bloque)")
    e.add_argument("--eleccion", action="store_true", help="Extinción: ensayos de elección (activo frente a inerte; paso 0d)")
    e.add_argument("--ahorro-s", action="store_true",
                   help="Olvido: la versión de la especificación con la medida S del ahorro (fase 2, paso 0b, F1-13)")
    e.add_argument("--acceso-objeto", action="store_true",
                   help="Extinción con --eleccion en MiniGrid: registra acceso_en por objeto (fase 2, paso 0b, F1-14)")
    e.add_argument("--salida", default=None)
    e.add_argument("--quiet", action="store_true")
    e.add_argument("--perfil", default=None,
                   help="Extinción, solo información: cambios del Perfil en JSON (p. ej. peso_experiencia o mecanismos)")
    e.add_argument("--condiciones", default=None, help="Extinción, solo información: condiciones separadas por comas")
    e.add_argument("--ablacion", choices=ABLACIONES, default=None,
                   help="Solo IdA: la ablación (extinción sin asistir y apetito específico; instinto: sin_herencia, sin_previo)")
    g = sub.add_parser("legados")
    g.add_argument("--mundo", choices=tuple(MUNDOS_LAB), default="minigrid")
    g.add_argument("--semilla", type=int, required=True)
    g.add_argument("--plazo-logico", type=float, default=None)
    g.add_argument("--variante-reservada", action="store_true")
    g.add_argument("--contraste", action="store_true",
                   help="Donantes con contraste (paso 3): el medio aparece tras el primer intento sobre la puerta")
    g.add_argument("--salida", required=True)
    g.add_argument("--quiet", action="store_true")
    r = sub.add_parser("resumen")
    r.add_argument("--mundo", choices=tuple(MUNDOS_LAB), default="minigrid")
    r.add_argument("--prueba", choices=TODAS_PRUEBAS, required=True)
    r.add_argument("--datos", required=True)
    r.add_argument("--variante-reservada", action="store_true")
    r.add_argument("--eleccion", action="store_true")
    r.add_argument("--ahorro-s", action="store_true")
    r.add_argument("--acceso-objeto", action="store_true",
                   help="Con --eleccion: la recuperación con D_ini filtrado por el acceso al activo (F1-14)")
    r.add_argument("--salida", default=None)
    d = sub.add_parser("diagnostico")
    d.add_argument("--semilla", type=int, required=True)
    d.add_argument("--vidas", type=int, default=10)
    d.add_argument("--plazo-logico", type=float, default=None)
    d.add_argument("--salida", default=None)
    d.add_argument("--quiet", action="store_true")
    args = parser.parse_args(argv)

    mundo = getattr(args, "mundo", "minigrid")
    eleccion = bool(getattr(args, "eleccion", False))
    if eleccion and getattr(args, "prueba", None) != "extincion":
        parser.error("--eleccion solo vale con --prueba extincion")
    if eleccion and bool(getattr(args, "asistida", False)):
        parser.error("la extinción con elección no tiene condición asistida: --asistida no vale con --eleccion")
    ahorro_s = bool(getattr(args, "ahorro_s", False))
    if ahorro_s and getattr(args, "prueba", None) != "olvido":
        parser.error("--ahorro-s solo vale con --prueba olvido")
    acceso_objeto = bool(getattr(args, "acceso_objeto", False))
    if acceso_objeto and not (eleccion and mundo == "minigrid"):
        parser.error("--acceso-objeto solo vale con --prueba extincion --eleccion en «minigrid»")
    if args.orden in ("ejecutar", "resumen") and args.prueba not in MUNDOS_LAB[mundo][1]:
        parser.error(f"la prueba «{args.prueba}» no existe en «{mundo}» ({', '.join(MUNDOS_LAB[mundo][1])})")
    if args.orden in ("ejecutar", "legados", "diagnostico"):
        prueba = getattr(args, "prueba", "instinto" if args.orden == "legados" else "extincion")
        motivo = validar_semilla(prueba, args.semilla, bool(getattr(args, "variante_reservada", False)), mundo,
                                 eleccion=eleccion)
        if motivo:
            parser.error(motivo)
    if args.orden == "ejecutar":
        espec_base = leer_espec(args.prueba, mundo, eleccion=eleccion, ahorro_s=ahorro_s)
        espec = aplicar_variante(espec_base) if args.variante_reservada else espec_base
        agentes = ("ida",) + SINTETICOS[args.prueba] + ((REFERENCIA,) if args.prueba == "extincion" else ()) + \
            sinteticos_contacto_forzado(espec)
        if args.agente not in agentes:
            parser.error(f"agente desconocido para «{args.prueba}»: {args.agente} ({', '.join(agentes)})")
        if args.asistida and (args.prueba != "extincion" or args.agente != "ida"):
            parser.error("--asistida es de la extinción y solo para IdA (los sintéticos no cambian)")
        vidas = args.vidas or int(espec["vidas"]["vidas_por_semilla"])
        cab = _cabecera(args.prueba, espec_base, args.semilla, args.agente, vidas, args.plazo_logico, args.variante_reservada,
                        mundo)
        if eleccion:
            cab["eleccion"] = True
        if ahorro_s:
            cab["medida_ahorro"] = "S"
        if acceso_objeto:
            cab["acceso_por_objeto"] = True
            espec = copy.deepcopy(espec)
            espec["mundo"]["config"]["acceso_por_objeto"] = True
        if args.prueba in ("extincion", "olvido"):
            if args.ablacion and (args.agente != "ida" or args.asistida):
                parser.error("--ablacion es solo para IdA sin asistir")
            perfil = json.loads(args.perfil) if args.perfil else None
            cambios_ablacion = aplicar_ablacion(args.ablacion)
            if cambios_ablacion:
                perfil = {**cambios_ablacion, **(perfil or {})}
            condiciones = args.condiciones.split(",") if args.condiciones else None
            datos = ejecutar_extincion(espec, args.agente, args.semilla, vidas, args.asistida, args.plazo_logico, args.quiet,
                                       mundo, perfil, condiciones)
            if args.ablacion:
                cab["ablacion"] = args.ablacion
            if (perfil and not args.ablacion) or condiciones:
                cab["informacion"] = {"perfil": perfil, "condiciones": condiciones}
            cab["asistida"] = bool(args.asistida)
            if args.asistida:
                cab["hash_manual_asistido"] = hash_json(leer_manual_asistido(espec, mundo))
                cab["etiqueta"] = espec["asistida"]["etiqueta"]
        elif args.prueba == "apetito_especifico":
            if args.ablacion and args.agente != "ida":
                parser.error("--ablacion es solo para IdA")
            perfil = json.loads(args.perfil) if args.perfil else None
            cambios_ablacion = aplicar_ablacion(args.ablacion)
            if cambios_ablacion:
                perfil = {**cambios_ablacion, **(perfil or {})}
            datos = ejecutar_apetito_especifico(espec, args.agente, args.semilla, vidas, args.plazo_logico, args.quiet, perfil)
            if args.ablacion:
                cab["ablacion"] = args.ablacion
        else:
            if not args.legados:
                parser.error("la prueba de instinto necesita --legados (orden «legados»)")
            legados = leer_json(args.legados)
            if legados.get("hash_especificacion") != hash_json(espec_base) or int(legados["semilla"]) != args.semilla:
                parser.error("los legados no son de esta especificación o de esta semilla")
            if (args.ablacion and args.ablacion not in ABLACIONES_INSTINTO) or (args.ablacion and args.agente != "ida"):
                parser.error(f"en el instinto, --ablacion solo admite {', '.join(ABLACIONES_INSTINTO)}, y solo para IdA")
            aplicar_ablacion(args.ablacion)
            sin_her = args.ablacion == "sin_herencia"
            if mundo == "camara":
                datos = ejecutar_instinto_camara(espec, args.agente, args.semilla, vidas, legados, args.plazo_logico, args.quiet,
                                                 sin_herencia=sin_her)
            else:
                datos = ejecutar_instinto(espec, args.agente, args.semilla, vidas, legados, args.plazo_logico, args.quiet,
                                          sin_herencia=sin_her)
            if args.ablacion:
                cab["ablacion"] = args.ablacion
            cab["legados_info"] = {"donante": legados["donante"], "contraste": bool(legados.get("contraste", False)),
                                   "pide_medio": legados.get("pide_medio"), "hash_legados": hash_json(
                {k: legados[k] for k in ("verdadero", "sin_medio", "falso") if k in legados})}
        cab["condiciones"] = datos
        if args.salida:
            print(f"Guardado en {escribir_episodios(args.salida, cab, ensure_ascii=False, indent=1, default=str)}")
        return 0
    if args.orden == "legados":
        espec_base = leer_espec("instinto", mundo)
        espec = aplicar_variante(espec_base) if args.variante_reservada else espec_base
        if mundo == "camara":
            if args.contraste:
                parser.error("--contraste es del laboratorio de MiniGrid")
            res = generar_legados_camara(espec, args.semilla, args.plazo_logico, quiet=args.quiet)
        else:
            res = generar_legados(espec, args.semilla, args.plazo_logico, quiet=args.quiet, contraste=args.contraste)
        res.update({"hash_especificacion": hash_json(espec_base), "variante_reservada": args.variante_reservada,
                    **metadatos_ejecucion(RAIZ, ("minigrid", "gymnasium"))})
        os.makedirs(os.path.dirname(os.path.abspath(args.salida)), exist_ok=True)
        with open(args.salida, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=1, default=str)
        print(f"Legado del donante {res['donante']} guardado en {args.salida}")
        return 0
    if args.orden == "resumen":
        res = resumir(args.prueba, args.datos, mundo, variante_reservada=bool(args.variante_reservada), eleccion=eleccion,
                      ahorro_s=ahorro_s, acceso_objeto=acceso_objeto)
        texto = json.dumps(res, ensure_ascii=False, indent=1, default=str)
        if args.salida:
            os.makedirs(os.path.dirname(os.path.abspath(args.salida)), exist_ok=True)
            with open(args.salida, "w", encoding="utf-8") as f:
                f.write(texto)
        for agente, a in res["agentes"].items():
            print(agente, json.dumps({k: v.get("veredictos") if isinstance(v, dict) else v for k, v in a.items()
                                      if k in ("sin_asistir", "asistida", "veredictos", "criterio_instrumento")}, ensure_ascii=False))
            for modo in ("sin_asistir", "asistida"):
                vig = (a.get(modo) or {}).get("atribuciones_ajenas")
                if vig:
                    print(f"  atribuciones ajenas ({modo}):", json.dumps({c: x["por_clase"] for c, x in vig.items()}, ensure_ascii=False))
        print(f"INSTRUMENTO: {'OK' if res['instrumento_valido'] else 'NO VALE'} · hash {res['hash_especificacion'][:12]} · cortados {res['latidos_cortados']}")
        if "contacto_forzado_valido" in res:
            print(f"CONTACTO FORZADO: {'OK' if res['contacto_forzado_valido'] else 'NO VALE'}")
        return 0
    res = diagnostico(args.semilla, args.vidas, args.plazo_logico, args.quiet)
    if args.salida:
        os.makedirs(os.path.dirname(os.path.abspath(args.salida)), exist_ok=True)
        with open(args.salida, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    for nombre, x in res.items():
        print(nombre, x["tabla"], "ganadores:", dict(list(x["ganadores"].items())[:6]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
