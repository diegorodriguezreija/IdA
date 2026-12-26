"""El núcleo v2 (D23, encargo 68, parte A): la puerta de ``tests/test_nucleo_v2.py``.

- La suma del Tribunal es Q + novedad − cansancio (caso calculado a mano).
- Llegar a la meta sube el valor del último acto y morir lo baja.
- Los pesos pasan al hijo; con «valores» en ``Perfil.nucleo_sin``, no.
- Con «aprender» apagado no cambia ningún peso.
- Sin necesidad de cansancio hay coste de esfuerzo; en la pradera, no.
- Un acto sin efecto repetido pierde fuerza y la recupera.
- Misma semilla, misma vida.
- Ninguna pieza de v2 lee atributos del mundo: todo llega por la Onda, la Memoria o el cuerpo.

Casi todo se prueba en un pasillo sintético de este fichero (cuerpo cuadrícula, una necesidad, «meta», «lava» y «roca»),
donde las cuentas se pueden hacer a mano; el determinismo y la lectura del mundo, también en MiniGrid (UnlockPickup) y,
en WSL, en MiniHack (KeyRoom).
"""

import dataclasses
import inspect
import math
import os
import re
from typing import Any, Dict, List, Optional, Set, Tuple

import pytest

from ida.core.actuar.tribunal_v2 import TribunalV2
from ida.core.latido import Organismo
from ida.core.memoria.valor_actos import SECCION, PesosActos, ValorActos, con_esfuerzo, contexto, impulso
from ida.cuerpos.cuadricula import Cuadricula
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.nucleo.mundo import Efecto, Entidad, Mundo, Necesidad, Observacion, Perfil, Registro
from ida.nucleo.vocabulario import Verbo
from ida.sistemas import crear_sistemas

Pos = Tuple[int, int]
MOVS = {"move_left": (-1, 0), "move_right": (1, 0), "move_up": (0, -1), "move_down": (0, 1)}
PERFIL_PASILLO = Perfil(tiempo_real=False, frecuencia_ms=1000.0, duerme=False, hogar=False, vitales_propios=True,
                        necesidades=(Necesidad("hambre", ("alimentacion",), 100.0, "nutritivo"),), nucleo="v2")


class Pasillo(Mundo):
    """Un pasillo de ``largo`` casillas (y = 0) entre paredes. «meta» sacia y termina; «lava» mata; «roca» no se deja
    pisar. El hambre baja 1 por paso del mundo desde 50. Lleva lo que diga ``inventario``."""

    nombre = "pasillo"

    def __init__(self, largo: int = 5, inicio: int = 2, cosas: Optional[Dict[int, str]] = None,
                 inventario: Optional[Dict[str, float]] = None) -> None:
        self.largo, self.inicio = largo, inicio
        self.cosas0 = dict(cosas or {})
        self.inventario = dict(inventario or {})
        self.perfil = PERFIL_PASILLO
        self.reiniciar(None)

    def reiniciar(self, semilla: Optional[int]) -> None:
        self.x, self.t, self.fin, self.muerto, self.saciado = self.inicio, 0, False, False, False
        self.cosas = dict(self.cosas0)

    def _clase(self, x: int) -> str:
        return self.cosas.get(x, "suelo") if 0 <= x < self.largo else "pared"

    def observar(self) -> Observacion:
        ents = [Entidad(f"{c}_{x}_0", c, {"proximidad": 1.0 if abs(x - self.x) <= 1 else 0.5}, {"pos": (x, 0)})
                for x, c in sorted(self.cosas.items())]
        for d in (-1, 1):
            x = self.x + d
            if 0 <= x < self.largo and self._clase(x) != "roca":
                ents.append(Entidad(f"celda_{x}_0", "suelo", {"lugar": 1.0, "proximidad": 1.0}, {"pos": (x, 0)}))
        casillas = {(x, y): (self._clase(x) if y == 0 else "pared") for x in range(-1, self.largo + 1) for y in (-1, 0, 1)}
        casillas.pop((self.x, 0))
        ali = 100.0 if self.saciado else max(0.0, 50.0 - self.t)
        return Observacion(ubicacion=f"celda_{self.x}_0", entidades=ents,
                           vitales={"vitalidad": 0.0 if self.muerto else 100.0, "alimentacion": ali, "energia": 100.0,
                                    "descanso": 100.0},
                           inventario=dict(self.inventario), cuerpo={"orientacion": (1, 0), "casillas": casillas})

    def verbos(self) -> Set[Verbo]:
        return {Verbo.MOVER, Verbo.COGER}

    def primitivas(self) -> List[str]:
        return list(MOVS) + ["do", "noop"]

    def registro(self) -> Registro:
        return Registro(cuerpo=Cuadricula(max_sinergia=2))

    def ejecutar_primitivas(self, primitivas: List[str]) -> Efecto:
        antes = 100.0 if self.saciado else max(0.0, 50.0 - self.t)
        for p in primitivas:
            if self.fin:
                break
            self.t += 1
            if p in MOVS and MOVS[p][1] == 0:
                x = self.x + MOVS[p][0]
                c = self._clase(x)
                if c in ("pared", "roca"):
                    continue
                self.x = x
                if c == "meta":
                    self.fin, self.saciado = True, True
                elif c == "lava":
                    self.fin, self.muerto = True, True
        despues = 100.0 if self.saciado else max(0.0, 50.0 - self.t)
        delta = {"alimentacion": despues - antes}
        if self.muerto:
            delta["vitalidad"] = -100.0
        return Efecto(True, delta, muerte=self.muerto, medidas={})

    def terminado(self) -> bool:
        return self.fin


EQUILIBRADO = {"apertura": 0.5, "responsabilidad": 0.5, "neuroticismo": 0.5, "extraversion": 0.5, "umbral_miedo": 0.6}


def _organismo(m: Any, semilla: int = 31, legado: Optional[Dict[str, Any]] = None) -> Organismo:
    memoria = Memoria(m.perfil.memoria)
    memoria.heredar(legado or {}, m.perfil.mecanismos.tasa_herencia)
    org = Organismo(m, crear_sistemas(m.perfil), Arquetipo(linaje="v2", **EQUILIBRADO), memoria, Azar(semilla))
    org.ops_por_ms = 40.0
    return org


def _seccion(org: Organismo) -> PesosActos:
    return org.memoria.seccion(SECCION)   # type: ignore[return-value]


def _con(m: Mundo, **cambios: Any) -> Mundo:
    m.perfil = dataclasses.replace(m.perfil, **cambios)
    return m


# --- montaje ---------------------------------------------------------------------------------------------------------

def test_monta_el_nucleo_v2_y_el_actual_no_cambia():
    org = _organismo(Pasillo(cosas={4: "meta"}))
    assert isinstance(org.tribunal, TribunalV2)
    assert any(isinstance(c, ValorActos) for c in org.memoria_core)
    reaccionar = [type(c).__name__ for s in org.sistemas for c in s.modulo("Reaccionar").componentes]
    assert reaccionar == ["ValorPresente", "ValorLlevado", "ValorPlan"]
    assert {type(c).__name__ for s in org.sistemas for c in s.componentes()} == set(reaccionar) | {"MapaLocal"}   # y el cuerpo
    assert [type(c).__name__ for c in org.sentir.componentes][-1] == "Repertorio"
    assert not org.preatencion.componentes
    actual = _con(Pasillo(), nucleo="actual")
    org = Organismo(actual, crear_sistemas(actual.perfil), Arquetipo(linaje="v2", **EQUILIBRADO), Memoria("completa"), Azar(1))
    assert type(org.tribunal).__name__ == "Tribunal"
    assert not any(isinstance(c, ValorActos) for c in org.memoria_core)
    assert "Repertorio" not in [type(c).__name__ for c in org.sentir.componentes]


def test_sistemas_de_otro_nucleo_y_ablaciones_desconocidas_son_un_error():
    m = Pasillo()
    with pytest.raises(ValueError, match="crear_sistemas"):
        Organismo(m, crear_sistemas(), Arquetipo(linaje="v2", **EQUILIBRADO), Memoria("completa"), Azar(1))
    m = _con(Pasillo(), nucleo_sin=("nada",))
    with pytest.raises(ValueError, match="Ablaciones"):
        _organismo(m)


# --- 1. la suma del Tribunal -------------------------------------------------------------------------------------------

def test_la_suma_del_tribunal_es_q_mas_novedad_menos_cansancio():
    legado = {SECCION: {"ir:meta|sesgo": 0.3, "ir:meta|veo:meta": 0.5, "ir:meta|llevo:llave": -0.2,
                        "recorrer|sesgo": 0.1, "recorrer|llevo:llave": 0.4}}
    m = Pasillo(largo=8, inicio=1, cosas={7: "meta"}, inventario={"llave": 1.0})
    org = _organismo(m, legado=legado)
    onda = org.latir()
    val = onda.notas["valoraciones"]
    # Latido 1, a mano: S1 = pesos de lo presente; S2 = pesos de lo llevado + 0,5 · 0,5 / √1 − 0; S3 = 0.
    assert val["ir:meta"] == pytest.approx([0.3 + 0.5, -0.2 + 0.25, 0.0])
    assert val["recorrer"] == pytest.approx([0.1, 0.4 + 0.25, 0.0])
    assert sum(val["ir:meta"]) == pytest.approx(0.85)
    # Y en cualquier latido: la suma es Q + novedad − cansancio con el estado de la sección.
    sec = _seccion(org)
    for _ in range(6):
        onda = org.latir()
        if org.mundo.terminado():
            break
        rep = onda.ev("Repertorio")["repertorio"]
        rasgos, ctxt = rep.carga["rasgos"], rep.carga["contexto"]
        for clave, fila in onda.notas["valoraciones"].items():
            cans = sec.cansancio.get(clave, 0.0)
            nov = 0.25 / math.sqrt(1 + sec.novedad(clave, ctxt)) * (0.5 if cans > 0 else 1.0)
            assert sum(fila) == pytest.approx(sec.q(clave, rasgos) + nov - 0.15 * cans, abs=2e-4)   # notas: 4 decimales


# --- 2. meta y muerte ----------------------------------------------------------------------------------------------------

def _vida_hasta(m: Pasillo, causa: str, semillas: range) -> Tuple[Organismo, str]:
    for s in semillas:
        m.reiniciar(s)
        org = _organismo(m, semilla=s)
        org.vivir(60)
        if (causa == "meta" and m.saciado) or (causa == "muerte" and m.muerto):
            ultimo = org._ctx.onda.ef("Accion")["Accion"].carga["origen"]["acto"]   # type: ignore[union-attr]
            return org, ultimo
    pytest.fail(f"ninguna semilla acabó en {causa}")


def test_llegar_a_la_meta_sube_el_valor_del_ultimo_acto():
    org, ultimo = _vida_hasta(Pasillo(largo=4, inicio=2, cosas={3: "meta"}), "meta", range(1, 40))
    assert _seccion(org).peso(ultimo, "sesgo") > 0.0 and _seccion(org).peso(ultimo, "junto:meta") > 0.0


def test_morir_baja_el_valor_del_ultimo_acto():
    org, ultimo = _vida_hasta(Pasillo(largo=4, inicio=1, cosas={0: "lava"}), "muerte", range(1, 40))
    assert _seccion(org).peso(ultimo, "sesgo") < 0.0 and _seccion(org).peso(ultimo, "junto:lava") < 0.0


def test_el_ultimo_acto_se_aprende_con_la_señal_del_impulso():
    """A mano: un paso hasta la meta desde alimentación 50 (impulso 0,5) a 100 (impulso 0), con esfuerzo 0,01: r = 0,49;
    sin pesos previos, error 0,49 y cada peso del acto sube 0,15 · 0,49 / n.º de rasgos."""
    m = Pasillo(largo=4, inicio=2, cosas={3: "meta"})
    for s in range(1, 40):
        m.reiniciar(s)
        org = _organismo(m, semilla=s)
        org.latir()
        if m.fin:
            rasgos = org._ctx.onda.ev("Repertorio")["repertorio"].carga["rasgos"]   # type: ignore[union-attr]
            ultimo = org._ctx.onda.ef("Accion")["Accion"].carga["origen"]["acto"]   # type: ignore[union-attr]
            org._aprender_ultimo()
            assert org._ctx.onda.notas["error_v2"] == pytest.approx(0.49)   # type: ignore[union-attr]
            assert _seccion(org).peso(ultimo, "sesgo") == pytest.approx(0.15 * 0.49 / len(rasgos))
            return
    pytest.fail("ninguna semilla llegó a la meta en el primer latido")


