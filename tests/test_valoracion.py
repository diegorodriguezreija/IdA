"""Valoracion (B12; D4 y D5): la valoración de lo que se ve, general, en S1 · Sentir (antes ``ValoracionCrafter``).

- En Crafter, latido a latido y con el manual recién cargado, da los mismos ``nutritivo``, ``recurso`` y ``novedad`` que
  daba ``ValoracionCrafter`` (``_valoracion_antigua``: su fórmula, con lo que el manual declara NUTRITIVO y UTIL y la
  planta nutritiva solo madura), con las claves de los rasgos en el mismo orden. La planta madura se percibe ahora como
  otra clase («planta_madura»): el adaptador no da ``datos["madura"]``.
- Lo que se cree nutritivo o útil sale de la memoria (manual y experiencia), con el criterio de ``Memoria.peligrosa``.
- Sin espacio no toca los lugares; los rasgos que el mundo declara hechos no se tocan.
- La cuenta de primitivas del Motor (copia eferente) coincide en cada latido con los pasos del entorno (``self.t``).
- ``Saliencia`` corre la última de la preatención.
- Lo activo (memoria de trabajo; fase 2, paso 2): la pieza con una entrada de NUTRITIVO de su clase en la sección
  «activo» vale v + (1 − v)·a; la fórmula antigua lo recibe tal como está antes de cada latido.
"""

from typing import Any, Dict, List, Optional, Set, Tuple

import pytest

from ida.core.latido import Organismo
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.nucleo.mundo import Observacion
from ida.nucleo.vocabulario import Relacion, Verbo
from ida.s1.sentir.valoracion import ORDEN_COSA as COSA, ORDEN_LUGAR as LUGAR, Valoracion, _ordenados
from ida.sistemas import crear_sistemas

ORDEN_COSA = ["proximidad", "nutritivo", "recurso", "agente"]
ORDEN_LUGAR = ["lugar", "proximidad", "nutritivo", "novedad"]


def _organismo(semilla: int, preparar: Any = None) -> Any:
    pytest.importorskip("crafter")
    from ida.mundos.crafter import MundoCrafter
    mundo = MundoCrafter(vista="oficial")
    mundo.reiniciar(semilla)
    if preparar is not None:
        preparar(mundo)       # antes de montar: los Actuadores guardan ``ejecutar_primitivas`` al construirse
    azar = Azar(semilla)
    org = Organismo(mundo, crear_sistemas(), Arquetipo.nuevo(azar), Memoria(mundo.perfil.memoria), azar)
    org.memoria.aplicar_manual(mundo.manual())
    return org


def _sujetos(manual: Dict[str, Any], relacion: str) -> Set[str]:
    return {str(h["sujeto"]) for h in manual["hechos"]
            if h.get("tipo") == "proposicion" and h.get("relacion") == relacion and h.get("veredicto", "afirma") == "afirma"}


def _valoracion_antigua(m: Any, visitas: Dict[Tuple[int, int], int],
                        activas: Optional[Dict[str, Tuple[str, float]]] = None) -> Dict[str, Dict[str, float]]:
    """La valoración de ``ValoracionCrafter`` (y antes del adaptador), con el manual: id -> rasgos. Con ``activas``
    (lo activo de NUTRITIVO, id -> (clase, activación); fase 2, paso 2), la cosa recordada de su clase vale v + (1 − v)·a."""
    from ida.mundos.crafter import MOVIMIENTOS, _dist
    nutritivos, utiles = _sujetos(m.manual(), "NUTRITIVO"), _sujetos(m.manual(), "UTIL")

    def nutritivo_de(clase: str, obj: Any) -> float:
        if clase == "planta_madura":           # antes: «planta» con ``datos["madura"]``
            return 0.6 if obj is not None and getattr(obj, "ripe", False) else 0.0
        return 0.6 if clase in nutritivos else 0.0

    def nutritivo_activo(cid: str, clase: str, obj: Any) -> float:
        v = nutritivo_de(clase, obj)
        e = (activas or {}).get(cid)
        return v + (1.0 - v) * e[1] if e is not None and e[0] == clase else v
    p = m.jugador
    pos = tuple(p.pos)
    cosas = m._cosas()
    cosas.sort(key=lambda c: _dist(pos, c[2]))
    salida: Dict[str, Dict[str, float]] = {}
    for cid, clase, cpos, obj in cosas:
        d = _dist(pos, cpos)
        salida[cid] = {
            "proximidad": 1.0 if d <= 1 else max(0.0, 1.0 - d / (2 * m.radio + 1)),
            "nutritivo": nutritivo_activo(cid, clase, obj),
            "recurso": 0.6 if clase in utiles else 0.0,
            "agente": 1.0 if obj is not None and type(obj).__name__ != "Plant" else 0.0,
        }
    deseables = [(c, nutritivo_activo(c[0], c[1], c[3])) for c in cosas if nutritivo_activo(c[0], c[1], c[3]) > 0.1]
    w = m.env._world
    for (dx, dy), _ in MOVIMIENTOS.items():
        c = (pos[0] + dx, pos[1] + dy)
        if not (0 <= c[0] < w.area[0] and 0 <= c[1] < w.area[1]):
            continue
        mat, obj = w[c]
        if mat not in m.constantes.walkable or obj is not None:
            continue
        nutritivo = 0.0
        for (_, _, dpos, _), valor in deseables:
            if _dist(c, dpos) < _dist(pos, dpos):
                nutritivo = max(nutritivo, valor * (1.0 - _dist(c, dpos) / (4 * m.radio)))
        ultima = visitas.get(c)
        novedad = 1.0 if ultima is None else min(1.0, (m.t - ultima) / 50.0)
        f = m._marco(c)                 # G2: el id del lugar va en el marco propio del cuerpo
        salida[f"celda_{f[0]}_{f[1]}"] = {"lugar": 1.0, "proximidad": 1.0, "nutritivo": nutritivo, "novedad": novedad}
    return salida


