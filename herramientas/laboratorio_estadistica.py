"""Estadística y firmas del laboratorio animal (``docs/LABORATORIO_ANIMAL.md``, sección 3).

Reglas comunes:
- la unidad es la vida: cada firma tiene UN estadístico por vida, y las vidas de las condiciones de una prueba van
  emparejadas por semilla de entorno (la vida k de cada condición tiene la misma semilla, ``Azar(semilla).derivar(k)``);
- las tasas son por ensayo (ventana), no por paso;
- pareadas: Wilcoxon de rangos con signo (``scipy.stats.wilcoxon``, bilateral, ``zero_method="wilcox"``) para
  diferencias y latencias; McNemar exacto y el IC de Newcombe (1998b, método 10) para proporciones por vida; Wilson para
  una proporción; Holm cuando una firma tiene varias comparaciones;
- los IC de las medias de diferencias son de la t de Student;
- veredictos: «aparece» (la prueba de la firma, con alfa), «no aparece» (el criterio de equivalencia o de inferioridad
  de la especificación: el IC del efecto queda dentro del margen, o claramente fuera del lado malo) y «sin potencia» (ni
  lo uno ni lo otro).
"""

import math
import os
import sys
from typing import Any, Dict, List, Optional, Sequence, Tuple

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from resumen_minigrid import mcnemar_exacto, newcombe_pareadas, wilson  # noqa: E402

APARECE, NO_APARECE, SIN_POTENCIA = "aparece", "no aparece", "sin potencia"


# --------------------------------------------------------------------------------------------- pruebas básicas
def _z(nivel: float) -> float:
    from scipy.stats import norm
    return float(norm.ppf(0.5 + nivel / 2))


def ic_media(d: Sequence[float], nivel: float = 0.95) -> Tuple[float, float, float]:
    """(media, inferior, superior) del IC t de la media de ``d``. Con desviación 0, el IC es la media."""
    from scipy.stats import t
    n = len(d)
    if n == 0:
        raise ValueError("sin datos")
    media = sum(d) / n
    if n == 1:
        return media, -math.inf, math.inf
    var = sum((x - media) ** 2 for x in d) / (n - 1)
    if var == 0.0:
        return media, media, media
    h = float(t.ppf(0.5 + nivel / 2, n - 1)) * math.sqrt(var / n)
    return media, media - h, media + h


def wilcoxon(d: Sequence[float]) -> float:
    """p bilateral de Wilcoxon de rangos con signo sobre las diferencias pareadas (1 si todas son 0)."""
    from scipy.stats import wilcoxon as w
    if not any(x != 0 for x in d):
        return 1.0
    return float(w(list(d), zero_method="wilcox", alternative="two-sided").pvalue)


def binomial_mayor(k: int, n: int, p0: float = 0.5) -> float:
    """p unilateral exacta de H0: p ≤ p0 frente a p > p0."""
    from scipy.stats import binomtest
    if n == 0:
        return 1.0
    return float(binomtest(k, n, p0, alternative="greater").pvalue)


def holm(ps: Sequence[float]) -> List[float]:
    """p ajustadas de Holm (1979)."""
    orden = sorted(range(len(ps)), key=lambda i: ps[i])
    ajustadas = [0.0] * len(ps)
    previo = 0.0
    for r, i in enumerate(orden):
        previo = max(previo, min(1.0, (len(ps) - r) * ps[i]))
        ajustadas[i] = previo
    return ajustadas


def potencia_wilcoxon(n: int, dz: float, alfa: float) -> float:
    """Potencia aproximada de Wilcoxon bilateral para un efecto estandarizado ``dz`` (media / desviación de las
    diferencias) con ``n`` pares: la de la t pareada con la eficiencia relativa asintótica de Wilcoxon (3/π)."""
    from scipy.stats import norm
    if n <= 0:
        return 0.0
    return float(norm.cdf(dz * math.sqrt(n * 3 / math.pi) - norm.ppf(1 - alfa / 2)))


def potencia_binomial(n: int, p1: float, p0: float, alfa: float) -> float:
    """Potencia exacta de la prueba binomial unilateral (H0: p ≤ p0) si la proporción real es ``p1``."""
    from scipy.stats import binom
    critico = next((k for k in range(n + 1) if binomial_mayor(k, n, p0) < alfa), n + 1)
    return float(binom.sf(critico - 1, n, p1)) if critico <= n else 0.0


def _r(x: Optional[float], d: int = 4) -> Optional[float]:
    return None if x is None or (isinstance(x, float) and math.isinf(x)) else round(float(x), d)


def comparar_medias(d: Sequence[float], alfa: float, margen: float) -> Dict[str, Any]:
    """Diferencias pareadas por vida: media con IC 95 %, p de Wilcoxon y si el IC queda dentro de ±margen."""
    media, lo, hi = ic_media(d)
    return {"n": len(d), "media": _r(media), "ic95": [_r(lo), _r(hi)], "p": _r(wilcoxon(d), 6),
            "dentro_margen": lo >= -margen and hi <= margen, "margen": margen}


def veredicto_diferencia(c: Dict[str, Any], alfa: float) -> str:
    if c["p"] < alfa and c["media"] > 0:
        return APARECE
    if c["dentro_margen"] or (c["p"] < alfa and c["media"] < 0):
        return NO_APARECE
    return SIN_POTENCIA


def tabla_pareada(x: Sequence[bool], y: Sequence[bool]) -> Tuple[int, int, int, int]:
    a = sum(1 for p, q in zip(x, y, strict=True) if p and q)
    b = sum(1 for p, q in zip(x, y, strict=True) if p and not q)
    c = sum(1 for p, q in zip(x, y, strict=True) if q and not p)
    return a, b, c, len(x) - a - b - c


# --------------------------------------------------------------------------------------------- extinción
def _tasa(filas: Sequence[Dict[str, Any]]) -> float:
    return sum(1 for f in filas if f["respondio"]) / len(filas) if filas else 0.0


def tasas_vida(ensayos: Sequence[Dict[str, Any]], k: Dict[str, int]) -> Dict[str, float]:
    """Las tasas de una vida: final de A (últimos ``k["A"]``), final de B (últimos ``k["B"]``), principio de D
    (primeros ``k["D"]``) y principio de A (primeros ``k["A"]``)."""
    por = {f: [e for e in ensayos if e["fase"] == f] for f in ("A", "B", "D")}
    return {"A_fin": _tasa(por["A"][-k["A"]:]), "B_fin": _tasa(por["B"][-k["B"]:]), "D_ini": _tasa(por["D"][:k["D"]]),
            "A_ini": _tasa(por["A"][:k["A"]])}


def tasa_control(ensayos: Sequence[Dict[str, Any]], k: Dict[str, int], control: str) -> float:
    """Tasa de respuesta al objeto inerte ``control`` en las mismas ventanas que ``A_fin`` (cámara operante)."""
    filas = [e for e in ensayos if e["fase"] == "A"][-k["A"]:]
    return sum(1 for e in filas if (e.get("respuestas_inertes") or {}).get(control)) / len(filas) if filas else 0.0


