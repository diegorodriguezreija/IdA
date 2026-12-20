"""Memoria de trabajo (fase 2, paso 2; ``datos/evaluacion/fase2_paso2/DISENO.md``, partes C y F): la sección «activo»
de la Memoria y su dueño ``MemoriaTrabajo`` (``CORE.Memoria``, fase «general»), leída por ``Valoracion``.

- guarda por la pieza evocadora (el id del objetivo de la Acción), con el juicio del efecto del Core;
- capacidad 4 (``Regulacion.AMPLITUD_ACCION``), sale la menos reciente; activación por recencia;
- la borran un efecto nulo sobre la misma pieza y el sueño;
- solo actúa sobre una pieza de la misma clase (regla b);
- apagada (``ACTIVA`` = False), la vida es la de un montaje sin el Componente.
"""

import math
import os
import sys
from types import SimpleNamespace
from typing import Any, Dict, List, Optional

import pytest

from ida.core.memoria.memoria_trabajo import MemoriaTrabajo
from ida.core.regulacion import Regulacion
from ida.nucleo.arquitectura import Componente
from ida.nucleo.memoria import Memoria
from ida.nucleo.memoria.activo import Activo
from ida.nucleo.memoria.proposiciones import Aprendizaje
from ida.nucleo.pieza import Pieza
from ida.nucleo.vocabulario import Relacion, Verbo

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))

N = Relacion.NUTRITIVO


# --------------------------------------------------------------------------------------------- la sección
def test_capacidad_de_la_amplitud_y_sale_la_menos_reciente() -> None:
    assert MemoriaTrabajo.CAPACIDAD == Regulacion.AMPLITUD_ACCION == 4
    a = Activo(4)
    for i in range(4):                                       # todas en el mismo latido: sin decaimiento, solo recencia
        assert a.registrar(f"w_{i}", "w", N, 7) is None
    assert [a.activacion(f"w_{i}", "w", N, 7) for i in range(4)] == [0.25, 0.5, 0.75, 1.0]
    assert a.registrar("w_4", "w", N, 7) == "w_0"          # lleno: desplaza a la menos reciente
    assert a.activacion("w_0", "w", N, 7) is None and len(a) == 4
    assert a.registrar("w_1", "w", N, 7) is None            # refresco: pasa a ser la más reciente
    assert a.activacion("w_1", "w", N, 7) == 1.0 and a.activacion("w_2", "w", N, 7) == 0.25
    assert a.activaciones(N, 7) == {"w_2": ("w", 0.25), "w_3": ("w", 0.5), "w_4": ("w", 0.75), "w_1": ("w", 1.0)}


def test_el_decaimiento_es_el_de_una_huella_sin_confirmar() -> None:
    """Iteración 3 (opción B, DISENO H.14): a·exp(−edad/τ), con τ = ``Proposicion.TAU_OLVIDO`` = 150 latidos
    (``proposiciones.py:378``), la edad desde el último efecto. A los 750 latidos ya no actúa: su sesgo no llega a lo que
    vale una casilla de distancia en el gradiente (v/alcance, con v = 0,6 y alcance 16)."""
    from ida.nucleo.memoria.proposiciones import Proposicion
    from ida.s1.sentir.valoracion import Valoracion
    assert Proposicion.TAU_OLVIDO == 150.0
    a = Activo(4)
    a.registrar("w_1", "w", N, 100)
    a.registrar("w_2", "w", N, 250)
    assert a.activacion("w_2", "w", N, 250) == 1.0
    assert a.activacion("w_2", "w", N, 400) == pytest.approx(math.exp(-1.0))
    assert a.activacion("w_1", "w", N, 400) == pytest.approx(0.75 * math.exp(-2.0))   # recencia y edad
    assert a.activaciones(N, 400)["w_1"][1] == pytest.approx(0.75 * math.exp(-2.0))
    tarde = a.activacion("w_2", "w", N, 1000)
    assert tarde is not None and tarde == pytest.approx(math.exp(-5.0))
    v, alcance = Valoracion.VALOR_NUTRITIVO, 16.0
    assert Valoracion.sesgada(v, tarde) - v < v / alcance
    # lo recordado a distancia d + 1 ya no gana a lo visto a distancia d, para cualquier d del alcance
    assert all(Valoracion.sesgada(v, tarde) * (1 - (d + 1) / alcance) < v * (1 - d / alcance) for d in range(16))
    a.ver("w_2", (3, 3))
    assert a.recordadas(N, set(), 1000)["w_2"][1] == pytest.approx(math.exp(-5.0))


