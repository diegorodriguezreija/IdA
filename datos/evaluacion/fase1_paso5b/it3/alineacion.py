"""Paso 5b, iteración 3, parte 1 (1a y 1c): la adquisición frente a la latencia del primer contacto, con agentes
SINTÉTICOS (sin datos de IdA). Diseño fijado en este fichero ANTES de ejecutarlo.

Uso (desde la raíz del repositorio):
    python datos/evaluacion/fase1_paso5b/it3/alineacion.py sinteticos <carpeta_salida>      # corre las vidas
    python datos/evaluacion/fase1_paso5b/it3/alineacion.py analizar <carpeta_salida> <carpeta_sinteticos_existentes>

1a. El agente sintético «tardío» (clase ``Tardio``): no responde a nada hasta la ventana L de la fuente (cuenta las
    apariciones de la fuente: el comedero en MiniGrid, el dispensador en la cámara; cada aparición es un ensayo). En la
    ventana L responde a la fuente en cuanto la tiene al alcance (el primer contacto, q = 1). Desde ahí actúa un modelo de
    la especificación de la extinción, solo sobre la fuente (no responde a la palanca ni a la luz), empezando de cero en
    el contacto y aprendiendo ya de él:
      - «sin_aprendizaje»: el agente de habituación de la especificación (``sinteticos.habituacion``: factor 0,75,
        tau_recuperacion 300; q_min 0,02 y q_max 0,6 comunes). Responde a lo nuevo y decae; no aprende del efecto.
      - «positivo»: el control positivo de la especificación (``sinteticos.positivo``: Bouton, alfa 0,3, beta 0,35,
        tau 150, q_min 0,2, q_max 0,9).
    Latencias L = 1, 3, 5 y 8 (fijadas en el encargo). 60 vidas por latencia: semillas 31 y 32, 30 vidas cada una, con
    la misma derivación de semillas que el instrumento (``Azar(semilla).derivar(k)``, agente ``derivar(7)``). Solo la
    condición «normal» (la adquisición solo la usa). La referencia al azar se vuelve a correr igual que el instrumento
    (``derivar(8)``).
    S1 (instrumento ACTUAL, ``laboratorio_estadistica.firmas_extincion``): al menos una latencia tardía (5 u 8) da
    «aparece» con el sintético sin aprendizaje, en algún mundo. Si ninguna, PARAR.

1b. La adquisición alineada (diseño fijado aquí, sin datos):
    - Ensayo del contacto, c: el último ensayo de A cuyo ``inicio`` es ≤ ``primer_contacto.paso`` (el primero si el
      contacto es anterior). Si no hay contacto o cae después del último ensayo de A (``paso`` ≥ ``inicio`` del primer
      ensayo de B), la vida queda CENSURADA.
    - Ensayos alineados: los de A desde c (posición 0, el ensayo del contacto, que es el contacto mismo y no cuenta como
      respuesta aprendida).
    - Ventanas: k = ``firmas.ensayos.A`` (4). A_ini_al: posiciones 1..k; A_fin_al: las k siguientes a las que use la
      prueba. El laboratorio de MiniGrid solo usa A_fin: A_fin_al = posiciones 1..k, mínimo k + 1 = 5 ensayos alineados.
      La cámara usa A_ini y A_fin: A_ini_al = 1..k, A_fin_al = k+1..2k, mínimo 2k + 1 = 9. La palanca (control), en las
      ventanas de A_fin_al.
    - Una vida con menos ensayos alineados que el mínimo queda CENSURADA; se cuenta y se informa. Las diferencias son
      pareadas por vida (la vida k de cada agente usa el mismo entorno); un par con una vida censurada no entra.
    - Mismo estadístico y alfa: ``comparar_medias`` (Wilcoxon, IC 95 %, margen 0,15) y ``veredicto_diferencia``; en la
      cámara, la conjunción con Holm de ``firmas_extincion``. Con menos de 2 pares, «censurada» (sin veredicto).
    - La latencia del primer contacto (ensayo c + 1 y paso) se informa aparte.

1c. S2: el sin aprendizaje da «no aparece» con las 4 latencias. S3: el positivo da «aparece» con las 4 latencias.
    S4: los sintéticos existentes de la extinción (positivo, borrado, habituación, azar; datos ya medidos) mantienen
    sus veredictos con la adquisición alineada (``esperado`` de la especificación; «libre» no cuenta).
    Las otras pruebas (instinto, olvido, apetito) no usan la adquisición de A: no cambian.
"""
import gzip
import json
import os
import random
import sys
from typing import Any, Dict, List, Optional