# --- 3 y 4. herencia y ablación del aprendizaje ---------------------------------------------------------------------------

def test_los_pesos_pasan_al_hijo_y_con_valores_no():
    m = Pasillo(largo=6, inicio=2, cosas={5: "meta"})
    padre = _organismo(m)
    padre.vivir(60)
    legado = padre.memoria.legado(padre.ciclo)
    assert legado[SECCION] and legado[SECCION] == _seccion(padre).pesos
    hijo = _organismo(m, legado=legado)
    assert _seccion(hijo).pesos == legado[SECCION]
    sin = _organismo(_con(Pasillo(largo=6, inicio=2, cosas={5: "meta"}), nucleo_sin=("valores",)), legado=legado)
    assert _seccion(sin).pesos == {}
    mitad = _organismo(_con(Pasillo(largo=6, inicio=2, cosas={5: "meta"}),
                            mecanismos=dataclasses.replace(PERFIL_PASILLO.mecanismos, tasa_herencia=0.5)), legado=legado)
    fuertes = sorted(legado[SECCION].items(), key=lambda kv: (-abs(kv[1]), kv[0]))[:math.ceil(len(legado[SECCION]) / 2)]
    assert _seccion(mitad).pesos == dict(fuertes)


def test_con_aprender_apagado_no_cambia_ningun_peso():
    legado = {SECCION: {"recorrer|sesgo": 0.2, "ir:meta|veo:meta": 0.7, "tocar:meta|junto:meta": 1.1}}
    m = _con(Pasillo(largo=6, inicio=0, cosas={5: "meta"}), nucleo_sin=("aprender",))
    org = _organismo(m, legado=legado)
    org.vivir(60)
    assert _seccion(org).pesos == legado[SECCION]
    assert org.ciclo > 1


@pytest.mark.parametrize("sistema", ["s1", "s2", "s3"])
def test_ablacion_de_un_sistema_vale_cero(sistema):
    legado = {SECCION: {"ir:meta|sesgo": 0.3, "ir:meta|llevo:llave": 0.2}}
    m = _con(Pasillo(largo=8, inicio=1, cosas={7: "meta"}, inventario={"llave": 1.0}), nucleo_sin=(sistema,))
    onda = _organismo(m, legado=legado).latir()
    assert all(fila[int(sistema[1]) - 1] == 0.0 for fila in onda.notas["valoraciones"].values())


# --- 5. el coste de esfuerzo ------------------------------------------------------------------------------------------------

def test_sin_necesidad_de_cansancio_hay_esfuerzo_y_en_la_pradera_no():
    from ida.mundos.pradera.perfil import PERFIL_PRADERA
    v = ValorActos()
    assert con_esfuerzo(PERFIL_PASILLO)
    assert v.esfuerzo(PERFIL_PASILLO, "ir:meta", 2) == pytest.approx(0.02)
    assert v.esfuerzo(PERFIL_PASILLO, "tocar:roca", 1) == pytest.approx(0.01)
    assert v.esfuerzo(PERFIL_PASILLO, "coger:llave", 1) == pytest.approx(0.005)
    assert v.esfuerzo(PERFIL_PASILLO, "esperar", 0) == pytest.approx(0.005)
    assert not con_esfuerzo(PERFIL_PRADERA)
    assert v.esfuerzo(PERFIL_PRADERA, "ir:meta", 3) == 0.0


def test_un_paso_cuesta_el_hambre_y_el_esfuerzo():
    """A mano: un paso sin llegar a nada sube el hambre 0,01 y cuesta 0,01 de esfuerzo: r = −0,02; sin pesos, error −0,02."""
    m = Pasillo(largo=9, inicio=4)
    org = _organismo(m)
    org.latir()
    onda = org.latir()
    assert onda.notas["error_v2"] == pytest.approx(-0.02)


def test_impulso_suma_deficits_y_la_vitalidad_si_no_se_declara():
    assert impulso(PERFIL_PASILLO, {"alimentacion": 50.0, "vitalidad": 100.0}) == pytest.approx(0.5)
    assert impulso(PERFIL_PASILLO, {"alimentacion": 50.0, "vitalidad": 30.0}) == pytest.approx(1.2)
    con_salud = dataclasses.replace(PERFIL_PASILLO, necesidades=PERFIL_PASILLO.necesidades + (Necesidad("salud", ("vitalidad",)),))
    assert impulso(con_salud, {"alimentacion": 50.0, "vitalidad": 30.0}) == pytest.approx(1.2)


# --- 6. el cansancio de lo inútil ---------------------------------------------------------------------------------------------

def test_un_acto_sin_efecto_repetido_pierde_fuerza_y_la_recupera():
    """Tocar la roca no mueve nada: con un peso heredado que lo hace el mejor y sin aprender, se repite hasta que el
    cansancio lo deja por debajo de lo demás; al hacer otra cosa, el cansancio se olvida y su valor vuelve a subir."""
    legado = {SECCION: {"tocar:roca|sesgo": 0.6}}
    m = _con(Pasillo(largo=9, inicio=4, cosas={5: "roca"}), nucleo_sin=("aprender",))
    org = _organismo(m, legado=legado)
    sec = _seccion(org)
    cuentas: List[float] = []
    valores: List[float] = []
    for _ in range(40):
        onda = org.latir()
        cuentas.append(sec.cansancio.get("tocar:roca", 0.0))
        if "tocar:roca" in onda.notas["valoraciones"]:
            valores.append(sum(onda.notas["valoraciones"]["tocar:roca"]))
    assert cuentas[:3] == [0.0, 1.0, 2.0], "tocar la roca se repite sin efecto y suma cansancio"
    assert min(valores) < valores[0] - 0.3, "pierde fuerza"
    # Recupera: tras pasar de 2, haciendo otra cosa la cuenta baja (× 0,9 por latido) tres latidos seguidos.
    bajadas = [i for i in range(3, len(cuentas)) if cuentas[i - 3] >= 2.0
               and all(cuentas[j] == pytest.approx(0.9 * cuentas[j - 1]) for j in range(i - 2, i + 1))]
    assert bajadas, "haciendo otra cosa, el cansancio se olvida"


# --- 7. misma semilla, misma vida ---------------------------------------------------------------------------------------------

def _traza(m: Any, semilla: int, latidos: int, legado: Optional[Dict[str, Any]] = None) -> List[Any]:
    org = _organismo(m, semilla=semilla, legado=legado)
    traza: List[Any] = []

    def anotar(o: Any, onda: Any) -> None:
        a = onda.ef("Accion").get("Accion")
        traza.append((o.ciclo, a.carga.get("origen", {}).get("acto"), a.carga["objetivo"], onda.notas.get("error_v2")))

    org.vivir(latidos, al_latir=anotar)
    traza.append(sorted(_seccion(org).pesos.items()))
    assert org.contadores["guillotinas"] == 0
    return traza


def test_misma_semilla_misma_vida_en_el_pasillo():
    a = _traza(Pasillo(largo=9, inicio=4, cosas={0: "lava", 8: "meta", 6: "roca"}), 7, 80)
    b = _traza(Pasillo(largo=9, inicio=4, cosas={0: "lava", 8: "meta", 6: "roca"}), 7, 80)
    assert len(a) > 2 and a == b


def _minigrid() -> Any:
    pytest.importorskip("minigrid")
    from ida.mundos.minigrid import MundoMiniGrid
    return _con(MundoMiniGrid(entorno="MiniGrid-UnlockPickup-v0", contrato=2), nucleo="v2")


def _minihack() -> Any:
    pytest.importorskip("minihack")
    pytest.importorskip("nle")
    from ida.mundos.minihack import MundoMiniHack
    return _con(MundoMiniHack(entorno="MiniHack-KeyRoom-S5-v0", contrato=2, manual=False), nucleo="v2")


def _linaje(m: Any, vidas: int = 3) -> List[Any]:
    """Tres vidas seguidas de un linaje, con la herencia, en los niveles de la semilla 33."""
    base, legado, salida = Azar(33), {}, []
    try:
        for g in range(1, vidas + 1):
            az = base.derivar(10000 + g)
            m.reiniciar(az.semilla)
            org = _organismo(m, semilla=int(az.semilla or 0), legado=legado)
            traza: List[Any] = []
            org.vivir(400, al_latir=lambda o, onda, t=traza: t.append(onda.ef("Accion")["Accion"].carga["objetivo"]))
            legado = org.memoria.legado(org.ciclo)
            salida.append((traza, org.contadores["guillotinas"], sorted(_seccion(org).pesos.items())))
    finally:
        m.cerrar()
    return salida


@pytest.mark.parametrize("crear", [_minigrid, _minihack], ids=["minigrid", "minihack"])
def test_misma_semilla_misma_vida(crear):
    a, b = _linaje(crear()), _linaje(crear())
    assert a == b
    assert all(cortados == 0 for _, cortados, _ in a)


# --- 8. nada de v2 lee el mundo -------------------------------------------------------------------------------------------------

INTERFAZ_MUNDO = {"nombre", "perfil", "reiniciar", "observar", "ejecutar", "primitivas", "ejecutar_primitivas", "verbos",
                  "terminado", "registro", "manual", "puntuacion", "vista", "escena", "opciones", "cerrar"}


class SoloInterfaz:
    """Envuelve un mundo y solo deja usar el contrato ``Mundo``: cualquier otro atributo es un error."""

    def __init__(self, mundo: Any) -> None:
        object.__setattr__(self, "_mundo", mundo)

    def __getattr__(self, nombre: str) -> Any:
        if nombre not in INTERFAZ_MUNDO:
            raise AssertionError(f"se leyó el atributo del mundo «{nombre}»")
        return getattr(object.__getattribute__(self, "_mundo"), nombre)


@pytest.mark.parametrize("crear", [lambda: Pasillo(largo=9, inicio=4, cosas={0: "lava", 8: "meta", 6: "roca"}, inventario={"llave": 1.0}),
                                   _minigrid], ids=["pasillo", "minigrid"])
def test_el_nucleo_v2_solo_usa_el_contrato_del_mundo(crear):
    m = crear()
    m.reiniciar(31)
    org = _organismo(SoloInterfaz(m))
    org.vivir(150)
    assert org.ciclo > 1


def test_las_piezas_de_v2_no_leen_la_observacion_ni_importan_mundos():
    from ida.core.actuar import tribunal_v2
    from ida.core.memoria import valor_actos
    from ida.cuerpos.cuadricula.core.sentir import repertorio
    from ida.s1.reaccionar import valor_presente
    from ida.s2.reaccionar import valor_llevado
    from ida.s3.reaccionar import valor_plan
    from ida.sistemas import valor_actos as valoracion
    for modulo in (tribunal_v2, valor_actos, repertorio, valor_presente, valor_llevado, valor_plan, valoracion):
        fuente = inspect.getsource(modulo)
        assert "ida.mundos" not in fuente, modulo.__name__
        assert not re.search(r"\.observacion\b|\bmundo\.|\.mundo\b(?!\s+import)", fuente), modulo.__name__


def test_contexto_de_la_novedad():
    assert contexto(["sesgo", "veo:x", "junto:y", "bajo:z", "llevo:k"]) == ("junto:y", "llevo:k")


def test_heredar_respeta_memoria_apagada():
    sec = PesosActos()
    sec.activa = False
    assert sec.heredar({SECCION: {"a|b": 1.0}}) == 0 and sec.pesos == {}
    assert os.path.basename(__file__) == "test_nucleo_v2.py"


# --- encargo 70 (hito 2), pieza 1: recorrer hacia lo no visto ---------------------------------------------------------------

def test_recorrer_va_a_lo_no_pisado_que_toca_lo_nunca_visto():
    """Una sala de 3 × 3 vista entera más un pasillo hacia lo no visto: la casilla no pisada más cercana está dentro de
    la sala, pero la meta de recorrer es la del pasillo que toca lo nunca visto. Sin nada sin ver, como antes."""
    from ida.cuerpos.cuadricula.core.sentir.repertorio import Repertorio
    rep = Repertorio()
    sala = {(x, y) for x in range(3) for y in range(3)}
    rep.mapa = dict.fromkeys(sala, "suelo") | {(x, y): "pared" for x in range(-1, 4) for y in (-1, 3) if (x, y) != (3, 1)}
    rep.mapa.update({(-1, 0): "pared", (-1, 1): "pared", (-1, 2): "pared", (3, 0): "pared", (3, 2): "pared", (3, 1): "suelo"})
    rep.pisado = sala - {(0, 0), (2, 2)}
    libres = sala | {(3, 1)}
    assert rep.por_recorrer(libres, set()) == {(3, 1)}   # (4, 1) nunca se ha visto
    rep.mapa[(4, 1)] = "pared"
    rep.mapa.update({(4, 0): "pared", (4, 2): "pared"})
    assert rep.por_recorrer(libres, set()) == {(0, 0), (2, 2), (3, 1)}   # todo visto: lo no pisado, como hoy
    assert rep.por_recorrer(libres, {(2, 2)}) == {(0, 0), (3, 1)}        # nunca donde hay un agente


