"""Medidor unificado del mapa de cobertura de IdA (encargo 81).

Mide linajes en ``minimo``, ``snake`` (``simulado=1``), ``ajedrez``, ``crafter`` y
``pradera``, con las mismas opciones de línea de comandos y formato de salida.

Uso:
    python -m herramientas.mapa.medir \\
        --mundo minimo snake ajedrez crafter pradera \\
        --linajes 2 --vidas 3 --semilla 7031 \\
        --condicion todas \\
        --tope-latidos 1000 \\
        --salida /tmp/mapa_check
"""

from __future__ import annotations

import argparse
import csv
import dataclasses
import json
import math
import os
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

RAIZ_REPO = Path(__file__).resolve().parent.parent.parent
if str(RAIZ_REPO) not in sys.path:
    sys.path.insert(0, str(RAIZ_REPO))

from ida.core.latido import Organismo  # noqa: E402
from ida.core.memoria.valor_actos import tipo_de_acto  # noqa: E402
from ida.nucleo.azar import Azar  # noqa: E402
from ida.nucleo.linaje import Arquetipo  # noqa: E402
from ida.nucleo.memoria import Memoria  # noqa: E402
from ida.sistemas import crear_sistemas  # noqa: E402

from herramientas.mapa.techos import TECHOS_DISPONIBLES, ejecutar_techo  # noqa: E402

MUNDOS: Tuple[str, ...] = ("minimo", "snake", "ajedrez", "crafter", "pradera")
PLAZO_LOGICO_DEFECTO = 40.0
TOPE_LATIDOS_DEFECTO = 1000

EQUILIBRADO: Dict[str, float] = {
    "apertura": 0.50,
    "responsabilidad": 0.50,
    "neuroticismo": 0.50,
    "extraversion": 0.50,
    "umbral_miedo": 0.60,
}


@dataclass(frozen=True)
class CondicionMapa:
    clave: str
    etiqueta: str
    tipo: str  # "ida" | "techo"
    nucleo: str = "v2"
    con_herencia: bool = True
    nucleo_sin: Tuple[str, ...] = ()
    con_experiencia: bool = True


CONDICIONES_IDA: Tuple[CondicionMapa, ...] = (
    CondicionMapa(
        clave="v2",
        etiqueta="IdA v2 (con herencia, sin manual)",
        tipo="ida",
        nucleo="v2",
        con_herencia=True,
        nucleo_sin=(),
        con_experiencia=True,
    ),
    CondicionMapa(
        clave="v2_sin_ineludible",
        etiqueta="IdA v2 sin el reflejo del sueño ineludible (nucleo_sin=ineludible, encargo 84)",
        tipo="ida",
        nucleo="v2",
        con_herencia=True,
        nucleo_sin=("ineludible",),
        con_experiencia=True,
    ),
    CondicionMapa(
        clave="v2_sin_aprender",
        etiqueta="IdA v2 sin aprender (nucleo_sin=aprender, sin manual)",
        tipo="ida",
        nucleo="v2",
        con_herencia=True,
        nucleo_sin=("aprender",),
        con_experiencia=True,
    ),
    CondicionMapa(
        clave="v2_sin_herencia",
        etiqueta="IdA v2 sin herencia (sin manual)",
        tipo="ida",
        nucleo="v2",
        con_herencia=False,
        nucleo_sin=(),
        con_experiencia=True,
    ),
    CondicionMapa(
        clave="azar",
        etiqueta="Azar con los mismos actos (sin manual)",
        tipo="ida",
        nucleo="v2",
        con_herencia=False,
        nucleo_sin=("s1", "s2", "s3", "aprender", "peligro"),
        con_experiencia=False,
    ),
    CondicionMapa(
        clave="anterior_con_herencia",
        etiqueta="IdA anterior con herencia (sin manual)",
        tipo="ida",
        nucleo="actual",
        con_herencia=True,
        nucleo_sin=(),
        con_experiencia=True,
    ),
    CondicionMapa(
        clave="anterior_sin_herencia",
        etiqueta="IdA anterior sin herencia (sin manual)",
        tipo="ida",
        nucleo="actual",
        con_herencia=False,
        nucleo_sin=(),
        con_experiencia=True,
    ),
)

