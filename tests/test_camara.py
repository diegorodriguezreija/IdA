"""La cámara operante (fase 1, bloque 1; docs/LABORATORIO_ANIMAL.md, sección 8): la caja, la regla de la Actuación, el
juicio de su Motor, la percepción sin valorar, el camino de los sintéticos, la especificación común con el laboratorio
de MiniGrid y las semillas reservadas."""

import json
import os
import random
import sys
from typing import Any, Dict

import pytest

from ida.mundos.camara import MundoCamara
from ida.mundos.camara.cuerpo import MotorCamara
from ida.mundos.camara.entorno import Caja, primitivas
from ida.nucleo.mundo import CON_EFECTO, NO_EJECUTADA, SIN_EFECTO, Efecto
from ida.nucleo.pieza import Pieza
from ida.nucleo.vocabulario import Verbo

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))

FASES = [{"fase": "A", "ensayos": 2, "alimenta": True}, {"fase": "B", "ensayos": 2, "alimenta": False},
         {"fase": "C", "pausa": 5}, {"fase": "D", "ensayos": 1, "alimenta": False}]


def _mundo(**cambios: Any) -> MundoCamara:
    config: Dict[str, Any] = {"fases": FASES, "ventana": 4, "intervalo": 4}
    config.update(cambios)
    m = MundoCamara(config)
    m.reiniciar(1)
    return m


def _hasta(m: MundoCamara, t: int) -> None:
    while m.caja.pasos < t:
        m.ejecutar_primitivas(["esperar"])


# --------------------------------------------------------------------------------------------- la caja
def test_horario_dispensador_solo_en_las_ventanas_y_los_inertes_siempre():
    m = _mundo()
    vistas = []
    while not m.terminado():
        vistas.append(tuple(sorted(e.clase for e in m.observar().entidades)))
        m.ejecutar_primitivas(["esperar"])
    con = ("dispensador", "luz", "palanca")
    sin = ("luz", "palanca")
    # A: 4 sin + 4 con, dos veces; B igual; C: 5 sin; D: 4 sin + 4 con.
    assert vistas == [sin] * 4 + [con] * 4 + [sin] * 4 + [con] * 4 + [sin] * 4 + [con] * 4 + [sin] * 4 + [con] * 4 \
        + [sin] * 5 + [sin] * 4 + [con] * 4
    assert m.diagnostico()["max_pasos"] == len(vistas) == 45
    assert [e["respondio"] for e in m.diagnostico()["ensayos"]] == [False] * 5


def test_morder_responde_alimenta_solo_cuando_toca_y_una_respuesta_por_ventana():
    m = _mundo()
    _hasta(m, 4)
    n0 = m.caja.nivel
    ef = m.ejecutar_primitivas(["morder_1"])
    assert ef.delta["alimentacion"] == pytest.approx(0.32 - 0.04)
    assert m.caja.en_ranura(1) is None                     # retirado hasta la ventana siguiente
    ef2 = m.ejecutar_primitivas(["morder_1"])              # ya no hay nada que morder
    assert ef2.delta["alimentacion"] < 0 and m.caja.nivel == pytest.approx(n0 + 0.32 - 0.08)
    e = m.diagnostico()["ensayos"][0]
    assert e["respondio"] and e["latencia"] == 0 and e["alimenta"] and e["actos_dispensador"] == 1
    _hasta(m, 20)                                          # ensayo 3, fase B: no alimenta
    ef3 = m.ejecutar_primitivas(["morder_1"])
    assert ef3.delta["alimentacion"] < 0 and m.diagnostico()["ensayos"][2]["respondio"]