def test_la_seccion_solo_vale_para_la_misma_clase_y_se_vacia() -> None:
    a = Activo(4)
    a.registrar("x_1", "caja", N, 1)
    assert a.activacion("x_1", "caja", N, 1) == 1.0
    assert a.activacion("x_1", "piedra", N, 1) is None
    assert a.activacion("x_1", "caja", Relacion.UTIL, 1) is None
    assert a.de_otra_clase({"x_1": "piedra", "x_2": "caja"}) == ["x_1"]
    assert a.de_otra_clase({"x_1": "caja"}) == []
    assert a.borrar("x_1") and not a.borrar("x_1")
    a.registrar("x_1", "caja", N, 2)
    a.registrar("x_2", "caja", N, 3)
    assert a.vaciar() == 2 and len(a) == 0


def test_una_memoria_apagada_no_guarda() -> None:
    a = Activo(4)
    a.activa = False
    assert a.registrar("x_1", "caja", N, 1) is None and len(a) == 0


# --------------------------------------------------------------------------------------------- el Componente
class _Onda:
    def __init__(self, vistas: Dict[str, str], previa: Optional[Pieza]) -> None:
        self.vistas = {i: Pieza(id=i, tipo="Exterocepcion", arousal=0.5, carga={"clase": c}) for i, c in vistas.items()}
        self.previa = previa

    def ev(self, canal: str) -> Dict[str, Pieza]:
        if canal == "Propiocepcion":
            return {"yo": Pieza(id="yo", tipo="Propiocepcion", arousal=0.5, carga={"cuerpo": {}})}
        return self.vistas if canal == "Exterocepcion" else {}

    def ei(self, canal: str) -> Dict[str, Pieza]:
        return {"Accion": self.previa} if canal == "Accion" and self.previa is not None else {}


def _memoria() -> Memoria:
    mem = Memoria()
    nombre, seccion = MemoriaTrabajo().seccion_memoria(None)   # type: ignore[arg-type]
    mem.registrar_seccion(nombre, "MemoriaTrabajo", seccion)
    return mem


def _accion(objetivo: str, clase: str, verbo: Verbo = Verbo.COMER) -> Pieza:
    return Pieza(id="Accion", tipo="Accion", arousal=0.5, carga={"verbo": verbo, "objetivo": objetivo, "clase": clase})


def _latido(mem: Memoria, latido: int, previa: Optional[Pieza] = None, ap: Optional[Aprendizaje] = None,
            vistas: Optional[Dict[str, str]] = None, dormido: bool = False, pos: Optional[Dict[str, Any]] = None,
            campo: Optional[set] = None) -> Activo:
    """Un latido del Componente. ``pos``: id -> posición de las piezas vistas; ``campo``: el campo visual del cuerpo
    (None: un cuerpo sin espacio)."""
    onda = _Onda(vistas or {}, previa)
    for i, q in (pos or {}).items():
        onda.vistas[i].carga["datos"] = {"pos": q}
    espacio = SimpleNamespace(con_espacio=campo is not None, percibidas=lambda postura: campo)
    ctx = SimpleNamespace(memoria=mem, soma=SimpleNamespace(dormido=dormido), onda=onda, espacio=espacio,
                          extra={} if ap is None else {"aprendizaje": ap}, latido=latido)
    MemoriaTrabajo().aprender(ctx)   # type: ignore[arg-type]
    return mem.seccion("activo")      # type: ignore[return-value]