CONDICION_TECHO = CondicionMapa(
    clave="techo",
    etiqueta="Jugador guionizado de techo (solo vara de medir)",
    tipo="techo",
    nucleo="techo",
    con_herencia=False,
    nucleo_sin=(),
    con_experiencia=False,
)

POR_CLAVE: Dict[str, CondicionMapa] = {c.clave: c for c in (*CONDICIONES_IDA, CONDICION_TECHO)}
CLAVES_IDA: Tuple[str, ...] = tuple(c.clave for c in CONDICIONES_IDA)
TODAS_CLAVES: Tuple[str, ...] = tuple(POR_CLAVE.keys())


def _logros_crafter_lista() -> List[str]:
    from crafter import constants

    return list(constants.achievements)


def calcular_crafter_score(vidas_logros: Sequence[Sequence[str]], catalogo_logros: Sequence[str]) -> float:
    """Fórmula oficial del repositorio (``herramientas/evaluar_crafter.py``):
    ``exp(mean(ln(1 + s_i))) - 1`` con ``s_i`` en % sobre los 22 logros."""
    if not catalogo_logros or not vidas_logros:
        return 0.0
    n = len(vidas_logros)
    suma_ln = 0.0
    for logro in catalogo_logros:
        exitos = sum(1 for lg in vidas_logros if logro in lg)
        s_i = (exitos / n) * 100.0
        suma_ln += math.log(1.0 + max(0.0, s_i))
    return float(math.exp(suma_ln / len(catalogo_logros)) - 1.0)


def crear_mundo(nombre: str) -> Any:
    """Instancia el adaptador de cada mundo sin manual."""
    if nombre == "minimo":
        from ida.mundos.minimo import MundoMinimo

        return MundoMinimo()
    if nombre == "snake":
        from ida.mundos.snake import MundoSnake

        return MundoSnake(simulado=True)
    if nombre == "ajedrez":
        from ida.mundos.ajedrez import MundoAjedrez

        return MundoAjedrez()
    if nombre == "crafter":
        from ida.mundos.crafter import MundoCrafter

        return MundoCrafter(vista="oficial", manual="estricto", longitud=10000)
    if nombre == "pradera":
        from ida.mundos.pradera import MundoPradera

        return MundoPradera(manual=False)
    raise ValueError(f"Mundo desconocido: {nombre!r} (esperado uno de {MUNDOS})")


def huella_mapa(nombre_mundo: str, mundo: Any) -> str:
    """Huella del mundo recién reiniciado (encargo 84): comprueba que dos condiciones ven los mismos mapas."""
    import hashlib

    if nombre_mundo == "minimo":
        datos: Any = (mundo.pos, sorted((k, c["clase"], c["pos"]) for k, c in mundo.cosas.items()))
        texto = repr(datos)
    elif nombre_mundo == "crafter":
        texto = mundo.env._world._mat_map.tobytes().hex() + repr(tuple(mundo.env._player.pos))
    elif nombre_mundo == "pradera":
        texto = repr((mundo.env.terreno, mundo.env.pos, [tuple(lb.pos) for lb in mundo.env.lobos]))
    else:
        texto = ""
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:16]


def _preparar_perfil(perfil: Any, cfg: CondicionMapa) -> Any:
    return dataclasses.replace(perfil, nucleo=cfg.nucleo, nucleo_sin=cfg.nucleo_sin)


