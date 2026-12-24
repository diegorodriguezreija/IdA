"""Tests de ``herramientas/transmision.py`` (encargo 74)."""

from herramientas import transmision as tr
from herramientas.arnes.medicion import _ejecutar_vida_real, crear_mundo, preparar_perfil
from ida.nucleo.azar import Azar


def test_b_ordena_llegar_pronto_llegar_tarde_morir_pronto():
    maximo = 100
    pronto = tr.nota_b([0.9] * 10, maximo, exito=True)
    tarde = tr.nota_b([0.9] * 10 + [0.6] * 70, maximo, exito=True)
    muere = tr.nota_b([0.9] * 10, maximo, exito=False)
    assert pronto > tarde > muere
    assert tr.nota_b([1.0] * 100, 100, exito=False) == 1.0   # vivir entera con todo saciado


def test_calidad_es_uno_menos_el_deficit_mas_apretado():
    m = crear_mundo("pradera")
    valores = {"comida": 100.0, "agua": 50.0, "energia": 100.0, "vitalidad": 100.0}
    sed = next(n for n in m.perfil.necesidades if n.nombre == "sed")
    assert abs(tr.calidad(m.perfil, valores) - (1.0 - sed.deficit(valores))) < 1e-12


def test_seleccion_y_azar_hacen_las_mismas_copias():
    medias = {1: 0.2, 2: 0.9, 3: 0.5, 4: 0.1, 5: 0.9, 6: 0.3}
    s = tr.elegir_selectiva(medias)
    assert s == [(4, 2), (1, 5)]
    for k in range(20):
        a = tr.elegir_azar(list(medias), Azar(k))
        assert len(a) == len(s) == tr.SUSTITUIDOS
        assert len({x for par in a for x in par}) == 2 * tr.SUSTITUIDOS


def test_poblaciones_s_y_a_copian_lo_mismo():
    """Con 2 linajes de 2 vidas y bloque de 1 vida, S y A copian tras cada vida salvo la última, el mismo número de veces."""
    n_bloque, n_sust = tr.BLOQUE, tr.SUSTITUIDOS
    try:
        tr.BLOQUE, tr.SUSTITUIDOS = 1, 1
        rs = tr.ejecutar_poblacion("unlockpickup", "S", 1, semilla=33, vidas=[3], tam=3)
        ra = tr.ejecutar_poblacion("unlockpickup", "A", 1, semilla=33, vidas=[3], tam=3)
    finally:
        tr.BLOQUE, tr.SUSTITUIDOS = n_bloque, n_sust
    assert len(rs["copias"]) == len(ra["copias"]) == 2
    assert [c["tras_vida"] for c in rs["copias"]] == [c["tras_vida"] for c in ra["copias"]] == [1, 2]


def test_r_sale_identica_al_arnes():
    """R: cada linaje, vida a vida, da lo mismo que la cadena de vidas del arnés con herencia."""
    r = tr.ejecutar_poblacion("unlockpickup", "R", 1, semilla=33, vidas=[4], tam=2)
    m = crear_mundo("MiniGrid-UnlockPickup-v0")
    m.perfil = preparar_perfil(m.perfil, nucleo="v2")
    try:
        for i in (1, 2):
            legado: dict = {}
            for g in range(1, 5):
                res, legado = _ejecutar_vida_real(m, Azar(33).derivar(10000 * i + g), legado, True, tr.PLAZO_LOGICO)
                mia = r["linajes"][str(i)][g - 1]
                assert (res["exito"], res["pasos"], res["latidos"]) == (mia["exito"], mia["pasos"], mia["latidos"])
    finally:
        m.cerrar()


def test_t_transmite_lo_recibido_si_le_fue_peor():
    r = tr.ejecutar_poblacion("unlockpickup", "T", 1, semilla=33, vidas=[6], tam=1)
    vidas = r["linajes"]["1"]
    for k, v in enumerate(vidas):
        hist = [x["B"] for x in vidas[max(0, k - tr.HISTORIAL_T):k]]
        esperado = "recibido" if hist and v["B"] < sum(hist) / len(hist) else "propio"
        assert v["transmite"] == esperado


def test_poblacion():
    assert [tr.poblacion(i) for i in (1, 6, 7, 48)] == [1, 1, 2, 8]
