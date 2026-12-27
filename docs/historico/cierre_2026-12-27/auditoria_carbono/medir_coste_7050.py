"""Diagnóstico empírico ligero (< 30 s, 1 proceso, semilla 7050) de frecuencia real de los hallazgos en vidas de v2."""

from __future__ import annotations

import dataclasses
import json
import os
import sys
import time
from typing import Any, Dict

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from ida.core.latido import Organismo
from ida.core.memoria.valor_actos import SECCION, ValorActos
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.s1.reaccionar.valor_presente import SECCION_PELIGRO
from ida.sistemas import crear_sistemas

EQUILIBRADO = {
    "apertura": 0.5,
    "responsabilidad": 0.5,
    "neuroticismo": 0.5,
    "extraversion": 0.5,
    "umbral_miedo": 0.6,
}
SEMILLA = 7050
PLAZO = 40.0


def diagnosticar_pradera(n_linajes: int = 8, n_vidas: int = 15) -> Dict[str, Any]:
    from ida.mundos.pradera import MundoPradera

    m = MundoPradera(manual=False)
    m.perfil = dataclasses.replace(m.perfil, nucleo="v2")
    azar_base = Azar(SEMILLA)

    mordiscos_tot = 0
    mordiscos_sin_aprender_peligro = 0
    redespertar_forzado_a_dormir_junto_lobo = 0
    suenos_tot = 0
    suenos_r_negativa = 0
    suenos_sin_siento_cansancio = 0
    suenos_sobre_confort = 0
    sesgos_dormir_final: list[float] = []
    cortados = 0
    vidas_con_bloqueada_fantasma = 0

    for lin in range(1, n_linajes + 1):
        legado: Dict[str, Any] = {}
        for g in range(1, n_vidas + 1):
            az = azar_base.derivar(10000 * lin + g)
            m.reiniciar(az.semilla)
            mem = Memoria(m.perfil.memoria)
            if legado:
                mem.heredar(legado, m.perfil.mecanismos.tasa_herencia)
            org = Organismo(m, crear_sistemas(m.perfil), Arquetipo(linaje="Pradera", **EQUILIBRADO), mem, az)
            org.ops_por_ms = PLAZO

            va = next(c for c in org.memoria_core if isinstance(c, ValorActos))
            orig_td = va._td

            def spy_td(ctx: Any, sec: Any, acto: str, rasgos: list[str], r: float, sig: float, cortar: bool = False) -> float:
                nonlocal suenos_tot, suenos_r_negativa, suenos_sin_siento_cansancio
                if acto == "dormir":
                    suenos_tot += 1
                    if r < 0.0:
                        suenos_r_negativa += 1
                    if "siento:cansancio" not in rasgos:
                        suenos_sin_siento_cansancio += 1
                return orig_td(ctx, sec, acto, rasgos, r, sig, cortar)

            va._td = spy_td  # type: ignore[method-assign]
            rep_comp = next(c for c in org.sentir.componentes if c.__class__.__name__ == "Repertorio")
            pel = mem.seccion(SECCION_PELIGRO)

            mordiscos_prev = 0
            n_lobo_prev = float(pel.n.get("lobo", 0.0))
            desperto_por_mordisco_prev = False
            fantasma_en_vida = False

            while org.soma.esta_vivo and not m.terminado() and org.ciclo < 6000:
                estaba_dormido = m.env.dormido
                e_antes = m.env.energia
                onda = org.latir()

                # ¿Se eligió dormir con energía >= 6 (sobre confort 60)?
                if not estaba_dormido and onda.notas.get("elegido") == "dormir" and e_antes >= 6:
                    suenos_sobre_confort += 1

                # ¿En el latido tras despertar de un mordisco con energia=0 la obligó ineludible a dormirse junto al lobo?
                if desperto_por_mordisco_prev:
                    cerca = onda.ev("Repertorio")["repertorio"].carga["cerca"]
                    if "lobo" in cerca and onda.notas.get("ineludible") and onda.notas.get("elegido") == "dormir":
                        redespertar_forzado_a_dormir_junto_lobo += 1
                    desperto_por_mordisco_prev = False

                # Comprobar si en este latido el aprendizaje de ValorPresente registró el mordisco del latido previo
                n_lobo_ahora = float(pel.n.get("lobo", 0.0))
                if mordiscos_prev < int(m.env.registro["mordiscos_recibidos"]):
                    # Acaba de ocurrir un mordisco en Actuar de este latido; se aprenderá en el siguiente latido (o al morir)
                    if estaba_dormido and not m.env.dormido and m.env.salud > 0:
                        desperto_por_mordisco_prev = True

                # Bloqueadas fantasma: en casillas vistas actuales, transitable en el entorno pero aún en rep_comp.bloqueadas
                if not m.env.dormido and not fantasma_en_vida:
                    yo = onda.ev("Propiocepcion")["yo"]
                    cas_vis = (yo.carga.get("cuerpo") or {}).get("casillas") or {}
                    aqui = m.odometria.posicion
                    for p in list(rep_comp.bloqueadas):
                        if p in cas_vis and abs(p[0] - aqui[0]) + abs(p[1] - aqui[1]) >= 2:
                            real_p = (m.env.pos[0] + (p[0] - aqui[0]), m.env.pos[1] + (p[1] - aqui[1]))
                            if m.env.es_transitable(real_p):
                                fantasma_en_vida = True
                                break

                mordiscos_prev = int(m.env.registro["mordiscos_recibidos"])

            if not org.soma.esta_vivo:
                org._aprender_ultimo()
            elif m.terminado():
                org._aprender_ultimo()

            mordiscos_vida = int(m.env.registro["mordiscos_recibidos"])
            contactos_ganados = int(round(float(pel.n.get("lobo", 0.0)) - n_lobo_prev))
            # Nota: contactos_ganados incluye contactos sin mordisco, pero si mordiscos_vida > contactos_ganados
            # al menos (mordiscos_vida - contactos_ganados) mordiscos no se registraron jamás; medimos mejor exacto abajo.
            mordiscos_tot += mordiscos_vida
            if contactos_ganados < mordiscos_vida:
                mordiscos_sin_aprender_peligro += mordiscos_vida - contactos_ganados
            if fantasma_en_vida:
                vidas_con_bloqueada_fantasma += 1

            cortados += int(org.contadores["guillotinas"])
            legado = mem.legado(org.ciclo)
            if g == n_vidas:
                sesgos_dormir_final.append(round(mem.seccion(SECCION).peso("dormir", "sesgo"), 4))

    return {
        "vidas": n_linajes * n_vidas,
        "cortados": cortados,
        "suenos_totales": suenos_tot,
        "suenos_r_negativa": suenos_r_negativa,
        "pct_suenos_r_negativa": round(100.0 * suenos_r_negativa / max(1, suenos_tot), 1),
        "suenos_sin_siento_cansancio": suenos_sin_siento_cansancio,
        "suenos_sobre_confort_60": suenos_sobre_confort,
        "dormir_sesgo_gen15_media": round(sum(sesgos_dormir_final) / max(1, len(sesgos_dormir_final)), 4),
        "dormir_sesgo_gen15": sesgos_dormir_final,
        "mordiscos_totales": mordiscos_tot,
        "mordiscos_cota_inf_sin_contacto": mordiscos_sin_aprender_peligro,
        "redespertar_forzado_a_dormir_junto_lobo": redespertar_forzado_a_dormir_junto_lobo,
        "vidas_con_bloqueada_fantasma": vidas_con_bloqueada_fantasma,
    }