def _extraer_metricas_vida(
    nombre_mundo: str,
    mundo: Any,
    org: Organismo,
    vividos: int,
    tope_latidos: int,
    pasos_ejecutados: int,
    catalogo_crafter: Optional[Sequence[str]],
) -> Tuple[int, Optional[str], bool, Any, Dict[str, Any]]:
    """Devuelve ``(pasos, causa_muerte, llego_al_tope, metrica_principal, metrica_mundo)``."""
    vivo = bool(org.soma.esta_vivo)
    termino = bool(mundo.terminado())

    if nombre_mundo == "minimo":
        pasos = int(getattr(mundo, "t", vividos))
        causa: Optional[str] = org.causa_muerte
        if causa is None and not vivo:
            causa = "hambre" if org.soma.alimentacion <= 0.0 else "vitalidad"
        llego_tope = vivo and not termino and vividos >= tope_latidos
        punt = mundo.puntuacion()
        metrica_mundo: Dict[str, Any] = {
            "latidos_vividos": vividos,
            "bayas": int(punt["bayas"]),
            "setas": int(punt["setas"]),
        }
        return pasos, causa, llego_tope, vividos, metrica_mundo

    if nombre_mundo == "snake":
        pasos = int(pasos_ejecutados)
        causa = getattr(mundo, "causa_muerte", None) or org.causa_muerte
        if causa is None and not vivo:
            causa = "hambre" if org.soma.alimentacion <= 0.0 else "vitalidad"
        llego_tope = vivo and not termino and vividos >= tope_latidos
        punt = mundo.puntuacion()
        puntos = int(punt["puntos"])
        metrica_mundo = {
            "puntos": puntos,
            "pasos": pasos,
            "longitud": int(punt["longitud"]),
        }
        return pasos, causa, llego_tope, puntos, metrica_mundo

    if nombre_mundo == "ajedrez":
        punt = mundo.puntuacion()
        resultado = str(punt["resultado"])
        jugadas = int(punt["jugadas"])
        mat_p, mat_r = float(punt["material"][0]), float(punt["material"][1])
        causa = "jaque_mate" if resultado == "DERROTA" else org.causa_muerte
        llego_tope = not termino and vividos >= tope_latidos
        metrica_mundo = {
            "resultado": resultado,
            "material_propio": round(mat_p, 2),
            "material_rival": round(mat_r, 2),
            "diferencia_material": round(mat_p - mat_r, 2),
            "jugadas": jugadas,
        }
        return jugadas, causa, llego_tope, resultado, metrica_mundo

    if nombre_mundo == "crafter":
        pasos = int(getattr(mundo, "t", 0))
        logros = list(mundo.logros())
        score_vida = round(calcular_crafter_score([logros], catalogo_crafter or ()), 4)
        salud = int(mundo.jugador.health) if getattr(mundo, "env", None) is not None else 0
        causa = None
        if salud <= 0 or not vivo:
            causa = mundo.causa_diagnostico() or org.causa_muerte or "muerte"
        llego_tope = salud > 0 and vivo and (vividos >= tope_latidos or pasos >= int(mundo.longitud))
        metrica_mundo = {
            "score_vida": score_vida,
            "logros": logros,
            "n_logros": len(logros),
            "pasos": pasos,
        }
        return pasos, causa, llego_tope, score_vida, metrica_mundo

    if nombre_mundo == "pradera":
        pasos = int(mundo.env.paso)
        causa = getattr(mundo.env, "causa_muerte", None) or org.causa_muerte
        llego_tope = causa is None and vivo and (pasos >= int(mundo.env.longitud) or vividos >= tope_latidos)
        punt = mundo.puntuacion()
        metrica_mundo = {
            "pasos": pasos,
            "bayas_comidas": int(punt["bayas_comidas"]),
        }
        return pasos, causa, llego_tope, pasos, metrica_mundo

    raise ValueError(f"Mundo no soportado: {nombre_mundo!r}")