def _valioso(clase: str) -> Aprendizaje:
    return Aprendizaje(valiosos=[(clase, Verbo.COMER)])


def test_guarda_por_la_pieza_evocadora_con_el_juicio_del_core() -> None:
    mem = _memoria()
    a = _latido(mem, 1, _accion("caja_1_0", "caja"), _valioso("caja"))
    assert list(a.entradas) == ["caja_1_0"] and a.entradas["caja_1_0"][:2] == ("caja", N)
    # sin juicio valioso (o sin aprendizaje, o sin objetivo), nada
    _latido(mem, 2, _accion("caja_2_0", "caja"), Aprendizaje())
    _latido(mem, 3, _accion("caja_3_0", "caja"))
    _latido(mem, 4, _accion("", "caja"), _valioso("caja"))
    _latido(mem, 5, _accion("piedra_1", "piedra"), _valioso("caja"))   # el juicio recae en otra clase
    assert list(a.entradas) == ["caja_1_0"]
    # un efecto valioso con daño (el Core confirma PELIGROSO) no crea entrada
    _latido(mem, 6, _accion("caja_4_0", "caja"), Aprendizaje(valiosos=[("caja", Verbo.COMER)], peligrosos=["caja"]))
    assert list(a.entradas) == ["caja_1_0"]


def test_capacidad_cuatro_en_el_componente() -> None:
    mem = _memoria()
    for i in range(6):
        a = _latido(mem, i, _accion(f"caja_{i}", "caja"), _valioso("caja"))
    assert list(a.entradas) == ["caja_2", "caja_3", "caja_4", "caja_5"]


def test_la_borra_un_efecto_nulo_sobre_la_misma_pieza() -> None:
    mem = _memoria()
    _latido(mem, 1, _accion("caja_1", "caja"), _valioso("caja"))
    a = _latido(mem, 2, _accion("caja_2", "caja"), _valioso("caja"))
    a = _latido(mem, 3, _accion("caja_1", "caja"), Aprendizaje(sin_valor=[("caja", Verbo.COMER)]))
    assert list(a.entradas) == ["caja_2"]


def test_el_sueño_vacia_el_almacen() -> None:
    mem = _memoria()
    _latido(mem, 1, _accion("caja_1", "caja"), _valioso("caja"))
    a = _latido(mem, 2, dormido=True)
    assert len(a) == 0


def test_una_pieza_vista_con_otra_clase_borra_su_entrada() -> None:
    mem = _memoria()
    _latido(mem, 1, _accion("x_1", "planta"), _valioso("planta"))
    a = _latido(mem, 2, vistas={"x_1": "planta"})
    assert list(a.entradas) == ["x_1"]
    a = _latido(mem, 3, vistas={"x_1": "planta_madura"})
    assert len(a) == 0


def test_la_seccion_marca_lo_visto_tras_el_efecto() -> None:
    a = Activo(4)
    a.registrar("x_1", "caja", N, 1)
    assert a.ausentes({(1, 0)}, set()) == []                # sin marca: su ausencia no cuenta
    a.ver("x_1", (1, 0))
    a.ver("x_9", (2, 0))                                    # sin entrada: no se marca
    assert a.vistas == {"x_1": (1, 0)}
    assert a.ausentes({(1, 0)}, {"x_1"}) == []               # está: no es una ausencia
    assert a.ausentes({(2, 0)}, set()) == []                 # fuera del campo: no se sabe
    assert a.ausentes({(1, 0)}, set()) == ["x_1"]
    a.registrar("x_1", "caja", N, 2)                        # el refresco quita la marca
    assert a.vistas == {}
    a.ver("x_1", (1, 0))
    for i in range(2, 6):                                   # desplazada, sin marca colgando
        a.registrar(f"x_{i}", "caja", N, i)
    assert "x_1" not in a.entradas and a.vistas == {}