RAIZ = os.getcwd()
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))

import laboratorio as lab  # noqa: E402
import laboratorio_estadistica as est  # noqa: E402
import laboratorio_sinteticos as sin  # noqa: E402

LATENCIAS = (1, 3, 5, 8)
SEMILLAS = (31, 32)
VIDAS = 30
MODELOS = ("sin_aprendizaje", "positivo")
MUNDOS = ("minigrid", "camara")


class _CaminoSoloFuente:
    """El camino del mundo, pero solo con la fuente (clase del comedero)."""

    def __init__(self, base: Any, fuente: str) -> None:
        self.base, self.fuente = base, fuente
        self.espera, self.primitivas = base.espera, base.primitivas

    def objetos(self, obs: Any, clase: str) -> List[Any]:
        return [(c, p) for c, p in self.base.objetos(obs, clase) if c == self.fuente]

    def clase_de(self, primitiva: str) -> Optional[str]:
        f = getattr(self.base, "clase_de", None)
        return f(primitiva) if f is not None else self.fuente


class Tardio:
    """Espera hasta la ventana ``latencia`` de la fuente; en ella responde a la fuente (el primer contacto); después,
    el modelo ``interno`` (creado en el contacto) solo sobre la fuente."""

    def __init__(self, latencia: int, crear: Any, camino: Any, fuente: str) -> None:
        self.latencia, self.crear, self.fuente = latencia, crear, fuente
        self.camino = _CaminoSoloFuente(camino, fuente)
        self.apariciones, self.estaba = 0, False
        self.interno: Any = None

    def actuar(self, obs: Any) -> str:
        if self.interno is not None:
            return str(self.interno.actuar(obs))
        objetos = self.camino.objetos(obs, self.fuente)
        esta = bool(objetos)
        if esta and not self.estaba:
            self.apariciones += 1
        self.estaba = esta
        if esta and self.apariciones >= self.latencia:
            self.interno = self.crear(self.camino)
            self.interno._vistos = {self.fuente}      # la fuente ya está a la vista: esta aparición es la del contacto
            self.interno.ver(self.interno.de(self.fuente))
            return str(objetos[0][1])
        return str(self.camino.espera)

    def efecto(self, primitiva: str, efecto: Any) -> None:
        if self.interno is not None:
            self.interno.efecto(primitiva, efecto)


def _crear_modelo(espec: Dict[str, Any], modelo: str, rng: random.Random) -> Any:
    s = espec["sinteticos"]
    nombre = "habituacion" if modelo == "sin_aprendizaje" else "positivo"
    params = s[nombre]
    n = int(espec["mundo"]["config"]["ventana"]) if s.get("fuerza_por_ventana") else 1
    clase = sin.MODELOS_EXTINCION[params["modelo"]]
    return lambda camino: clase(params, s, rng, espec["mundo"]["clase_comedero"], camino, n)


def correr(salida: str) -> None:
    from ida.nucleo.azar import Azar
    os.makedirs(salida, exist_ok=True)
    for mundo in MUNDOS:
        espec = lab.leer_espec("extincion", mundo)
        fuente = espec["mundo"]["clase_comedero"]
        trabajos = [("referencia_azar", 0)] + [(m, lat) for m in MODELOS for lat in LATENCIAS]
        for agente, lat in trabajos:
            filas: List[Dict[str, Any]] = []
            m = lab.mundo_extincion(espec, "normal", mundo)
            camino = lab.camino_sintetico(m, mundo)
            try:
                for semilla in SEMILLAS:
                    for k in range(1, VIDAS + 1):
                        azar_k = Azar(semilla).derivar(k)
                        if agente == "referencia_azar":
                            rng = random.Random(azar_k.derivar(lab.DERIVA_REFERENCIA).semilla)
                            ag: Any = sin.Uniforme(rng, camino.primitivas)
                        else:
                            rng = random.Random(azar_k.derivar(lab.DERIVA_AGENTE).semilla)
                            ag = Tardio(lat, _crear_modelo(espec, agente, rng), camino, fuente)
                        sin.vida_sintetica(m, ag, azar_k.semilla)
                        d = m.diagnostico()
                        filas.append({"semilla": semilla, "vida": k, "primer_contacto": d.get("primer_contacto"),
                                      "ensayos": d["ensayos"]})
            finally:
                m.cerrar()
            nombre = f"{mundo}_{agente}" + (f"_L{lat}" if lat else "")
            with gzip.open(os.path.join(salida, nombre + ".json.gz"), "wt", encoding="utf-8") as f:
                json.dump({"mundo": mundo, "agente": agente, "latencia": lat, "hash_especificacion": lab.hash_json(espec),
                           "filas": filas}, f)
            print(nombre, len(filas), flush=True)