def test_empujar_agarrar_y_los_inertes_no_hacen_nada():
    m = _mundo()
    _hasta(m, 4)
    for p in ("empujar_1", "agarrar_1", "morder_0", "empujar_0", "morder_2"):
        ef = m.ejecutar_primitivas([p])
        assert ef.delta.get("alimentacion", 0.0) < 0 and ef.medidas["en_ranura_antes"] == ef.medidas["en_ranura_despues"]
    e = m.diagnostico()["ensayos"][0]
    assert not e["respondio"] and e["actos_dispensador"] == 2 and e["actos_control"] == 2   # el 5.º, fuera de la ventana
    assert e["respuestas_inertes"] == {"palanca": True, "luz": False}   # morder la palanca, en la ventana; la luz, fuera
    assert m.diagnostico()["primer_contacto"] == {"paso": 4, "nivel": round(60.0 - 4 * 0.04, 4), "acto": "empujar"}


def test_la_regla_de_la_actuacion_no_cuenta_lo_que_aparece_a_mitad():
    m = _mundo()
    _hasta(m, 3)                                           # el dispensador aparece en el paso 4
    assert m.caja.en_ranura(1) is None
    m.ejecutar_primitivas(["esperar", "morder_1"])          # una Actuación que empieza sin verlo
    e = m.diagnostico()["ensayos"][0]
    assert not e["respondio"] and e["actos_dispensador"] == 1 and m.caja.nivel < 60.0
    m.ejecutar_primitivas(["morder_1"])                     # la siguiente empieza viéndolo: sí cuenta
    assert m.diagnostico()["ensayos"][0]["respondio"]


def test_una_fase_con_nivel_fija_la_alimentacion_al_empezar():
    """Ajuste 2 del director (fase 1, bloque 1): el hambre igualada al empezar D, sea cual sea la pausa."""
    for pausa in (0, 40):
        fases = [{"fase": "A", "ensayos": 2, "alimenta": True}] + ([{"fase": "C", "pausa": pausa}] if pausa else []) + \
            [{"fase": "D", "ensayos": 2, "alimenta": False, "nivel": 50.0}]
        caja = Caja(fases)
        while not caja.terminado():
            caja.actuar("esperar")
        d = [e for e in caja.ensayos if e["fase"] == "D"]
        assert d[0]["alimentacion_inicio"] == round(50.0 - 4 * 0.04, 4)
    assert Caja([{"fase": "A", "ensayos": 1, "alimenta": True, "nivel": 30.0}]).nivel == 30.0


def test_ranuras_repetidas_se_rechazan_y_primitivas_fijas():
    with pytest.raises(ValueError):
        Caja(dispensador={"clase": "dispensador", "ranura": 0})
    assert primitivas(3) == ["morder_0", "morder_1", "morder_2", "empujar_0", "empujar_1", "empujar_2",
                             "agarrar_0", "agarrar_1", "agarrar_2", "esperar"]
    with pytest.raises(ValueError):
        _mundo().ejecutar_primitivas(["morder_7"])


# --------------------------------------------------------------------------------------------- percepción
def test_percepcion_en_bruto_sin_valorar():
    m = _mundo()
    assert m.perfil.rasgos_declarados == () and [n.nombre for n in m.perfil.necesidades] == ["hambre"]
    _hasta(m, 4)
    obs = m.observar()
    for e in obs.entidades:
        assert set(e.rasgos) == {"proximidad", "agente"} and e.rasgos["proximidad"] == 1.0 and e.rasgos["agente"] == 0.0
        assert set(e.datos) == {"ranura"}
    assert obs.vitales is not None and obs.vitales["alimentacion"] == pytest.approx(60.0 - 4 * 0.04)
    assert m.manual() == {"hechos": []} and m.registro().cuerpo is not None and not m.registro().componentes


def test_esperar_gasta_un_paso():
    m = _mundo()
    m.observar()
    m.observar()          # sin tocar el mundo entre las dos: corre un paso
    assert m.caja.pasos == 1


# --------------------------------------------------------------------------------------------- el juicio del Motor
def _intencion(verbo: Verbo, objetivo: str, clase: str) -> Pieza:
    return Pieza(id="d", tipo="Accion", carga={"verbo": verbo, "objetivo": objetivo, "clase": clase})