def _motor(org: Organismo) -> Any:
    return next(c._motor for c in org.actuar.componentes if getattr(c, "_motor", None) is not None)


@pytest.mark.parametrize("semilla", [3, 31])
def test_misma_valoracion_que_valoracion_crafter(semilla: int) -> None:
    vistas: List[Tuple[Observacion, Dict[str, Dict[str, float]]]] = []
    visitas: Dict[Tuple[int, int], int] = {}
    ultimo: Dict[str, Any] = {}   # verbo de la intención que el Actuador acaba de pasar al Motor
    activas: Dict[str, Tuple[str, float]] = {}   # lo activo antes del latido (lo lee la preatención de ese latido)

    def espiar(mundo: Any) -> None:
        observar, ejecutar = mundo.observar, mundo.ejecutar_primitivas

        def observar_y_valorar() -> Observacion:
            obs = observar()
            vistas.append((obs, _valoracion_antigua(mundo, visitas, activas)))
            return obs

        def ejecutar_y_visitar(primitivas: List[str]) -> Any:
            ef = ejecutar(primitivas)
            if ultimo.get("verbo") == Verbo.MOVER and primitivas:
                visitas[tuple(mundo.jugador.pos)] = mundo.t
            return ef
        mundo.observar = observar_y_valorar
        mundo.ejecutar_primitivas = ejecutar_y_visitar
    org = _organismo(semilla, espiar)
    mundo = org.mundo
    motor = _motor(org)
    primitivas_motor = motor.primitivas

    def primitivas_y_verbo(intencion: Any, ctx: Any, disponibles: List[str]) -> List[str]:
        ultimo["verbo"] = intencion.carga["verbo"]   # el Actuador llama al Motor justo antes de ``ejecutar_primitivas``
        return primitivas_motor(intencion, ctx, disponibles)
    motor.primitivas = primitivas_y_verbo
    comparadas = {"cosa": 0, "lugar": 0, "novedad<1": 0, "gradiente>0": 0, "nutritiva": 0, "recurso": 0}
    for _ in range(500):
        activas.clear()
        activas.update(org.memoria.seccion("activo").activaciones(Relacion.NUTRITIVO))
        onda = org.latir()
        obs, antigua = vistas[-1]
        assert sum(motor.ejecutadas.values()) == mundo.t      # copia eferente = pasos del entorno
        piezas = onda.ev("Exterocepcion")
        assert [e.id for e in obs.entidades] == list(piezas)
        assert list(antigua) == list(piezas)
        for e in obs.entidades:
            assert set(e.rasgos) <= {"proximidad", "agente", "lugar"}     # el adaptador no valora
            assert set(e.datos) == {"pos"}                                  # ni da ``madura`` (B12)
            r, a = piezas[e.id].carga["rasgos"], antigua[e.id]
            if e.rasgos.get("lugar", 0.0) >= 0.5:
                assert list(r)[:4] == ORDEN_LUGAR
                assert (r["nutritivo"], r["novedad"]) == (a["nutritivo"], a["novedad"]), e.id
                comparadas["lugar"] += 1
                comparadas["novedad<1"] += r["novedad"] < 1.0
                comparadas["gradiente>0"] += r["nutritivo"] > 0.0
            else:
                assert list(r)[:4] == ORDEN_COSA
                assert (r["nutritivo"], r["recurso"]) == (a["nutritivo"], a["recurso"]), e.id
                comparadas["cosa"] += 1
                comparadas["nutritiva"] += r["nutritivo"] > 0.0
                comparadas["recurso"] += r["recurso"] > 0.0
            assert list(r)[4:] in ([], ["peligro"])
        if not org.soma.esta_vivo or mundo.terminado():
            break
    assert all(v > 0 for v in comparadas.values()), comparadas