def diagnosticar_mordiscos_sueno_pradera(n_linajes: int = 8, n_vidas: int = 15) -> Dict[str, Any]:
    """Cuenta con exactitud cada mordisco de lobo en Pradera y si ``Peligro.contacto`` recibió ``'lobo'`` por él."""
    from ida.mundos.pradera import MundoPradera

    m = MundoPradera(manual=False)
    m.perfil = dataclasses.replace(m.perfil, nucleo="v2")
    azar_base = Azar(SEMILLA)

    mordiscos_despierta = 0
    mordiscos_dormida = 0
    mordiscos_dormida_aprendidos = 0
    mordiscos_despierta_aprendidos = 0

    for lin in range(1, n_linajes + 1):
        legado: Dict[str, Any] = {}
        for g in range(1, n_vidas + 1):
            az = azar_base.derivar(10000 * lin + g)
            m.reiniciar(az.semilla)
            mem = Memoria(m.perfil.memoria)
            if legado:
                mem.heredar(legado, m.perfil.mecanismos.tasa_herencia)
            org = Organismo(m, crear_sistemas(m.perfil), Arquetipo(linaje="Pradera", **EQUILIBRADO), mem, az)
            org.ops_por_ms = PLAZO
            pel = mem.seccion(SECCION_PELIGRO)
            orig_contacto = pel.contacto
            aprendio_lobo_en_este_paso = [False]

            def spy_contacto(clases: Any, dano: float, orig: Any = orig_contacto) -> None:
                if dano > 0.0 and "lobo" in clases:
                    aprendio_lobo_en_este_paso[0] = True
                return orig(clases, dano)

            pel.contacto = spy_contacto  # type: ignore[method-assign]
            pendiente_dormida: bool | None = None

            while org.soma.esta_vivo and not m.terminado() and org.ciclo < 6000:
                aprendio_lobo_en_este_paso[0] = False
                m_antes = int(m.env.registro["mordiscos_recibidos"])
                estaba_dormida = m.env.dormido
                org.latir()
                if pendiente_dormida is not None:
                    # Si sigue dormida, aún no llamó a contacto (y ya machacó previo[0]); solo al no estar dormida corre.
                    if pendiente_dormida:
                        if aprendio_lobo_en_este_paso[0]:
                            mordiscos_dormida_aprendidos += 1
                    else:
                        if aprendio_lobo_en_este_paso[0]:
                            mordiscos_despierta_aprendidos += 1
                    pendiente_dormida = None
                if int(m.env.registro["mordiscos_recibidos"]) > m_antes:
                    if estaba_dormida:
                        mordiscos_dormida += 1
                        pendiente_dormida = True
                    else:
                        mordiscos_despierta += 1
                        pendiente_dormida = False

            if not org.soma.esta_vivo and pendiente_dormida is not None:
                aprendio_lobo_en_este_paso[0] = False
                org._aprender_ultimo()
                if pendiente_dormida and aprendio_lobo_en_este_paso[0]:
                    mordiscos_dormida_aprendidos += 1
                elif not pendiente_dormida and aprendio_lobo_en_este_paso[0]:
                    mordiscos_despierta_aprendidos += 1

            legado = mem.legado(org.ciclo)

    return {
        "mordiscos_despierta": mordiscos_despierta,
        "mordiscos_despierta_aprendidos": mordiscos_despierta_aprendidos,
        "mordiscos_dormida": mordiscos_dormida,
        "mordiscos_dormida_aprendidos": mordiscos_dormida_aprendidos,
        "mordiscos_dormida_perdidos": mordiscos_dormida - mordiscos_dormida_aprendidos,
    }