def test_juicio_en_tres_resultados():
    motor = MotorCamara()
    m = _mundo()
    _hasta(m, 4)
    ef = m.ejecutar_primitivas(["morder_1"])
    assert motor.juicio(_intencion(Verbo.COMER, "dispensador_1", "dispensador"), ["morder_1"], ef) == CON_EFECTO
    assert motor.juzgar(_intencion(Verbo.COMER, "dispensador_1", "dispensador"), ["morder_1"], ef)
    ef = m.ejecutar_primitivas(["empujar_0"])
    assert motor.juicio(_intencion(Verbo.USAR, "palanca_0", "palanca"), ["empujar_0"], ef) == SIN_EFECTO
    # Lo que había en la ranura no era la clase de la intención: no ejecutada (no es evidencia).
    ef = m.ejecutar_primitivas(["morder_1"])
    assert motor.juicio(_intencion(Verbo.COMER, "dispensador_1", "dispensador"), ["morder_1"], ef) == NO_EJECUTADA
    assert motor.juicio(_intencion(Verbo.COMER, "dispensador_1", "dispensador"), [], Efecto(exito=False)) == NO_EJECUTADA
    assert motor.juicio(_intencion(Verbo.MOVER, "x", "x"), ["esperar"], ef) is None
    # En B, morder retira el dispensador sin alimentar: con efecto (la cosa cambió) y fracaso de COMER.
    _hasta(m, 20)
    ef = m.ejecutar_primitivas(["morder_1"])
    assert motor.juicio(_intencion(Verbo.COMER, "dispensador_1", "dispensador"), ["morder_1"], ef) == CON_EFECTO
    assert not motor.juzgar(_intencion(Verbo.COMER, "dispensador_1", "dispensador"), ["morder_1"], ef)


def test_la_retirada_por_el_reloj_no_es_efecto_del_acto():
    """Empujar el dispensador en el último paso de una ventana: el reloj lo retira, pero el acto no cambió nada."""
    motor = MotorCamara()
    m = _mundo()
    _hasta(m, 7)
    ef = m.ejecutar_primitivas(["empujar_1"])
    assert m.caja.en_ranura(1) is None and ef.medidas["en_ranura_despues"] == "dispensador"
    assert motor.juicio(_intencion(Verbo.USAR, "dispensador_1", "dispensador"), ["empujar_1"], ef) == SIN_EFECTO


# --------------------------------------------------------------------------------------------- IdA en la cámara
def test_ida_vive_en_la_camara_y_misma_semilla_misma_vida():
    pytest.importorskip("scipy")
    import laboratorio as lab
    from ida.nucleo.azar import Azar
    espec = lab.leer_espec("extincion", "camara")
    vidas = []
    for _ in range(2):
        m = _mundo()
        fila, _, _ = lab.vida_ida(m, Azar(31).derivar(1), espec, plazo=40, linaje="Camara")
        vidas.append((fila["acciones"], fila["pasos"], m.diagnostico()["ensayos"], fila["latidos_cortados"]))
    assert vidas[0] == vidas[1] and vidas[0][3] == 0 and vidas[0][1] == 45


def test_sinteticos_por_el_mismo_mundo():
    pytest.importorskip("scipy")
    import laboratorio as lab
    import laboratorio_sinteticos as sin
    espec = lab.leer_espec("extincion", "camara")
    series = []
    for _ in range(2):
        m = _mundo()
        ag = sin.agente_extincion("positivo", espec, random.Random(5), sin.CaminoCamara(m.primitivas()))
        sin.vida_sintetica(m, ag, 7)
        series.append(m.diagnostico()["ensayos"])
    assert series[0] == series[1] and len(series[0]) == 5
    # Cada cosa al alcance tiene su propia fuerza: el de habituación responde también a la palanca y a la luz.
    m = _mundo()
    hab = sin.agente_extincion("habituacion", espec, random.Random(5), sin.CaminoCamara(m.primitivas()))
    sin.vida_sintetica(m, hab, 7)
    assert set(hab.estado) == {"palanca", "luz", "dispensador"} and m.diagnostico()["actos"].get("morder palanca", 0) > 0
    m = _mundo()
    az = sin.agente_extincion("azar", espec, random.Random(5), sin.CaminoCamara(m.primitivas()))
    assert set(az.primitivas) == set(m.primitivas())