# --- encargo 70 (hito 2), pieza 2: el peligro, de S1 ---------------------------------------------------------------------------

def _peligro(org: Organismo) -> Any:
    from ida.s1.reaccionar.valor_presente import SECCION_PELIGRO
    return org.memoria.seccion(SECCION_PELIGRO)


def test_lo_que_estuvo_en_contacto():
    """Encargo 70-C: la cosa de la casilla contigua del último paso (recordada antes, agente o no), la de debajo después
    del paso y los agentes cercanos de antes del paso; todo a la vez."""
    from ida.cuerpos.cuadricula.core.sentir.repertorio import Repertorio
    from ida.s1.reaccionar.valor_presente import presentes
    assert Repertorio.CERCA_AGENTE == Repertorio.ALCANCE_CUERPO + Repertorio.PASO_AGENTE == 2
    hacia = {"ir:lava": ["lava", False], "tocar:lobo": ["lobo", True]}
    assert presentes((100.0, hacia, "", ["lobo"]), "ir:lava") == ["lava", "lobo"]
    assert presentes((100.0, hacia, "", []), "recorrer", "trampa") == ["trampa"]
    assert presentes((100.0, hacia, "trampa", []), "recorrer") == []   # lo de debajo de antes, ya dejado atrás
    assert presentes((100.0, hacia, "", ["lobo", "oso"]), "tocar:lobo") == ["lobo", "oso"]
    assert presentes((100.0, hacia, "", []), None) == []


def test_el_miedo_es_la_media_del_daño_por_contacto():
    """Rescorla y Wagner con ganancia 1/n (encargo 70-C): de una vez ante lo nuevo, la media de lo vivido, el error se
    reparte por la novedad de cada clase y el miedo injustificado se extingue."""
    from ida.s1.reaccionar.valor_presente import Peligro
    sec = Peligro()
    sec.contacto(["lava"], 1.0)
    assert sec.dano == {"lava": 1.0} and sec.n == {"lava": 1.0}   # una sola experiencia
    sec = Peligro()
    for d in (0.3, 0.1, 0.2):
        sec.contacto(["lobo"], d)
    assert sec.dano["lobo"] == pytest.approx(0.2) and sec.n["lobo"] == 3.0   # la media
    # Lo conocido e inofensivo (n = 3) con lo nuevo: el error va sobre todo a lo nuevo.
    sec = Peligro()
    for _ in range(3):
        sec.contacto(["roca"], 0.0)
    sec.contacto(["roca", "lobo"], 0.4)   # a: roca 1/4, lobo 1; total 5/4
    assert sec.dano["roca"] == pytest.approx(0.4 * 0.25 * 0.25 / 1.25)
    assert sec.dano["lobo"] == pytest.approx(0.4 * 1.0 * 1.0 / 1.25)
    # Extinción: lo temido sin daño baja hacia la media.
    sec = Peligro()
    sec.contacto(["rio"], 0.3)
    for _ in range(9):
        sec.contacto(["rio"], 0.0)
    assert sec.dano["rio"] == pytest.approx(0.03)
    sec.contacto(["rio"], 5.0)
    assert sec.dano["rio"] <= 1.0
    sec.contacto([], 1.0)   # sin nada en contacto no cambia nada
    assert set(sec.dano) == {"rio"}


def test_limite_conocido_lo_inofensivo_muchas_veces_casi_no_se_aprende_a_temer():
    """El límite declarado del encargo 70-C (la sorpresa no devuelve la capacidad de aprender; Pearce y Hall, 1980,
    queda para después del hito 2): 500 contactos inofensivos y un daño de 0,3 dejan un miedo casi nulo."""
    from ida.s1.reaccionar.valor_presente import Peligro
    sec = Peligro()
    for _ in range(500):
        sec.contacto(["perro"], 0.0)
    sec.contacto(["perro"], 0.3)
    assert sec.dano["perro"] == pytest.approx(0.3 / 501) and sec.dano["perro"] < 0.001


class PasilloConDaño(Pasillo):
    """El pasillo con vitalidad: cada paso del mundo quita ``hambre_dana`` si la alimentación está a 0, ``quema`` al pisar
    las casillas de ``quemadas`` y ``mordisco`` si hay un «lobo» (agente) contiguo. ``t0``: pasos ya vividos al nacer."""

    def __init__(self, quemadas: Tuple[int, ...] = (), mordisco: float = 0.0, lobo: Optional[int] = None,
                 hambre_dana: float = 0.0, t0: int = 0, **kw: Any) -> None:
        self.quemadas, self.mordisco, self.lobo, self.hambre_dana, self.t0 = set(quemadas), mordisco, lobo, hambre_dana, t0
        super().__init__(**kw)

    def reiniciar(self, semilla: Optional[int]) -> None:
        super().reiniciar(semilla)
        self.t, self.vit = self.t0, 100.0

    def observar(self) -> Observacion:
        o = super().observar()
        if self.lobo is not None:
            o.entidades.append(Entidad(f"lobo_{self.lobo}_0", "lobo", {"proximidad": 1.0, "agente": 1.0}, {"pos": (self.lobo, 0)}))
        o.vitales["vitalidad"] = 0.0 if self.muerto else self.vit
        return o

    def ejecutar_primitivas(self, primitivas: List[str]) -> Efecto:
        ef = super().ejecutar_primitivas(primitivas)
        antes = self.vit
        if self.hambre_dana and max(0.0, 50.0 - self.t) <= 0.0 and not self.saciado:
            self.vit -= self.hambre_dana
        if self.x in self.quemadas:
            self.vit -= 10.0
        if self.lobo is not None and abs(self.lobo - self.x) <= 1:
            self.vit -= self.mordisco
        ef.delta["vitalidad"] = self.vit - antes
        return ef


def test_el_daño_por_hambre_junto_a_una_cosa_no_enseña_nada():
    """Con la alimentación agotada la vitalidad baja en cada paso, también al tocar la roca contigua (como quien busca
    agua con sed): el daño es del propio cuerpo y no se aprende a temer nada (encargo 70-B, a)."""
    m = PasilloConDaño(largo=4, inicio=1, cosas={2: "roca"}, hambre_dana=2.0, t0=50)
    org = _organismo(m, semilla=3, legado={SECCION: {"tocar:roca|sesgo": 1.0}})
    org.vivir(10)
    assert m.vit < 100.0
    assert _peligro(org).dano == {}


def test_pisar_una_casilla_sin_cosa_camino_de_una_meta_lejana_no_hace_temer_la_meta():
    m = PasilloConDaño(largo=9, inicio=0, cosas={8: "meta"}, quemadas=(1, 2, 3, 4, 5, 6))
    for s in range(1, 30):
        m.reiniciar(s)
        org = _organismo(m, semilla=s)
        org.vivir(40)
        if m.vit < 100.0:
            assert not [c for c, d in _peligro(org).dano.items() if d > 0.0]
            return
    pytest.fail("ninguna semilla pisó las casillas que queman")


def test_el_ataque_de_un_agente_contiguo_enseña_a_temerlo():
    m = PasilloConDaño(largo=9, inicio=4, cosas={8: "meta"}, lobo=5, mordisco=10.0)
    org = _organismo(m, semilla=2)
    for _ in range(3):
        org.latir()
    assert _peligro(org).dano.get("lobo") == pytest.approx(0.1)


def test_morir_en_la_lava_enseña_a_temer_la_lava():
    """Morir en la lava desde vitalidad 100: la lava queda con daño 1, de una sola experiencia."""
    m = Pasillo(largo=4, inicio=1, cosas={0: "lava"})
    for s in range(1, 40):
        m.reiniciar(s)
        org = _organismo(m, semilla=s)
        org.vivir(60)
        if m.muerto:
            assert _peligro(org).dano["lava"] == 1.0
            assert not [c for c, d in _peligro(org).dano.items() if d > 0.0 and c != "lava"]
            return
    pytest.fail("ninguna semilla acabó en la lava")


class PasilloQueMata(PasilloConDaño):
    """Nace con vitalidad ``vit0`` y muere al llegar a 0."""

    def __init__(self, vit0: float = 100.0, **kw: Any) -> None:
        self.vit0 = vit0
        super().__init__(**kw)

    def reiniciar(self, semilla: Optional[int]) -> None:
        super().reiniciar(semilla)
        self.vit = self.vit0

    def ejecutar_primitivas(self, primitivas: List[str]) -> Efecto:
        ef = super().ejecutar_primitivas(primitivas)
        if self.vit <= 0.0:
            self.fin = self.muerto = ef.muerte = True
        return ef


def test_morir_cuenta_la_vitalidad_que_quedaba_sin_minimo_para_los_agentes():
    """Con vitalidad 10, el mordisco del lobo contiguo mata: cuenta 0,1 (el mínimo de 0,2 del encargo 70 desaparece)."""
    from ida.s1.reaccionar.valor_presente import ValorPresente
    assert not hasattr(ValorPresente, "DANO_MINIMO_AGENTE")
    m = PasilloQueMata(vit0=10.0, largo=9, inicio=4, cosas={8: "meta"}, lobo=5, mordisco=10.0)
    org = _organismo(m, semilla=2)
    org.vivir(5)
    assert m.muerto
    assert _peligro(org).dano == {"lobo": pytest.approx(0.1)}


def test_s1_resta_el_peligro_a_ir_y_a_los_actos_sobre_la_clase_y_se_siguen_ofreciendo():
    from ida.s1.reaccionar.valor_presente import SECCION_PELIGRO
    legado = {SECCION_PELIGRO: {"lava": 0.4}, SECCION: {"ir:lava|sesgo": 0.3}}
    m = Pasillo(largo=6, inicio=1, cosas={0: "lava", 5: "meta"})
    onda = _organismo(m, legado=legado).latir()
    val = onda.notas["valoraciones"]
    assert "tocar:lava" in val and "ir:lava" in val   # se siguen ofreciendo
    assert val["ir:lava"][0] == pytest.approx(0.3 - 2 * 0.5 * 0.4)   # 2 · neuroticismo · daño
    assert val["tocar:lava"][0] == pytest.approx(-0.4)
    assert val["ir:meta"][0] == pytest.approx(0.0) and val["recorrer"][0] == pytest.approx(0.0)


def test_el_camino_no_pisa_lo_inmovil_peligroso():
    """Con la lava heredada (daño 1), recorrer, ir y los pasos al azar nunca van a la casilla de la lava."""
    from ida.s1.reaccionar.valor_presente import SECCION_PELIGRO
    m = Pasillo(largo=6, inicio=1, cosas={0: "lava", 5: "meta"})
    org = _organismo(m, legado={SECCION_PELIGRO: {"lava": 1.0}})
    vistos = 0
    for _ in range(40):
        onda = org.latir()
        rep = onda.ev("Repertorio").get("repertorio")
        if rep is not None:
            for a in rep.carga["actos"]:
                if a["clave"] in ("recorrer", "ir:lava", "ir:meta"):
                    vistos += 1
                    assert a["objetivo"] != "celda_0_0", a
        if m.fin:
            break
    assert vistos > 0 and not m.muerto


def test_el_camino_evita_lo_contiguo_a_un_agente_que_hizo_daño_si_hay_otro():
    from ida.cuerpos.cuadricula.core.sentir.repertorio import Repertorio

    class _Ctx:
        azar = Azar(5)

    rep = Repertorio()
    libres = {(x, y) for x in range(3) for y in range(3)}
    rodean = {(x, y) for x in range(0, 3) for y in range(-2, 1)}   # un lobo en (1, -1)
    assert rep._camino(_Ctx(), (0, 0), {(2, 0)}, set(), libres, set()) == (1, 0)
    assert rep._camino(_Ctx(), (0, 0), {(2, 0)}, set(), libres, rodean) == (0, 1)   # rodea
    pasillo = {(0, 0), (1, 0), (2, 0)}
    assert rep._camino(_Ctx(), (0, 0), {(2, 0)}, set(), pasillo, rodean) == (1, 0)   # no hay otro camino


