"""Fase 3, paso 1b (encargo 47), parte A.1 y A.2: diagnóstico de las vidas de la pradera del encargo 44 (puerta D.4).

No son vidas nuevas: reproduce las vidas guardadas en ``datos/evaluacion/fase3_paso1/d4/datos`` (mismas semillas, mismo
código, rama en 26a106d2) con una sonda que además apunta la trayectoria y el motivo de la acción ganadora de cada
latido, y comprueba que cada vida reproducida coincide con la guardada (pasos, causa, caras, verbos). Para el buscador
guionizado (``diagnostico_piloto.BuscadorGuionizado``) corre el control en las mismas semillas (no es IdA).

Uso (desde la raíz):
    python datos/evaluacion/fase3_paso1b/diag_pradera.py ida <sin|con> <ablacion> <semilla> <salida.jsonl>
    python datos/evaluacion/fase3_paso1b/diag_pradera.py buscador <semilla> <salida.jsonl>
"""
from __future__ import annotations

import json
import os
import sys
import time
from typing import Any, Dict, List, Tuple

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
PASO1 = os.path.join(RAIZ, "datos", "evaluacion", "fase3_paso1")
sys.path.insert(0, RAIZ)
sys.path.insert(0, PASO1)
sys.path.insert(0, os.path.join(RAIZ, "datos", "evaluacion", "pradera", "piloto"))

from ablacion import aplicar, contar_caras  # noqa: E402
from medidas_paso1 import UMBRAL, SondaPaso1, medidas_vida, urgencia  # noqa: E402

from ida.core.latido import Organismo  # noqa: E402
from ida.mundos.pradera import MundoPradera  # noqa: E402
from ida.nucleo.azar import Azar  # noqa: E402
from ida.nucleo.linaje import Arquetipo  # noqa: E402
from ida.nucleo.memoria import Memoria  # noqa: E402
from ida.sistemas import crear_sistemas  # noqa: E402

LOBOS, REPOSICION, LONGITUD = 3, 60, 3000


def trayectoria(sonda: SondaPaso1) -> Dict[str, Any]:
    """Medidas de recorrido sobre los pasos despierta: desplazamiento, casillas distintas, repetición y nacimiento."""
    F = [dict(zip(SondaPaso1.COLUMNAS, f, strict=True)) for f in sonda.filas]
    pos = sonda.posiciones()
    env = sonda.env
    x0, y0 = pos[0]
    vistas = {pos[0]}
    movs = repetidos = 0
    max_neto = 0
    for i in range(len(F)):
        if pos[i + 1] != pos[i]:
            movs += 1
            if pos[i + 1] in vistas:
                repetidos += 1
            vistas.add(pos[i + 1])
            max_neto = max(max_neto, abs(pos[i + 1][0] - x0) + abs(pos[i + 1][1] - y0))
    despierta = sum(1 for f in F if not f["dormida"])
    # pasos hasta la primera vista del agua, y desplazamiento neto en los primeros 100 y 200 pasos
    vista = next((i for i, f in enumerate(F) if f["agua_vis"]), None)

    def neto(t: int) -> int:
        t = min(t, len(pos) - 1)
        return abs(pos[t][0] - x0) + abs(pos[t][1] - y0)

    # dirección: ¿se acerca al agua? dist_agua al final frente al nacer
    d_fin = env.dist_agua[pos[-1][0]][pos[-1][1]]
    return {"dist_agua_nacer": int(env.dist_agua[x0][y0]), "dist_agua_fin": int(d_fin),
            "dist_agua_min": int(min(env.dist_agua[p[0]][p[1]] for p in pos)),
            "pasos": len(F), "despierta": despierta, "movimientos": movs,
            "frac_mover_despierta": round(movs / despierta, 4) if despierta else None,
            "casillas_distintas": len(vistas), "repetidos": repetidos,
            "frac_repetidos": round(repetidos / movs, 4) if movs else None,
            "max_neto": max_neto, "neto_100": neto(100), "neto_200": neto(200),
            "primera_vista_agua": vista}