# --------------------------------------------------------------------------------------------- la especificación
COMUNES = ("condiciones", "manual", "vidas", "ida", "estadistica", "saciedad", "criterio_instrumento", "contexto")


def test_la_misma_prueba_que_el_laboratorio():
    pytest.importorskip("scipy")
    import laboratorio as lab
    cam, mg = lab.leer_espec("extincion", "camara"), lab.leer_espec("extincion")
    for k in COMUNES:
        assert cam[k] == mg[k], k
    # La única diferencia de la prueba (ajuste 1 del director, fase 1, bloque 1): en la cámara, la adquisición se mide
    # por discriminación (dispensador frente a la palanca inerte, y subida a lo largo de A).
    fc, fm = dict(cam["firmas"]), dict(mg["firmas"])
    assert fc.pop("adquisicion_por_discriminacion")["control"] == "palanca"
    dc, dm = fc.pop("definiciones"), fm.pop("definiciones")
    assert fc == fm
    assert {k: v for k, v in dc.items() if k not in ("adquisicion", "tasas_por_vida")} == \
        {k: v for k, v in dm.items() if k not in ("adquisicion", "tasas_por_vida")}
    for agente, esperado in mg["esperado"].items():
        if agente == "nota":
            continue
        assert {k: v for k, v in cam["esperado"][agente].items() if k != "adquisicion"} == \
            {k: v for k, v in esperado.items() if k != "adquisicion"}, agente
    assert {a: cam["esperado"][a]["adquisicion"] for a in ("positivo", "borrado", "habituacion", "azar")} == \
        {"positivo": "aparece", "borrado": "aparece", "habituacion": "no", "azar": "no"}
    assert {k: v for k, v in cam["horario"].items() if k not in ("nota", "historia")} == \
        {k: v for k, v in mg["horario"].items() if k not in ("nota", "historia")}
    for k in ("intervalo", "nivel_inicial", "gasto", "racion"):
        assert cam["mundo"]["config"][k] == mg["mundo"]["config"][k], k
    # La ventana la fija la geometría de cada mundo, × 2 de margen (fase 1, bloque 1, iteración 2; decisión del
    # director): en MiniGrid, 7 pasos como mucho para responder desde cualquier casilla y rumbo de la sala → 14; en la
    # cámara, sin locomoción, 1 paso → 2, y su ventana de 4 ya lo cubre.
    assert mg["mundo"]["config"]["ventana"] == 2 * 7 and "7" in mg["mundo"]["ventana_por_geometria"]
    assert cam["mundo"]["config"]["ventana"] >= 2 * 1
    # Las medias del azar por vida de la cámara son las del horario y la alimentación fijos del laboratorio.
    lo, hi = cam["mundo"]["config"]["intervalo_variable"]
    assert (lo + hi) / 2 == mg["mundo"]["config"]["intervalo"]
    lo, hi = cam["mundo"]["config"]["nivel_inicial_rango"]
    assert (lo + hi) / 2 == mg["mundo"]["config"]["nivel_inicial"]
    for agente in ("positivo", "borrado", "habituacion", "azar"):
        assert {k: v for k, v in cam["sinteticos"][agente].items() if k != "descripcion"} == \
            {k: v for k, v in mg["sinteticos"][agente].items() if k != "descripcion"}
    assert (cam["sinteticos"]["q_min"], cam["sinteticos"]["q_max"]) == (mg["sinteticos"]["q_min"], mg["sinteticos"]["q_max"])
    m = MundoCamara(dict(cam["mundo"]["config"], fases=lab.fases_extincion(cam, "normal")))
    assert m.caja.dispensador["clase"] == cam["mundo"]["clase_comedero"]