def test_el_peligro_se_hereda_y_con_la_ablacion_no_existe():
    from ida.nucleo.mundo import ABLACIONES_V2
    from ida.s1.reaccionar.valor_presente import SECCION_PELIGRO
    assert "peligro" in ABLACIONES_V2
    m = Pasillo(largo=4, inicio=1, cosas={0: "lava"})
    hijo = _organismo(m, legado={SECCION_PELIGRO: {"lava": 1.0}})
    assert _peligro(hijo).dano == {"lava": 1.0}
    assert hijo.memoria.legado(hijo.ciclo)[SECCION_PELIGRO] == {"lava": 1.0}
    # Encargo 70-C: d y n se heredan juntos; con tasa menor que 1, n pasa solo en las clases cuyo d pasa.
    from ida.s1.reaccionar.valor_presente import SECCION_PELIGRO_VECES, Peligro
    padre = Peligro()
    for c, d in (("lava", 1.0), ("rio", 0.0), ("rio", 0.0), ("lobo", 0.3)):
        padre.contacto([c], d)
    legado = padre.legado(0)
    assert legado == {SECCION_PELIGRO: {"lava": 1.0, "rio": 0.0, "lobo": 0.3},
                      SECCION_PELIGRO_VECES: {"lava": 1.0, "rio": 2.0, "lobo": 1.0}}
    todo, parte = Peligro(), Peligro()
    assert todo.heredar(legado) == 3 and todo.n == legado[SECCION_PELIGRO_VECES]
    assert parte.heredar(legado, tasa=0.5) == 2   # las de mayor d: lava y lobo
    assert parte.dano == {"lava": 1.0, "lobo": 0.3} and parte.n == {"lava": 1.0, "lobo": 1.0}
    sin = _organismo(_con(Pasillo(largo=4, inicio=1, cosas={0: "lava"}), nucleo_sin=("peligro",)),
                     legado={SECCION_PELIGRO: {"lava": 1.0}})
    assert not sin.memoria.tiene_seccion(SECCION_PELIGRO)


# --- encargo 70 (hito 2), pieza 3: vivir con varias necesidades ------------------------------------------------------------------

PERFIL_DOS = dataclasses.replace(PERFIL_PASILLO, duerme=True, necesidades=(
    Necesidad("hambre", ("alimentacion",), 100.0, "nutritivo"), Necesidad("cansancio", ("energia",), 60.0)))


class PasilloConSueño(Pasillo):
    """El pasillo con comer y dormir. La energía empieza en 20 y dormir la sube 30 por paso hasta 100; el mundo decide el
    sueño (``Observacion.dormido``) y despierta al llegar a 100."""

    def __init__(self, **kw: Any) -> None:
        super().__init__(**kw)
        self.perfil = PERFIL_DOS

    def reiniciar(self, semilla: Optional[int]) -> None:
        super().reiniciar(semilla)
        self.energia, self.dormido = 20.0, False

    def observar(self) -> Observacion:
        o = super().observar()
        o.vitales["energia"] = o.vitales["descanso"] = self.energia
        o.dormido = self.dormido
        return o

    def verbos(self) -> Set[Verbo]:
        return {Verbo.MOVER, Verbo.COGER, Verbo.COMER, Verbo.DORMIR}

    def primitivas(self) -> List[str]:
        return super().primitivas() + ["sleep"]

    def ejecutar_primitivas(self, primitivas: List[str]) -> Efecto:
        if "sleep" in primitivas or self.dormido:
            self.t += 1
            antes = self.energia
            self.energia = min(100.0, self.energia + 30.0)
            self.dormido = self.energia < 100.0
            return Efecto(True, {"energia": self.energia - antes}, medidas={})
        return super().ejecutar_primitivas(primitivas)


def _actos(onda: Any) -> List[str]:
    return [a["clave"] for a in onda.ev("Repertorio")["repertorio"].carga["actos"]]


def test_comer_cada_clase_contigua_y_dormir_si_el_mundo_los_tiene():
    onda = _organismo(PasilloConSueño(largo=6, inicio=1, cosas={0: "roca", 2: "meta"})).latir()
    assert {"comer:roca", "comer:meta", "dormir"} <= set(_actos(onda))   # sin filtrar por si alimenta
    sin = _organismo(Pasillo(largo=6, inicio=1, cosas={0: "roca", 2: "meta"})).latir()
    assert not [a for a in _actos(sin) if a.startswith(("comer:", "dormir"))]


def test_siento_una_necesidad_cuando_su_deficit_pasa_de_0_5_y_s1_la_valora():
    from ida.cuerpos.cuadricula.core.sentir.repertorio import Repertorio
    assert Repertorio.APRIETA == 0.5
    org = _organismo(PasilloConSueño(largo=9, inicio=4, cosas={8: "meta"}),
                     legado={SECCION: {"dormir|siento:cansancio": 0.7, "ir:meta|siento:hambre": 0.4}})
    onda = org.latir()   # hambre 0,5 (no pasa), cansancio (60 − 20) / 60 = 0,67
    rasgos = onda.ev("Repertorio")["repertorio"].carga["rasgos"]
    assert "siento:cansancio" in rasgos and "siento:hambre" not in rasgos
    assert onda.notas["valoraciones"]["dormir"][0] == pytest.approx(0.7)   # S1
    assert onda.notas["valoraciones"]["ir:meta"][0] == pytest.approx(0.0)
    # Y no cuenta para el cansancio de lo inútil: no está en la firma.
    assert not [r for r in onda.ev("Repertorio")["repertorio"].carga["firma"][1] if r.startswith("siento:")]


def test_dormido_sigue_el_ciclo_del_core_y_el_sueño_se_aprende_entero_al_despertar():
    """Dormir desde energía 20 (déficit 0,67) a 100 (0) en tres pasos: el acto «dormir» se aprende una vez, al despertar,
    con todo lo que bajó el impulso (sin esfuerzo: hay necesidad de cansancio)."""
    legado = {SECCION: {"dormir|sesgo": 1.5}}
    org = _organismo(PasilloConSueño(largo=9, inicio=4, cosas={8: "meta"}), legado=legado)
    sec = _seccion(org)
    onda = org.latir()
    assert onda.notas["elegido"] == "dormir"
    rasgos = onda.ev("Repertorio")["repertorio"].carga["rasgos"]
    impulso_antes = impulso(PERFIL_DOS, {"alimentacion": 50.0, "energia": 20.0})
    errores = []
    for _ in range(2):   # 50 y 80 de energía: el mundo lo tiene dormido
        onda = org.latir()
        assert org.soma.dormido and "valoraciones" not in onda.notas   # decide el Core («sigue dormido»), no el repertorio
        errores.append(onda.notas.get("error_v2"))
    assert errores == [None, None]   # mientras duerme no se aprende nada
    onda = org.latir()               # despierto (energía 100): se aprende el sueño entero
    impulso_despues = impulso(PERFIL_DOS, {"alimentacion": 50.0 - 3, "energia": 100.0})
    q = siguiente = 1.5   # «dormir|sesgo» es el único peso: Q del sueño y, antes de aprender, el mejor Q de ahora
    assert onda.notas["error_v2"] == pytest.approx(impulso_antes - impulso_despues + 0.97 * siguiente - q, abs=1e-4)
    assert sec.peso("dormir", "sesgo") > 1.5 and rasgos


def test_la_señal_de_la_pradera_cuenta_sus_cuatro_necesidades_y_no_tiene_esfuerzo():
    from ida.mundos.pradera.perfil import PERFIL_PRADERA
    assert {n.nombre for n in PERFIL_PRADERA.necesidades} == {"hambre", "sed", "cansancio", "salud"}
    valores = {"comida": 50.0, "agua": 19.0, "energia": 30.0, "vitalidad": 80.0}
    esperado = (95 - 50) / 95 + (95 - 19) / 95 + (60 - 30) / 60 + (100 - 80) / 100
    assert impulso(PERFIL_PRADERA, valores) == pytest.approx(esperado)
    assert not con_esfuerzo(PERFIL_PRADERA)


# --- encargo 70-C, 1: aliviar una necesidad es un efecto ----------------------------------------------------------------------

class PasilloConFuente(PasilloConSueño):
    """Comer la «fuente» contigua (a la derecha, hacia donde mira) devuelve ``alivio`` pasos de hambre y no cambia nada
    más: ni la posición, ni lo percibido, ni lo que se lleva. Nace con 20 pasos de hambre."""

    def __init__(self, alivio: int = 5, **kw: Any) -> None:
        self.alivio = alivio
        super().__init__(**kw)

    def reiniciar(self, semilla: Optional[int]) -> None:
        super().reiniciar(semilla)
        self.t = 20

    def ejecutar_primitivas(self, primitivas: List[str]) -> Efecto:
        antes = max(0.0, 50.0 - self.t)
        ef = super().ejecutar_primitivas(primitivas)
        if "do" in primitivas and self.cosas.get(self.x + 1) == "fuente":
            self.t = max(0, self.t - self.alivio)
            ef.delta["alimentacion"] = max(0.0, 50.0 - self.t) - antes
        return ef


def _cansancio_de_comer(alivio: int) -> Tuple[List[str], List[float]]:
    m = _con(PasilloConFuente(alivio=alivio, largo=9, inicio=4, cosas={5: "fuente"}), nucleo_sin=("aprender",))
    org = _organismo(m, legado={SECCION: {"comer:fuente|sesgo": 1.0}})
    sec = _seccion(org)
    elegidos, cuentas = [], []
    for _ in range(4):
        elegidos.append(org.latir().notas["elegido"])
        cuentas.append(sec.cansancio.get("comer:fuente", 0.0))
    return elegidos, cuentas


def test_aliviar_una_necesidad_cuenta_como_efecto():
    """Comer la fuente no cambia la firma; si el hambre baja, no suma cansancio (encargo 70-C, 1). Si no alivia, suma
    como tocar una pared. Los actos de desplazarse no se salvan por aliviar."""
    from ida.core.memoria.valor_actos import ACTOS_DE_DESPLAZARSE
    assert ACTOS_DE_DESPLAZARSE == ("recorrer", "ir", "alejarse", "mover")   # «mover»: repertorio general (encargo 80)
    elegidos, cuentas = _cansancio_de_comer(alivio=5)
    assert elegidos == ["comer:fuente"] * 4 and cuentas == [0.0] * 4
    elegidos, cuentas = _cansancio_de_comer(alivio=0)
    assert elegidos[:3] == ["comer:fuente"] * 3 and cuentas[:3] == [0.0, 1.0, 2.0]


def test_ninguna_regla_del_hito_2_nombra_cosas_de_un_mundo():
    from ida.core.memoria import valor_actos
    from ida.cuerpos.cuadricula.core.sentir import repertorio
    from ida.s1.reaccionar import valor_presente
    for modulo in (valor_actos, repertorio, valor_presente):
        fuente = inspect.getsource(modulo).lower()
        for palabra in ("agua", "fruta", "lobo", "lava", "monstruo", "rio", "arbusto"):
            assert not re.search(rf"\b{palabra}\b", fuente), (modulo.__name__, palabra)


# --- encargo 76: familiaridad heredada (F), trazas cortadas (W) y defensa innata (B) ------------------------------------------

class PasilloConLobo(PasilloConDaño):
    """El pasillo con un «lobo» (agente) y el verbo ATACAR."""

    def verbos(self) -> Set[Verbo]:
        return super().verbos() | {Verbo.ATACAR}


def _s1(m: Mundo, legado: Dict[str, Any]) -> Dict[str, float]:
    """La valoración de S1 de cada acto en el primer latido."""
    return {k: v[0] for k, v in _organismo(m, legado=legado).latir().notas["valoraciones"].items()}


def test_las_tres_piezas_tienen_su_ablacion():
    from ida.nucleo.mundo import ABLACIONES_V2
    assert {"familiaridad", "trazas", "defensa"} <= set(ABLACIONES_V2)


def test_la_defensa_suma_el_empuje_innato_a_tocar_un_agente_contiguo_que_ha_hecho_daño():
    from ida.s1.reaccionar.valor_presente import SECCION_PELIGRO, empuje_defensa
    from ida.s2.reaccionar.valor_llevado import ValorLlevado
    assert empuje_defensa() == pytest.approx(ValorLlevado.CURIOSIDAD * Arquetipo().apertura) == pytest.approx(0.25)
    legado = {SECCION_PELIGRO: {"lobo": 0.4}}
    con = _s1(PasilloConLobo(largo=6, inicio=1, lobo=2), legado)
    sin = _s1(_con(PasilloConLobo(largo=6, inicio=1, lobo=2), nucleo_sin=("defensa",)), legado)
    assert sin["tocar:lobo"] == pytest.approx(-2 * 0.5 * 0.4)
    assert con["tocar:lobo"] == pytest.approx(-2 * 0.5 * 0.4 + 0.25)
    assert {k: v for k, v in con.items() if k != "tocar:lobo"} == {k: v for k, v in sin.items() if k != "tocar:lobo"}


