"""Ejecución de vidas, linajes, ablaciones, trazas de orientación y Pradera 1."""

from __future__ import annotations

import collections
import dataclasses
import time
from concurrent.futures import ProcessPoolExecutor
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from herramientas.arnes.config import validar_procesos
from herramientas.arnes.estadistica import ic95_emparejado, ic95_t
from ida.nucleo.azar import Azar

EQUILIBRADO: Dict[str, float] = {
    "apertura": 0.50,
    "responsabilidad": 0.50,
    "neuroticismo": 0.50,
    "extraversion": 0.50,
    "umbral_miedo": 0.60,
}
LATIDOS_POR_PASO = 20
CONTRATO_ARNES = 2

CorredorVida = Callable[
    [str, int, int, int, int, str, Tuple[str, ...], float, Dict[str, Any], bool],
    Tuple[Dict[str, Any], Dict[str, Any]],
]


class NucleoNoDisponibleError(RuntimeError):
    """El Perfil aún no tiene los campos ``nucleo`` / ``nucleo_sin`` del encargo 68."""


class LatidoCortadoError(RuntimeError):
    """Una medición cortó latidos dos veces seguidas."""


def preparar_perfil(perfil: Any, nucleo: str = "v2", ablaciones: Sequence[str] = ()) -> Any:
    """Devuelve el Perfil configurado para ``nucleo`` y ``ablaciones``.

    Para ``nucleo="v2"`` exige los campos ``nucleo`` y ``nucleo_sin`` (encargo 68);
    si no existen, lanza ``NucleoNoDisponibleError``.
    """
    nombres = {f.name for f in dataclasses.fields(perfil)}
    ablaciones_perfil = tuple(a for a in ablaciones if a != "herencia")
    if nucleo == "actual":
        if "nucleo" in nombres and "nucleo_sin" in nombres:
            return dataclasses.replace(perfil, nucleo="actual", nucleo_sin=ablaciones_perfil)
        return perfil
    if nucleo != "v2":
        raise ValueError(f"Núcleo desconocido: {nucleo!r} (esperado 'v2' o 'actual')")
    if "nucleo" not in nombres or "nucleo_sin" not in nombres:
        raise NucleoNoDisponibleError(
            "El núcleo nuevo (encargo 68) aún no está disponible: Perfil no declara los campos 'nucleo' y 'nucleo_sin'. "
            "Usa --nucleo actual para medir la IdA actual."
        )
    return dataclasses.replace(perfil, nucleo="v2", nucleo_sin=ablaciones_perfil)


def crear_mundo(tarea: str, contrato: int = CONTRATO_ARNES) -> Any:
    """Instancia el adaptador del mundo para ``tarea`` con ``contrato=2`` y sin manual."""
    if tarea.startswith("MiniHack-"):
        from ida.mundos.minihack import MundoMiniHack

        return MundoMiniHack(entorno=tarea, manual=False, contrato=contrato)
    if tarea.startswith("MiniGrid-"):
        from ida.mundos.minigrid import MundoMiniGrid

        return MundoMiniGrid(entorno=tarea, contrato=contrato)
    if tarea == "pradera":
        from ida.mundos.pradera import MundoPradera

        return MundoPradera(manual=False)
    raise ValueError(f"Tarea desconocida para el arnés: {tarea!r}")