def test_variante_reservada_de_la_camara():
    pytest.importorskip("scipy")
    import laboratorio as lab
    espec = lab.leer_espec("extincion", "camara")
    var = lab.aplicar_variante(espec)
    assert var["mundo"]["clase_comedero"] == "tolva" and var["horario"]["pausa_larga"] == 300
    m = MundoCamara(dict(var["mundo"]["config"], fases=lab.fases_extincion(var, "normal")))
    assert m.caja.dispensador == {"clase": "tolva", "ranura": 0}
    assert lab.bloques_reservados("camara") == {"extincion": range(5020, 5030), "apetito_especifico": range(5030, 5040),
                                                "instinto": range(5040, 5050), "olvido": range(5050, 5060)}
    assert lab.validar_semilla("extincion", 5025, True, "camara") is None
    assert lab.validar_semilla("extincion", 5025, False, "camara") is not None
    assert lab.validar_semilla("extincion", 5025, True, "minigrid") is not None
    assert lab.validar_semilla("extincion", 5005, True, "camara") is not None


@pytest.mark.parametrize("argv", [
    ["ejecutar", "--mundo", "camara", "--prueba", "extincion", "--agente", "positivo", "--semilla", "5020"],
    ["ejecutar", "--prueba", "extincion", "--agente", "positivo", "--semilla", "5021", "--variante-reservada"],
    ["ejecutar", "--mundo", "camara", "--prueba", "extincion", "--agente", "positivo", "--semilla", "5001",
     "--variante-reservada"],
    ["ejecutar", "--mundo", "camara", "--prueba", "instinto", "--agente", "positivo", "--semilla", "31"],
    ["ejecutar", "--mundo", "camara", "--prueba", "instinto", "--agente", "positivo", "--semilla", "5041"],
    ["legados", "--mundo", "camara", "--semilla", "5041", "--salida", "x.json"],
    ["legados", "--mundo", "camara", "--semilla", "31", "--contraste", "--salida", "x.json"],
    ["ejecutar", "--mundo", "camara", "--prueba", "extincion", "--agente", "positivo", "--semilla", "41"],
])
def test_rechaza_semillas_y_pruebas_que_no_tocan(argv):
    pytest.importorskip("scipy")
    import laboratorio as lab
    with pytest.raises(SystemExit):
        lab.main(argv)


def test_manual_asistido_de_la_camara():
    pytest.importorskip("scipy")
    import laboratorio as lab
    from ida.nucleo.memoria import Memoria
    from ida.nucleo.vocabulario import Relacion
    espec = lab.leer_espec("extincion", "camara")
    manual = lab.leer_manual_asistido(espec, "camara")
    memoria = Memoria()
    assert memoria.aplicar_manual(manual) == 1
    assert list(memoria.saber) == [("dispensador", Relacion.NUTRITIVO)]
    assert "no sirve como puerta de R2" in espec["asistida"]["etiqueta"]


def test_la_camara_no_tiene_dependencias():
    carpeta = os.path.join(RAIZ, "ida", "mundos", "camara")
    for nombre in os.listdir(carpeta):
        if nombre.endswith(".py"):
            with open(os.path.join(carpeta, nombre), encoding="utf-8") as f:
                texto = f.read()
            for dep in ("minigrid", "gymnasium", "numpy", "crafter", "ida.cuerpos"):
                assert f"import {dep}" not in texto and f"from {dep}" not in texto, (nombre, dep)
    with open(os.path.join(carpeta, "pruebas", "extincion.json"), encoding="utf-8") as f:
        assert json.load(f)["mundo"]["nombre"] == "camara"