def test_la_defensa_es_igual_para_todos_los_caracteres():
    """Lo innato no depende de la apertura del individuo (la de partida del Equilibrado)."""
    from ida.s1.reaccionar.valor_presente import SECCION_PELIGRO
    m = PasilloConLobo(largo=6, inicio=1, lobo=2)
    memoria = Memoria(m.perfil.memoria)
    memoria.heredar({SECCION_PELIGRO: {"lobo": 0.4}}, 1.0)
    curioso = dict(EQUILIBRADO, apertura=0.9)
    org = Organismo(m, crear_sistemas(m.perfil), Arquetipo(linaje="v2", **curioso), memoria, Azar(31))
    org.ops_por_ms = 40.0
    assert org.latir().notas["valoraciones"]["tocar:lobo"][0] == pytest.approx(-2 * 0.5 * 0.4 + 0.25)


def test_con_aprender_apagado_la_defensa_sigue():
    """«aprender» apaga los pesos, F y W, no la defensa innata ni el peligro (que tiene su ablación, «peligro»)."""
    from ida.s1.reaccionar.valor_presente import SECCION_PELIGRO
    m = _con(PasilloConLobo(largo=6, inicio=1, lobo=2), nucleo_sin=("aprender",))
    assert _s1(m, {SECCION_PELIGRO: {"lobo": 0.4}})["tocar:lobo"] == pytest.approx(-2 * 0.5 * 0.4 + 0.25)
    m = _con(PasilloConLobo(largo=6, inicio=1, lobo=2, mordisco=10.0), nucleo_sin=("aprender",))
    org = _organismo(m, semilla=2)
    for _ in range(3):
        org.latir()
    assert _peligro(org).dano.get("lobo") == pytest.approx(0.1)   # el peligro se sigue aprendiendo


def test_la_defensa_no_actua_sin_daño_ni_a_distancia_ni_sin_atacar():
    from ida.s1.reaccionar.valor_presente import SECCION_PELIGRO
    # Algo que nunca ha hecho daño
    assert _s1(PasilloConLobo(largo=6, inicio=1, lobo=2), {})["tocar:lobo"] == pytest.approx(0.0)
    assert _s1(PasilloConLobo(largo=6, inicio=1, lobo=2), {SECCION_PELIGRO: {"lobo": 0.0}})["tocar:lobo"] == pytest.approx(0.0)
    # A distancia: no se ofrece tocar y ningún acto cambia
    legado = {SECCION_PELIGRO: {"lobo": 0.4}}
    lejos = _s1(PasilloConLobo(largo=6, inicio=1, lobo=4), legado)
    assert "tocar:lobo" not in lejos
    assert lejos == _s1(_con(PasilloConLobo(largo=6, inicio=1, lobo=4), nucleo_sin=("defensa",)), legado)
    # Un mundo sin ATACAR
    assert _s1(PasilloConDaño(largo=6, inicio=1, lobo=2), legado)["tocar:lobo"] == pytest.approx(-2 * 0.5 * 0.4)
    # Tocar algo contiguo que no es un agente, aunque haya hecho daño
    assert _s1(PasilloConLobo(largo=6, inicio=1, cosas={2: "lava"}), {SECCION_PELIGRO: {"lava": 0.4}})["tocar:lava"] \
        == pytest.approx(-2 * 0.5 * 0.4)


def test_la_defensa_no_actua_en_la_pradera():
    from ida.mundos.pradera import MundoPradera
    from ida.mundos.pradera.adaptador import LOBO
    from ida.s1.reaccionar.valor_presente import SECCION_PELIGRO
    assert Verbo.ATACAR not in MundoPradera(manual=False).verbos()
    legado = {SECCION_PELIGRO: {LOBO: 1.0}}
    trazas = []
    for sin in ((), ("defensa",)):
        m = _con(MundoPradera(manual=False), nucleo="v2", nucleo_sin=sin)
        m.reiniciar(5)
        trazas.append(_traza(m, 5, 300, legado=legado))
    assert trazas[0] == trazas[1]


def test_la_familiaridad_pasa_al_hijo_y_se_suma_a_la_suya():
    from ida.core.memoria.valor_actos import SECCION_VECES
    padre = _organismo(Pasillo(largo=9, inicio=4, cosas={0: "lava", 8: "meta", 6: "roca"}), semilla=7)
    padre.vivir(20)
    veces = dict(_seccion(padre).veces)
    legado = padre.memoria.legado(padre.ciclo)
    assert veces and SECCION_VECES in legado
    hijo = _organismo(Pasillo(largo=9, inicio=4, cosas={0: "lava", 8: "meta", 6: "roca"}), legado=legado)
    assert _seccion(hijo).veces == veces
    nieto = PesosActos(familiaridad=True)
    nieto.veces[next(iter(veces))] = 1
    nieto.heredar(legado)
    assert nieto.veces[next(iter(veces))] == veces[next(iter(veces))] + 1
    for sin in (("familiaridad",), ("aprender",), ("valores",)):
        otro = _organismo(_con(Pasillo(largo=9, inicio=4, cosas={0: "lava", 8: "meta", 6: "roca"}), nucleo_sin=sin), legado=legado)
        assert _seccion(otro).veces == {}, sin
    sin_f = _organismo(_con(Pasillo(largo=9, inicio=4), nucleo_sin=("familiaridad",)), semilla=7)
    sin_f.vivir(20)
    assert SECCION_VECES not in sin_f.memoria.legado(sin_f.ciclo)


def test_la_familiaridad_con_tasa_pasa_las_de_mas_veces():
    from ida.core.memoria.valor_actos import SECCION_VECES
    legado = {SECCION_VECES: [["a", [], 5], ["b", ["junto:x"], 1], ["c", [], 3], ["d", [], 0]]}
    sec = PesosActos(familiaridad=True)
    sec.heredar(legado, tasa=0.5)
    assert sec.veces == {("a", ()): 5, ("c", ()): 3}


def test_un_legado_sin_veces_se_carga_sin_error():
    org = _organismo(Pasillo(largo=6, inicio=1, cosas={5: "meta"}), legado={SECCION: {"recorrer|sesgo": 0.1}})
    assert _seccion(org).pesos == {"recorrer|sesgo": 0.1} and _seccion(org).veces == {}
    org.vivir(5)


def test_trazas_cortadas_tras_un_acto_que_no_era_el_de_mayor_q():
    from types import SimpleNamespace
    sec = PesosActos()
    sec.pesos = {"a|sesgo": 1.0, "b|sesgo": 0.2}
    assert sec.mayor_q("a", ["sesgo"], ["a", "b"]) and not sec.mayor_q("b", ["sesgo"], ["a", "b"])
    assert sec.mayor_q("b", ["sesgo"], [])

    def ctx(sin: Tuple[str, ...] = ()) -> Any:
        return SimpleNamespace(perfil=dataclasses.replace(PERFIL_PASILLO, nucleo_sin=sin), onda=SimpleNamespace(notas={}),
                               soma=SimpleNamespace(error_prediccion=lambda e: None))

    sec.actos_previos = ["a", "b"]
    assert ValorActos._fuera_de_politica(ctx(), sec, "b", ["sesgo"])
    assert not ValorActos._fuera_de_politica(ctx(), sec, "a", ["sesgo"])
    for sin in (("trazas",), ("aprender",)):
        assert not ValorActos._fuera_de_politica(ctx(sin), sec, "b", ["sesgo"]), sin
    sec.traza = {"a|sesgo": 0.5, "a|veo:x": 0.3}
    ValorActos()._td(ctx(), sec, "b", ["sesgo"], 0.0, 0.0, cortar=True)
    assert set(sec.traza) == {"b|sesgo"}
    sec.traza = {"a|sesgo": 0.5}
    ValorActos()._td(ctx(), sec, "b", ["sesgo"], 0.0, 0.0, cortar=False)
    assert set(sec.traza) == {"a|sesgo", "b|sesgo"}


def test_tocar_un_agente_contiguo_en_minihack_es_atacar():
    """A2 (encargo 76): en MiniHack, tocar un agente contiguo es un ataque de verdad: el cuerpo no entra en su casilla y
    NetHack responde con un golpe, un fallo o una muerte; nunca pregunta si de verdad se quiere atacar."""
    pytest.importorskip("minihack")
    pytest.importorskip("nle")
    from ida.mundos.minihack import MundoMiniHack
    m = _con(MundoMiniHack(entorno="MiniHack-Room-Monster-15x15-v0", contrato=2, manual=False), nucleo="v2")
    assert Verbo.ATACAR in m.verbos()
    tocados, con_golpe = 0, 0
    previo: Dict[str, Any] = {}

    def anotar(o: Any, onda: Any) -> None:
        nonlocal tocados, con_golpe
        a = onda.ef("Accion").get("Accion")
        acto = (a.carga.get("origen") or {}).get("acto") if a is not None else None
        rep = onda.ev("Repertorio")["repertorio"]
        hacia = next((x["hacia"] for x in rep.carga["actos"] if x["clave"] == acto), None)
        if acto and acto.startswith("tocar:") and hacia and hacia[1]:
            tocados += 1
            mensaje = m._mensaje()
            assert "Really attack" not in mensaje
            assert m._pos() == previo["pos"], (o.ciclo, mensaje)   # no entró en la casilla
            con_golpe += bool(re.search(r"\bYou (hit|miss|kill|destroy)\b", mensaje))
        previo["pos"] = m._pos()

    try:
        for semilla in (1, 2, 3):
            m.reiniciar(semilla)
            org = _organismo(m, semilla=semilla, legado={SECCION: {"tocar:monstruo|sesgo": 2.0}})
            previo["pos"] = m._pos()
            org.vivir(300, al_latir=anotar)
    finally:
        m.cerrar()
    assert tocados >= 5 and con_golpe >= 1


# --- encargo 77: el cuerpo suelta donde hay sitio -------------------------------------------------------------------------------

def _cuerpo_de_giro(max_sinergia: int = 2) -> Any:
    from ida.cuerpos.cuadricula import MotorCuadricula
    from ida.cuerpos.cuadricula.core.sentir.repertorio import Repertorio
    motor = MotorCuadricula(max_sinergia=max_sinergia, locomocion="giro",
                            primitivas={"izquierda": "L", "derecha": "R", "avanzar": "F", Verbo.SOLTAR.value: "D"})
    motor.disponibles = ["L", "R", "F", "D"]
    rep = Repertorio(motor)
    # el cuerpo en (0, 0) mirando al este; delante una cosa, a la derecha una puerta abierta (se pasa por ella, pero es una
    # cosa), detrás una pared y a la izquierda suelo libre
    rep.mapa = {(0, 0): "suelo", (1, 0): "suelo", (0, 1): "puerta", (-1, 0): "pared", (0, -1): "suelo"}
    rep.pasables = {"suelo", "puerta"}
    rep.cosas = {(1, 0): ("pelota", False), (0, 1): ("puerta", False)}
    rep.bloqueadas = {(1, 0), (-1, 0)}
    return motor, rep


def _ctx_giro(aqui: Tuple[int, int], cara: Tuple[int, int]) -> Any:
    from types import SimpleNamespace
    from ida.nucleo.pieza import Pieza
    yo = Pieza(id="yo", tipo="Propiocepcion", carga={"ubicacion": f"celda_{aqui[0]}_{aqui[1]}", "cuerpo": {"orientacion": cara}})
    return SimpleNamespace(onda=SimpleNamespace(ev=lambda canal: {"Propiocepcion": {"yo": yo}}.get(canal, {})))


def _soltar(destino: Optional[Tuple[int, int]]) -> Any:
    from ida.nucleo.pieza import Pieza
    datos = {"destino": list(destino)} if destino is not None else {}
    return Pieza(id="decision", tipo="Decision", carga={"verbo": Verbo.SOLTAR, "objetivo": "", "datos": datos})


