"""Tests de la memoria episódica (fase 2, paso 3; ``datos/evaluacion/fase2_paso3/DISENO.md``, B.3, D1, D3 y D4): la
sección «episodios», su dueño ``MemoriaEpisodica``, la lectura en ``Valoracion`` (orden, no umbral), una vida entera con
piezas reales y la ablación."""

import os
import random
import sys
from types import SimpleNamespace
from typing import Any, Dict, List, Optional, Tuple

import pytest

from ida.core.memoria.memoria_episodica import MemoriaEpisodica
from ida.core.memoria.memoria_trabajo import MemoriaTrabajo
from ida.nucleo.memoria import Memoria
from ida.nucleo.memoria.activo import Activo
from ida.nucleo.memoria.episodios import DANINO, NULO, VALIOSO, Episodio, Episodios
from ida.nucleo.memoria.proposiciones import Aprendizaje
from ida.nucleo.pieza import Pieza
from ida.nucleo.vocabulario import Afecto, Relacion, Verbo
from ida.s1.sentir.valoracion import Valoracion

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
N = Relacion.NUTRITIVO


def _e(id: str, latido: int, resultado: str = VALIOSO, clase: str = "caja") -> Episodio:
    return Episodio(id, clase, Verbo.COMER, N, None, latido, resultado)


def _a(s: Episodios, vistas: Dict[str, str], ahora: int, deseada: bool = True) -> Dict[str, float]:
    return {i: x[1] for i, x in s.activaciones(N, vistas, ahora, lambda c: deseada).items()}


# --------------------------------------------------------------------------------------------- la sección
def test_activacion_fuerza_entre_suma_de_fuerzas() -> None:
    s = Episodios()
    s.registrar(_e("c1", 0))
    s.registrar(_e("c2", 5))
    s.registrar(_e("b1", 8, clase="bola"))
    vistas = {"c1": "caja", "c2": "caja", "b1": "bola"}
    a = _a(s, vistas, 10)                                    # edades 10 y 5; la bola compite aparte
    assert a == {"c1": pytest.approx(1 / 3), "c2": pytest.approx(2 / 3), "b1": 1.0}
    assert _a(s, {"c1": "caja"}, 10) == {"c1": 1.0}           # lo recién comido (ni visto ni marcado) no compite
    assert _a(s, {"c1": "bola"}, 10) == {}                    # vista con otra clase: no es esa pieza


def test_el_suceso_nulo_compite_y_no_promueve_y_manda_el_mas_reciente() -> None:
    s = Episodios()
    s.registrar(_e("c1", 0))
    s.registrar(_e("c2", 5))
    s.registrar(_e("c1", 8, NULO))
    vistas = {"c1": "caja", "c2": "caja"}
    a = _a(s, vistas, 10)                                    # edades 2 (nulo) y 5
    assert a == {"c2": pytest.approx((1 / 5) / (1 / 2 + 1 / 5))}
    assert len(s) == 3                                        # el almacén guarda cada suceso
    s.registrar(_e("c1", 9, DANINO))
    assert set(_a(s, vistas, 10)) == {"c2"}
    s.registrar(_e("c1", 10))                                 # vuelve a ser valioso: el último manda
    assert set(_a(s, vistas, 11)) == {"c1", "c2"}


def test_caducidad_cota_y_marcas() -> None:
    s = Episodios(3)
    s.registrar(_e("c1", 0))
    s.caducar(150)
    assert len(s) == 1
    s.caducar(151)
    assert len(s) == 0 and s.ultimo == {}
    for i in range(4):
        s.registrar(_e(f"c{i}", 200 + i))
    assert list(s.ultimo) == ["c1", "c2", "c3"]
    s.registrar(_e("c1", 210))                                # sale el suceso antiguo de c1, no la pieza
    assert len(s) == 3 and s.ultimo["c1"].latido == 210
    s.ver({"c1": ("caja", (1, 0)), "c2": ("caja", (2, 0))}, {(1, 0), (2, 0)})
    assert s.vistas == {"c1": (1, 0), "c2": (2, 0)}
    assert set(_a(s, {}, 211)) == {"c1", "c2"} and _a(s, {}, 211, deseada=False) == {}
    s.ver({}, {(1, 0)})                                       # su sitio, vacío: pierde la marca y conserva el episodio
    assert s.vistas == {"c2": (2, 0)} and "c1" in s.ultimo and set(_a(s, {}, 211)) == {"c2"}
    s.ver({"c2": ("piedra", (2, 0))}, {(2, 0)})
    assert s.vistas == {} and "c2" in s.ultimo
    with pytest.raises(ValueError):
        Episodios(0)