def test_el_borrado_reaferente() -> None:
    """Iteración de diseño 2 (DISENO, H.5 y H.11): lo comido desaparece por la propia acción y no se borra; una entrada
    cuya pieza se ha vuelto a ver se borra si su posición se ve vacía."""
    mem = _memoria()
    _latido(mem, 1, _accion("caja_1_0", "caja"), _valioso("caja"), campo={(1, 0)})   # comida: ya no se ve
    a = _latido(mem, 2, campo={(1, 0)})
    assert list(a.entradas) == ["caja_1_0"]                  # ausencia reaferente: no borra
    a = _latido(mem, 3, vistas={"caja_1_0": "caja"}, pos={"caja_1_0": (1, 0)}, campo={(1, 0)})
    assert a.vistas == {"caja_1_0": (1, 0)}                  # vuelve a verse: marcada
    a = _latido(mem, 4, campo={(2, 0)})
    assert list(a.entradas) == ["caja_1_0"]                  # fuera de la vista: sigue
    a = _latido(mem, 5, campo={(1, 0), (2, 0)})
    assert len(a) == 0                                       # se ve su sitio sin ella: borrada
    # sin espacio, solo marca
    mem = _memoria()
    _latido(mem, 1, _accion("cuenco_1", "cuenco"), _valioso("cuenco"))
    a = _latido(mem, 2, vistas={"cuenco_1": "cuenco"})
    a = _latido(mem, 3)
    assert list(a.entradas) == ["cuenco_1"]