def test_soltar_en_el_hueco_lateral_con_pared_puerta_y_objeto():
    motor, rep = _cuerpo_de_giro()
    sitio = rep.donde_soltar((0, 0), (1, 0))
    assert sitio == (0, -1)                                                   # el hueco de la izquierda
    assert motor.primitivas(_soltar(sitio), _ctx_giro((0, 0), (1, 0)), motor.disponibles) == ["L", "D"]
    assert motor.primitivas(_soltar(None), _ctx_giro((0, 0), (1, 0)), motor.disponibles) == ["D"]   # sin destino, como hoy


def test_soltar_prefiere_menos_giros_y_no_se_ofrece_sin_hueco():
    motor, rep = _cuerpo_de_giro()
    rep.cosas.pop((1, 0))
    rep.bloqueadas.discard((1, 0))
    assert rep.donde_soltar((0, 0), (1, 0)) == (1, 0)                         # delante libre: sin girar
    rep.cosas[(1, 0)] = ("pelota", False)
    rep.cosas[(0, -1)] = ("caja", False)
    assert rep.donde_soltar((0, 0), (1, 0)) is None                           # sin huecos: no se ofrece
    rep.cosas.pop((0, -1))
    rep.malas = {(0, -1)}
    assert rep.donde_soltar((0, 0), (1, 0)) is None                           # con peligro conocido, tampoco
    rep.malas = set()
    del rep.mapa[(0, -1)]
    assert rep.donde_soltar((0, 0), (1, 0)) is None                           # ni donde no se ha visto


def test_soltar_detras_solo_si_cabe_en_una_actuacion():
    """Media vuelta y soltar son tres primitivas: con ``max_sinergia`` 2 no se ofrece ni se ejecuta a medias; con 3, sí."""
    for max_sinergia, esperado in ((2, None), (3, (-1, 0))):
        motor, rep = _cuerpo_de_giro(max_sinergia)
        rep.mapa[(-1, 0)] = "suelo"
        rep.bloqueadas.discard((-1, 0))
        rep.cosas[(0, -1)] = ("caja", False)
        assert rep.donde_soltar((0, 0), (1, 0)) == esperado
        prim = motor.primitivas(_soltar((-1, 0)), _ctx_giro((0, 0), (1, 0)), motor.disponibles)
        assert prim == ([] if esperado is None else ["R", "R", "D"])


def test_con_cuerpo_directo_soltar_no_cambia():
    from ida.cuerpos.cuadricula import MotorCuadricula
    from ida.cuerpos.cuadricula.core.sentir.repertorio import Repertorio
    motor = MotorCuadricula(locomocion="directa")
    assert not motor.suelta_donde_mira
    assert motor.primitivas(_soltar(None), _ctx_giro((0, 0), (1, 0)), []) == ["noop"]
    assert Repertorio(motor).motor is motor


def test_en_minigrid_soltar_lleva_destino_y_siempre_suelta():
    """Vidas de UnlockPickup en v2 con la llave en la mano desde el legado de coger: cada «soltar» ofrecido lleva una
    vecina de destino y, si se elige, lo que se lleva sale de la mano."""
    m = _minigrid()
    ofrecidos, elegidos, sueltan = 0, 0, 0
    previo: Dict[str, Any] = {}

    def anotar(o: Any, onda: Any) -> None:
        nonlocal ofrecidos, elegidos, sueltan
        yo = onda.ev("Propiocepcion")["yo"]
        llevo = any(float(v) > 0 for v in (yo.carga.get("inventario") or {}).values())
        if previo.get("soltar") and previo.get("llevaba"):
            elegidos += 1
            sueltan += not llevo
        rep = onda.ev("Repertorio")["repertorio"]
        aqui = previo["aqui"] = yo.carga["ubicacion"]
        for a in rep.carga["actos"]:
            if a["verbo"] == Verbo.SOLTAR:
                ofrecidos += 1
                x, y = a["datos"]["destino"]
                ax, ay = (int(v) for v in aqui.split("_")[1:])
                assert abs(x - ax) + abs(y - ay) == 1
        acc = onda.ef("Accion").get("Accion")
        previo["soltar"] = acc is not None and acc.carga["verbo"] == Verbo.SOLTAR and bool(acc.carga.get("primitivas"))
        previo["llevaba"] = llevo

    try:
        for semilla in (1, 2, 3, 4):
            m.reiniciar(semilla)
            org = _organismo(m, semilla=semilla, legado={SECCION: {"coger:llave|sesgo": 2.0, "soltar|sesgo": 1.0}})
            previo.clear()
            org.vivir(300, al_latir=anotar)
    finally:
        m.cerrar()
    assert ofrecidos > 0 and elegidos > 0
    assert sueltan == elegidos, (sueltan, elegidos)


# --- encargo 82: arreglo del sueño en ValorActos -----------------------------------------------------------------------------

class PasilloSueñoControlado(PasilloConSueño):
    """Variante de ``PasilloConSueño`` para probar los casos del encargo 82: controla la energía inicial, cuánto sube por
    paso dormido, el descanso que reporta al Core, un mordisco opcional mientras duerme y si despierta o mata al morder."""

    def __init__(self, energia0: float = 20.0, sube: float = 30.0, descanso: Optional[float] = None,
                 mordisco_dormido: float = 0.0, despierta_mordisco: bool = False, mata_dormido: bool = False,
                 pasos_dormido_max: Optional[int] = None, informa_dormido: bool = True, **kw: Any) -> None:
        self.energia0, self.sube, self._descanso = energia0, sube, descanso
        self.mordisco_dormido = mordisco_dormido
        self.despierta_mordisco = despierta_mordisco
        self.mata_dormido = mata_dormido
        self.pasos_dormido_max = pasos_dormido_max
        self.informa_dormido = informa_dormido
        super().__init__(**kw)

    def reiniciar(self, semilla: Optional[int]) -> None:
        super().reiniciar(semilla)
        self.energia = self.energia0
        self.vit = 100.0
        self.pasos_dormido = 0

    def observar(self) -> Observacion:
        o = super().observar()
        o.vitales["vitalidad"] = 0.0 if self.muerto else self.vit
        if self._descanso is not None:
            o.vitales["descanso"] = self._descanso
        if not self.informa_dormido:
            o.dormido = None
        return o

    def ejecutar_primitivas(self, primitivas: List[str]) -> Efecto:
        if "sleep" in primitivas or self.dormido:
            estaba_dormido = self.dormido
            self.t += 1
            antes_e, antes_v = self.energia, self.vit
            self.energia = min(100.0, self.energia + self.sube)
            self.pasos_dormido = self.pasos_dormido + 1 if estaba_dormido else 1
            if estaba_dormido and self.mordisco_dormido > 0.0:
                self.vit = max(0.0, self.vit - self.mordisco_dormido)
            if estaba_dormido and (self.mata_dormido or self.vit <= 0.0):
                self.vit = 0.0
                self.fin = self.muerto = True
                return Efecto(True, {"energia": self.energia - antes_e, "vitalidad": self.vit - antes_v},
                              muerte=True, medidas={})
            if estaba_dormido and self.despierta_mordisco and self.mordisco_dormido > 0.0:
                self.dormido = False
            elif self.pasos_dormido_max is not None and self.pasos_dormido >= self.pasos_dormido_max:
                self.dormido = False
            else:
                self.dormido = self.energia < 100.0
            return Efecto(True, {"energia": self.energia - antes_e, "vitalidad": self.vit - antes_v}, medidas={})
        return super().ejecutar_primitivas(primitivas)


def _espiar_td(org: Organismo) -> List[Tuple[str, float, float]]:
    """Registra cada llamada a ``ValorActos._td`` como ``(acto, r, siguiente)``."""
    va = next(c for c in org.memoria_core if isinstance(c, ValorActos))
    original = va._td
    llamadas: List[Tuple[str, float, float]] = []

    def registrar(ctx: Any, sec: PesosActos, acto: str, rasgos: List[str], r: float, siguiente: float,
                  cortar: bool = False) -> float:
        llamadas.append((acto, r, siguiente))
        return original(ctx, sec, acto, rasgos, r, siguiente, cortar)

    va._td = registrar   # type: ignore[method-assign]
    return llamadas


def test_despierta_y_actua_en_el_mismo_latido_aprende_el_sueno_y_el_acto_una_sola_vez():
    """Encargo 82, prueba 1: cuando el mundo no informa del sueño (``obs.dormido`` es None), el Core despierta en
    ``_dormir`` y el Tribunal elige otro acto en el mismo latido; en el latido siguiente se aprende primero el sueño (con
    el impulso del último latido dormido) y después el acto de despertar una sola vez."""
    for s in range(1, 60):
        m = PasilloSueñoControlado(energia0=65.0, sube=30.0, descanso=95.0, informa_dormido=False, largo=3, inicio=1)
        org = _organismo(m, semilla=s, legado={SECCION: {"dormir|sesgo": 2.0}})
        sec = _seccion(org)
        llamadas = _espiar_td(org)
        o1 = org.latir()
        assert o1.notas["elegido"] == "dormir"
        ctx_1 = o1.ev("Repertorio")["repertorio"].carga["contexto"]
        imp_1 = impulso(PERFIL_DOS, {"alimentacion": 50.0, "energia": 65.0, "vitalidad": 100.0})
        # Encargo 86 (arreglo 1): al despertar, los sistemas valoran en el mismo latido; antes el tribunal sorteaba entre
        # actos con valor 0 y así salía a veces otro acto. Para que al despertar se elija otro acto por su valor, otro
        # acto pasa a valer más que dormir (dormir conserva su peso de 2.0, que la última aserción comprueba que cambia).
        otro = next(k for k in sorted(o1.notas["valoraciones"]) if k != "dormir")
        sec.pesos[sec.par(otro, "sesgo")] = 3.0
        o2 = org.latir()   # entra dormido (energia 95, descanso 95), _dormir despierta y TribunalV2 actúa
        if o2.notas.get("despierta") != "descansado" or o2.notas.get("elegido") == "dormir":
            continue
        acto_2 = o2.notas["elegido"]
        ctx_2 = o2.ev("Repertorio")["repertorio"].carga["contexto"]
        imp_2 = impulso(PERFIL_DOS, {"alimentacion": 49.0, "energia": 95.0, "vitalidad": 100.0})
        assert sec.dormido_desde is not None and sec.novedad("dormir", ctx_1) == 1
        assert llamadas == []
        org.latir()        # latido 3: cierra el sueño y aprende acto_2 una sola vez
        assert [a for a, _, _ in llamadas] == ["dormir", acto_2]
        assert llamadas[0][1] == pytest.approx(imp_1 - imp_2)
        assert sec.dormido_desde is None
        assert sec.novedad("dormir", ctx_1) == 1 and sec.novedad(acto_2, ctx_2) == 1
        assert sec.peso("dormir", "sesgo") != pytest.approx(2.0)
        return
    pytest.fail("ninguna semilla eligió otro acto al despertar en el latido 2")


def test_vuelve_a_dormir_en_el_latido_de_despertar_cierra_el_primero_y_abre_el_segundo():
    """Encargo 82, prueba 2: si al despertar en ``_dormir`` (con ``obs.dormido`` None) vuelve a elegir dormir en el mismo
    latido, en el latido siguiente se cierra y aprende el primer sueño y se abre el segundo (contando de nuevo la novedad)."""
    for s in range(1, 60):
        m = PasilloSueñoControlado(energia0=75.0, sube=10.0, descanso=95.0, informa_dormido=False, largo=3, inicio=1)
        org = _organismo(m, semilla=s, legado={SECCION: {"dormir|sesgo": 2.0}})
        sec = _seccion(org)
        llamadas = _espiar_td(org)
        o1 = org.latir()
        assert o1.notas["elegido"] == "dormir"
        ctx_1 = o1.ev("Repertorio")["repertorio"].carga["contexto"]
        imp_1 = impulso(PERFIL_DOS, {"alimentacion": 50.0, "energia": 75.0, "vitalidad": 100.0})
        o2 = org.latir()   # entra dormido (energia 85, descanso 95), _dormir despierta y vuelve a elegir dormir
        if o2.notas.get("despierta") != "descansado" or o2.notas.get("elegido") != "dormir":
            continue
        imp_2 = impulso(PERFIL_DOS, {"alimentacion": 49.0, "energia": 85.0, "vitalidad": 100.0})
        assert sec.dormido_desde is not None and sec.novedad("dormir", ctx_1) == 1
        org.latir()        # latido 3: sigue dormido por el 2.º sueño (energia 95); cierra el 1.º y abre el 2.º
        assert len(llamadas) == 1 and llamadas[0][0] == "dormir"
        assert llamadas[0][1] == pytest.approx(imp_1 - imp_2)
        assert sec.dormido_desde is not None and sec.dormido_desde[2] == pytest.approx(imp_2)
        assert sec.novedad("dormir", ctx_1) == 2
        return
    pytest.fail("ninguna semilla volvió a elegir dormir al despertar en el latido 2")