def test_la_seccion_es_la_regla_simulada() -> None:
    """Las activaciones son las de la regla aprobada, calculadas aparte (B.3), en historias al azar."""
    rng = random.Random(4)
    for _ in range(200):
        s, hist = Episodios(), {}
        for t in range(0, 140, 7):
            i = f"c{rng.randrange(6)}"
            hist[i] = (t, rng.random() < 0.6)
            s.registrar(_e(i, t, VALIOSO if hist[i][1] else NULO))
        vistas = {f"c{i}": "caja" for i in range(6) if rng.random() < 0.7}
        f = {i: (1 / (140 - t), ok) for i, (t, ok) in hist.items() if i in vistas}
        esperada = {i: x / sum(y for y, _ in f.values()) for i, (x, ok) in f.items() if ok}
        assert _a(s, vistas, 140) == pytest.approx(esperada)


# --------------------------------------------------------------------------------------------- el Componente
class _Onda:
    def __init__(self, vistas: Dict[str, Tuple[str, Any]], previa: Optional[Pieza]) -> None:
        self.vistas = {i: Pieza(id=i, tipo="Exterocepcion", carga={"clase": c, "rasgos": {}, "datos": {"pos": q}})
                       for i, (c, q) in vistas.items()}
        self.previa = previa

    def ev(self, canal: str) -> Dict[str, Pieza]:
        if canal == "Propiocepcion":
            return {"yo": Pieza(id="yo", tipo="Propiocepcion", carga={"cuerpo": {}})}
        return self.vistas if canal == "Exterocepcion" else {}

    def ei(self, canal: str) -> Dict[str, Pieza]:
        return {"Accion": self.previa} if canal == "Accion" and self.previa is not None else {}


class _Vida:
    def __init__(self) -> None:
        self.mem, self.comp = Memoria(), MemoriaEpisodica()
        nombre, seccion = self.comp.seccion_memoria(None)   # type: ignore[arg-type,misc]
        self.mem.registrar_seccion(nombre, "MemoriaEpisodica", seccion)

    def latido(self, t: int, objetivo: str = "", ap: Optional[Aprendizaje] = None, vistas: Optional[Dict[str, Any]] = None,
               campo: Any = (), dormido: bool = False, clase: str = "caja", afecto: Afecto = Afecto.CURIOSIDAD) -> Episodios:
        previa = Pieza(id="Accion", tipo="Accion", carga={"verbo": Verbo.COMER, "objetivo": objetivo, "clase": clase}) if objetivo else None
        soma = SimpleNamespace(dormido=dormido, afecto=Afecto.DORMIDO if dormido else afecto)
        ctx = SimpleNamespace(memoria=self.mem, soma=soma, onda=_Onda(vistas or {}, previa), latido=t,
                              espacio=SimpleNamespace(con_espacio=True, percibidas=lambda postura: campo),
                              extra={} if ap is None else {"aprendizaje": ap})
        self.comp.aprender(ctx)   # type: ignore[arg-type]
        return self.mem.seccion("episodios")   # type: ignore[return-value]


BIEN, MAL = Aprendizaje(valiosos=[("caja", Verbo.COMER)]), Aprendizaje(sin_valor=[("caja", Verbo.COMER)])