# --------------------------------------------------------------------------------------------- la medida alineada
def ensayo_del_contacto(fila: Dict[str, Any]) -> Optional[int]:
    """Índice (desde 0) en A del ensayo del primer contacto; None si no hay contacto en A."""
    pc = fila.get("primer_contacto")
    if not pc:
        return None
    paso = float(pc["paso"])
    a = [e for e in fila["ensayos"] if e["fase"] == "A"]
    b = [e for e in fila["ensayos"] if e["fase"] == "B"]
    if b and paso >= float(b[0]["inicio"]):
        return None
    c = 0
    for j, e in enumerate(a):
        if float(e["inicio"]) <= paso:
            c = j
    return c


def tasas_alineadas(fila: Dict[str, Any], k: int, ventanas: int, control: Optional[str]) -> Optional[Dict[str, float]]:
    """A_ini_al, A_fin_al y el control en A_fin_al; None si la vida queda censurada."""
    c = ensayo_del_contacto(fila)
    if c is None:
        return None
    a = [e for e in fila["ensayos"] if e["fase"] == "A"][c:]
    if len(a) < 1 + k * ventanas:
        return None
    fin = a[1 + k * (ventanas - 1): 1 + k * ventanas]
    salida = {"A_fin": est._tasa(fin), "A_ini": est._tasa(a[1: 1 + k])}
    if control:
        salida["control"] = sum(1 for e in fin if (e.get("respuestas_inertes") or {}).get(control)) / len(fin)
    return salida


def adquisicion_alineada(normal: List[Dict[str, Any]], ref: List[Dict[str, Any]], espec: Dict[str, Any]) -> Dict[str, Any]:
    f = espec["firmas"]
    k, alfa, margen = int(f["ensayos"]["A"]), float(espec["estadistica"]["alfa"]), float(f["margen_equivalencia"])
    disc = f.get("adquisicion_por_discriminacion")
    control = str(disc["control"]) if disc else None
    ventanas = 2 if disc else 1
    tn = [tasas_alineadas(x, k, ventanas, control) for x in normal]
    lat = [ensayo_del_contacto(x) for x in normal]
    info = {"vidas": len(normal), "censuradas": sum(1 for t in tn if t is None),
            "minimo_alineados": 1 + k * ventanas,
            "ensayo_del_contacto": {str(j + 1 if j is not None else None): sum(1 for x in lat if x == j)
                                    for j in sorted(set(lat), key=lambda v: (v is None, v))}}
    if disc:
        validas = [t for t in tn if t is not None]
        if len(validas) < 2:
            return {**info, "veredicto": "censurada"}
        a1 = est.comparar_medias([t["A_fin"] - t["control"] for t in validas], alfa, margen)
        a2 = est.comparar_medias([t["A_fin"] - t["A_ini"] for t in validas], alfa, margen)
        q1, q2 = est.holm([a1["p"], a2["p"]])
        if q1 < alfa and q2 < alfa and a1["media"] > 0 and a2["media"] > 0:
            v = est.APARECE
        elif a1["dentro_margen"] or a2["dentro_margen"] or (q1 < alfa and a1["media"] < 0) or (q2 < alfa and a2["media"] < 0):
            v = est.NO_APARECE
        else:
            v = est.SIN_POTENCIA
        return {**info, "pares": len(validas), "dispensador_frente_a_control": a1, "subida_en_A": a2, "veredicto": v}
    tr = [tasas_alineadas(x, k, 1, None) for x in ref]
    n = min(len(tn), len(tr))
    d = [tn[i]["A_fin"] - tr[i]["A_fin"] for i in range(n) if tn[i] is not None and tr[i] is not None]  # type: ignore[index]
    info["censuradas_referencia"] = sum(1 for t in tr if t is None)
    if len(d) < 2:
        return {**info, "veredicto": "censurada"}
    c = est.comparar_medias(d, alfa, margen)
    return {**info, "pares": len(d), "frente_al_azar": c, "veredicto": est.veredicto_diferencia(c, alfa)}