def _ejecutar_vida_real(
    mundo: Any,
    azar_vida: Azar,
    legado: Dict[str, Any],
    con_herencia: bool,
    plazo_logico: float,
    grabar_actos: bool = False,
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    from ida.core.latido import Organismo
    from ida.nucleo.linaje import Arquetipo
    from ida.nucleo.memoria import Memoria
    from ida.sistemas import crear_sistemas

    mundo.reiniciar(azar_vida.semilla)
    memoria = Memoria(mundo.perfil.memoria)
    if con_herencia and legado:
        memoria.heredar(legado, mundo.perfil.mecanismos.tasa_herencia)
    arquetipo = Arquetipo(
        linaje=mundo.nombre.capitalize(),
        apertura=EQUILIBRADO["apertura"],
        responsabilidad=EQUILIBRADO["responsabilidad"],
        neuroticismo=EQUILIBRADO["neuroticismo"],
        extraversion=EQUILIBRADO["extraversion"],
        umbral_miedo=EQUILIBRADO["umbral_miedo"],
    )
    org = Organismo(mundo, crear_sistemas(mundo.perfil), arquetipo, memoria, azar_vida, con_experiencia=True)
    org.ops_por_ms = float(plazo_logico)

    actos: List[str] = []

    def anotar(_o: Any, onda: Any) -> None:
        if not grabar_actos:
            return
        accion = onda.ef("Accion").get("Accion")
        if accion is None:
            return
        verbo = getattr(accion.carga.get("verbo"), "value", accion.carga.get("verbo"))
        objetivo = accion.carga.get("objetivo")
        etiqueta = f"{verbo}({objetivo})" if objetivo else str(verbo)
        actos.append(etiqueta)

    diag_inicio = mundo.diagnostico()
    max_pasos = int(diag_inicio.get("max_pasos") or getattr(mundo, "longitud", 3000) or 3000)
    tope_latidos = LATIDOS_POR_PASO * max_pasos
    vividos = int(org.vivir(tope_latidos, al_latir=anotar if grabar_actos else None))
    diag = mundo.diagnostico()

    if mundo.nombre == "pradera":
        pasos = int(getattr(mundo.env, "paso", getattr(mundo, "t", 0)))
        causa_muerte = getattr(mundo.env, "causa_muerte", None)
        vivo = bool(org.soma.esta_vivo) and causa_muerte is None
        resultado: Dict[str, Any] = {
            "exito": vivo,
            "pasos": pasos,
            "vivo": vivo,
            "causa_fin": causa_muerte or ("vivo" if vivo else "atasco"),
            "causa_muerte": causa_muerte,
            "muerte_necesidad": diag.get("muerte_necesidad"),
            "latidos": vividos,
            "latidos_cortados": int(org.contadores["guillotinas"]),
        }
    else:
        termino = bool(mundo.terminado())
        causa = diag.get("causa_fin") if termino else "atasco"
        if not causa:
            causa = "atasco"
        exito = bool(diag.get("exito")) and termino
        resultado = {
            "exito": exito,
            "pasos": int(diag.get("pasos", 0)),
            "vivo": exito,
            "causa_fin": str(causa),
            "causa_muerte": None,
            "muerte_necesidad": None,
            "latidos": vividos,
            "latidos_cortados": int(org.contadores["guillotinas"]),
        }

    if grabar_actos:
        resultado["actos"] = actos

    nuevo_legado = memoria.legado(org.ciclo) if con_herencia else {}
    return resultado, nuevo_legado


def _media_ventana(valores: Sequence[float], inicio_1: int, fin_1: int) -> float:
    tramo = valores[max(0, inicio_1 - 1) : fin_1]
    if not tramo:
        return 0.0
    return float(sum(tramo) / len(tramo))


def ejecutar_linaje(
    tarea: str,
    base_semilla: int,
    idx_linaje: int,
    n_vidas: int,
    deciden: Tuple[int, int],
    informa: Sequence[Tuple[int, int]],
    plazo_logico: float,
    *,
    nucleo: str = "v2",
    ablaciones: Tuple[str, ...] = (),
    corredor_vida: Optional[CorredorVida] = None,
    metrica: str = "exito",
) -> Dict[str, Any]:
    """Ejecuta un linaje completo (``n_vidas`` vidas consecutivas con herencia, salvo ablación ``herencia``)."""
    con_herencia = "herencia" not in ablaciones
    azar_base = Azar(base_semilla)
    legado: Dict[str, Any] = {}
    resultados_vidas: List[Dict[str, Any]] = []
    cortados = 0
    latidos_totales = 0
    mundo: Any = None

    try:
        if corredor_vida is None:
            mundo = crear_mundo(tarea, contrato=CONTRATO_ARNES)
            mundo.perfil = preparar_perfil(mundo.perfil, nucleo=nucleo, ablaciones=ablaciones)

        for g in range(1, n_vidas + 1):
            azar_vida = azar_base.derivar(10000 * idx_linaje + g)
            if corredor_vida is not None:
                res, nuevo_legado = corredor_vida(
                    tarea,
                    int(azar_vida.semilla or 0),
                    idx_linaje,
                    g,
                    base_semilla,
                    nucleo,
                    ablaciones,
                    plazo_logico,
                    legado if con_herencia else {},
                    False,
                )
            else:
                res, nuevo_legado = _ejecutar_vida_real(
                    mundo,
                    azar_vida,
                    legado,
                    con_herencia,
                    plazo_logico,
                    grabar_actos=False,
                )
            resultados_vidas.append(res)
            cortados += int(res.get("latidos_cortados", 0))
            latidos_totales += int(res.get("latidos", 0))
            legado = nuevo_legado if con_herencia else {}
    finally:
        if mundo is not None:
            mundo.cerrar()

    if metrica == "pasos":
        serie = [float(r.get("pasos", 0.0)) for r in resultados_vidas]
    else:
        serie = [100.0 if r.get("exito") else 0.0 for r in resultados_vidas]

    media_deciden = _media_ventana(serie, deciden[0], deciden[1])
    ventanas_informa = {f"{a}-{b}": round(_media_ventana(serie, a, b), 3) for a, b in informa}

    salida: Dict[str, Any] = {
        "grupo": base_semilla,
        "linaje": idx_linaje,
        "media_deciden": media_deciden,
        "ventanas": ventanas_informa,
        "vidas": n_vidas,
        "latidos": latidos_totales,
        "latidos_cortados": cortados,
    }
    if metrica == "pasos":
        dec_vidas = resultados_vidas[max(0, deciden[0] - 1) : deciden[1]]
        pasos_tot = sum(int(r.get("pasos", 0)) for r in dec_vidas)
        muertes_nec = sum(1 for r in dec_vidas if r.get("causa_muerte") in ("hambre", "sed", "agotamiento"))
        causas: Dict[str, int] = {}
        vivas = 0
        for r in dec_vidas:
            if r.get("vivo"):
                vivas += 1
            else:
                c = str(r.get("causa_muerte") or r.get("causa_fin") or "desconocida")
                causas[c] = causas.get(c, 0) + 1
        salida["pradera_info"] = {
            "pasos_totales": pasos_tot,
            "muertes_necesidad_conocida": muertes_nec,
            "causas_muerte": causas,
            "vivas_al_final": vivas,
            "n_deciden": len(dec_vidas),
        }
    return salida


def _worker_linaje(args: Tuple[Any, ...]) -> Dict[str, Any]:
    (
        tarea,
        base_semilla,
        idx_linaje,
        n_vidas,
        deciden,
        informa,
        plazo_logico,
        nucleo,
        ablaciones,
        corredor_vida,
        metrica,
    ) = args
    return ejecutar_linaje(
        tarea,
        base_semilla,
        idx_linaje,
        n_vidas,
        deciden,
        informa,
        plazo_logico,
        nucleo=nucleo,
        ablaciones=ablaciones,
        corredor_vida=corredor_vida,
        metrica=metrica,
    )


def medir_tarea(
    tarea: str,
    grupos: Sequence[int],
    n_linajes: int,
    n_vidas: int,
    deciden: Tuple[int, int],
    informa: Sequence[Tuple[int, int]],
    plazo_logico: float,
    *,
    cortados_max: int = 0,
    procesos: int = 1,
    nucleo: str = "v2",
    ablaciones: Tuple[str, ...] = (),
    corredor_vida: Optional[CorredorVida] = None,
    metrica: str = "exito",
) -> Dict[str, Any]:
    """Mide ``tarea`` en ``grupos`` × ``n_linajes`` linajes. Repite una vez si hay latidos cortados."""
    validar_procesos(procesos)
    trabajos = [
        (
            tarea,
            int(g),
            l_idx,
            n_vidas,
            deciden,
            tuple(informa),
            plazo_logico,
            nucleo,
            tuple(ablaciones),
            corredor_vida,
            metrica,
        )
        for g in grupos
        for l_idx in range(1, n_linajes + 1)
    ]

    for intento in range(2):
        t0 = time.perf_counter()
        if procesos > 1:
            with ProcessPoolExecutor(max_workers=procesos) as pool:
                filas = list(pool.map(_worker_linaje, trabajos))
        else:
            filas = [_worker_linaje(tr) for tr in trabajos]
        dt = time.perf_counter() - t0
        cortados = sum(int(f["latidos_cortados"]) for f in filas)
        if cortados <= cortados_max:
            break
        if intento == 1:
            raise LatidoCortadoError(
                f"Latidos cortados en {tarea} tras repetir ({cortados} > {cortados_max})."
            )

    # Orden determinista por (grupo, linaje) independiente de procesos
    filas.sort(key=lambda f: (int(f["grupo"]), int(f["linaje"])))
    por_grupo: Dict[str, List[float]] = {str(g): [] for g in grupos}
    for f in filas:
        por_grupo[str(f["grupo"])].append(float(f["media_deciden"]))

    todos = [float(f["media_deciden"]) for f in filas]
    media_total, li_total, ls_total = ic95_t(todos)
    medias_grupo = {g_key: round(ic95_t(vals)[0], 3) for g_key, vals in por_grupo.items()}
    linajes_bajos = sum(1 for v in todos if v <= 25.0)
    total_vidas = len(filas) * n_vidas

    resultado: Dict[str, Any] = {
        "tarea": tarea,
        "por_grupo": por_grupo,
        "medias_grupo": medias_grupo,
        "media": round(media_total, 3),
        "ic95": [round(li_total, 3), round(ls_total, 3)],
        "linajes_25_o_menos": linajes_bajos,
        "n_linajes_total": len(todos),
        "vidas_total": total_vidas,
        "t_segundos": round(dt, 3),
        "vidas_por_segundo": round(total_vidas / dt, 3) if dt > 0 else 0.0,
        "latidos_cortados": cortados,
        "linajes_detalle": filas,
    }
    return resultado


def trazas_peor_tarea(
    tarea: str,
    semilla_orientacion: int,
    plazo_logico: float,
    *,
    nucleo: str = "v2",
    ablaciones: Tuple[str, ...] = (),
    n_vidas: int = 60,
    corredor_vida: Optional[CorredorVida] = None,
) -> List[Dict[str, Any]]:
    """Ejecuta un linaje con herencia de ``n_vidas`` vidas (semilla 33) y devuelve las 3 últimas vidas fallidas."""
    con_herencia = "herencia" not in ablaciones
    azar_base = Azar(semilla_orientacion)
    legado: Dict[str, Any] = {}
    fallos: List[Dict[str, Any]] = []
    mundo: Any = None
    try:
        if corredor_vida is None:
            mundo = crear_mundo(tarea, contrato=CONTRATO_ARNES)
            mundo.perfil = preparar_perfil(mundo.perfil, nucleo=nucleo, ablaciones=ablaciones)
        for g in range(1, n_vidas + 1):
            azar_vida = azar_base.derivar(10000 + g)
            if corredor_vida is not None:
                res, nuevo_legado = corredor_vida(
                    tarea,
                    int(azar_vida.semilla or 0),
                    1,
                    g,
                    semilla_orientacion,
                    nucleo,
                    ablaciones,
                    plazo_logico,
                    legado if con_herencia else {},
                    True,
                )
            else:
                res, nuevo_legado = _ejecutar_vida_real(
                    mundo,
                    azar_vida,
                    legado,
                    con_herencia,
                    plazo_logico,
                    grabar_actos=True,
                )
            legado = nuevo_legado if con_herencia else {}
            if not res.get("exito"):
                actos = list(res.get("actos", []))
                mas_repetido = collections.Counter(actos).most_common(1)[0][0] if actos else "ninguno"
                fallos.append(
                    {
                        "vida": g,
                        "semilla": int(azar_vida.semilla or 0),
                        "causa_fin": str(res.get("causa_fin", "desconocida")),
                        "acto_mas_repetido": mas_repetido,
                        "ultimos_5_actos": actos[-5:],
                    }
                )
    finally:
        if mundo is not None:
            mundo.cerrar()
    return fallos[-3:]


def medir_pradera1(
    config_pradera: Dict[str, Any],
    grupos: Sequence[int],
    *,
    procesos: int = 1,
    nucleo_nuevo: str = "v2",
    corredor_vida: Optional[CorredorVida] = None,
    cronometrar: bool = True,
) -> Dict[str, Any]:
    """Compara ``nucleo_nuevo`` frente a la mejor IdA actual (con y sin herencia) en Pradera 1, emparejado por linaje."""
    n_linajes = int(config_pradera["linajes"])
    n_vidas = int(config_pradera["vidas"])
    deciden = (int(config_pradera["deciden"][0]), int(config_pradera["deciden"][1]))
    informa = [(int(v[0]), int(v[1])) for v in config_pradera.get("informa", [])]
    plazo_logico = float(config_pradera["plazo_logico"])
    cortados_max = int(config_pradera.get("cortados_max", 0))
    margen_abs = float(config_pradera["margen_abs"])
    reserva = config_pradera.get("reserva", {})
    umbral_h = float(reserva.get("si_estimacion_h_mayor", 10.0))

    estimacion_h = 0.0
    uso_reserva = False
    if cronometrar:
        t0 = time.perf_counter()
        ejecutar_linaje(
            "pradera",
            int(grupos[0]),
            1,
            5,
            (1, 5),
            (),
            plazo_logico,
            nucleo=nucleo_nuevo,
            corredor_vida=corredor_vida,
            metrica="pasos",
        )
        ejecutar_linaje(
            "pradera",
            int(grupos[0]),
            1,
            5,
            (1, 5),
            (),
            plazo_logico,
            nucleo="actual",
            ablaciones=(),
            corredor_vida=corredor_vida,
            metrica="pasos",
        )
        ejecutar_linaje(
            "pradera",
            int(grupos[0]),
            1,
            5,
            (1, 5),
            (),
            plazo_logico,
            nucleo="actual",
            ablaciones=("herencia",),
            corredor_vida=corredor_vida,
            metrica="pasos",
        )
        dt_piloto = time.perf_counter() - t0
        vidas_piloto = 15.0
        vidas_totales_lote = 3.0 * len(grupos) * n_linajes * n_vidas
        estimacion_h = (dt_piloto / vidas_piloto) * vidas_totales_lote / 3600.0
        if estimacion_h > umbral_h and reserva:
            uso_reserva = True
            n_vidas = int(reserva["vidas"])
            deciden = (int(reserva["deciden"][0]), int(reserva["deciden"][1]))

    res_nuevo = medir_tarea(
        "pradera",
        grupos,
        n_linajes,
        n_vidas,
        deciden,
        informa,
        plazo_logico,
        cortados_max=cortados_max,
        procesos=procesos,
        nucleo=nucleo_nuevo,
        ablaciones=(),
        corredor_vida=corredor_vida,
        metrica="pasos",
    )
    res_actual_con = medir_tarea(
        "pradera",
        grupos,
        n_linajes,
        n_vidas,
        deciden,
        informa,
        plazo_logico,
        cortados_max=cortados_max,
        procesos=procesos,
        nucleo="actual",
        ablaciones=(),
        corredor_vida=corredor_vida,
        metrica="pasos",
    )
    res_actual_sin = medir_tarea(
        "pradera",
        grupos,
        n_linajes,
        n_vidas,
        deciden,
        informa,
        plazo_logico,
        cortados_max=cortados_max,
        procesos=procesos,
        nucleo="actual",
        ablaciones=("herencia",),
        corredor_vida=corredor_vida,
        metrica="pasos",
    )

    if float(res_actual_sin["media"]) > float(res_actual_con["media"]):
        comparado_con = "actual_sin_herencia"
        res_ref = res_actual_sin
    else:
        comparado_con = "actual_con_herencia"
        res_ref = res_actual_con

    vals_nuevo = [float(f["media_deciden"]) for f in res_nuevo["linajes_detalle"]]
    vals_ref = [float(f["media_deciden"]) for f in res_ref["linajes_detalle"]]
    diff, li, ls = ic95_emparejado(vals_nuevo, vals_ref)
    cumple = li > margen_abs

    def _resumen_info(res: Dict[str, Any]) -> Dict[str, Any]:
        pasos_tot = 0
        muertes_nec = 0
        vivas = 0
        n_dec = 0
        causas: Dict[str, int] = {}
        for f in res["linajes_detalle"]:
            info = f.get("pradera_info", {})
            pasos_tot += int(info.get("pasos_totales", 0))
            muertes_nec += int(info.get("muertes_necesidad_conocida", 0))
            vivas += int(info.get("vivas_al_final", 0))
            n_dec += int(info.get("n_deciden", 0))
            for c, k in info.get("causas_muerte", {}).items():
                causas[c] = causas.get(c, 0) + int(k)
        tasa_1000 = round(1000.0 * muertes_nec / pasos_tot, 4) if pasos_tot > 0 else 0.0
        return {
            "pasos_medios": res["media"],
            "muertes_necesidad_por_1000_pasos": tasa_1000,
            "causas_muerte": dict(sorted(causas.items())),
            "vivas_al_final": vivas,
            "vidas_deciden": n_dec,
        }

    info_con = _resumen_info(res_actual_con)
    info_sin = _resumen_info(res_actual_sin)
    return {
        "cumple": cumple,
        "comparado_con": comparado_con,
        "diferencia_pasos": round(diff, 3),
        "ic95_pasos": [round(li, 3), round(ls, 3)],
        "margen_abs": margen_abs,
        "n_linajes": len(vals_nuevo),
        "vidas_por_linaje": n_vidas,
        "deciden": list(deciden),
        "estimacion_horas": round(estimacion_h, 3),
        "uso_reserva": uso_reserva,
        "nuevo": _resumen_info(res_nuevo),
        "actual": info_sin if comparado_con == "actual_sin_herencia" else info_con,
        "actual_con_herencia": info_con,
        "actual_sin_herencia": info_sin,
    }