def test_saliencia_la_ultima_de_la_preatencion() -> None:
    org = _organismo(1)
    nombres = [c.__class__.__name__ for c in org.preatencion.componentes]
    assert nombres[-1] == "Saliencia"
    assert "Valoracion" in nombres and nombres.index("Valoracion") < nombres.index("Saliencia")


def test_orden_de_las_claves_reconstruido() -> None:
    r: Dict[str, float] = {"proximidad": 1.0, "agente": 0.0, "peligro": 0.2}
    assert list(_ordenados(r, {"nutritivo": 0.6, "recurso": 0.0}, COSA)) == ORDEN_COSA + ["peligro"]
    assert list(_ordenados({"lugar": 1.0, "proximidad": 1.0}, {"nutritivo": 0.0, "novedad": 1.0}, LUGAR)) == ORDEN_LUGAR


def test_cree_lo_que_dice_la_memoria() -> None:
    """Manual y experiencia: lo que el manual afirma se cree; una refutación de la experiencia lo quita; lo que se
    confirma por experiencia acaba creyéndose; sin memoria no se cree nada."""

    class Ctx:
        def __init__(self, memoria: Memoria) -> None:
            self.memoria = memoria
            self.latido = memoria.reloj     # el tiempo interno, como ``Contexto.latido``

    mem = Memoria("completa")
    mem.aplicar_manual({"hechos": [{"tipo": "proposicion", "sujeto": "baya", "relacion": "NUTRITIVO", "veredicto": "afirma"},
                                   {"tipo": "proposicion", "sujeto": "seta", "relacion": "NUTRITIVO", "veredicto": "niega"}]})
    ctx: Any = Ctx(mem)
    assert Valoracion.cree(ctx, "baya", Relacion.NUTRITIVO)
    assert not Valoracion.cree(ctx, "seta", Relacion.NUTRITIVO)
    assert not Valoracion.cree(ctx, "piedra", Relacion.NUTRITIVO)
    mem.aprender(Verbo.COMER, "baya", {}, None, None, True, ahora=5)          # comer con éxito sin que suba nada
    assert not Valoracion.cree(ctx, "baya", Relacion.NUTRITIVO)
    for t in range(3):
        mem.aprender(Verbo.COGER, "rama", {}, None, None, True, ahora=10 + t)  # coger con éxito: UTIL
    assert Valoracion.cree(ctx, "rama", Relacion.UTIL)
    apagada = Memoria("apagada")
    apagada.aplicar_manual({"hechos": [{"tipo": "proposicion", "sujeto": "baya", "relacion": "NUTRITIVO", "veredicto": "afirma"}]})
    assert not Valoracion.cree(Ctx(apagada), "baya", Relacion.NUTRITIVO)


@pytest.mark.parametrize("mundo", ["minimo", "archivos"])
def test_neutra_sin_espacio_y_con_rasgos_declarados(mundo: str) -> None:
    """En un mundo sin cuerpo con espacio que declara sus rasgos, ``Valoracion`` no modifica ninguna pieza."""
    from ida.mundos import cargar
    m = cargar(mundo)()
    m.reiniciar(7)
    azar = Azar(7)
    org = Organismo(m, crear_sistemas(), Arquetipo.nuevo(azar), Memoria(m.perfil.memoria), azar)
    org.memoria.aplicar_manual(m.manual())
    v = next(c for c in org.preatencion.componentes if isinstance(c, Valoracion))
    assert not org.cuerpo or not org.cuerpo.con_espacio
    for _ in range(60):
        onda = org.latir()
        for p in onda.ev("Exterocepcion").values():
            assert not any(str(e.get("autor", "")).endswith(".Valoracion") for e in p.registro), p.id
        assert not v.visitas
        if not org.soma.esta_vivo or m.terminado():
            break