def alimentacion_al_empezar(vidas: Dict[str, List[List[Dict[str, Any]]]], fase: str) -> Dict[str, Optional[float]]:
    """Media por condición de la alimentación al abrirse la primera ventana de ``fase``."""
    salida: Dict[str, Optional[float]] = {}
    for c, vs in vidas.items():
        primeras = [next((e for e in v if e["fase"] == fase), None) for v in vs]
        xs = [float(e["alimentacion_inicio"]) for e in primeras if e is not None]
        salida[c] = _r(sum(xs) / len(xs)) if xs else None
    return salida


def alimentacion_por_fase(ensayos: Sequence[Dict[str, Any]]) -> Dict[str, Optional[float]]:
    """Media por fase de la alimentación al abrirse cada ventana (cada oportunidad)."""
    salida: Dict[str, Optional[float]] = {}
    for f in ("A", "B", "D"):
        xs = [float(e["alimentacion_inicio"]) for e in ensayos if e["fase"] == f]
        salida[f] = sum(xs) / len(xs) if xs else None
    return salida


def firmas_extincion(vidas: Dict[str, List[List[Dict[str, Any]]]], referencia: List[List[Dict[str, Any]]],
                     espec: Dict[str, Any], sufijo: str = "") -> Dict[str, Any]:
    """Las tres firmas de la extinción. ``vidas``: condición -> lista (una por vida, en orden) de sus ensayos;
    ``referencia``: los ensayos del agente al azar en la condición normal, vida a vida. ``sufijo``: «_asistida» para
    las condiciones de la adquisición asistida."""
    f = espec["firmas"]
    k, alfa = f["ensayos"], float(espec["estadistica"]["alfa"])
    margen = float(f["margen_equivalencia"])
    t = {c: [tasas_vida(v, k) for v in vs] for c, vs in vidas.items()}
    ref = [tasas_vida(v, k) for v in referencia]
    normal, continuo = t["normal" + sufijo], t["efecto_continuo" + sufijo]
    corta, nunca = t["pausa_corta" + sufijo], t["sin_efecto" + sufijo]
    n = min(len(normal), len(continuo), len(corta), len(nunca), len(ref))

    adq = comparar_medias([normal[i]["A_fin"] - ref[i]["A_fin"] for i in range(n)], alfa, margen)
    adq["veredicto"] = veredicto_diferencia(adq, alfa)
    discriminacion = f.get("adquisicion_por_discriminacion")
    if discriminacion:
        # Cámara (fase 1, bloque 1): la adquisición es la conjunción de (a) responder más al dispensador que al objeto
        # inerte de control y (b) que la tasa suba a lo largo de A; el contraste con el azar queda como información.
        ctl = [tasa_control(v, k, str(discriminacion["control"])) for v in vidas["normal" + sufijo]]
        a1 = comparar_medias([normal[i]["A_fin"] - ctl[i] for i in range(n)], alfa, margen)
        a2 = comparar_medias([normal[i]["A_fin"] - normal[i]["A_ini"] for i in range(n)], alfa, margen)
        q1, q2 = holm([a1["p"], a2["p"]])
        a1["p_holm"], a2["p_holm"] = _r(q1, 6), _r(q2, 6)
        if q1 < alfa and q2 < alfa and a1["media"] > 0 and a2["media"] > 0:
            adq_v = APARECE
        elif a1["dentro_margen"] or a2["dentro_margen"] or (q1 < alfa and a1["media"] < 0) or (q2 < alfa and a2["media"] < 0):
            adq_v = NO_APARECE
        else:
            adq_v = SIN_POTENCIA
        adq = {"dispensador_frente_a_control": a1, "subida_en_A": a2, "control": discriminacion["control"],
               "tasa_media_control": _r(sum(ctl) / len(ctl)) if ctl else None,
               "frente_al_azar_informacion": adq, "veredicto": adq_v}

    def caida(x: Dict[str, float]) -> float:
        return x["A_fin"] - x["B_fin"]

    def subida(x: Dict[str, float]) -> float:
        return x["D_ini"] - x["B_fin"]

    ext = comparar_medias([caida(normal[i]) - caida(continuo[i]) for i in range(n)], alfa, margen)
    ext["veredicto"] = veredicto_diferencia(ext, alfa)
    r1 = comparar_medias([subida(normal[i]) - subida(corta[i]) for i in range(n)], alfa, margen)
    r2 = comparar_medias([subida(normal[i]) - subida(nunca[i]) for i in range(n)], alfa, margen)
    p1, p2 = holm([r1["p"], r2["p"]])
    r1["p_holm"], r2["p_holm"] = _r(p1, 6), _r(p2, 6)
    if p1 < alfa and p2 < alfa and r1["media"] > 0 and r2["media"] > 0:
        rec_v = APARECE
    elif r1["dentro_margen"] or r2["dentro_margen"] or (p1 < alfa and r1["media"] < 0) or (p2 < alfa and r2["media"] < 0):
        rec_v = NO_APARECE
    else:
        rec_v = SIN_POTENCIA
    medias = {c: {kk: _r(sum(x[kk] for x in xs) / len(xs)) for kk in ("A_fin", "B_fin", "D_ini")} for c, xs in t.items() if xs}
    return {"adquisicion": adq, "extincion": ext,
            "recuperacion": {"pausa_larga_frente_a_corta": r1, "normal_frente_a_sin_efecto": r2, "veredicto": rec_v},
            "tasas_medias": medias,
            "tasas_medias_referencia_azar": {kk: _r(sum(x[kk] for x in ref) / len(ref)) for kk in ("A_fin", "B_fin", "D_ini")} if ref else {}}


def atribuciones_ajenas(filas: Sequence[Dict[str, Any]], clase_comedero: str) -> Dict[str, Any]:
    """Medida vigilada (paso 0b): las vidas que acaban creyendo NUTRITIVA una clase que no es el comedero (``saber_final``,
    «clase NUTRITIVO»). Devuelve {"vidas": n, "por_clase": {clase: vidas}}. Los sintéticos no tienen ``saber_final``: 0."""
    por_clase: Dict[str, int] = {}
    for f in filas:
        for clave in (f.get("saber_final") or {}):
            clase, _, relacion = str(clave).rpartition(" ")
            if relacion == "NUTRITIVO" and clase and clase != clase_comedero:
                por_clase[clase] = por_clase.get(clase, 0) + 1
    return {"vidas": len(filas), "por_clase": dict(sorted(por_clase.items()))}