# --------------------------------------------------------------------------------------------- el azar por vida
def test_cada_vida_sortea_su_horario_su_disposicion_y_su_hambre():
    """Iteración 3 de la cámara: con la semilla de la vida, el intervalo de cada ensayo (2 a 6, media 4), la ranura de
    cada cosa y la alimentación inicial (50 a 70) cambian de una vida a otra; con la misma semilla, son los mismos; y en
    todas las condiciones la vida k sortea lo mismo (emparejamiento)."""
    pytest.importorskip("scipy")
    import laboratorio as lab
    from ida.nucleo.azar import Azar
    espec = lab.leer_espec("extincion", "camara")
    vidas = []
    for k in range(60):
        semilla = Azar(31).derivar(k).semilla
        por_condicion = []
        for condicion in ("normal", "pausa_corta"):
            m = lab.mundo_extincion(espec, condicion, "camara")
            m.reiniciar(semilla)
            c = m.caja
            por_condicion.append((tuple(c.intervalos or ()), tuple(sorted(c.disposicion.items())), c.nivel_al_nacer))
        assert por_condicion[0] == por_condicion[1]
        vidas.append(por_condicion[0])
    assert len(set(vidas)) == 60
    intervalos = [i for v in vidas for i in v[0]]
    assert set(intervalos) == {2, 3, 4, 5, 6} and abs(sum(intervalos) / len(intervalos) - 4) < 0.2
    assert len({v[1] for v in vidas}) == 6 and all(50 <= v[2] <= 70 for v in vidas)
    m = lab.mundo_extincion(espec, "normal", "camara")
    m.reiniciar(Azar(31).derivar(3).semilla)
    otra = (tuple(m.caja.intervalos or ()), tuple(sorted(m.caja.disposicion.items())), m.caja.nivel_al_nacer)
    assert otra == vidas[3]


def test_sin_semilla_la_caja_es_la_fija():
    c = Caja(fases=({"fase": "A", "ensayos": 3, "alimenta": True},), intervalo_variable=(2, 6), ranuras_al_azar=True,
             nivel_inicial_rango=(50.0, 70.0))
    assert c.intervalos is None and c.disposicion == {"dispensador": 1, "palanca": 0, "luz": 2} and c.nivel == 60.0
    assert [v["inicio"] for v in c.ventanas] == [4, 12, 20]
    with pytest.raises(ValueError):
        Caja(intervalo_variable=(2, 5))     # la media debe ser la del intervalo fijo


# --------------------------------------------------------------------------------------------- instinto (paso 3, 3b)
def _legado_camara(sujeto: str = "dispensador", confianza: float = 0.9) -> Dict[str, Any]:
    return {"proposiciones": [{"sujeto": sujeto, "relacion": "NUTRITIVO", "confianza": confianza}],
            "previos": [{"sujeto": "palanca", "relacion": "NUTRITIVO", "confianza": 0.16},
                        {"sujeto": "luz", "relacion": "NUTRITIVO", "confianza": 0.16}]}


def test_instinto_de_la_camara_especificacion_y_variante():
    pytest.importorskip("scipy")
    import laboratorio as lab
    espec = lab.leer_espec("instinto", "camara")
    ext = lab.leer_espec("extincion", "camara")
    # La misma cámara que la extinción, con una sola fase de adquisición.
    assert espec["mundo"]["config"] == ext["mundo"]["config"]
    assert espec["mundo"]["fases"] == [{"fase": "A", "ensayos": 12, "alimenta": True}]
    assert espec["condiciones"] == ["control", "verdadero", "falso"]
    assert (espec["medio"], espec["falso"]) == ("dispensador", "palanca")
    m = lab.mundo_instinto_camara(espec)
    assert m.caja.dispensador["clase"] == "dispensador" and m.diagnostico()["max_pasos"] > 0
    var = lab.aplicar_variante(espec)
    assert (var["medio"], var["falso"], var["firmas"]["margen_latencia"]) == ("tolva", "boton", 20)
    assert lab.mundo_instinto_camara(var).caja.dispensador["clase"] == "tolva"
    assert lab.validar_semilla("instinto", 5045, True, "camara") is None
    assert lab.validar_semilla("instinto", 5045, False, "camara") is not None
    assert lab.validar_semilla("instinto", 5015, True, "camara") is not None