def diagnosticar_minimo(n_linajes: int = 8, n_vidas: int = 20) -> Dict[str, Any]:
    from ida.mundos.minimo import MundoMinimo

    m = MundoMinimo()
    m.perfil = dataclasses.replace(m.perfil, nucleo="v2")
    azar_base = Azar(SEMILLA)

    despertares_ciegos = 0
    ineludible_con_alarma = 0
    mordiscos_al_dormirse_perdidos = 0
    latidos_tot = 0
    cortados = 0

    for lin in range(1, n_linajes + 1):
        legado: Dict[str, Any] = {}
        for g in range(1, n_vidas + 1):
            az = azar_base.derivar(10000 * lin + g)
            m.reiniciar(az.semilla)
            mem = Memoria(m.perfil.memoria)
            if legado:
                mem.heredar(legado, m.perfil.mecanismos.tasa_herencia)
            org = Organismo(m, crear_sistemas(m.perfil), Arquetipo(linaje="Minimo", **EQUILIBRADO), mem, az)
            org.ops_por_ms = PLAZO

            for _ in range(1000):
                if not org.soma.esta_vivo or m.terminado():
                    break
                vit_antes_actuar = org.soma.vitalidad
                onda = org.latir()
                latidos_tot += 1
                if onda.notas.get("despierta") is not None and not onda.ev("ValorActo"):
                    despertares_ciegos += 1
                if onda.notas.get("ineludible"):
                    pel = max(
                        (p.rasgo("peligro") * p.rasgo("proximidad") for p in onda.ev("Exterocepcion").values()),
                        default=0.0,
                    )
                    if pel >= 0.6 or org.soma.alimentacion <= org.soma.HAMBRE_CRITICA:
                        ineludible_con_alarma += 1
                acc = onda.ef("Accion").get("Accion")
                if acc is not None and (acc.carga.get("origen") or {}).get("acto") == "dormir":
                    if float((acc.carga.get("delta") or {}).get("vitalidad", 0.0)) < 0.0 and org.soma.dormido:
                        mordiscos_al_dormirse_perdidos += 1
            if not org.soma.esta_vivo:
                org._aprender_ultimo()
            cortados += int(org.contadores["guillotinas"])
            legado = mem.legado(org.ciclo)

    return {
        "vidas": n_linajes * n_vidas,
        "latidos": latidos_tot,
        "cortados": cortados,
        "despertares_ciegos_valor_0": despertares_ciegos,
        "ineludible_forzado_en_alarma": ineludible_con_alarma,
        "mordiscos_al_dormirse_perdidos": mordiscos_al_dormirse_perdidos,
    }