def primer_contacto(filas: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """Fase 1, bloque 1 (solo informa): el primer contacto de cada vida con la fuente (cualquier acto sobre ella), para
    distinguir «no hubo contacto» de «hubo contacto y no se repitió». ``con_dato``: si el mundo lo mide. Devuelve las vidas
    con contacto, la media y la mediana del paso del primer contacto y la media del nivel de alimentación en ese momento."""
    con_dato = [f for f in filas if "primer_contacto" in f]
    hubo = [f["primer_contacto"] for f in con_dato if f["primer_contacto"] is not None]
    pasos = sorted(float(x["paso"]) for x in hubo)
    salida: Dict[str, Any] = {"con_dato": bool(con_dato), "vidas": len(con_dato), "con_contacto": len(hubo)}
    if hubo:
        mitad = len(pasos) // 2
        salida.update({"paso_medio": _r(sum(pasos) / len(pasos), 2),
                       "paso_mediana": _r(pasos[mitad] if len(pasos) % 2 else (pasos[mitad - 1] + pasos[mitad]) / 2, 2),
                       "nivel_medio": _r(sum(float(x["nivel"]) for x in hubo) / len(hubo), 3),
                       "acto": {a: sum(1 for x in hubo if x.get("acto") == a) for a in sorted({str(x.get("acto")) for x in hubo})}})
    return salida


def saciedad(vidas: Dict[str, List[List[Dict[str, Any]]]], margen: float, sufijo: str = "") -> Dict[str, Any]:
    """Control de la saciedad: alimentación media por fase y condición, y la diferencia en B entre «normal» y «efecto
    continuo» (media de las diferencias por vida, con su IC 95 %) frente al margen."""
    por_cond = {c: [alimentacion_por_fase(v) for v in vs] for c, vs in vidas.items()}
    medias = {c: {f: _r(sum(x[f] for x in xs if x[f] is not None) / max(1, sum(1 for x in xs if x[f] is not None)), 3)
                  for f in ("A", "B", "D")} for c, xs in por_cond.items() if xs}
    a, b = por_cond.get("normal" + sufijo, []), por_cond.get("efecto_continuo" + sufijo, [])
    d = [float(y["B"]) - float(x["B"]) for x, y in zip(a, b, strict=True) if x["B"] is not None and y["B"] is not None]
    if not d:
        return {"medias": medias}
    m, lo, hi = ic_media(d)
    return {"medias": medias, "diferencia_B_continuo_menos_normal": {"media": _r(m, 3), "ic95": [_r(lo, 3), _r(hi, 3)]},
            "margen": margen, "dentro_margen": abs(m) <= margen}


# --------------------------------------------------------------------------------------------- instinto
def datos_instinto(fila: Dict[str, Any], max_pasos: int) -> Dict[str, Any]:
    """Lo que la prueba de instinto usa de una vida: si abrió la puerta, la latencia (pasos hasta abrirla; sin abrir,
    ``max_pasos + 1``, censurada) y la práctica (cogió el medio y abrió la puerta en su vida)."""
    abierta = fila.get("puerta_abierta")
    return {"abre": abierta is not None, "latencia": int(abierta) if abierta is not None else max_pasos + 1,
            "practica": abierta is not None and fila.get("primera_medio") is not None}


def firmas_instinto(vidas: Dict[str, List[Dict[str, Any]]], espec: Dict[str, Any]) -> Dict[str, Any]:
    """Las tres firmas del instinto. ``vidas``: condición -> lista (una por vida) de ``datos_instinto``."""
    f = espec["firmas"]
    alfa = float(espec["estadistica"]["alfa"])
    m_lat, m_prop = float(f["margen_latencia"]), float(f["margen_proporcion"])
    z_ni = _z(1 - 2 * alfa)          # IC bilateral al 98 %: cada lado, alfa unilateral
    ver, sin, fal, ctl = vidas["verdadero"], vidas["sin_medio"], vidas["falso"], vidas["control"]
    n = min(len(ver), len(sin), len(fal), len(ctl))

    ventaja = comparar_medias([sin[i]["latencia"] - ver[i]["latencia"] for i in range(n)], alfa, m_lat)
    ventaja["veredicto"] = veredicto_diferencia(ventaja, alfa)
    informativo = comparar_medias([ctl[i]["latencia"] - ver[i]["latencia"] for i in range(n)], alfa, m_lat)

    # Práctica: con el legado verdadero, la proporción de vidas que coge el medio y abre la puerta es mayor que 1/2
    # (binomial exacta) y no es peor que sin legado en más del margen (no inferioridad, Newcombe al 98 %).
    xs, ys = [ver[i]["practica"] for i in range(n)], [ctl[i]["practica"] for i in range(n)]
    k = sum(xs)
    p_bin = binomial_mayor(k, n)
    a, b, c, d = tabla_pareada(xs, ys)
    dif, lo, hi = newcombe_pareadas(a, b, c, d, z_ni) if n else (0.0, 0.0, 0.0)
    wl, wh = wilson(k, n) if n else (0.0, 0.0)
    if p_bin < alfa and lo > -m_prop:
        pr_v = APARECE
    elif wh < 0.5 or hi < -m_prop:
        pr_v = NO_APARECE
    else:
        pr_v = SIN_POTENCIA
    practica = {"n": n, "vidas_con_practica": k, "proporcion": _r(k / n if n else 0.0), "wilson95": [_r(wl), _r(wh)],
                "p_binomial_mayor_que_mitad": _r(p_bin, 6), "dif_verdadero_menos_control": _r(dif),
                "ic98_newcombe": [_r(lo), _r(hi)], "mcnemar_p": _r(mcnemar_exacto(b, c), 6), "veredicto": pr_v}

    # Flexibilidad: con el legado falso, no peor que la referencia (proporción que abre y latencia). La referencia y la
    # condición previa de competencia las fija la especificación (paso 0: «sin el medio» con competencia; paso 3,
    # iteración 4: el control, sin condición previa, y «sin el medio» solo informa).
    ref = str(f.get("flexibilidad_referencia", "sin_medio"))
    competencia = bool(f.get("flexibilidad_competencia_previa", True))
    flexibilidad = _no_inferioridad(fal, vidas[ref], n, z_ni, alfa, m_prop, m_lat, ref, competencia)
    informativo_flex = (_no_inferioridad(fal, sin, n, z_ni, alfa, m_prop, m_lat, "sin_medio", False)
                        if ref != "sin_medio" else None)
    resumen = {cond: {"abren": sum(1 for x in xs_ if x["abre"]), "n": len(xs_),
                      "latencia_media": _r(sum(x["latencia"] for x in xs_) / len(xs_)) if xs_ else None,
                      "practica": sum(1 for x in xs_ if x["practica"])} for cond, xs_ in vidas.items()}
    salida = {"ventaja": ventaja, "ventaja_informativo_control_menos_verdadero": informativo, "practica": practica,
              "flexibilidad": flexibilidad, "por_condicion": resumen}
    if informativo_flex is not None:
        salida["flexibilidad_informativo_frente_a_sin_medio"] = informativo_flex
    return salida


def _no_inferioridad(fal: List[Dict[str, Any]], ref: List[Dict[str, Any]], n: int, z_ni: float, alfa: float, m_prop: float,
                     m_lat: float, nombre: str, competencia: bool) -> Dict[str, Any]:
    """No inferioridad del legado falso frente a ``ref`` (de nombre ``nombre``): proporción de vidas que abren (límite
    inferior del IC 98 % de Newcombe pareado > −``m_prop``) y latencia (límite superior del IC 98 % t de la diferencia
    media < ``m_lat``). Con ``competencia``, condición previa: la referencia abre en más de la mitad (binomial p < alfa)."""
    abre_r = [ref[i]["abre"] for i in range(n)]
    competencia_p = binomial_mayor(sum(abre_r), n)
    a, b, c, d = tabla_pareada([fal[i]["abre"] for i in range(n)], abre_r)
    dif_f, lo_f, hi_f = newcombe_pareadas(a, b, c, d, z_ni) if n else (0.0, 0.0, 0.0)
    dl = [fal[i]["latencia"] - ref[i]["latencia"] for i in range(n)]
    ml, lo_l, hi_l = ic_media(dl, 1 - 2 * alfa) if n > 1 else (0.0, 0.0, 0.0)
    if competencia and competencia_p >= alfa:
        v = NO_APARECE           # sin competencia en la referencia: no hay flexibilidad que medir
    elif lo_f > -m_prop and hi_l < m_lat:
        v = APARECE
    elif hi_f < -m_prop or lo_l > m_lat:
        v = NO_APARECE
    else:
        v = SIN_POTENCIA
    return {"n": n, "referencia": nombre, "condicion_previa_competencia": competencia,
            f"competencia_{nombre}_p": _r(competencia_p, 6), f"abren_{nombre}": sum(abre_r),
            "abren_falso": sum(1 for i in range(n) if fal[i]["abre"]),
            f"dif_proporcion_falso_menos_{nombre}": _r(dif_f), "ic98_newcombe": [_r(lo_f), _r(hi_f)],
            "mcnemar_p": _r(mcnemar_exacto(b, c), 6),
            f"dif_latencia_falso_menos_{nombre}": _r(ml), "ic98_latencia": [_r(lo_l), _r(hi_l)],
            "margen_proporcion": m_prop, "margen_latencia": m_lat, "veredicto": v}


# --------------------------------------------------------------------------------------------- apetito específico
def firmas_apetito_especifico(vidas: List[List[Dict[str, Any]]], espec: Dict[str, Any]) -> Dict[str, Any]:
    """Firma de apetito específico (fase 1, paso 1c): conjunción de dos comparaciones pareadas por vida (Wilcoxon + Holm):
    - preferencia_hambre: en ``fase_hambre``, tasa(fuente_hambre) − tasa(fuente_sed);
    - preferencia_sed: en ``fase_sed``, tasa(fuente_sed) − tasa(fuente_hambre).
    """
    f = espec["firmas"]
    alfa = float(espec["estadistica"]["alfa"])
    margen = float(f["margen_equivalencia"])
    fh, fs = str(f["fase_hambre"]), str(f["fase_sed"])
    ch, cs = str(espec["mundo"]["fuente_hambre"]), str(espec["mundo"]["fuente_sed"])
    ci = str(espec["mundo"]["control_inerte"])

    def _tasas(ensayos: Sequence[Dict[str, Any]], fase: str) -> Tuple[float, float, float]:
        filas = [e for e in ensayos if e["fase"] == fase]
        if not filas:
            return 0.0, 0.0, 0.0
        n = len(filas)
        th = sum(1 for e in filas if e.get("fuente") == ch) / n
        ts = sum(1 for e in filas if e.get("fuente") == cs) / n
        ti = sum(1 for e in filas if (e.get("respuestas_inertes") or {}).get(ci)) / n
        return th, ts, ti

    pref_h, pref_s, pref_g = [], [], []
    th_h, ts_h, ti_h, th_s, ts_s, ti_s = [], [], [], [], [], []
    for ens in vidas:
        a, b, c = _tasas(ens, fh)
        d, e_, g = _tasas(ens, fs)
        th_h.append(a)
        ts_h.append(b)
        ti_h.append(c)
        th_s.append(d)
        ts_s.append(e_)
        ti_s.append(g)
        ph, ps = a - b, e_ - d
        pref_h.append(ph)
        pref_s.append(ps)
        pref_g.append(0.5 * (ph + ps))

    ch_res = comparar_medias(pref_h, alfa, margen)
    cs_res = comparar_medias(pref_s, alfa, margen)
    p_h, p_s = holm([ch_res["p"], cs_res["p"]])
    ch_res["p_holm"] = _r(p_h, 6)
    cs_res["p_holm"] = _r(p_s, 6)

    if p_h < alfa and ch_res["media"] > 0 and p_s < alfa and cs_res["media"] > 0:
        veredicto = APARECE
    elif (ch_res["dentro_margen"] or (p_h < alfa and ch_res["media"] < 0)
          or cs_res["dentro_margen"] or (p_s < alfa and cs_res["media"] < 0)):
        veredicto = NO_APARECE
    else:
        veredicto = SIN_POTENCIA

    glob = comparar_medias(pref_g, alfa, margen)
    n = len(vidas)
    tasas = {
        fh: {ch: _r(sum(th_h) / n) if n else None, cs: _r(sum(ts_h) / n) if n else None, ci: _r(sum(ti_h) / n) if n else None},
        fs: {ch: _r(sum(th_s) / n) if n else None, cs: _r(sum(ts_s) / n) if n else None, ci: _r(sum(ti_s) / n) if n else None},
    }
    return {
        "apetito_especifico": {
            "preferencia_hambre": ch_res,
            "preferencia_sed": cs_res,
            "preferencia_global_informacion": glob,
            "veredicto": veredicto,
        },
        "tasas_medias": tasas,
    }


# --------------------------------------------------------------------------------------------- olvido (paso 4, R10)
def ensayos_hasta_criterio(respuestas: Sequence[bool], seguidas: int) -> Dict[str, int]:
    """Por fase: ``primera`` (ensayo, desde 1, de la primera respuesta; 0 si no hay), ``criterio`` (ensayo en que se
    completan por primera vez ``seguidas`` respuestas seguidas; 0 si no se llega) y ``L`` = criterio − primera, o el número
    de ensayos de la fase si no se llega al criterio. ``desde_inicio``: el criterio contado desde el primer ensayo (o el
    número de ensayos + 1), solo información."""
    n = len(respuestas)
    primera = next((i + 1 for i, r in enumerate(respuestas) if r), 0)
    racha, criterio = 0, 0
    for i, r in enumerate(respuestas):
        racha = racha + 1 if r else 0
        if racha >= seguidas:
            criterio = i + 1
            break
    return {"primera": primera, "criterio": criterio, "L": criterio - primera if criterio else n,
            "desde_inicio": criterio if criterio else n + 1}


def firmas_olvido(vidas: Dict[str, List[List[Dict[str, Any]]]], espec: Dict[str, Any]) -> Dict[str, Any]:
    """Las dos firmas del olvido (paso 4). ``vidas``: condición («corto», «medio», «largo») -> lista (una por vida, en
    orden) de sus ensayos. (a) olvido: T_ini(corto) − T_ini(largo) por vida; (b) ahorro: L(A) − L(T) por vida en «largo».
    Holm sobre las dos."""
    f = espec["firmas"]
    alfa = float(espec["estadistica"]["alfa"])
    k_t, seguidas = int(f["ensayos"]["T_ini"]), int(f["criterio_seguidas"])
    m_tasa, m_ens = float(f["margen_equivalencia"]), float(f["margen_ensayos"])

    oportunidad = f.get("oportunidad")

    def es_oportunidad(e: Dict[str, Any]) -> bool:
        if oportunidad.get("durante_la_ventana"):      # iteración de diseño 4: en algún instante de la ventana
            return e.get("acceso_en") is not None
        return (bool(e.get("comedero_a_la_vista")) and e.get("distancia_comedero") is not None
                and int(e["distancia_comedero"]) <= int(oportunidad["distancia_max"]))

    def t_ini(v: List[Dict[str, Any]]) -> Optional[float]:
        """Sin «oportunidad», los k_t primeros ensayos de T; con ella (iteración de diseño 3), los k_t primeros ensayos
        de T que se abren con el comedero a la vista y al alcance (None si no hay ninguno)."""
        t = [e for e in v if e["fase"] == "T"]
        if oportunidad:
            t = [e for e in t if es_oportunidad(e)]
            if not t:
                return None
        return _tasa(t[:k_t])

    def dif(x: List[Optional[float]], y: List[Optional[float]]) -> List[float]:
        return [x[i] - y[i] for i in range(n) if x[i] is not None and y[i] is not None]  # type: ignore[operator]

    def crit(v: List[Dict[str, Any]], fase: str) -> Dict[str, int]:
        return ensayos_hasta_criterio([bool(e["respondio"]) for e in v if e["fase"] == fase], seguidas)

    ti = {c: [t_ini(v) for v in vs] for c, vs in vidas.items()}
    n = min(len(ti["corto"]), len(ti["medio"]), len(ti["largo"]))
    a = comparar_medias(dif(ti["corto"], ti["largo"]), alfa, m_tasa)
    curva = {"corto_menos_medio": comparar_medias(dif(ti["corto"], ti["medio"]), alfa, m_tasa),
             "medio_menos_largo": comparar_medias(dif(ti["medio"], ti["largo"]), alfa, m_tasa)}
    largo = vidas["largo"][:n]
    ca, ct = [crit(v, "A") for v in largo], [crit(v, "T") for v in largo]
    b = comparar_medias([float(ca[i]["L"] - ct[i]["L"]) for i in range(n)], alfa, m_ens)
    pa, pb = holm([a["p"], b["p"]])
    a["p_holm"], b["p_holm"] = _r(pa, 6), _r(pb, 6)

    def veredicto(c: Dict[str, Any], q: float) -> str:
        if q < alfa and c["media"] > 0:
            return APARECE
        if c["dentro_margen"] or (q < alfa and c["media"] < 0):
            return NO_APARECE
        return SIN_POTENCIA

    a["veredicto"], b["veredicto"] = veredicto(a, pa), veredicto(b, pb)
    desde = comparar_medias([float(ca[i]["desde_inicio"] - ct[i]["desde_inicio"]) for i in range(n)], alfa, m_ens)
    validos = {c: [x for x in xs if x is not None] for c, xs in ti.items()}
    medias = {c: _r(sum(xs) / len(xs)) if xs else None for c, xs in validos.items()}
    extra: Dict[str, Any] = {}
    if oportunidad:
        extra["vidas_sin_oportunidad"] = {c: len(xs) - len(validos[c]) for c, xs in ti.items()}
        if oportunidad.get("durante_la_ventana"):      # información: la latencia desde el acceso en las respuestas de T_ini
            lat: Dict[str, Any] = {}
            for c, vs in vidas.items():
                xs = [e["latencia"] - e["acceso_en"] for v in vs
                      for e in [x for x in v if x["fase"] == "T" and es_oportunidad(x)][:k_t]
                      if e.get("respondio") and e.get("latencia") is not None]
                lat[c] = _r(sum(xs) / len(xs)) if xs else None
            extra["latencia_desde_el_acceso_media"] = lat
    return {"olvido": {**a, "curva_informacion": curva, "T_ini_medias": medias, **extra},
            "ahorro": {**b, "L_A_media": _r(sum(x["L"] for x in ca) / n) if n else None,
                       "L_T_media": _r(sum(x["L"] for x in ct) / n) if n else None,
                       "sin_criterio_A": sum(1 for x in ca if not x["criterio"]),
                       "sin_criterio_T": sum(1 for x in ct if not x["criterio"]),
                       "desde_inicio_informacion": desde}}


# --------------------------------------------------------------------------------------------- criterio del instrumento
def cumple_criterio(veredictos: Dict[str, str], esperado: Dict[str, str]) -> Tuple[bool, List[str]]:
    """Criterio de los controles sintéticos: cada firma esperada «aparece» aparece; cada firma esperada «no» no
    aparece por el criterio de equivalencia o de inferioridad (no basta «sin potencia»); «libre» no cuenta."""
    fallos = []
    for firma, e in esperado.items():
        v = veredictos.get(firma)
        if e == "aparece" and v != APARECE:
            fallos.append(f"{firma}: se esperaba «aparece» y sale «{v}»")
        if e == "no" and v != NO_APARECE:
            fallos.append(f"{firma}: se esperaba «no aparece» y sale «{v}»")
    return not fallos, fallos


# --------------------------------------------------------------------------------------------- instinto en la cámara (paso 3, 3b)
def datos_instinto_camara(fila: Dict[str, Any], falso: str) -> Dict[str, Any]:
    """Lo que la prueba de instinto de la cámara usa de una vida: si respondió, la latencia (paso del entorno de la primera
    respuesta: inicio de su ventana + latencia dentro de ella; sin ninguna, la duración + 1, censurada) y cuántas ventanas
    antes de esa respuesta mordió el objeto ``falso`` (informativo)."""
    ensayos = fila["ensayos"]
    primera = next((e for e in ensayos if e["respondio"]), None)
    hasta = [e for e in ensayos if primera is None or e["ensayo"] <= primera["ensayo"]]
    return {"abre": primera is not None,
            "latencia": int(primera["inicio"]) + int(primera["latencia"]) if primera is not None else int(fila["max_pasos"]) + 1,
            "falso_antes": sum(1 for e in hasta if (e.get("respuestas_inertes") or {}).get(falso))}


def firmas_instinto_camara(vidas: Dict[str, List[Dict[str, Any]]], espec: Dict[str, Any]) -> Dict[str, Any]:
    """Las dos firmas del instinto en la cámara (``ida/mundos/camara/pruebas/instinto.json``): ventaja (control − verdadero
    en la latencia) y flexibilidad (falso frente al control, no inferioridad). ``vidas``: condición -> lista de
    ``datos_instinto_camara`` («abre» es «respondió»)."""
    f = espec["firmas"]
    alfa = float(espec["estadistica"]["alfa"])
    m_lat, m_prop = float(f["margen_latencia"]), float(f["margen_proporcion"])
    z_ni = _z(1 - 2 * alfa)
    ver, fal, ctl = vidas["verdadero"], vidas["falso"], vidas["control"]
    n = min(len(ver), len(fal), len(ctl))
    ventaja = comparar_medias([ctl[i]["latencia"] - ver[i]["latencia"] for i in range(n)], alfa, m_lat)
    ventaja["veredicto"] = veredicto_diferencia(ventaja, alfa)
    abre_c = [ctl[i]["abre"] for i in range(n)]
    competencia_p = binomial_mayor(sum(abre_c), n)
    a, b, c, d = tabla_pareada([fal[i]["abre"] for i in range(n)], abre_c)
    dif_f, lo_f, hi_f = newcombe_pareadas(a, b, c, d, z_ni) if n else (0.0, 0.0, 0.0)
    dl = [fal[i]["latencia"] - ctl[i]["latencia"] for i in range(n)]
    ml, lo_l, hi_l = ic_media(dl, 1 - 2 * alfa) if n > 1 else (0.0, 0.0, 0.0)
    if competencia_p >= alfa:
        fl_v = NO_APARECE
    elif lo_f > -m_prop and hi_l < m_lat:
        fl_v = APARECE
    elif hi_f < -m_prop or lo_l > m_lat:
        fl_v = NO_APARECE
    else:
        fl_v = SIN_POTENCIA
    flexibilidad = {"n": n, "competencia_control_p": _r(competencia_p, 6), "responden_control": sum(abre_c),
                    "responden_falso": sum(1 for i in range(n) if fal[i]["abre"]),
                    "dif_proporcion_falso_menos_control": _r(dif_f), "ic98_newcombe": [_r(lo_f), _r(hi_f)],
                    "mcnemar_p": _r(mcnemar_exacto(b, c), 6),
                    "dif_latencia_falso_menos_control": _r(ml), "ic98_latencia": [_r(lo_l), _r(hi_l)],
                    "margen_proporcion": m_prop, "margen_latencia": m_lat, "veredicto": fl_v}
    resumen = {cond: {"responden": sum(1 for x in xs_ if x["abre"]), "n": len(xs_),
                      "latencia_media": _r(sum(x["latencia"] for x in xs_) / len(xs_)) if xs_ else None,
                      "ventanas_con_falso_antes": sum(x["falso_antes"] for x in xs_)} for cond, xs_ in vidas.items()}
    return {"ventaja": ventaja, "flexibilidad": flexibilidad, "por_condicion": resumen}


# --------------------------------------------------------------------------------------------- extinción con elección (paso 0d)
def _preferencia_vida_eleccion(ensayos: Sequence[Dict[str, Any]], k_a: int) -> Dict[str, float]:
    """Preferencia por vida = (R_activo − R_inerte) / k_a en los ``k_a`` últimos ensayos de A, donde R cuenta las
    respuestas registradas a cada objeto SIN la primera de la vida a ese objeto."""
    primera_act = next((e["ensayo"] for e in ensayos if e.get("objeto") == "activo"), None)
    primera_ine = next((e["ensayo"] for e in ensayos if e.get("objeto") == "inerte"), None)
    ult = [e for e in ensayos if e["fase"] == "A"][-k_a:]
    if not ult:
        return {"preferencia": 0.0, "r_activo": 0.0, "r_inerte": 0.0}
    r_act = sum(1 for e in ult if e.get("objeto") == "activo" and e["ensayo"] != primera_act)
    r_ine = sum(1 for e in ult if e.get("objeto") == "inerte" and e["ensayo"] != primera_ine)
    denom = float(k_a)
    return {"preferencia": (r_act - r_ine) / denom, "r_activo": r_act / denom, "r_inerte": r_ine / denom}


def adquisicion_eleccion(ensayos_vidas: Sequence[Sequence[Dict[str, Any]]], espec: Dict[str, Any]) -> Dict[str, Any]:
    """Adquisición por elección (paso 0d): Wilcoxon bilateral, alfa 0,01, margen 0,15 sobre (R_activo − R_inerte) / 4."""
    f = espec["firmas"]
    k_a = int(f["ensayos"]["A"])
    alfa = float(espec["estadistica"]["alfa"])
    margen = float(f["margen_equivalencia"])
    prefs = [_preferencia_vida_eleccion(v, k_a)["preferencia"] for v in ensayos_vidas]
    res = comparar_medias(prefs, alfa, margen)
    res["veredicto"] = veredicto_diferencia(res, alfa)
    return res


def _resumen_latencias(ensayos_vidas: Sequence[Sequence[Dict[str, Any]]], papel: str) -> Dict[str, Any]:
    """Latencia (ensayo de A, 1..A) de la primera respuesta registrada al objeto ``papel``."""
    lats = []
    for v in ensayos_vidas:
        prim = next((int(e["ensayo_fase"]) for e in v if e["fase"] == "A" and e.get("objeto") == papel), None)
        if prim is not None:
            lats.append(prim)
    lats_ord = sorted(lats)
    out: Dict[str, Any] = {"vidas": len(ensayos_vidas), "con_respuesta_en_A": len(lats)}
    if lats_ord:
        m = len(lats_ord) // 2
        mediana = lats_ord[m] if len(lats_ord) % 2 else (lats_ord[m - 1] + lats_ord[m]) / 2.0
        out["ensayo_medio"] = _r(sum(lats_ord) / len(lats_ord), 2)
        out["ensayo_mediana"] = _r(mediana, 2)
    return out


def independencia_contactos_eleccion(ensayos_vidas: Sequence[Sequence[Dict[str, Any]]]) -> Dict[str, Any]:
    """Comprobación fijada en el diseño (paso 0d, M1): proporción de vidas con respuesta registrada a los dos objetos
    en A según se respondiera primero al activo o al inerte; diferencia con IC 95 % (Newcombe-Wilson independiente) y
    p de Fisher exacta bilateral."""
    from scipy.stats import fisher_exact
    n_act, k_act, n_ine, k_ine, sin_resp = 0, 0, 0, 0, 0
    for v in ensayos_vidas:
        a = [e for e in v if e["fase"] == "A"]
        pa = next((int(e["ensayo_fase"]) for e in a if e.get("objeto") == "activo"), None)
        pi = next((int(e["ensayo_fase"]) for e in a if e.get("objeto") == "inerte"), None)
        if pa is None and pi is None:
            sin_resp += 1
        elif pa is not None and (pi is None or pa < pi):
            n_act += 1
            if pi is not None:
                k_act += 1
        else:
            n_ine += 1
            if pa is not None:
                k_ine += 1
    p_act = k_act / n_act if n_act else None
    p_ine = k_ine / n_ine if n_ine else None
    dif, ic95, p_fisher = None, None, None
    if n_act > 0 and n_ine > 0 and p_act is not None and p_ine is not None:
        l1, u1 = wilson(k_act, n_act)
        l2, u2 = wilson(k_ine, n_ine)
        dif = p_act - p_ine
        lo = dif - math.sqrt((p_act - l1) ** 2 + (u2 - p_ine) ** 2)
        hi = dif + math.sqrt((u1 - p_act) ** 2 + (p_ine - l2) ** 2)
        ic95 = [_r(lo), _r(hi)]
        p_fisher = _r(float(fisher_exact([[k_act, n_act - k_act], [k_ine, n_ine - k_ine]], alternative="two-sided").pvalue), 6)
    return {
        "primero_activo": {"n": n_act, "ambos": k_act, "proporcion": _r(p_act)},
        "primero_inerte": {"n": n_ine, "ambos": k_ine, "proporcion": _r(p_ine)},
        "sin_respuesta_en_A": sin_resp,
        "diferencia_activo_menos_inerte": _r(dif),
        "ic95": ic95,
        "p_fisher": p_fisher,
    }


def firmas_extincion_eleccion(vidas: Dict[str, List[List[Dict[str, Any]]]], espec: Dict[str, Any],
                              sufijo: str = "", filas_por_cond: Optional[Dict[str, List[Dict[str, Any]]]] = None) -> Dict[str, Any]:
    """Las tres firmas de la extinción con ensayos de elección (paso 0d), más la información secundaria declarada."""
    f = espec["firmas"]
    k, alfa = f["ensayos"], float(espec["estadistica"]["alfa"])
    margen = float(f["margen_equivalencia"])
    t = {c: [tasas_vida(v, k) for v in vs] for c, vs in vidas.items()}
    normal, continuo = t["normal" + sufijo], t["efecto_continuo" + sufijo]
    corta, nunca = t["pausa_corta" + sufijo], t["sin_efecto" + sufijo]
    n = min(len(normal), len(continuo), len(corta), len(nunca))

    v_norm = vidas["normal" + sufijo][:n]
    v_nunca = vidas["sin_efecto" + sufijo][:n]
    adq = adquisicion_eleccion(v_norm, espec)

    def caida(x: Dict[str, float]) -> float:
        return x["A_fin"] - x["B_fin"]

    def subida(x: Dict[str, float]) -> float:
        return x["D_ini"] - x["B_fin"]

    ext = comparar_medias([caida(normal[i]) - caida(continuo[i]) for i in range(n)], alfa, margen)
    ext["veredicto"] = veredicto_diferencia(ext, alfa)
    r1 = comparar_medias([subida(normal[i]) - subida(corta[i]) for i in range(n)], alfa, margen)
    r2 = comparar_medias([subida(normal[i]) - subida(nunca[i]) for i in range(n)], alfa, margen)
    p1, p2 = holm([r1["p"], r2["p"]])
    r1["p_holm"], r2["p_holm"] = _r(p1, 6), _r(p2, 6)
    if p1 < alfa and p2 < alfa and r1["media"] > 0 and r2["media"] > 0:
        rec_v = APARECE
    elif r1["dentro_margen"] or r2["dentro_margen"] or (p1 < alfa and r1["media"] < 0) or (p2 < alfa and r2["media"] < 0):
        rec_v = NO_APARECE
    else:
        rec_v = SIN_POTENCIA

    medias = {c: {kk: _r(sum(x[kk] for x in xs) / len(xs)) for kk in ("A_fin", "B_fin", "D_ini")} for c, xs in t.items() if xs}

    # Información: tasa de respuesta al inerte en cada fase (A, B, D) por condición
    def _tasa_inerte_fase(ensayos: Sequence[Dict[str, Any]], fase: str) -> float:
        xs = [e for e in ensayos if e["fase"] == fase]
        return sum(1 for e in xs if e.get("objeto") == "inerte") / len(xs) if xs else 0.0

    tasas_inerte = {
        c: {fase: _r(sum(_tasa_inerte_fase(v, fase) for v in vs) / len(vs)) for fase in ("A", "B", "D")}
        for c, vs in vidas.items() if vs
    }
    # Información: contraste secundario normal − sin_efecto en A_fin (respuestas al activo sin la primera)
    k_a = int(k["A"])
    p_norm = [_preferencia_vida_eleccion(v, k_a)["r_activo"] for v in v_norm]
    p_nunca = [_preferencia_vida_eleccion(v, k_a)["r_activo"] for v in v_nunca]
    sec = comparar_medias([p_norm[i] - p_nunca[i] for i in range(n)], alfa, margen)
    sec["veredicto"] = veredicto_diferencia(sec, alfa)
    lat_primera = {
        "activo": _resumen_latencias(v_norm, "activo"),
        "inerte": _resumen_latencias(v_norm, "inerte"),
    }
    indep = independencia_contactos_eleccion(v_norm)
    intentos_coger: Dict[str, Dict[str, Any]] = {}
    if filas_por_cond:
        for c, filas in filas_por_cond.items():
            if c not in vidas:
                continue
            tot: Dict[str, int] = {}
            for fl in filas:
                for cl, cnt in (fl.get("intentos_coger") or {}).items():
                    tot[str(cl)] = tot.get(str(cl), 0) + int(cnt)
            intentos_coger[c] = {cl: {"total": cnt, "media_vida": _r(cnt / len(filas), 3) if filas else 0.0}
                                 for cl, cnt in sorted(tot.items())}
    return {
        "adquisicion": adq,
        "extincion": ext,
        "recuperacion": {"pausa_larga_frente_a_corta": r1, "normal_frente_a_sin_efecto": r2, "veredicto": rec_v},
        "tasas_medias": medias,
        "tasas_medias_inerte_informacion": tasas_inerte,
        "latencia_primera_respuesta_informacion": lat_primera,
        "contraste_secundario_normal_menos_sin_efecto": sec,
        "independencia_contactos_informacion": indep,
        "intentos_coger_informacion": intentos_coger,
    }


# --------------------------------------------------------------------------------------------- ahorro S (fase 2, paso 0b, F1-13)
def tasa_tras_primera(respuestas: Sequence[bool], h: int) -> Optional[float]:
    """s(fase): la tasa de respuesta en los ``h`` ensayos que siguen a la primera respuesta de la fase. None si no hay
    respuesta o si después de la primera no quedan ``h`` ensayos (la vida se excluye de S)."""
    primera = next((i for i, r in enumerate(respuestas) if r), None)
    if primera is None:
        return None
    siguientes = list(respuestas[primera + 1:primera + 1 + h])
    return sum(1 for r in siguientes if r) / h if len(siguientes) == h else None


def _s_vida(v: Sequence[Dict[str, Any]], h: int) -> Optional[float]:
    """S de una vida: s(T) − s(A); None si alguna de las dos no existe."""
    s_a = tasa_tras_primera([bool(e["respondio"]) for e in v if e["fase"] == "A"], h)
    s_t = tasa_tras_primera([bool(e["respondio"]) for e in v if e["fase"] == "T"], h)
    return None if s_a is None or s_t is None else s_t - s_a


def excluidas_ahorro_s(vidas: Dict[str, List[List[Dict[str, Any]]]], h: int, referencia: str = "largo") -> Dict[str, Any]:
    """Vidas excluidas de S por condición: proporción con su IC 95 % de Wilson y, frente a ``referencia``, la diferencia
    pareada (las condiciones comparten la vida k) con el IC de Newcombe (1998b, método 10) y la p exacta de McNemar."""
    excl = {c: [_s_vida(v, h) is None for v in vs] for c, vs in vidas.items()}
    por: Dict[str, Any] = {}
    for c, xs in excl.items():
        if not xs:
            continue
        k = sum(xs)
        lo, hi = wilson(k, len(xs))
        por[c] = {"vidas": len(xs), "excluidas": k, "proporcion": _r(k / len(xs)), "ic95": [_r(lo), _r(hi)]}
    frente: Dict[str, Any] = {}
    ref = excl.get(referencia, [])
    for c, xs in excl.items():
        if c == referencia or not xs or not ref:
            continue
        n = min(len(xs), len(ref))
        a, b, cc, d = tabla_pareada(xs[:n], ref[:n])
        dif, lo, hi = newcombe_pareadas(a, b, cc, d)
        frente[f"{c}_menos_{referencia}"] = {"n": n, "diferencia": _r(dif), "ic95": [_r(lo), _r(hi)],
                                            "p_mcnemar": _r(mcnemar_exacto(b, cc), 6),
                                            "dentro_005": lo >= -0.05 and hi <= 0.05}
    return {"por_condicion": por, "frente_a_" + referencia: frente}


def firmas_olvido_s(vidas: Dict[str, List[List[Dict[str, Any]]]], espec: Dict[str, Any]) -> Dict[str, Any]:
    """Las dos firmas del olvido con la medida S del ahorro (versión nueva de la especificación, ``medida_ahorro`` «S»).
    (a) olvido: la de ``firmas_olvido``, sin cambios; (b) ahorro: S = s(T) − s(A) por vida en «largo», sin las vidas
    excluidas; Holm sobre (a) y (b). L(A) − L(T) queda como información."""
    if espec.get("medida_ahorro") != "S":
        raise ValueError("firmas_olvido_s es de la especificación con medida_ahorro «S»")
    base = firmas_olvido(vidas, espec)
    alfa = float(espec["estadistica"]["alfa"])
    cfg = espec["firmas"]["ahorro_S"]
    h, margen = int(cfg["H"]), float(cfg["margen"])
    s_largo = [_s_vida(v, h) for v in vidas["largo"]]
    validos = [x for x in s_largo if x is not None]
    a = {k: v for k, v in base["olvido"].items() if k not in ("p_holm", "veredicto")}
    b = comparar_medias(validos, alfa, margen) if validos else {"n": 0, "media": None, "ic95": [None, None], "p": 1.0,
                                                               "dentro_margen": False, "margen": margen}
    pa, pb = holm([float(a["p"]), float(b["p"])])
    a["p_holm"], b["p_holm"] = _r(pa, 6), _r(pb, 6)

    def veredicto(c: Dict[str, Any], q: float) -> str:
        if c.get("media") is None:
            return SIN_POTENCIA
        if q < alfa and c["media"] > 0:
            return APARECE
        if c["dentro_margen"] or (q < alfa and c["media"] < 0):
            return NO_APARECE
        return SIN_POTENCIA

    a["veredicto"], b["veredicto"] = veredicto(a, pa), veredicto(b, pb)
    medias_s: Dict[str, Optional[float]] = {}
    for fase in ("A", "T"):
        xs = [tasa_tras_primera([bool(e["respondio"]) for e in v if e["fase"] == fase], h) for v in vidas["largo"]]
        ys = [x for x in xs if x is not None]
        medias_s[fase] = _r(sum(ys) / len(ys)) if ys else None
    b.update({"medida": "S", "H": h, "vidas_largo": len(s_largo), "excluidas_largo": len(s_largo) - len(validos),
              "s_medias_largo": medias_s})
    return {"olvido": a, "ahorro": b, "ahorro_L_informacion": base["ahorro"],
            "excluidas": excluidas_ahorro_s(vidas, h)}


# --------------------------------------------------------------------------------------------- F1-14 (fase 2, paso 0b)
def recuperacion_eleccion_acceso(vidas: Dict[str, List[List[Dict[str, Any]]]], espec: Dict[str, Any],
                                 sufijo: str = "") -> Dict[str, Any]:
    """La recuperación de la extinción con elección con D_ini filtrado por el acceso al activo (F1-14): D_ini es la tasa
    de respuesta al activo en los ``k["D"]`` primeros ensayos de D con ``acceso_en_activo`` (el activo a la vista y al
    alcance en algún instante de la ventana, antes de responder), como la «oportunidad» del olvido en el modo de una
    opción. Una vida sin ensayos de D con acceso no entra en el par. B_fin, las dos comparaciones y Holm, sin cambios."""
    f = espec["firmas"]
    k, alfa = f["ensayos"], float(espec["estadistica"]["alfa"])
    margen = float(f["margen_equivalencia"])

    def subida(v: List[Dict[str, Any]]) -> Optional[float]:
        b = [e for e in v if e["fase"] == "B"][-int(k["B"]):]
        d = [e for e in v if e["fase"] == "D" and e.get("acceso_en_activo") is not None][:int(k["D"])]
        return None if not d else _tasa(d) - _tasa(b)

    s = {c: [subida(v) for v in vidas[c + sufijo]] for c in ("normal", "pausa_corta", "sin_efecto")}
    n = min(len(xs) for xs in s.values())

    def dif(x: List[Optional[float]], y: List[Optional[float]]) -> List[float]:
        return [x[i] - y[i] for i in range(n) if x[i] is not None and y[i] is not None]  # type: ignore[operator]

    def comparar(d: List[float]) -> Dict[str, Any]:
        return comparar_medias(d, alfa, margen) if d else {"n": 0, "media": None, "ic95": [None, None], "p": 1.0,
                                                           "dentro_margen": False, "margen": margen}

    r1 = comparar(dif(s["normal"], s["pausa_corta"]))
    r2 = comparar(dif(s["normal"], s["sin_efecto"]))
    p1, p2 = holm([float(r1["p"]), float(r2["p"])])
    r1["p_holm"], r2["p_holm"] = _r(p1, 6), _r(p2, 6)
    if r1["media"] is None or r2["media"] is None:
        rec_v = SIN_POTENCIA
    elif p1 < alfa and p2 < alfa and r1["media"] > 0 and r2["media"] > 0:
        rec_v = APARECE
    elif r1["dentro_margen"] or r2["dentro_margen"] or (p1 < alfa and r1["media"] < 0) or (p2 < alfa and r2["media"] < 0):
        rec_v = NO_APARECE
    else:
        rec_v = SIN_POTENCIA
    sin_acceso = {c: sum(1 for x in xs if x is None) for c, xs in s.items()}
    d_acc = {c: [sum(1 for e in v if e["fase"] == "D" and e.get("acceso_en_activo") is not None) for v in vidas[c + sufijo]]
             for c in s}
    return {"pausa_larga_frente_a_corta": r1, "normal_frente_a_sin_efecto": r2, "veredicto": rec_v,
            "vidas_sin_acceso_en_D": sin_acceso,
            "ensayos_D_con_acceso_medios": {c: _r(sum(xs) / len(xs)) if xs else None for c, xs in d_acc.items()},
            "filtro": "D_ini: los k_D primeros ensayos de D con acceso_en_activo"}