def test_apagada_no_registra(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(MemoriaTrabajo, "ACTIVA", False)
    mem = _memoria()
    a = _latido(mem, 1, _accion("caja_1", "caja"), _valioso("caja"))
    assert len(a) == 0


def test_el_core_anota_el_juicio_del_efecto() -> None:
    mem = Memoria()
    ap = mem.aprender(Verbo.COMER, "caja", {"alimentacion": 0.3}, None, None, True, 1)
    assert ap.valiosos == [("caja", Verbo.COMER)] and not ap.sin_valor
    ap = mem.aprender(Verbo.COMER, "caja", {}, None, None, True, 2)
    assert ap.sin_valor == [("caja", Verbo.COMER)] and not ap.valiosos


# --------------------------------------------------------------------------------------------- en una vida (cámara)
class _SinMemoriaTrabajo(Componente):
    """El montaje de antes del paso: ningún Componente con sección «activo»."""
    tipo = "MemoriaTrabajo"
    fase_plasticidad = "general"

    def activo(self, onda: Any) -> bool:
        return False


def _vida_camara(al_latir: Any = None, mundo: str = "camara") -> Dict[str, Any]:
    pytest.importorskip("scipy")
    if mundo == "minigrid":
        pytest.importorskip("minigrid")
    import laboratorio as lab
    import laboratorio_rd as lrd
    from ida.nucleo.azar import Azar
    espec = lrd.leer_espec(mundo)
    m = lrd.crear_mundo(espec, mundo)
    try:
        fila, org, _ = lab.vida_ida(m, Azar(31).derivar(1), espec, plazo=40, al_latir=al_latir,
                                    linaje="Camara" if mundo == "camara" else "MiniGrid")
        fila["ensayos"] = lrd.protocolo_de(m, mundo).ensayos
        fila["org"] = org
    finally:
        m.cerrar()
    return fila


def test_en_la_camara_lo_activo_no_toca_el_umbral_y_decae_con_la_edad() -> None:
    """Opción B (DISENO, H.14): ``Valoracion`` deja el ``nutritivo`` de las cosas en v (el umbral) también con una entrada
    activa: vale lo mismo que una pieza de su clase sin entrada. Las activaciones que lee la cognición son las de la
    recencia por exp(−edad/150), con la edad real (latidos desde el efecto que registró ``MemoriaTrabajo``); las entradas
    son ids de piezas percibidas."""
    vistos: List[int] = [0, 0, 0, 0]   # cosas con entrada comprobadas, entradas máximas, ids percibidos, activaciones comprobadas

    def al_latir(o: Any, onda: Any) -> None:
        cosas = list(onda.ev("Exterocepcion").values())
        almacen = o.memoria.seccion("activo")
        ahora = onda.ciclo
        activas = almacen.activaciones(Relacion.NUTRITIVO, ahora)
        for p in cosas:
            e = activas.get(p.id)
            libres = [q.rasgo("nutritivo") for q in cosas if q.id not in activas and q.carga.get("clase") == p.carga.get("clase")]
            if e is not None and e[0] == p.carga.get("clase") and libres:
                assert p.rasgo("nutritivo") == libres[0]
                vistos[0] += 1
        n = len(almacen)
        for rango, (id, (_, _, latido)) in enumerate(reversed(almacen.entradas.items())):
            esperada = (almacen.capacidad - rango) / almacen.capacidad * math.exp(-(ahora - latido) / 150.0)
            assert activas[id][1] == pytest.approx(esperada)
            vistos[3] += 1
        vistos[1] = max(vistos[1], n)
        ids = {p.id for p in cosas}
        vistos[2] += sum(1 for i in almacen.entradas if i in ids)

    fila = _vida_camara(al_latir)
    assert fila["latidos_cortados"] == 0
    assert vistos[0] > 0 and 0 < vistos[1] <= 4 and vistos[2] > 0 and vistos[3] > 0


def test_apagada_es_la_vida_sin_el_componente(monkeypatch: pytest.MonkeyPatch) -> None:
    import ida.core.montaje as montaje
    monkeypatch.setattr(MemoriaTrabajo, "ACTIVA", False)
    apagada = _vida_camara()
    assert len(apagada["org"].memoria.seccion("activo")) == 0
    monkeypatch.setattr(montaje, "MemoriaTrabajo", _SinMemoriaTrabajo)
    sin = _vida_camara()
    assert not sin["org"].memoria.tiene_seccion("activo")
    for clave in ("acciones", "pasos", "latidos", "ensayos"):
        assert apagada[clave] == sin[clave], clave


def test_sin_memoria_la_ganancia_neta_no_cambia_el_laboratorio(monkeypatch: pytest.MonkeyPatch) -> None:
    """La ablación (e) de la iteración de diseño 2 (DISENO, H.11): con la memoria apagada, la ganancia neta encendida no
    cambia una vida del laboratorio (sin memoria todas las W valen lo mismo y nada vale más que lo que está al alcance).
    Desde el paso 3 la memoria son dos: de trabajo y episódica."""
    from ida.core.memoria.memoria_episodica import MemoriaEpisodica
    from ida.s1.reaccionar.estrategias.alimentarse import Alimentarse
    monkeypatch.setattr(MemoriaTrabajo, "ACTIVA", False)
    monkeypatch.setattr(MemoriaEpisodica, "ACTIVA", False)
    encendida = _vida_camara(mundo="minigrid")
    monkeypatch.setattr(Alimentarse, "GANANCIA_NETA", False)
    apagada = _vida_camara(mundo="minigrid")
    assert encendida["latidos_cortados"] == apagada["latidos_cortados"] == 0
    for clave in ("acciones", "pasos", "latidos", "ensayos"):
        assert encendida[clave] == apagada[clave], clave


def test_la_herramienta_d6_lee_lo_activo() -> None:
    """``laboratorio_rd.entrada_viva`` (el registro de D6) lee la sección con la firma de la opción B (con el latido)."""
    import laboratorio_rd as lrd
    from ida.nucleo.onda import Onda
    onda = Onda(2, 50, 100.0)
    onda.percibir("Exterocepcion", Pieza(id="caja_1", tipo="Exterocepcion", carga={"clase": "caja", "rasgos": {}}))
    activo = Activo(4)
    mem = SimpleNamespace(tiene_seccion=lambda n: n == "activo", seccion=lambda n: activo)
    assert not lrd.entrada_viva(mem, onda, "caja")
    activo.registrar("caja_1", "caja", N, 0)
    assert lrd.entrada_viva(mem, onda, "caja")