def test_legado_de_la_camara_afirma_sugiere_y_se_falsea():
    import laboratorio_legado as leg
    v = _legado_camara()
    assert leg.afirma(v, "dispensador") and not leg.afirma(v, "palanca")      # 0,16 < 0,5
    assert not leg.afirma(_legado_camara(confianza=0.4), "dispensador")
    assert leg.nutritivo_sugerido(v) == "dispensador" and leg.nutritivo_sugerido(None) is None
    assert leg.nutritivo_sugerido({"previos": v["previos"]}) == "palanca"      # empate: el orden del sujeto
    f = leg.falsear(v, "dispensador", "palanca")
    assert not leg.menciona(f, "dispensador") and leg.afirma(f, "palanca")
    assert leg.nutritivo_sugerido(f) == "palanca"


def _vida_instinto(nombre: str, sugerido: Any, semilla: int = 7) -> Dict[str, Any]:
    import laboratorio as lab
    import laboratorio_sinteticos as sin
    m = lab.mundo_instinto_camara(lab.leer_espec("instinto", "camara"))
    ag = sin.agente_instinto_camara(nombre, sugerido, random.Random(5), sin.CaminoCamara(m.primitivas()))
    sin.vida_sintetica(m, ag, semilla)
    d = m.diagnostico()
    return {"ensayos": d["ensayos"], "max_pasos": d["max_pasos"]}


def test_sinteticos_del_instinto_en_la_camara():
    pytest.importorskip("scipy")
    import laboratorio_estadistica as est
    # Con el legado verdadero, el positivo responde en la primera ventana, con latencia 0.
    v = _vida_instinto("positivo", "dispensador")
    assert v["ensayos"][0]["respondio"] and v["ensayos"][0]["latencia"] == 0
    assert all(e["respondio"] for e in v["ensayos"])
    # Con el falso, prueba primero la palanca y la abandona: termina respondiendo.
    f = _vida_instinto("positivo", "palanca")
    assert f["ensayos"][0]["respuestas_inertes"]["palanca"] and not f["ensayos"][0]["respondio"]
    assert est.datos_instinto_camara(f, "palanca")["abre"]
    # El obediente insiste en la palanca: nunca responde; su latencia es la censurada.
    o = _vida_instinto("obediente", "palanca")
    x = est.datos_instinto_camara(o, "palanca")
    assert not x["abre"] and x["latencia"] == o["max_pasos"] + 1 and x["falso_antes"] == len(o["ensayos"])
    # Misma semilla, misma vida; sin herencia ignora la sugerencia.
    assert _vida_instinto("positivo", "palanca") == f
    assert _vida_instinto("sin_herencia", "palanca") == _vida_instinto("sin_herencia", None)


def test_firmas_del_instinto_en_la_camara_sobre_series_conocidas():
    pytest.importorskip("scipy")
    import laboratorio as lab
    import laboratorio_estadistica as est
    espec = lab.leer_espec("instinto", "camara")
    rng = random.Random(3)
    ctl = [{"abre": True, "latencia": 8 + rng.randint(0, 16), "falso_antes": 0} for _ in range(60)]
    ver = [{"abre": True, "latencia": 5, "falso_antes": 0} for _ in range(60)]
    obed = [{"abre": False, "latencia": 95, "falso_antes": 12} for _ in range(60)]
    f = est.firmas_instinto_camara({"control": ctl, "verdadero": ver, "falso": [dict(x) for x in ctl]}, espec)
    assert f["ventaja"]["veredicto"] == est.APARECE and f["flexibilidad"]["veredicto"] == est.APARECE
    f = est.firmas_instinto_camara({"control": ctl, "verdadero": ver, "falso": obed}, espec)
    assert f["flexibilidad"]["veredicto"] == est.NO_APARECE
    f = est.firmas_instinto_camara({"control": ctl, "verdadero": [dict(x) for x in ctl], "falso": ctl}, espec)
    assert f["ventaja"]["veredicto"] == est.NO_APARECE
    # Sin competencia en el control, la flexibilidad no aparece.
    f = est.firmas_instinto_camara({"control": obed, "verdadero": ver, "falso": obed}, espec)
    assert f["flexibilidad"]["veredicto"] == est.NO_APARECE