def diagnosticar_keycorridor(n_linajes: int = 6, n_vidas: int = 20) -> Dict[str, Any]:
    from ida.mundos.minigrid import MundoMiniGrid

    m = MundoMiniGrid(entorno="MiniGrid-KeyCorridorS3R2-v0", contrato=2)
    m.perfil = dataclasses.replace(m.perfil, nucleo="v2")
    azar_base = Azar(SEMILLA)

    vidas_puerta_en_pasables = 0
    cierres_de_puerta_ya_abierta = 0
    pasos_td = 0
    cortes_watkins = 0
    cortados = 0

    for lin in range(1, n_linajes + 1):
        legado: Dict[str, Any] = {}
        for g in range(1, n_vidas + 1):
            az = azar_base.derivar(10000 * lin + g)
            m.reiniciar(az.semilla)
            mem = Memoria(m.perfil.memoria)
            if legado:
                mem.heredar(legado, m.perfil.mecanismos.tasa_herencia)
            org = Organismo(m, crear_sistemas(m.perfil), Arquetipo(linaje="KC", **EQUILIBRADO), mem, az)
            org.ops_por_ms = PLAZO
            rep_comp = next(c for c in org.sentir.componentes if c.__class__.__name__ == "Repertorio")
            va = next(c for c in org.memoria_core if isinstance(c, ValorActos))
            orig_td = va._td

            def spy_td(ctx: Any, sec: Any, acto: str, rasgos: list[str], r: float, sig: float, cortar: bool = False) -> float:
                nonlocal pasos_td, cortes_watkins
                pasos_td += 1
                if cortar:
                    cortes_watkins += 1
                return orig_td(ctx, sec, acto, rasgos, r, sig, cortar)

            va._td = spy_td  # type: ignore[method-assign]
            vio_pasable = False

            while org.soma.esta_vivo and not m.terminado() and org.ciclo < 3000:
                # Estado de puertas antes del latido
                grid = m._base.grid
                abiertas_antes = {
                    (x, y)
                    for x in range(grid.width)
                    for y in range(grid.height)
                    for o in [grid.get(x, y)]
                    if o is not None and o.type == "door" and o.is_open
                }
                onda = org.latir()
                if "puerta" in rep_comp.pasables:
                    vio_pasable = True
                acc = onda.ef("Accion").get("Accion")
                if acc is not None and (acc.carga.get("origen") or {}).get("acto") == "usar:puerta":
                    abiertas_despues = {
                        (x, y)
                        for x in range(grid.width)
                        for y in range(grid.height)
                        for o in [grid.get(x, y)]
                        if o is not None and o.type == "door" and o.is_open
                    }
                    if len(abiertas_despues) < len(abiertas_antes):
                        cierres_de_puerta_ya_abierta += 1

            if m.terminado() or not org.soma.esta_vivo:
                org._aprender_ultimo()
            if vio_pasable:
                vidas_puerta_en_pasables += 1
            cortados += int(org.contadores["guillotinas"])
            legado = mem.legado(org.ciclo)

    m.cerrar()
    return {
        "vidas": n_linajes * n_vidas,
        "cortados": cortados,
        "vidas_con_puerta_en_pasables": vidas_puerta_en_pasables,
        "cierres_de_puerta_ya_abierta": cierres_de_puerta_ya_abierta,
        "pasos_td": pasos_td,
        "cortes_watkins": cortes_watkins,
        "pct_cortes_watkins": round(100.0 * cortes_watkins / max(1, pasos_td), 1),
    }


def main() -> None:
    t0 = time.perf_counter()
    res = {
        "semilla": SEMILLA,
        "pradera": diagnosticar_pradera(n_linajes=2, n_vidas=4),
        "pradera_mordiscos": diagnosticar_mordiscos_sueno_pradera(n_linajes=2, n_vidas=4),
        "minimo": diagnosticar_minimo(n_linajes=3, n_vidas=6),
        "keycorridor_s3r2": diagnosticar_keycorridor(n_linajes=3, n_vidas=6),
    }
    res["segundos"] = round(time.perf_counter() - t0, 2)
    ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultados_7050.json")
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