def comida_vista(sonda: SondaPaso1, motivos: List[Tuple[int, str, str]]) -> Dict[str, Any]:
    """A.2: pasos con bayas a la vista y hambre (u > 0,3), y qué hizo en ellos (acción del entorno y motivo ganador)."""
    F = [dict(zip(SondaPaso1.COLUMNAS, f, strict=True)) for f in sonda.filas]
    por_paso = {p: (v, m) for p, v, m in motivos}
    con_baya = [f for f in F if f["baya_vis"] and not f["dormida"]]
    con_hambre = [f for f in con_baya if urgencia(f["comida"]) > UMBRAL]
    acciones: Dict[str, int] = {}
    mot: Dict[str, int] = {}
    for f in con_hambre:
        acciones[f["accion"]] = acciones.get(f["accion"], 0) + 1
        vm = por_paso.get(f["paso"])
        if vm is not None:
            clave = f"{vm[0]}: {vm[1]}"
            mot[clave] = mot.get(clave, 0) + 1
    return {"pasos_baya_vis": len(con_baya), "pasos_baya_vis_hambre": len(con_hambre),
            "primer_paso_baya_vis": next((f["paso"] for f in F if f["baya_vis"]), None),
            "acciones_baya_hambre": acciones, "motivos_baya_hambre": mot}


def vida_ida(sem_vida: int, manual: bool) -> Dict[str, Any]:
    mundo = MundoPradera(lobos=LOBOS, reposicion=REPOSICION, longitud=LONGITUD, manual=manual)
    mundo.reiniciar(sem_vida)
    sonda = SondaPaso1(mundo)
    mem = Memoria(mundo.perfil.memoria)
    if manual:
        mem.aplicar_manual(mundo.manual())
    org = Organismo(mundo, crear_sistemas(), Arquetipo(), mem, Azar(sem_vida))
    org.ops_por_ms = 40.0
    caras: Dict[str, int] = {}
    verbos: Dict[str, int] = {}
    motivos: List[Tuple[int, str, str]] = []
    mot_nada: Dict[str, int] = {}

    def al_latir(o: Any, onda: Any) -> None:
        contar_caras(onda, caras)
        a = onda.reactiva.ef.get("Accion", {}).get("Accion")
        if a is not None:
            v = str(getattr(a.carga.get("verbo"), "value", a.carga.get("verbo")))
            verbos[v] = verbos.get(v, 0) + 1
            m = str(a.carga.get("motivo", ""))
            motivos.append((mundo.env.paso, v, m))
            env = mundo.env
            if not env.dormido and not env._hay_agua_en_ventana() and not env._hay_baya_en_ventana():
                clave = f"{v}: {m}"
                mot_nada[clave] = mot_nada.get(clave, 0) + 1

    org.vivir(20 * mundo.longitud, al_latir=al_latir)
    d = mundo.diagnostico()
    fila = medidas_vida(sonda, mundo.env.paso)
    fila.update({"sem_vida": sem_vida, "causa": d.get("causa_muerte"), "latidos_cortados": int(org.contadores["guillotinas"]),
                 "caras": caras, "verbos": verbos, "bayas": d.get("bayas_comidas"), "tragos": d.get("tragos_bebidos")})
    fila["tray"] = trayectoria(sonda)
    fila["comida"] = comida_vista(sonda, motivos)
    fila["motivos_sin_nada"] = mot_nada
    fila["posiciones"] = [list(p) for p in sonda.posiciones()]
    return fila


def vida_a2(sem_vida: int, manual: bool) -> Dict[str, Any]:
    """A.2, detalle: en cada latido despierta con bayas a la vista y hambre (u > 0,3), la acción ganadora, las caras
    anotadas con su impulso y las urgencias de sed y hambre del entorno."""
    mundo = MundoPradera(lobos=LOBOS, reposicion=REPOSICION, longitud=LONGITUD, manual=manual)
    mundo.reiniciar(sem_vida)
    mem = Memoria(mundo.perfil.memoria)
    if manual:
        mem.aplicar_manual(mundo.manual())
    org = Organismo(mundo, crear_sistemas(), Arquetipo(), mem, Azar(sem_vida))
    org.ops_por_ms = 40.0
    filas: List[Dict[str, Any]] = []

    def al_latir(o: Any, onda: Any) -> None:
        env = mundo.env
        if env.dormido or not env._hay_baya_en_ventana() or urgencia(env.comida) <= UMBRAL:
            return
        a = onda.reactiva.ef.get("Accion", {}).get("Accion")
        v = str(getattr(a.carga.get("verbo"), "value", a.carga.get("verbo"))) if a is not None else None
        atendidos = [p.carga.get("clase") for p in onda.ev("Objeto").values()]
        brutos = [p.carga.get("clase") for p in onda.ev("Exterocepcion").values() if p.rasgo("lugar") < 0.5]
        filas.append({"paso": env.paso, "accion": f"{v}: {a.carga.get('motivo', '')}" if a is not None else None,
                      "arbusto_atendido": int(any(str(c).startswith("arbusto") for c in atendidos)),
                      "arbusto_percibido": int(any(str(c).startswith("arbusto") for c in brutos)),
                      "rio_atendidos": sum(1 for c in atendidos if c == "rio"), "objetos_percibidos": len(brutos),
                      "caras": [(c["cara"], c["impulso"]) for c in onda.notas.get("caras", [])],
                      "u_sed": round(urgencia(env.agua), 3), "u_hambre": round(urgencia(env.comida), 3),
                      "agua_vis": int(env._hay_agua_en_ventana())})

    org.vivir(20 * mundo.longitud, al_latir=al_latir)
    return {"sem_vida": sem_vida, "pasos": mundo.env.paso, "causa": mundo.diagnostico().get("causa_muerte"),
            "bayas": mundo.diagnostico().get("bayas_comidas"), "latidos_baya_hambre": filas}