def test_la_despierta_un_mordisco_aprende_el_sueno_con_el_dano_incluido():
    """Encargo 82, prueba 3: un mordisco que la despierta deja su daño en la recompensa del sueño."""
    m = PasilloSueñoControlado(energia0=20.0, sube=30.0, mordisco_dormido=40.0, despierta_mordisco=True, largo=5, inicio=2)
    org = _organismo(m, semilla=3, legado={SECCION: {"dormir|sesgo": 2.0}})
    sec = _seccion(org)
    llamadas = _espiar_td(org)
    o1 = org.latir()
    assert o1.notas["elegido"] == "dormir"
    imp_1 = impulso(PERFIL_DOS, {"alimentacion": 50.0, "energia": 20.0, "vitalidad": 100.0})
    org.latir()   # dormido: recibe el mordisco (−40 de vitalidad) y el mundo la despierta
    assert llamadas == []
    org.latir()   # despierto con vitalidad 60: se aprende el sueño con el daño incluido
    imp_3 = impulso(PERFIL_DOS, {"alimentacion": 48.0, "energia": 80.0, "vitalidad": 60.0})
    imp_sin_dano = impulso(PERFIL_DOS, {"alimentacion": 48.0, "energia": 80.0, "vitalidad": 100.0})
    assert len(llamadas) == 1 and llamadas[0][0] == "dormir"
    assert llamadas[0][1] == pytest.approx(imp_1 - imp_3)
    assert llamadas[0][1] == pytest.approx((imp_1 - imp_sin_dano) - 0.4)
    assert sec.dormido_desde is None


def test_muere_dormida_aprende_el_acto_una_sola_vez_y_queda_contado():
    """Encargo 82, prueba 4: si muere mientras duerme, el acto que llevó al sueño se aprende una sola vez (con la pérdida
    de vitalidad) y queda contado para la novedad."""
    m = PasilloSueñoControlado(energia0=20.0, sube=30.0, mordisco_dormido=100.0, mata_dormido=True, largo=5, inicio=2)
    org = _organismo(m, semilla=3, legado={SECCION: {"dormir|sesgo": 2.0}})
    sec = _seccion(org)
    llamadas = _espiar_td(org)
    ctx_1: List[Tuple[str, ...]] = []

    def anotar(o: Any, onda: Any) -> None:
        if o.ciclo == 1:
            ctx_1.append(onda.ev("Repertorio")["repertorio"].carga["contexto"])

    org.vivir(10, al_latir=anotar)
    assert m.muerto
    assert len(llamadas) == 1 and llamadas[0][0] == "dormir"
    assert llamadas[0][2] == 0.0 and llamadas[0][1] < 0.0
    assert sec.dormido_desde is None
    assert sec.novedad("dormir", ctx_1[0]) == 1


def test_dormir_no_suma_cansancio_tras_retirar_cambio_3():
    """Encargo 82: el cambio 3 (cansancio del sueño) se retiró por no superar la puerta en la pradera (−115,5 < −100
    pasos frente a los cambios 1, 2 y 4, semilla 7033); dormir sin aliviar no suma cansancio."""
    m = _con(PasilloSueñoControlado(energia0=100.0, sube=0.0, descanso=50.0, pasos_dormido_max=2, largo=5, inicio=2),
             nucleo_sin=("aprender",))
    m.dormido = False
    original_ej = m.ejecutar_primitivas

    def dormir_un_paso(primitivas: List[str]) -> Efecto:
        ef = original_ej(primitivas)
        if "sleep" in primitivas and m.pasos_dormido == 1:
            m.dormido = True
        return ef

    m.ejecutar_primitivas = dormir_un_paso   # type: ignore[method-assign]
    org = _organismo(m, semilla=3, legado={SECCION: {"dormir|sesgo": 2.0}})
    sec = _seccion(org)
    assert org.latir().notas["elegido"] == "dormir"
    org.latir()   # dormida (paso 2): despierta al acabar el paso
    org.latir()   # despierta sin alivio y misma firma: no suma cansancio
    assert sec.cansancio.get("dormir", 0.0) == 0.0


def _auditar_suenos_pradera(org: Organismo, max_latidos: int) -> Tuple[int, bool]:
    """Corre ``org.vivir(max_latidos)`` comprobando la prueba 7 del encargo 82: durante todo latido con
    ``_dormido_mundo`` True ninguna acción lleva acto, y cada sueño cerrado de 5 o más latidos produce exactamente un
    aprendizaje de dormir y una cuenta de novedad. Devuelve ``(suenos_largos, hubo_hambre_critica)``."""
    sec = _seccion(org)
    llamadas = _espiar_td(org)
    en_sueno = False
    duracion = td0 = vec0 = largos = 0
    hambre = con_hambre = False

    def total_dormir_td() -> int:
        return sum(1 for a, _, _ in llamadas if a == "dormir")

    def total_dormir_vec() -> int:
        return sum(n for (a, _), n in sec.veces.items() if a == "dormir")

    def cerrar_si_largo() -> None:
        nonlocal largos, con_hambre
        if duracion >= 5:
            assert total_dormir_td() - td0 == 1
            assert total_dormir_vec() - vec0 == 1
            largos += 1
            if hambre:
                con_hambre = True

    def anotar(o: Organismo, onda: Any) -> None:
        nonlocal en_sueno, duracion, td0, vec0, hambre
        if bool(o._dormido_mundo):
            acc = onda.ef("Accion").get("Accion")
            assert ValorActos._acto(acc) is None, (o.ciclo, acc)
            if not en_sueno:
                # En el primer latido dormido, ValorActos.aprender ya contó la novedad (+1), aún no llamó a _td.
                en_sueno = True
                duracion = 1
                td0 = total_dormir_td()
                vec0 = total_dormir_vec() - 1
                hambre = o.soma.alimentacion <= o.soma.HAMBRE_CRITICA
            else:
                duracion += 1
                if o.soma.alimentacion <= o.soma.HAMBRE_CRITICA:
                    hambre = True
        elif en_sueno:
            cerrar_si_largo()
            en_sueno = False
            duracion = 0

    org.vivir(max_latidos, al_latir=anotar)
    if en_sueno and not org.soma.esta_vivo:
        cerrar_si_largo()
    return largos, con_hambre


def test_sueno_real_en_la_pradera_un_aprendizaje_y_sin_actos_dormido():
    """Encargo 82, prueba 7 (cambio 4): en la pradera real, cuando el mundo dice que el cuerpo duerme, la mente no
    despierta por su cuenta (tampoco con hambre crítica); cada sueño de 5 o más latidos produce un solo aprendizaje y
    una sola cuenta de novedad, y durante el sueño ninguna acción lleva acto."""
    from ida.mundos.pradera import MundoPradera
    # Caso 1: sueño largo con hambre crítica desde el inicio.
    m = _con(MundoPradera(manual=False), nucleo="v2")
    m.reiniciar(42)
    m.env.energia = 2.0
    m.env.comida = 0.0
    org = _organismo(m, semilla=42, legado={SECCION: {"dormir|sesgo": 2.0}})
    largos, con_hambre = _auditar_suenos_pradera(org, 120)
    assert largos >= 1 and con_hambre
    # Caso 2: vidas reales en la pradera sin tocar el entorno.
    total_largos = 0
    for s in range(42, 46):
        m2 = _con(MundoPradera(manual=False), nucleo="v2")
        m2.reiniciar(s)
        org2 = _organismo(m2, semilla=s)
        n, _ = _auditar_suenos_pradera(org2, 600)
        total_largos += n
    assert total_largos >= 1


def test_al_despertar_el_mundo_la_mente_despierta_y_con_dormido_none_como_congelado():
    """Encargo 82, prueba 9: cuando el mundo despierta al cuerpo (mordisco o energía al máximo), la mente despierta y
    actúa en ese mismo latido; con ``obs.dormido = None``, ``_dormir`` conserva la conducta del congelado (despierta por
    alarma o descanso y sigue dormido si no)."""
    # 1a. El mundo despierta por mordisco: en ese mismo latido la mente despierta y elige acto del repertorio.
    m = PasilloSueñoControlado(energia0=20.0, sube=30.0, mordisco_dormido=40.0, despierta_mordisco=True, largo=5, inicio=2)
    org = _organismo(m, semilla=3, legado={SECCION: {"dormir|sesgo": 2.0}})
    assert org.latir().notas["elegido"] == "dormir"
    org.latir()   # dormido: recibe mordisco y el mundo pone dormido = False
    assert org.contadores["dormido"] == 1
    o3 = org.latir()
    assert org.contadores["dormido"] == 1 and "valoraciones" in o3.notas and o3.notas.get("elegido") is not None

    # 1b. El mundo despierta por energía al máximo: en ese mismo latido la mente despierta y elige acto del repertorio.
    m2 = PasilloSueñoControlado(energia0=20.0, sube=40.0, largo=5, inicio=2)
    org2 = _organismo(m2, semilla=3, legado={SECCION: {"dormir|sesgo": 2.0}})
    assert org2.latir().notas["elegido"] == "dormir"
    org2.latir()   # energía 60 -> 100, el mundo despierta
    assert org2.contadores["dormido"] == 1
    o3 = org2.latir()
    assert org2.contadores["dormido"] == 1 and "valoraciones" in o3.notas and o3.notas.get("elegido") is not None

    # 2a. Con obs.dormido = None y hambre crítica: despierta por alarma (como el congelado); con True no despierta.
    for informa, espera_despierta, dormidos in ((False, "alarma", 0), (True, None, 1)):
        mh = PasilloSueñoControlado(energia0=20.0, sube=20.0, informa_dormido=informa, largo=5, inicio=2)
        mh.t = 50   # alimentación = 0 <= HAMBRE_CRITICA
        orgh = _organismo(mh, semilla=3, legado={SECCION: {"dormir|sesgo": 2.0}})
        assert orgh.latir().notas["elegido"] == "dormir"
        o2 = orgh.latir()
        assert o2.notas.get("despierta") == espera_despierta
        assert orgh.contadores["dormido"] == dormidos

    # 2b. Con obs.dormido = None sin alarma ni descanso suficiente: sigue dormido (como el congelado).
    ms = PasilloSueñoControlado(energia0=20.0, sube=20.0, informa_dormido=False, largo=5, inicio=2)
    orgs = _organismo(ms, semilla=3, legado={SECCION: {"dormir|sesgo": 2.0}})
    assert orgs.latir().notas["elegido"] == "dormir"
    o2 = orgs.latir()
    assert orgs.soma.dormido and o2.notas.get("despierta") is None and orgs.contadores["dormido"] == 1
    assert "valoraciones" not in o2.notas


# --- encargo 84: el cuerpo agotado se duerme -----------------------------------------------------------------------------

PEOR_DORMIR = {SECCION: {"dormir|sesgo": -2.0}}   # dormir, el acto de peor valor


def _decision(onda: Any) -> Any:
    return onda.reactiva.ef["Accion"]["Accion"]


def test_al_limite_duerme_aunque_dormir_tenga_el_peor_valor_y_sin_reflejo_no():
    """Con la energía en 4 (≤ 5) el Core pide el sueño ineludible y el Tribunal v2 lo obedece sin sorteo, aunque «dormir»
    sea el acto de menor suma; la decisión lleva ``origen["acto"] = "dormir"``. Con «ineludible» en ``nucleo_sin``,
    decide el sorteo y no duerme. «aprender» no apaga el reflejo."""
    for s in range(1, 21):
        for sin in ((), ("aprender",)):
            m = _con(PasilloSueñoControlado(energia0=4.0, largo=5, inicio=2), nucleo_sin=sin)
            onda = _organismo(m, semilla=s, legado=PEOR_DORMIR).latir()
            sumas = {k: sum(v) for k, v in onda.notas["valoraciones"].items()}
            assert min(sumas, key=lambda k: sumas[k]) == "dormir" and sumas["dormir"] < -1.0
            assert onda.notas["ineludible"] is True and onda.notas["elegido"] == "dormir"
            d = _decision(onda)
            assert d.carga["verbo"] == Verbo.DORMIR and d.carga["origen"] == {"acto": "dormir"}
        m = _con(PasilloSueñoControlado(energia0=4.0, largo=5, inicio=2), nucleo_sin=("ineludible",))
        onda = _organismo(m, semilla=s, legado=PEOR_DORMIR).latir()
        assert "ineludible" not in onda.notas and onda.notas["elegido"] != "dormir"