def ejecutar_vida_ida(
    nombre_mundo: str,
    mundo: Any,
    cfg: CondicionMapa,
    azar_vida: Azar,
    legado: Dict[str, Any],
    tope_latidos: int,
    plazo_logico: float,
    catalogo_crafter: Optional[Sequence[str]],
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Ejecuta una vida de IdA (o azar sobre el repertorio) y devuelve ``(registro_vida, nuevo_legado)``."""
    mundo.reiniciar(azar_vida.semilla)
    huella = huella_mapa(nombre_mundo, mundo)
    memoria = Memoria(mundo.perfil.memoria)
    # Todas las condiciones van sin manual.
    if cfg.con_herencia and legado:
        memoria.heredar(legado, mundo.perfil.mecanismos.tasa_herencia)

    arquetipo = Arquetipo(
        linaje=mundo.nombre.capitalize(),
        apertura=EQUILIBRADO["apertura"],
        responsabilidad=EQUILIBRADO["responsabilidad"],
        neuroticismo=EQUILIBRADO["neuroticismo"],
        extraversion=EQUILIBRADO["extraversion"],
        umbral_miedo=EQUILIBRADO["umbral_miedo"],
    )
    org = Organismo(
        mundo,
        crear_sistemas(mundo.perfil),
        arquetipo,
        memoria,
        azar_vida,
        con_experiencia=cfg.con_experiencia,
    )
    org.ops_por_ms = float(plazo_logico)

    actos_por_tipo: Dict[str, int] = {}
    ofrece_actos_v2 = False
    pasos_ejecutados = 0
    # Encargo 84: sueño y reflejo del cuerpo agotado.
    sueno = {"peticiones_ineludible": 0, "ineludible_obedecido": 0}
    dormida_antes = [False]

    def al_latir(_org: Any, onda: Any) -> None:
        nonlocal ofrece_actos_v2, pasos_ejecutados
        if any(c.carga.get("ineludible") is True for c in onda.acc("Accion").values()):
            sueno["peticiones_ineludible"] += 1
        if onda.notas.get("ineludible"):
            sueno["ineludible_obedecido"] += 1
        if _org.soma.esta_vivo:
            dormida_antes[0] = bool(_org.soma.dormido)
        rep = onda.ev("Repertorio").get("repertorio")
        if rep is not None and rep.carga.get("actos"):
            ofrece_actos_v2 = True
        accion = onda.ef("Accion").get("Accion")
        if accion is None:
            return
        pasos_ejecutados += 1
        origen = accion.carga.get("origen") or {}
        if "acto" in origen and origen["acto"]:
            tipo = tipo_de_acto(str(origen["acto"]))
        else:
            verbo = accion.carga.get("verbo")
            tipo = str(getattr(verbo, "value", verbo))
        actos_por_tipo[tipo] = actos_por_tipo.get(tipo, 0) + 1

    vividos = int(org.vivir(tope_latidos, al_latir=al_latir))
    pasos, causa_muerte, llego_al_tope, metrica_principal, metrica_mundo = _extraer_metricas_vida(
        nombre_mundo, mundo, org, vividos, tope_latidos, pasos_ejecutados, catalogo_crafter
    )

    registro: Dict[str, Any] = {
        "semilla": int(azar_vida.semilla or 0),
        "latidos": vividos,
        "latidos_cortados": int(org.contadores["guillotinas"]),
        "pasos": pasos,
        "causa_muerte": causa_muerte,
        "llego_al_tope": llego_al_tope,
        "ofrece_actos_v2": ofrece_actos_v2 if cfg.nucleo == "v2" else True,
        "actos_por_tipo": dict(sorted(actos_por_tipo.items())),
        "metrica_principal": metrica_principal,
        "metrica_mundo": metrica_mundo,
        "huella_mapa": huella,
        "dormido_core": int(org.contadores["dormido"]),
        "dormida_al_morir": bool(causa_muerte is not None and dormida_antes[0]),
        **sueno,
    }
    nuevo_legado = memoria.legado(org.ciclo) if cfg.con_herencia else {}
    return registro, nuevo_legado


def _resumen_grupo_vidas(
    nombre_mundo: str,
    vidas: Sequence[Dict[str, Any]],
    catalogo_crafter: Optional[Sequence[str]],
) -> Dict[str, Any]:
    """Resume una lista de vidas (p. ej. vida 1, vidas 2..N o un linaje completo)."""
    if not vidas:
        return {"n_vidas": 0}

    n = len(vidas)
    latidos_m = round(sum(int(v["latidos"]) for v in vidas) / n, 3)
    pasos_m = round(sum(int(v["pasos"]) for v in vidas) / n, 3)
    topes = sum(1 for v in vidas if v["llego_al_tope"])
    cortados = sum(int(v["latidos_cortados"]) for v in vidas)
    res: Dict[str, Any] = {
        "n_vidas": n,
        "latidos_medios": latidos_m,
        "pasos_medios": pasos_m,
        "llegaron_al_tope": topes,
        "latidos_cortados": cortados,
    }

    if nombre_mundo == "minimo":
        res["metrica_principal"] = latidos_m
        res["bayas_medias"] = round(sum(int(v["metrica_mundo"]["bayas"]) for v in vidas) / n, 3)
        res["setas_medias"] = round(sum(int(v["metrica_mundo"]["setas"]) for v in vidas) / n, 3)
    elif nombre_mundo == "snake":
        res["metrica_principal"] = round(sum(float(v["metrica_principal"]) for v in vidas) / n, 3)
        res["puntos_max"] = max(int(v["metrica_mundo"]["puntos"]) for v in vidas)
    elif nombre_mundo == "ajedrez":
        victorias = sum(1 for v in vidas if v["metrica_mundo"]["resultado"] == "VICTORIA")
        tablas = sum(1 for v in vidas if v["metrica_mundo"]["resultado"] == "TABLAS")
        derrotas = sum(1 for v in vidas if v["metrica_mundo"]["resultado"] == "DERROTA")
        sin_term = sum(1 for v in vidas if v["metrica_mundo"]["resultado"] == "SIN TERMINAR")
        res["metrica_principal"] = round((victorias + 0.5 * tablas) / n, 4)
        res["resultados"] = {
            "VICTORIA": victorias,
            "TABLAS": tablas,
            "DERROTA": derrotas,
            "SIN TERMINAR": sin_term,
        }
        res["diferencia_material_media"] = round(
            sum(float(v["metrica_mundo"]["diferencia_material"]) for v in vidas) / n, 3
        )
        res["jugadas_medias"] = round(sum(int(v["metrica_mundo"]["jugadas"]) for v in vidas) / n, 3)
    elif nombre_mundo == "crafter":
        listas_logros = [list(v["metrica_mundo"]["logros"]) for v in vidas]
        res["metrica_principal"] = round(calcular_crafter_score(listas_logros, catalogo_crafter or ()), 4)
        res["logros_medios"] = round(sum(int(v["metrica_mundo"]["n_logros"]) for v in vidas) / n, 3)
    elif nombre_mundo == "pradera":
        res["metrica_principal"] = pasos_m
        res["bayas_medias"] = round(sum(int(v["metrica_mundo"]["bayas_comidas"]) for v in vidas) / n, 3)

    return res


def medir_mundo_condicion(
    nombre_mundo: str,
    condicion: str,
    n_linajes: int,
    n_vidas: int,
    semilla: int,
    tope_latidos: int,
    plazo_logico: float,
) -> Tuple[Dict[str, Any], float]:
    """Ejecuta ``n_linajes × n_vidas`` para ``(nombre_mundo, condicion)`` en un solo proceso.

    Devuelve ``(datos_deterministas, duracion_segundos)``.
    """
    cfg = POR_CLAVE[condicion]
    catalogo_crafter = _logros_crafter_lista() if nombre_mundo == "crafter" else None

    if cfg.tipo == "techo" and nombre_mundo not in TECHOS_DISPONIBLES:
        return (
            {
                "mundo": nombre_mundo,
                "condicion": condicion,
                "etiqueta": cfg.etiqueta,
                "disponible": False,
                "motivo": f"No hay jugador guionizado de techo para {nombre_mundo!r}; ver referencias documentadas.",
            },
            0.0,
        )

    t0 = time.perf_counter()
    azar_base = Azar(semilla)
    linajes_filas: List[Dict[str, Any]] = []
    todas_vidas: List[Dict[str, Any]] = []
    primeras_vidas: List[Dict[str, Any]] = []
    vidas_restantes_global: List[Dict[str, Any]] = []
    ofrece_actos_global = False

    mundo: Any = None
    try:
        if cfg.tipo == "ida":
            mundo = crear_mundo(nombre_mundo)
            mundo.perfil = _preparar_perfil(mundo.perfil, cfg)

        for l_idx in range(1, n_linajes + 1):
            legado: Dict[str, Any] = {}
            vidas_linaje: List[Dict[str, Any]] = []
            for g in range(1, n_vidas + 1):
                azar_vida = azar_base.derivar(10000 * l_idx + g)
                if cfg.tipo == "techo":
                    reg = ejecutar_techo(nombre_mundo, int(azar_vida.semilla or 0), tope_latidos=tope_latidos)
                    nuevo_legado: Dict[str, Any] = {}
                else:
                    reg, nuevo_legado = ejecutar_vida_ida(
                        nombre_mundo,
                        mundo,
                        cfg,
                        azar_vida,
                        legado,
                        tope_latidos=tope_latidos,
                        plazo_logico=plazo_logico,
                        catalogo_crafter=catalogo_crafter,
                    )
                reg["linaje"] = l_idx
                reg["vida"] = g
                vidas_linaje.append(reg)
                todas_vidas.append(reg)
                if g == 1:
                    primeras_vidas.append(reg)
                else:
                    vidas_restantes_global.append(reg)
                if reg["ofrece_actos_v2"]:
                    ofrece_actos_global = True
                legado = nuevo_legado if cfg.con_herencia else {}

            res_v1 = _resumen_grupo_vidas(nombre_mundo, vidas_linaje[:1], catalogo_crafter)
            res_rest = _resumen_grupo_vidas(nombre_mundo, vidas_linaje[1:], catalogo_crafter)
            res_all = _resumen_grupo_vidas(nombre_mundo, vidas_linaje, catalogo_crafter)
            linajes_filas.append(
                {
                    "linaje": l_idx,
                    "vida_1": res_v1,
                    "vidas_2_a_n": res_rest,
                    "todas_vidas": res_all,
                    "ofrece_actos_v2": any(v["ofrece_actos_v2"] for v in vidas_linaje),
                    "vidas": vidas_linaje,
                }
            )
    finally:
        if mundo is not None:
            mundo.cerrar()

    dt = time.perf_counter() - t0
    aviso_sin_actos: Optional[str] = None
    if cfg.tipo == "ida" and cfg.nucleo == "v2" and not ofrece_actos_global:
        aviso_sin_actos = (
            f"El mundo {nombre_mundo!r} no ofrece actos en Repertorio a la v2 todavía "
            "(pendiente del repertorio general del encargo 80). No se ha inventado ningún acto."
        )

    datos: Dict[str, Any] = {
        "mundo": nombre_mundo,
        "condicion": condicion,
        "etiqueta": cfg.etiqueta,
        "disponible": True,
        "parametros": {
            "linajes": int(n_linajes),
            "vidas": int(n_vidas),
            "semilla": int(semilla),
            "tope_latidos": int(tope_latidos),
            "plazo_logico": float(plazo_logico),
            "manual": False,
        },
        "ofrece_actos_v2": ofrece_actos_global if (cfg.tipo == "ida" and cfg.nucleo == "v2") else True,
        "aviso_sin_actos_v2": aviso_sin_actos,
        "primera_vida": _resumen_grupo_vidas(nombre_mundo, primeras_vidas, catalogo_crafter),
        "vidas_2_a_n": _resumen_grupo_vidas(nombre_mundo, vidas_restantes_global, catalogo_crafter),
        "resumen_global": _resumen_grupo_vidas(nombre_mundo, todas_vidas, catalogo_crafter),
        "linajes": linajes_filas,
    }
    return datos, dt


def escribir_json_atomico(ruta: Path, datos: Any) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    tmp = ruta.with_name(f"{ruta.name}.tmp.{os.getpid()}")
    texto = json.dumps(datos, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    tmp.write_text(texto, encoding="utf-8", newline="\n")
    os.replace(tmp, ruta)


def escribir_csv_linajes(ruta: Path, bloques: Sequence[Dict[str, Any]]) -> None:
    """Escribe un CSV con una fila por (mundo, condicion, linaje) para inspeccionar linajes hundidos."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    campos = [
        "mundo",
        "condicion",
        "linaje",
        "ofrece_actos_v2",
        "vida_1_metrica",
        "vidas_2_a_n_metrica",
        "todas_metrica",
        "latidos_medios",
        "pasos_medios",
        "llegaron_al_tope",
        "latidos_cortados",
    ]
    with ruta.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        for b in bloques:
            if not b.get("disponible", False):
                continue
            for lin in b["linajes"]:
                v1 = lin["vida_1"]
                vr = lin["vidas_2_a_n"]
                va = lin["todas_vidas"]
                w.writerow(
                    {
                        "mundo": b["mundo"],
                        "condicion": b["condicion"],
                        "linaje": lin["linaje"],
                        "ofrece_actos_v2": lin["ofrece_actos_v2"],
                        "vida_1_metrica": v1.get("metrica_principal", ""),
                        "vidas_2_a_n_metrica": vr.get("metrica_principal", ""),
                        "todas_metrica": va.get("metrica_principal", ""),
                        "latidos_medios": va.get("latidos_medios", ""),
                        "pasos_medios": va.get("pasos_medios", ""),
                        "llegaron_al_tope": va.get("llegaron_al_tope", 0),
                        "latidos_cortados": va.get("latidos_cortados", 0),
                    }
                )