def vida_buscador(sem_vida: int) -> Dict[str, Any]:
    import diagnostico_piloto as piloto

    mundo = MundoPradera(lobos=LOBOS, reposicion=REPOSICION, longitud=LONGITUD, manual=False)
    mundo.reiniciar(sem_vida)
    sonda = SondaPaso1(mundo)
    guion = piloto.BuscadorGuionizado()
    while not mundo.terminado():
        mundo.ejecutar_primitivas([guion.decidir(mundo.observar())])
    fila = medidas_vida(sonda, mundo.env.paso)
    fila.update({"sem_vida": sem_vida, "causa": mundo.diagnostico().get("causa_muerte")})
    fila["tray"] = trayectoria(sonda)
    return fila


def main() -> None:
    if sys.argv[1] == "ida":
        manual_txt, ablacion, semilla, salida = sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
        if semilla not in (31, 32, 33):
            raise SystemExit("solo semillas de desarrollo")
        aplicar(ablacion)
        guardadas = {}
        ruta = os.path.join(PASO1, "d4", "datos", f"{manual_txt}_{ablacion}_{semilla}.jsonl")
        with open(ruta, encoding="utf-8") as f:
            for linea in f:
                g = json.loads(linea)
                guardadas[g["sem_vida"]] = g
        with open(salida, "w", encoding="utf-8") as out:
            for sem in sorted(guardadas):
                t0 = time.perf_counter()
                fila = vida_ida(sem, manual_txt == "con")
                g = guardadas[sem]
                fila["coincide"] = all(fila[k] == g[k] for k in ("pasos", "causa", "caras", "verbos", "bayas", "tragos"))
                fila.update({"manual": manual_txt, "ablacion": ablacion, "semilla": semilla})
                out.write(json.dumps(fila, ensure_ascii=False) + "\n")
                print(f"{manual_txt} {ablacion} {sem}: pasos={fila['pasos']} coincide={fila['coincide']} "
                      f"t={time.perf_counter() - t0:.1f}s", flush=True)
    elif sys.argv[1] == "a2":
        # a2 <sin|con> <ablacion> <fichero de la reproducción .jsonl> <salida.jsonl>: las vidas que beben y mueren de hambre
        manual_txt, ablacion, origen, salida = sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]
        aplicar(ablacion)
        with open(origen, encoding="utf-8") as f:
            sems = [g["sem_vida"] for g in map(json.loads, f) if g["bebio"] and g["causa"] == "hambre"]
        with open(salida, "w", encoding="utf-8") as out:
            for sem in sems:
                out.write(json.dumps(vida_a2(sem, manual_txt == "con"), ensure_ascii=False) + "\n")
        print("a2", origen, len(sems), flush=True)
    else:
        semilla, salida = int(sys.argv[2]), sys.argv[3]
        if semilla not in (31, 32, 33):
            raise SystemExit("solo semillas de desarrollo")
        with open(salida, "w", encoding="utf-8") as out:
            for k in range(100):
                fila = vida_buscador(semilla * 1000 + k)
                out.write(json.dumps(fila, ensure_ascii=False) + "\n")
        print("buscador", semilla, "hecho", flush=True)


if __name__ == "__main__":
    main()