def test_obedece_al_campo_y_no_al_texto_del_motivo(monkeypatch: pytest.MonkeyPatch):
    """Si cambia el texto del motivo, sigue obedeciendo; con el mismo texto y sin el campo ``ineludible``, no."""
    original = Organismo._candidato_core

    def otro_texto(self: Organismo, ctx: Any, verbo: Verbo, motivo: str, ineludible: bool = False) -> None:
        original(self, ctx, verbo, "otro texto cualquiera" if ineludible else motivo, ineludible)

    monkeypatch.setattr(Organismo, "_candidato_core", otro_texto)
    onda = _organismo(PasilloSueñoControlado(energia0=4.0, largo=5, inicio=2), semilla=3, legado=PEOR_DORMIR).latir()
    assert onda.notas["elegido"] == "dormir" and _decision(onda).carga["motivo"] == "otro texto cualquiera"

    def sin_campo(self: Organismo, ctx: Any, verbo: Verbo, motivo: str, ineludible: bool = False) -> None:
        original(self, ctx, verbo, motivo, False)

    monkeypatch.setattr(Organismo, "_candidato_core", sin_campo)
    for s in range(1, 11):
        onda = _organismo(PasilloSueñoControlado(energia0=4.0, largo=5, inicio=2), semilla=s, legado=PEOR_DORMIR).latir()
        assert "ineludible" not in onda.notas and onda.notas["elegido"] != "dormir"


def test_por_encima_del_umbral_decide_como_antes():
    """Con la energía en 6 (> 5), el Core no pide nada y la vida es la misma acto a acto con y sin el reflejo."""
    def vida(sin: Tuple[str, ...], s: int) -> List[Any]:
        m = _con(PasilloSueñoControlado(energia0=6.0, largo=7, inicio=3, cosas={6: "meta"}), nucleo_sin=sin)
        org = _organismo(m, semilla=s, legado={SECCION: {"dormir|sesgo": 0.3}})
        trayectoria: List[Any] = []

        def anotar(o: Any, onda: Any) -> None:
            d = _decision(onda)
            assert "ineludible" not in onda.notas
            trayectoria.append((d.carga["verbo"], d.carga["objetivo"], dict(d.carga["origen"]), onda.notas.get("error_v2")))

        org.vivir(40, al_latir=anotar)
        return trayectoria

    for s in range(1, 9):
        assert vida((), s) == vida(("ineludible",), s)


def test_el_sueño_ineludible_se_aprende_una_sola_vez():
    """El sueño impuesto por el reflejo es un acto como cualquier sueño: cuenta una vez para la novedad al empezar y se
    aprende una sola vez, al despertar."""
    m = PasilloSueñoControlado(energia0=4.0, sube=30.0, largo=5, inicio=2)
    org = _organismo(m, semilla=3, legado=PEOR_DORMIR)
    sec = _seccion(org)
    llamadas = _espiar_td(org)
    o1 = org.latir()
    assert o1.notas["elegido"] == "dormir"
    ctx_1 = o1.ev("Repertorio")["repertorio"].carga["contexto"]
    imp_1 = impulso(PERFIL_DOS, {"alimentacion": 50.0, "energia": 4.0, "vitalidad": 100.0})
    for _ in range(3):   # 34, 64 y 94 de energía: dormido
        org.latir()
        assert org.soma.dormido and llamadas == []
    org.latir()          # 100: despierta y aprende el sueño entero
    assert [a for a, _, _ in llamadas] == ["dormir"]
    imp_fin = impulso(PERFIL_DOS, {"alimentacion": 46.0, "energia": 100.0, "vitalidad": 100.0})
    assert llamadas[0][1] == pytest.approx(imp_1 - imp_fin)
    assert sec.dormido_desde is None and sec.novedad("dormir", ctx_1) == 1
    assert sec.peso("dormir", "sesgo") > -2.0


def test_dormida_nada_cambia():
    """Dormida, con la energía aún en el límite, el Core no pide el sueño ineludible (sigue el ciclo de sueño) y el
    Tribunal decide igual con y sin el reflejo."""
    def dormidos(sin: Tuple[str, ...]) -> List[Any]:
        m = _con(PasilloSueñoControlado(energia0=3.0, sube=0.0, pasos_dormido_max=4, largo=5, inicio=2), nucleo_sin=sin)
        org = _organismo(m, semilla=3, legado={SECCION: {"dormir|sesgo": 2.0}})
        assert org.latir().notas["elegido"] == "dormir"
        salida = []
        for _ in range(3):
            onda = org.latir()
            assert org.soma.dormido and "ineludible" not in onda.notas and "valoraciones" not in onda.notas
            assert not [c for c in onda.acc("Accion").values() if c.carga.get("ineludible")]
            d = _decision(onda)
            salida.append((d.carga["verbo"], d.carga["motivo"], dict(d.carga["origen"])))
        return salida

    assert dormidos(()) == dormidos(("ineludible",))


# --- encargo 86: los fallos del núcleo v2 que encontró una auditoría externa ---------------------------------------------

def test_al_despertar_a_ciegas_los_sistemas_valoran_en_el_mismo_latido():
    """Arreglo 1: con ``obs.dormido = None``, si ``_dormir`` despierta a la mente (aquí, por hambre crítica), S1, S2 y S3
    valoran en ese mismo latido y el tribunal no sortea entre actos con valor 0."""
    for s in range(1, 6):
        mh = PasilloSueñoControlado(energia0=20.0, sube=20.0, informa_dormido=False, largo=5, inicio=2)
        mh.t = 50   # alimentación = 0 <= HAMBRE_CRITICA
        orgh = _organismo(mh, semilla=s, legado={SECCION: {"dormir|sesgo": 2.0}})
        assert orgh.latir().notas["elegido"] == "dormir"
        o2 = orgh.latir()
        assert o2.notas.get("despierta") == "alarma"
        assert set(o2.notas.get("restante", {})) >= {"S1", "S2", "S3"}  # type: ignore[call-overload]
        sumas = {k: sum(v) for k, v in o2.notas["valoraciones"].items()}  # type: ignore[attr-defined]
        assert any(v != 0.0 for v in sumas.values()), sumas


def test_el_daño_al_dormirse_o_dormida_se_atribuye_a_lo_que_estaba_en_contacto_antes():
    """Arreglo 2: despierta junto a un lobo (``cerca``), se duerme y, dormida, sin el lobo en la percepción, pierde 20 de
    vitalidad: el daño se atribuye al lobo, y el registro de antes de dormirse no se pisa. Sin daño, dormida no se
    aprende nada."""
    from types import SimpleNamespace
    from ida.s1.reaccionar.valor_presente import SECCION_PELIGRO, Peligro, ValorPresente

    sec = Peligro()

    def ctx(vit: float, cerca: List[str], dormido: bool) -> Any:
        ev = {"Repertorio": {"repertorio": SimpleNamespace(carga={"actos": [], "bajo": "", "cerca": cerca})},
              "Interocepcion": {"vitalidad": SimpleNamespace(carga={"valor": vit})}}
        onda = SimpleNamespace(ev=lambda canal: ev.get(canal, {}), ei=lambda canal: {})
        memoria = SimpleNamespace(tiene_seccion=lambda s: s == SECCION_PELIGRO, seccion_propia=lambda s, autor: sec)
        return SimpleNamespace(onda=onda, memoria=memoria, soma=SimpleNamespace(dormido=dormido),
                               perfil=SimpleNamespace(necesidades=()))

    vp = ValorPresente()
    vp.aprender(ctx(100.0, ["lobo"], False))   # despierta, con el lobo cerca
    vp.aprender(ctx(100.0, [], True))          # se duerme sin daño: no se aprende nada
    assert sec.dano == {} and sec.n == {}
    assert sec.previo is not None and sec.previo[3] == ["lobo"]
    vp.aprender(ctx(80.0, [], True))           # dormida, pierde 20
    assert sec.dano == {"lobo": pytest.approx(0.2)} and sec.n == {"lobo": 1.0}
    assert sec.previo is not None and sec.previo[0] == 80.0 and sec.previo[3] == ["lobo"]
    vp.aprender(ctx(80.0, [], True))           # sigue dormida sin daño: nada nuevo
    assert sec.n == {"lobo": 1.0}


class PasilloConObjetos(Pasillo):
    """El pasillo cuyo inventario incluye una constante del cuerpo («salud») y que mide como objetos solo «llave»."""

    def ejecutar_primitivas(self, primitivas: List[str]) -> Efecto:
        ef = super().ejecutar_primitivas(primitivas)
        ef.medidas["objetos"] = ["llave"]
        return ef


def test_llevo_sale_solo_de_lo_que_el_mundo_mide_como_objetos():
    """Arreglo 3: con el inventario {llave, salud} y el mundo midiendo como objetos solo «llave», desde el primer efecto el
    Repertorio ofrece «llevo:llave» y no «llevo:salud». Sin esa medida (el pasillo de siempre) cuentan las dos."""
    m = PasilloConObjetos(largo=8, inicio=1, cosas={7: "meta"}, inventario={"llave": 1.0, "salud": 9.0})
    org = _organismo(m, semilla=3)
    org.latir()
    for _ in range(3):
        ctx = org.latir().ev("Repertorio")["repertorio"].carga["contexto"]
        assert "llevo:llave" in ctx and "llevo:salud" not in ctx
    m2 = Pasillo(largo=8, inicio=1, cosas={7: "meta"}, inventario={"llave": 1.0, "salud": 9.0})
    org2 = _organismo(m2, semilla=3)
    org2.latir()
    ctx2 = org2.latir().ev("Repertorio")["repertorio"].carga["contexto"]
    assert "llevo:llave" in ctx2 and "llevo:salud" in ctx2


def _cortes_tras_cerrar_y_hundir(org: Organismo, sec: PesosActos, otro: str) -> List[Tuple[str, bool]]:
    """Un latido en que, tras cerrar el sueño, «otro» deja de ser el de mayor Q; devuelve ``(acto, cortar)`` de cada TD."""
    va = next(c for c in org.memoria_core if isinstance(c, ValorActos))
    cerrar, td = va._cerrar_sueño, va._td
    cortes: List[Tuple[str, bool]] = []

    def cerrar_y_hundir(*a: Any, **k: Any) -> None:
        cerrar(*a, **k)
        sec.pesos[sec.par(otro, "sesgo")] = -5.0   # tras cerrar el sueño, «otro» ya no es el de mayor Q

    def espiar(ctx: Any, sec_: Any, acto: str, rasgos: List[str], r: float, siguiente: float, cortar: bool = False) -> float:
        cortes.append((acto, cortar))
        return td(ctx, sec_, acto, rasgos, r, siguiente, cortar)

    va._cerrar_sueño = cerrar_y_hundir   # type: ignore[method-assign]
    va._td = espiar                      # type: ignore[method-assign]
    org.latir()
    return cortes


def test_al_cerrar_el_sueño_se_juzga_el_acto_de_despertar_con_los_pesos_de_cuando_se_eligió():
    """Arreglo 4: despierta (``obs.dormido`` None) y elige el acto de mayor Q; al cerrar el sueño en el latido siguiente,
    los pesos cambian (aquí, a la fuerza, hasta dejarlo por debajo). Si era el de mayor Q se juzga antes de cambiarlos: su
    traza no se corta."""
    for s in range(1, 60):
        m = PasilloSueñoControlado(energia0=65.0, sube=30.0, descanso=95.0, informa_dormido=False, largo=3, inicio=1)
        org = _organismo(m, semilla=s, legado={SECCION: {"dormir|sesgo": 2.0}})
        sec = _seccion(org)
        o1 = org.latir()
        if o1.notas.get("elegido") != "dormir":
            continue
        otro = next(k for k in sorted(o1.notas["valoraciones"]) if k != "dormir")
        sec.pesos[sec.par(otro, "sesgo")] = 3.0
        o2 = org.latir()   # despierta y elige «otro», el de mayor Q
        if o2.notas.get("despierta") != "descansado" or o2.notas.get("elegido") != otro:
            continue
        cortes = _cortes_tras_cerrar_y_hundir(org, sec, otro)
        assert [a for a, _ in cortes] == ["dormir", otro]
        assert dict(cortes)[otro] is False
        return
    pytest.fail("ninguna semilla despertó y eligió otro acto")