def _expandir_mundos(raw: Sequence[str]) -> List[str]:
    salida: List[str] = []
    for m in raw:
        if m == "todos":
            for x in MUNDOS:
                if x not in salida:
                    salida.append(x)
        elif m in MUNDOS:
            if m not in salida:
                salida.append(m)
        else:
            raise ValueError(f"Mundo desconocido: {m!r}")
    return salida


def _expandir_condiciones(raw: Sequence[str]) -> List[str]:
    salida: List[str] = []
    for c in raw:
        if c == "todas":
            for x in CLAVES_IDA:
                if x not in salida:
                    salida.append(x)
        elif c in POR_CLAVE:
            if c not in salida:
                salida.append(c)
        else:
            raise ValueError(f"Condición desconocida: {c!r}")
    return salida


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument(
        "--mundo",
        nargs="+",
        required=True,
        choices=(*MUNDOS, "todos"),
        help="Uno o varios mundos, o 'todos'.",
    )
    parser.add_argument("--linajes", type=int, default=2, help="Número de linajes (por defecto: 2).")
    parser.add_argument("--vidas", type=int, default=3, help="Vidas por linaje (por defecto: 3).")
    parser.add_argument("--semilla", type=int, required=True, help="Semilla base del lote.")
    parser.add_argument(
        "--condicion",
        nargs="+",
        default=["todas"],
        choices=(*TODAS_CLAVES, "todas"),
        help="Condiciones a medir ('todas' = las 6 condiciones de IdA/azar; también existe 'techo').",
    )
    parser.add_argument(
        "--tope-latidos",
        type=int,
        default=TOPE_LATIDOS_DEFECTO,
        help=f"Tope de latidos por vida (por defecto: {TOPE_LATIDOS_DEFECTO}).",
    )
    parser.add_argument(
        "--plazo-logico",
        type=float,
        default=PLAZO_LOGICO_DEFECTO,
        help=f"Plazo lógico de la guillotina (por defecto: {PLAZO_LOGICO_DEFECTO}).",
    )
    parser.add_argument("--salida", type=Path, required=True, help="Carpeta de salida (fuera del repositorio).")
    args = parser.parse_args(argv)

    mundos = _expandir_mundos(args.mundo)
    condiciones = _expandir_condiciones(args.condicion)

    args.salida.mkdir(parents=True, exist_ok=True)
    bloques: List[Dict[str, Any]] = []
    tiempos: Dict[str, Dict[str, Any]] = {}

    for m in mundos:
        tiempos[m] = {}
        for c in condiciones:
            datos, dt = medir_mundo_condicion(
                m,
                c,
                n_linajes=args.linajes,
                n_vidas=args.vidas,
                semilla=args.semilla,
                tope_latidos=args.tope_latidos,
                plazo_logico=args.plazo_logico,
            )
            bloques.append(datos)
            ruta_json = args.salida / m / f"{c}.json"
            escribir_json_atomico(ruta_json, datos)

            if not datos.get("disponible", False):
                print(f"[{m:7s} | {c:21s}] NO DISPONIBLE: {datos.get('motivo')}", flush=True)
                tiempos[m][c] = {"disponible": False, "duracion_s": 0.0}
                continue

            rg = datos["resumen_global"]
            v1 = datos["primera_vida"]
            vr = datos["vidas_2_a_n"]
            n_tot = int(rg.get("n_vidas", 0))
            lat_tot = sum(int(v["latidos"]) for lin in datos["linajes"] for v in lin["vidas"])
            ms_por_latido = (1000.0 * dt / lat_tot) if lat_tot > 0 else 0.0
            tiempos[m][c] = {
                "disponible": True,
                "duracion_s": round(dt, 4),
                "vidas": n_tot,
                "latidos_totales": lat_tot,
                "latidos_cortados": int(rg.get("latidos_cortados", 0)),
                "ms_por_latido": round(ms_por_latido, 4),
            }
            print(
                f"[{m:7s} | {c:21s}] v1={v1.get('metrica_principal')} | "
                f"v2..N={vr.get('metrica_principal', '-')} | "
                f"lat={rg.get('latidos_medios')} | pasos={rg.get('pasos_medios')} | "
                f"cortados={rg.get('latidos_cortados')} | {dt:.2f}s",
                flush=True,
            )
            if datos.get("aviso_sin_actos_v2"):
                print(f"  AVISO: {datos['aviso_sin_actos_v2']}", flush=True)

    escribir_csv_linajes(args.salida / "linajes.csv", bloques)
    escribir_json_atomico(args.salida / "tiempos.json", tiempos)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