def test_registra_cada_suceso_con_que_donde_cuando_y_resultado() -> None:
    v = _Vida()
    v.latido(1, vistas={"c1": ("caja", (1, 0))}, campo={(1, 0)})
    s = v.latido(2, "c1", BIEN, campo={(1, 0)})               # comida: ya no se ve; la posición es la del latido anterior
    assert list(s.sucesos) == [Episodio("c1", "caja", Verbo.COMER, N, (1, 0), 2, VALIOSO)] and s.vistas == {}
    v.latido(3, "c2", MAL)
    v.latido(4, "c3", Aprendizaje(valiosos=[("caja", Verbo.COMER)], peligrosos=["caja"]))
    v.latido(5, "c4", Aprendizaje())                          # el Core no juzga: sin episodio
    v.latido(6, "c5")
    v.latido(7, "p1", BIEN, clase="piedra")                  # el juicio recae en otra clase
    assert [e.resultado for e in s.sucesos] == [VALIOSO, NULO, DANINO]


def test_sobrevive_al_sueño_y_caduca() -> None:
    v = _Vida()
    s = v.latido(1, "c1", BIEN)
    v.latido(2, dormido=True)
    assert len(s) == 1
    v.latido(152, dormido=True)
    assert len(s) == 0


def test_apagada_no_registra(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(MemoriaEpisodica, "ACTIVA", False)
    assert len(_Vida().latido(1, "c1", BIEN)) == 0


# --------------------------------------------------------------------------------------------- la lectura
def _ctx(episodios: Episodios, activo: Optional[Activo], vistas: Dict[str, str], creidas: Tuple[str, ...] = ("caja",)) -> Any:
    prop = SimpleNamespace(estado=lambda t: None, confianza_en=lambda t: 0.9)
    secciones: Dict[str, Any] = {"episodios": episodios}
    if activo is not None:
        secciones["activo"] = activo
    piezas = {i: Pieza(id=i, tipo="Exterocepcion", carga={"clase": c, "rasgos": {"nutritivo": 0.6}}) for i, c in vistas.items()}
    return SimpleNamespace(latido=10, perfil=SimpleNamespace(rasgos_declarados=()), onda=SimpleNamespace(ev=lambda canal: piezas),
                           memoria=SimpleNamespace(tiene_seccion=lambda n: n in secciones, seccion=lambda n: secciones[n],
                                                   proposicion=lambda c, r: prop if c in creidas else None))


def test_valoracion_toma_el_maximo_y_solo_ordena() -> None:
    s, trabajo = Episodios(), Activo(4)
    for i, t in (("c1", 2), ("c2", 6)):
        s.registrar(_e(i, t))
    trabajo.registrar("c1", "caja", N, 2)
    vistas = {"c1": "caja", "c2": "caja", "c3": "caja"}
    solo = Valoracion.activas(_ctx(s, None, vistas))
    assert solo == {"c1": ("caja", pytest.approx(1 / 3)), "c2": ("caja", pytest.approx(2 / 3))}
    ctx = _ctx(s, trabajo, vistas)
    assert Valoracion.activas(ctx)["c1"][1] == trabajo.activaciones(N, 10)["c1"][1] > 1 / 3
    o = ctx.onda.ev("Exterocepcion")["c2"]
    assert Valoracion.orden_cosa(ctx, o) == pytest.approx(0.6 + 0.4 * 2 / 3) and o.rasgo("nutritivo") == 0.6
    s.vistas["c2"] = (3, 3)
    assert Valoracion.recordadas(_ctx(s, None, {"c1": "caja"}), {"c1"}) == [("c2", "caja", (3, 3), 0.6, pytest.approx(2 / 3))]
    assert Valoracion.recordadas(_ctx(s, None, {"c1": "caja"}, creidas=()), {"c1"}) == []


# --------------------------------------------------------------------------------------------- vidas con piezas reales
def _vida(prueba: str, al_latir: Any = None) -> Dict[str, Any]:
    pytest.importorskip("scipy")
    pytest.importorskip("minigrid")
    import laboratorio as lab
    import laboratorio_rd as lrd
    from ida.nucleo.azar import Azar
    espec = lrd.leer_espec("minigrid", prueba)
    if prueba in lrd.CON_SUCESOS:
        espec["mundo"]["config"]["bloques"] = 1
    m = lrd.crear_mundo(espec, "minigrid")
    try:
        fila, org, _ = lab.vida_ida(m, Azar(33).derivar(1), espec, plazo=40, al_latir=al_latir, linaje="MiniGrid")
        fila["ensayos"], fila["org"] = lrd.protocolo_de(m, "minigrid").ensayos, org
    finally:
        m.cerrar()
    return fila


def test_en_una_vida_los_episodios_son_los_sucesos_y_llegan_al_orden() -> None:
    """Integración: con piezas reales, los episodios coinciden con lo que registra el aparato; tras los sucesos la memoria de
    trabajo no tiene la muestra y la episódica sí; y la lectura no cambia el ``nutritivo`` de las cosas (el umbral)."""
    sucesos: List[Episodio] = []
    cuenta = {"solo_episodica": 0, "umbral": 0}

    def al_latir(o: Any, onda: Any) -> None:
        s = o.memoria.seccion("episodios")
        if s.sucesos and (not sucesos or sucesos[-1] != s.sucesos[-1]):
            sucesos.append(s.sucesos[-1])
        cosas = [p for p in onda.ev("Exterocepcion").values() if p.rasgo("lugar") < 0.5]
        activo = o.memoria.seccion("activo")
        epis = s.activaciones(N, {p.id: p.clase for p in cosas}, onda.ciclo, lambda c: True)
        cuenta["solo_episodica"] += sum(1 for p in cosas if p.id in epis and p.id not in activo.entradas)
        for clase in {p.clase for p in cosas}:
            assert len({p.rasgo("nutritivo") for p in cosas if p.clase == clase}) == 1
            cuenta["umbral"] += 1

    f = _vida("respuesta_demorada_sucesos", al_latir)
    assert f["latidos_cortados"] == 0
    comidas = sum(len(e["recogidas"]) + sum(s["comida"] for s in e["sucesos"]) + sum(x["acierto"] for x in e["elecciones"])
                  for e in f["ensayos"])
    errores = sum(not x["acierto"] for e in f["ensayos"] for x in e["elecciones"])
    prueba = [e for e in sucesos if e.clase in ("caja", "bola")]   # lo que el aparato no anota (p. ej. probar una pared) también es un suceso
    cuantos = {r: sum(e.resultado == r for e in prueba) for r in (VALIOSO, NULO, DANINO)}
    assert cuantos == {VALIOSO: comidas, NULO: errores, DANINO: 0}
    assert all(e.pos is not None for e in sucesos) and cuenta["solo_episodica"] > 0 and cuenta["umbral"] > 0


class _SinMemoriaEpisodica(MemoriaTrabajo):
    """El montaje de antes del paso: ningún Componente con sección «episodios»."""
    tipo = "MemoriaEpisodica"
    ACTIVA = False

    def seccion_memoria(self, perfil: Any) -> Any:
        return None


def test_apagada_es_la_vida_sin_el_componente(monkeypatch: pytest.MonkeyPatch) -> None:
    import ida.core.montaje as montaje
    encendida = _vida("respuesta_demorada_sucesos")
    monkeypatch.setattr(MemoriaEpisodica, "ACTIVA", False)
    apagada = _vida("respuesta_demorada_sucesos")
    monkeypatch.setattr(montaje, "MemoriaEpisodica", _SinMemoriaEpisodica)
    sin = _vida("respuesta_demorada_sucesos")
    assert not sin["org"].memoria.tiene_seccion("episodios")
    claves = ("acciones", "pasos", "latidos", "ensayos")
    assert all(apagada[c] == sin[c] for c in claves) and any(encendida[c] != apagada[c] for c in claves)