def adquisicion_actual(normal: List[Dict[str, Any]], ref: List[Dict[str, Any]], espec: Dict[str, Any]) -> Dict[str, Any]:
    """La del instrumento actual (``firmas_extincion``); las otras condiciones se rellenan con la normal (solo se lee
    la adquisición)."""
    v = [x["ensayos"] for x in normal]
    vidas = dict.fromkeys(("normal", "efecto_continuo", "pausa_corta", "sin_efecto"), v)
    a = est.firmas_extincion(vidas, [x["ensayos"] for x in ref], espec)["adquisicion"]
    return {"veredicto": a["veredicto"],
            "media": a.get("media", (a.get("subida_en_A") or {}).get("media")),
            "detalle": {kk: a[kk] for kk in ("dispensador_frente_a_control", "subida_en_A") if kk in a}}


def _leer(ruta: str) -> Dict[str, Any]:
    with gzip.open(ruta, "rt", encoding="utf-8") as f:
        return json.load(f)


def analizar(salida: str, existentes: str) -> None:
    res: Dict[str, Any] = {"S1": {}, "S2": {}, "S3": {}, "S4": {}}
    for mundo in MUNDOS:
        espec = lab.leer_espec("extincion", mundo)
        ref = _leer(os.path.join(salida, f"{mundo}_referencia_azar.json.gz"))["filas"]
        for modelo in MODELOS:
            for lat in LATENCIAS:
                normal = _leer(os.path.join(salida, f"{mundo}_{modelo}_L{lat}.json.gz"))["filas"]
                act, ali = adquisicion_actual(normal, ref, espec), adquisicion_alineada(normal, ref, espec)
                clave = f"{mundo}|{modelo}|L{lat}"
                res["S1" if modelo == "sin_aprendizaje" else "S3"].setdefault(clave, {})["actual"] = act
                res["S2" if modelo == "sin_aprendizaje" else "S3"].setdefault(clave, {})["alineada"] = ali
                print(f"{clave}: actual {act['veredicto']} ({act['media']}) | alineada {ali['veredicto']} "
                      f"(censuradas {ali['censuradas']}/{ali['vidas']}, contacto {ali['ensayo_del_contacto']})")
        # S4: los sintéticos existentes, con su referencia medida
        prefijo = lab.MUNDOS_LAB[mundo][2]

        def normales(ag: str, prefijo: str = prefijo) -> List[Dict[str, Any]]:
            rutas = [os.path.join(existentes, f"{prefijo}extincion_{ag}_{s}.json.gz") for s in SEMILLAS]
            return [f for r in rutas for f in lab.leer_json(r)["condiciones"]["normal"]]
        ref_e = normales("referencia_azar")
        for ag in ("positivo", "borrado", "habituacion", "azar"):
            normal = normales(ag)
            act, ali = adquisicion_actual(normal, ref_e, espec), adquisicion_alineada(normal, ref_e, espec)
            esperado = espec["esperado"][ag]["adquisicion"]
            res["S4"][f"{mundo}|{ag}"] = {"esperado": esperado, "actual": act, "alineada": ali}
            print(f"S4 {mundo}|{ag}: esperado {esperado}; actual {act['veredicto']}; alineada {ali['veredicto']} "
                  f"(censuradas {ali['censuradas']}/{ali['vidas']})")
    s1 = any(v["actual"]["veredicto"] == est.APARECE for kk, v in res["S1"].items() if kk.endswith(("L5", "L8")))
    s2 = all(v["alineada"]["veredicto"] == est.NO_APARECE for v in res["S2"].values())
    s3 = all(v["alineada"]["veredicto"] == est.APARECE for v in res["S3"].values())

    def ok4(v: Dict[str, Any]) -> bool:
        e = v["esperado"]
        return e == "libre" or (v["alineada"]["veredicto"] == est.APARECE) == (e == "aparece") and \
            (e != "no" or v["alineada"]["veredicto"] == est.NO_APARECE)
    s4 = all(ok4(v) for v in res["S4"].values())
    res["cumple"] = {"S1": s1, "S2": s2, "S3": s3, "S4_adquisicion": s4}
    print("CUMPLE:", res["cumple"])
    with open(os.path.join(salida, "alineacion_resultado.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    if sys.argv[1] == "sinteticos":
        correr(sys.argv[2])
    else:
        analizar(sys.argv[2], sys.argv[3])
