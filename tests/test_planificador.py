"""Paso 5 de la fase de generalización: metas, planificador general (PerseguirMetas) y aprendizaje de requisitos."""

from types import SimpleNamespace
from typing import Any, Dict, List, Optional

import pytest

from ida.nucleo.memoria import Memoria
from ida.nucleo.mundo import Perfil
from ida.nucleo.pieza import Pieza
from ida.nucleo.soma import Soma
from ida.nucleo.vocabulario import Verbo
from ida.cuerpos.cuadricula import Cuadricula
from ida.s3.reaccionar.estrategias import PerseguirMetas

from _secciones import memoria_con_secciones, requisitos

# Mundo de juguete: la meta es USAR «hacer_a», que requiere B; B se obtiene cogiendo C.
MANUAL = {
    "inventario": ["b", "llave"],
    "hechos": [
        {"tipo": "meta", "verbo": "USAR", "objetivo": "hacer_a"},
        {"tipo": "requisito", "verbo": "USAR", "objetivo": "hacer_a", "requiere_inventario": {"b": None}},
        {"tipo": "requisito", "verbo": "COGER", "objetivo": "c", "requiere_inventario": {}, "efecto": {"b": 1}},
    ],
}


class _Onda:
    def __init__(self, canales: Dict[str, Dict[str, Pieza]]):
        self.canales = canales
        self.estrategias: Dict[str, Pieza] = {}          # estrategias activas (paso M: su frustración)

    def ev(self, canal: str) -> Dict[str, Pieza]:
        return self.canales.get(canal, {})

    def ef(self, canal: str) -> Dict[str, Pieza]:      # lo registrado en el latido (p. ej. peticiones): nada en estos tests
        return {}


def _entidad(id_: str, clase: str, proximidad: float, lugar: float = 0.0, pos: Optional[tuple] = None) -> Pieza:
    return Pieza(id=id_, tipo="Exterocepcion", carga={"clase": clase, "rasgos": {"proximidad": proximidad, "lugar": lugar},
                                                       "datos": {"pos": pos} if pos else {}})


def _ctx(memoria: Memoria, entidades: List[Pieza], inventario: Dict[str, float], delante: Optional[Dict[str, str]] = None,
         latido: int = 1, ubicacion: str = "aqui", perfil: Optional[Perfil] = None, cuerpo: Optional[Any] = None) -> Any:
    yo = Pieza(id="yo", tipo="Propiocepcion", carga={"inventario": inventario, "cuerpo": {"delante": delante} if delante else {}})
    onda = _Onda({"Exterocepcion": {e.id: e for e in entidades}, "Propiocepcion": {"yo": yo}})
    return SimpleNamespace(memoria=memoria, onda=onda, con_experiencia=True, latido=latido,
                           ubicacion=lambda: ubicacion, verbos=set(Verbo), perfil=perfil or Perfil(), cuerpo=cuerpo,
                           espacio=cuerpo or Cuadricula(),   # C1: las posiciones (de cuadrícula) las da el cuerpo
                           soma=Soma())                      # M6-2c: el balbuceo por curiosidad mira la calma


def test_planificador_encadena_hacia_atras():
    m = memoria_con_secciones()
    m.aplicar_manual(MANUAL)
    ctx = _ctx(m, [_entidad("c_1", "c", 1.0)], {})
    plan = PerseguirMetas()
    assert plan.elegible(ctx, "progresar", 0.5)
    propuestas = plan.actuar(ctx, None)
    assert [(p.verbo, p.objetivo) for p in propuestas] == [(Verbo.COGER, "c_1")]
    assert propuestas[0].motivo == "metas: hacer_a ← falta b ← COGER c"

    ctx = _ctx(m, [_entidad("c_1", "c", 1.0)], {"b": 1.0})      # con B ya se puede
    assert [(p.verbo, p.objetivo) for p in plan.actuar(ctx, None)] == [(Verbo.USAR, "hacer_a")]


def test_con_manual_vacio_no_es_elegible():
    m = memoria_con_secciones()
    m.aplicar_manual({})
    assert not PerseguirMetas().elegible(_ctx(m, [], {}), "progresar", 0.5)


def test_meta_conseguida_por_inventario_o_por_vital():
    m = memoria_con_secciones()
    m.aplicar_manual({"hechos": [{"tipo": "meta", "verbo": "USAR", "objetivo": "hacer_a"},
                                 {"tipo": "meta", "verbo": "COMER", "objetivo": "agua"}]})
    assert not requisitos(m).registrar_meta(Verbo.USAR, "hacer_a", True, {"b": 1.0}, {"b": 1.0}, {})       # éxito sin efecto
    assert requisitos(m).registrar_meta(Verbo.USAR, "hacer_a", True, {"b": 1.0}, {"b": 0.0}, {})
    assert not requisitos(m).registrar_meta(Verbo.COMER, "agua", False, None, None, {"alimentacion": 11.0})
    assert requisitos(m).registrar_meta(Verbo.COMER, "agua", True, None, None, {"alimentacion": 11.0})     # cambia una vital
    assert all(meta.conseguida for meta in requisitos(m).metas.values())


def test_induccion_por_diferencia():
    m = memoria_con_secciones()
    requisitos(m).aprender_requisito(Verbo.COGER, "c", {}, {}, set(), True)                     # falla sin llave
    requisitos(m).aprender_requisito(Verbo.COGER, "c", {"llave": 1.0}, {"llave": 1.0, "b": 1.0}, set(), True)
    r = requisitos(m).requisitos[(Verbo.COGER, "c")]
    assert r.fuente == "experiencia" and r.requiere_inventario == {"llave": 1} and r.efecto == {"b": 1}


def test_reintento_tras_novedad():
    m = memoria_con_secciones()
    for _ in range(3):
        requisitos(m).aprender_requisito(Verbo.COGER, "c", {}, {}, set(), True)
    assert requisitos(m).bloqueada(Verbo.COGER, "c")
    requisitos(m).aprender_requisito(Verbo.COGER, "otra", {}, {"llave": 1.0}, set(), True)      # gana un objeto nuevo
    assert not requisitos(m).bloqueada(Verbo.COGER, "c")


def test_efecto_probabilistico_no_se_bloquea():
    m = memoria_con_secciones()
    requisitos(m).aprender_requisito(Verbo.COGER, "c", {}, {"b": 1.0}, set(), True)
    for _ in range(5):
        requisitos(m).aprender_requisito(Verbo.COGER, "c", {"b": 1.0}, {"b": 1.0}, set(), True)
    assert not requisitos(m).bloqueada(Verbo.COGER, "c")


def test_meta_del_manual_no_se_bloquea():
    """Una acción que el manual declara (meta o requisito) puede salir aunque falle seguido: no se bloquea, y su
    tasa estimada cuenta la declaración como un éxito. Una que nadie declara y nunca ha funcionado, sí se bloquea."""
    m = memoria_con_secciones()
    m.aplicar_manual({"hechos": [{"tipo": "meta", "verbo": "COGER", "objetivo": "hierba"}]})
    for _ in range(3):
        requisitos(m).aprender_requisito(Verbo.COGER, "hierba", {}, {}, set(), False)
        requisitos(m).aprender_requisito(Verbo.COGER, "piedra", {}, {}, set(), False)
    assert requisitos(m).puede_salir(Verbo.COGER, "hierba") and not requisitos(m).bloqueada(Verbo.COGER, "hierba")
    assert requisitos(m).tasa_estimada(Verbo.COGER, "hierba") == 1.0 / 4.0          # (0 + 1) / (0 + 3 + 1)
    assert not requisitos(m).puede_salir(Verbo.COGER, "piedra") and requisitos(m).bloqueada(Verbo.COGER, "piedra")
    assert requisitos(m).tasa_estimada(Verbo.COGER, "piedra") == 0.0


def test_el_coste_del_paso_es_uno_entre_la_tasa():
    """El planificador cuenta los fallos esperados antes del éxito: 1 / tasa − 1. Con 3 fallos y la declaración
    del manual (tasa 1/4), 3; sin intentos, 0, como una acción que siempre funciona."""
    m = memoria_con_secciones()
    m.aplicar_manual({"inventario": [], "hechos": [{"tipo": "meta", "verbo": "COGER", "objetivo": "hierba"}]})
    plan = PerseguirMetas()
    ctx = _ctx(m, [_entidad("hierba_1", "hierba", 1.0)], {})
    assert plan._resolver(ctx, (Verbo.COGER, "hierba"), {}, frozenset(), 0).coste == 0.0
    for _ in range(3):
        requisitos(m).aprender_requisito(Verbo.COGER, "hierba", {}, {}, set(), False)
    paso = plan._resolver(ctx, (Verbo.COGER, "hierba"), {}, frozenset(), 0)
    assert (paso.verbo, paso.objetivo) == (Verbo.COGER, "hierba_1")
    assert paso.coste == pytest.approx(3.0)


def test_donde_se_puede_colocar_y_lo_que_aparece():
    m = memoria_con_secciones()
    m.aplicar_manual(MANUAL)
    requisitos(m).aprender_requisito(Verbo.USAR, "hacer_a", {"b": 1.0}, {"b": 1.0}, set(), True, delante="agua")
    requisitos(m).aprender_requisito(Verbo.USAR, "hacer_a", {"b": 1.0}, {"b": 0.0}, set(), True, cerca_despues={"a"}, delante="suelo")
    r = requisitos(m).requisitos[(Verbo.USAR, "hacer_a")]
    assert r.requiere_delante == {"suelo"} and r.delante_fallido == {"agua"} and r.aparece == {"a"}


def test_exploracion_de_efectos_prueba_lo_de_delante():
    m = memoria_con_secciones()
    # Sin plan: la meta requiere una llave que ninguna acción conocida da. (Antes se forzaba con la meta bloqueada
    # por fallos seguidos; una meta del manual ya no se bloquea: ver test_meta_del_manual_no_se_bloquea.)
    m.aplicar_manual({"hechos": [{"tipo": "meta", "verbo": "USAR", "objetivo": "imposible"},
                                 {"tipo": "requisito", "verbo": "USAR", "objetivo": "imposible", "requiere_inventario": {"llave": 1}}],
                      "inventario": ["llave"]})
    ctx = _ctx(m, [], {}, delante={"id": "d_1_2", "clase": "d"}, latido=5)
    # M6b: el balbuceo sin plan es el de curiosidad, al servicio de la intención «saber» (no de «progresar»)
    assert PerseguirMetas().actuar(ctx, None) == []
    explorar = Pieza(id="S3:perseguir_metas:saber", tipo="Estrategia", carga={"impulso": "saber"})
    propuestas = PerseguirMetas().actuar(ctx, explorar)
    assert [(p.verbo, p.objetivo) for p in propuestas] == [(Verbo.COGER, "d_1_2")]


MANUAL_CERCA = {"hechos": [{"tipo": "meta", "verbo": "USAR", "objetivo": "hacer_x"},
                           {"tipo": "requisito", "verbo": "USAR", "objetivo": "hacer_x", "requiere_cerca": ["taller"]}]}


def test_prueba_antes_de_caminar_y_aprende_el_radio():
    m = memoria_con_secciones()
    m.aplicar_manual(MANUAL_CERCA)
    vista = [_entidad("taller_2_0", "taller", 0.78, pos=(2, 0)), _entidad("celda_1_0", "suelo", 1.0, lugar=1.0, pos=(1, 0))]
    ctx = _ctx(m, vista, {}, ubicacion="celda_0_0")
    plan = PerseguirMetas()
    assert [(p.verbo, p.objetivo) for p in plan.actuar(ctx, None)] == [(Verbo.USAR, "hacer_x")]   # a 2: se prueba
    requisitos(m).aprender_requisito(Verbo.USAR, "hacer_x", {}, {}, set(), True, distancias={"taller": (0, 2)}, espacio=Cuadricula())   # falla desde (0, 2)
    assert [(p.verbo, p.objetivo) for p in plan.actuar(ctx, None)] == [(Verbo.MOVER, "celda_1_0")]  # ahora camina

    m2 = memoria_con_secciones()
    m2.aplicar_manual(MANUAL_CERCA)
    requisitos(m2).aprender_requisito(Verbo.USAR, "hacer_x", {}, {"cosa": 1.0}, set(), True, distancias={"taller": (0, 2)}, espacio=Cuadricula())   # funciona
    assert requisitos(m2).requisitos[(Verbo.USAR, "hacer_x")].cerca_ok == {"taller": {(0, 2)}}


def test_antibloqueo_aparca_un_destino_que_no_se_acerca():
    m = memoria_con_secciones()
    m.aplicar_manual({"hechos": [{"tipo": "meta", "verbo": "COGER", "objetivo": "c"}]})
    vista = [_entidad("c_3_0", "c", 0.6, pos=(3, 0)), _entidad("celda_1_0", "suelo", 1.0, lugar=1.0, pos=(1, 0))]
    plan = PerseguirMetas()
    for latido in range(1, 10):     # 1 propuesta inicial + 8 sin acercarse (la posición no cambia)
        ctx = _ctx(m, vista, {}, ubicacion="celda_0_0", latido=latido)
        assert [(p.verbo, p.objetivo) for p in plan.actuar(ctx, None)] == [(Verbo.MOVER, "celda_1_0")]
    ctx = _ctx(m, vista, {}, ubicacion="celda_0_0", latido=11)
    assert plan.actuar(ctx, None) == []                                   # aparcado
    ctx = _ctx(m, vista, {}, ubicacion="celda_0_0", latido=9 + PerseguirMetas.APARCAR + 1)
    assert [(p.verbo, p.objetivo) for p in plan.actuar(ctx, None)] == [(Verbo.MOVER, "celda_1_0")]   # vuelve a intentarlo


# --- Efecto probabilístico en un mundo de juguete ---------------------------------------------------------------
class MundoRetono:
    """Hierba siempre al alcance. COGER hierba da un retoño con probabilidad ``p`` (como en Crafter, 0,1); si no sale,
    no es éxito. El manual solo declara la meta (coger hierba con efecto), no la probabilidad."""

    def __new__(cls, *a, **k):
        from ida.nucleo.mundo import Efecto, Entidad, Mundo, Observacion, Perfil

        class _Mundo(Mundo):
            nombre = "retono"
            perfil = Perfil(vitales_propios=True, duerme=False, intenciones=("progresar",))

            def __init__(self, p: float = 0.1, semilla: int = 1):
                import random

                self.p, self.azar, self.inv = p, random.Random(semilla), {"reton": 0.0}
                self.intentos = 0

            def reiniciar(self, semilla):
                self.inv = {"reton": 0.0}

            def observar(self):
                entidades = [Entidad("hierba_1", "hierba", {"proximidad": 1.0}, {"pos": (1, 0)}),
                             Entidad("celda_a", "suelo", {"lugar": 1.0, "proximidad": 1.0, "novedad": 0.0}, {"pos": (0, 0)})]
                vitales = {"vitalidad": 100.0, "alimentacion": 100.0, "energia": 100.0, "descanso": 100.0}
                return Observacion(ubicacion="celda_0_0", entidades=entidades, vitales=vitales, inventario=dict(self.inv),
                                   cuerpo={"delante": {"id": "hierba_1", "clase": "hierba"}})

            def ejecutar(self, verbo, objetivo, datos):
                if verbo == Verbo.COGER and objetivo.startswith("hierba"):
                    self.intentos += 1
                    if self.azar.random() < self.p:
                        self.inv["reton"] += 1
                        return Efecto(exito=True, obtenido="reton")
                    return Efecto(exito=False)
                return Efecto(exito=True)

            def verbos(self):
                return {Verbo.COGER, Verbo.MOVER, Verbo.ESPERAR}

            def manual(self):
                return {"inventario": ["reton"], "hechos": [{"tipo": "meta", "verbo": "COGER", "objetivo": "hierba"}]}

        return _Mundo(*a, **k)


def _vivir_retono(semilla: int, latidos: int = 150):
    from ida.nucleo.azar import Azar
    from ida.core.latido import Organismo
    from ida.nucleo.linaje import Arquetipo
    from ida.sistemas import crear_sistemas

    mundo = MundoRetono(p=0.1, semilla=semilla)
    memoria = memoria_con_secciones()
    memoria.aplicar_manual(mundo.manual())
    org = Organismo(mundo, crear_sistemas(), Arquetipo(), memoria, Azar(semilla), con_experiencia=True)
    bloqueos = []
    org.vivir(latidos, al_latir=lambda o, _onda: bloqueos.append(requisitos(o.memoria).bloqueada(Verbo.COGER, "hierba")))
    return mundo, org.memoria, bloqueos


@pytest.mark.parametrize("semilla", range(1, 11))
def test_efecto_con_probabilidad_0_1_no_se_bloquea_y_acaba_saliendo(semilla):
    """Con el bloqueo por 3 fallos seguidos, el retoño no saldría en el 73 % de las vidas (0,9³). La meta del manual
    dice que puede salir: no se bloquea nunca y se sigue intentando hasta conseguirlo."""
    mundo, memoria, bloqueos = _vivir_retono(semilla)
    assert not any(bloqueos)
    assert requisitos(memoria).metas[(Verbo.COGER, "hierba")].conseguida and mundo.inv["reton"] >= 1


# --- reutilizar lo construido: ir a la X recordada frente a producir otra -----------------------------------------
MANUAL_BANCO = {
    "inventario": ["madera"],
    "hechos": [
        {"tipo": "meta", "verbo": "USAR", "objetivo": "hacer_a"},
        {"tipo": "requisito", "verbo": "USAR", "objetivo": "hacer_a", "requiere_inventario": {"madera": None}, "requiere_cerca": ["banco"]},
        {"tipo": "requisito", "verbo": "USAR", "objetivo": "poner_banco", "requiere_inventario": {"madera": None}, "aparece": ["banco"]},
        {"tipo": "requisito", "verbo": "COGER", "objetivo": "arbol", "requiere_inventario": {}, "efecto": {"madera": 1}},
    ],
}


def _pasillo(banco_en: int, consumo_aprendido: bool = True) -> Any:
    """Un pasillo de suelo recordado (mapa local) de (0, 0) a (banco_en − 1, 0) y un banco en (banco_en, 0), fuera de la vista.
    Con ``consumo_aprendido``, la experiencia ya sabe que poner un banco gasta una madera."""
    m = memoria_con_secciones()   # D7: el mapa local es la sección del cuerpo
    m.aplicar_manual(MANUAL_BANCO)
    mapa = m.seccion("cuadricula")
    mapa.casillas.update({(x, 0): "suelo" for x in range(banco_en)})
    mapa.casillas[(banco_en, 0)] = "banco"
    mapa.paso_libre["suelo"] = 1
    mapa.paso_bloqueado["banco"] = 1
    if consumo_aprendido:
        requisitos(m).aprender_requisito(Verbo.USAR, "poner_banco", {"madera": 2.0}, {"madera": 1.0}, set(), True, cerca_despues={"banco"})
    lugar = _entidad("celda_1_0", "suelo", 1.0, lugar=1.0, pos=(1, 0))
    return _ctx(m, [lugar], {"madera": 2.0}, ubicacion="celda_0_0", cuerpo=Cuadricula())


def test_va_al_banco_recordado_si_cuesta_menos_que_poner_otro():
    """Poner otro banco gasta una madera, y aquí no hay de dónde sacar más (coste alto de reponerla): con el banco
    recordado a 6 pasos, el planificador vuelve a él por el mapa local en vez de poner otro."""
    propuestas = PerseguirMetas().actuar(_pasillo(7), None)
    assert [(p.verbo, p.objetivo) for p in propuestas] == [(Verbo.MOVER, "celda_1_0")]
    assert "volver a banco (mapa, 6 pasos)" in propuestas[0].motivo


def test_pone_otro_banco_si_el_recordado_queda_mas_caro():
    """Con el banco recordado a 37 pasos, reponer la madera (30) más poner el banco cuesta menos: pone otro."""
    propuestas = PerseguirMetas().actuar(_pasillo(38), None)
    assert [(p.verbo, p.objetivo) for p in propuestas] == [(Verbo.USAR, "poner_banco")]


def test_sin_saber_lo_que_consume_poner_es_casi_gratis():
    """Sin experiencia de lo que consume poner un banco, producir no cuesta reponer nada y gana aunque el recordado esté cerca."""
    propuestas = PerseguirMetas().actuar(_pasillo(7, consumo_aprendido=False), None)
    assert [(p.verbo, p.objetivo) for p in propuestas] == [(Verbo.USAR, "poner_banco")]


def test_primero_lo_que_se_lleva_despues_el_sitio():
    """Sin madera, con un árbol a la vista en otra dirección (más caro que el banco, recordado a 6 pasos): primero va a por
    la madera (lo que se usa junto al banco) y no al banco, que obligaría a volver."""
    ctx = _pasillo(7)
    ctx.onda.canales["Exterocepcion"]["arbol_1"] = _entidad("arbol_1", "arbol", 0.2, pos=(0, 8))
    ctx.onda.canales["Exterocepcion"]["celda_0_1"] = _entidad("celda_0_1", "suelo", 1.0, lugar=1.0, pos=(0, 1))
    ctx.onda.canales["Propiocepcion"]["yo"].carga["inventario"] = {}
    propuestas = PerseguirMetas().actuar(ctx, None)
    assert [(p.verbo, p.objetivo) for p in propuestas] == [(Verbo.MOVER, "celda_0_1")]


def test_el_material_se_busca_tambien_en_el_mapa_local():
    """Deuda 11c. La meta pide madera, que da coger un árbol. No se ve ninguno, pero el mapa local recuerda uno a 5 pasos
    por un pasillo: el planificador va hacia él por el mapa. Si el mapa no recuerda ningún árbol, no hay ruta por el mapa."""
    m = memoria_con_secciones()   # D7: el mapa local es la sección del cuerpo
    m.aplicar_manual({"inventario": ["madera"], "hechos": [
        {"tipo": "meta", "verbo": "USAR", "objetivo": "hacer_b"},
        {"tipo": "requisito", "verbo": "USAR", "objetivo": "hacer_b", "requiere_inventario": {"madera": None}},
        {"tipo": "requisito", "verbo": "COGER", "objetivo": "arbol", "requiere_inventario": {}, "efecto": {"madera": 1}},
    ]})
    mapa = m.seccion("cuadricula")
    mapa.casillas.update({(x, 0): "suelo" for x in range(6)})
    mapa.casillas[(6, 0)] = "arbol"
    mapa.paso_libre["suelo"] = 1
    mapa.paso_bloqueado["arbol"] = 1
    entidades = [_entidad("celda_1_0", "suelo", 1.0, lugar=1.0, pos=(1, 0))]
    propuestas = PerseguirMetas().actuar(_ctx(m, entidades, {}, ubicacion="celda_0_0", cuerpo=Cuadricula()), None)
    assert [(p.verbo, p.objetivo) for p in propuestas] == [(Verbo.MOVER, "celda_1_0")]
    assert "volver a arbol (mapa, 5 pasos)" in propuestas[0].motivo
    mapa.casillas[(6, 0)] = "suelo"          # el mapa ya no recuerda ningún árbol
    sin_mapa = PerseguirMetas().actuar(_ctx(m, entidades, {}, ubicacion="celda_0_0", latido=2, cuerpo=Cuadricula()), None)
    assert not any("(mapa," in p.motivo for p in sin_mapa), [p.motivo for p in sin_mapa]


def test_lo_que_estorba_se_aprende_por_contraste():
    """G3-a: COGER funcionó con las manos vacías y falla siempre llevando la llave: la llave estorba a COGER caja. Antes
    del tercer fallo sin causa conocida, nada; un éxito de COGER llevándola lo descarta."""
    m = memoria_con_secciones()
    m.aplicar_manual({"inventario": ["llave", "caja"]})
    req = requisitos(m)
    req.aprender_requisito(Verbo.COGER, "llave", {}, {"llave": 1.0}, set(), True)
    for _ in range(2):
        req.aprender_requisito(Verbo.COGER, "caja", {"llave": 1.0}, {"llave": 1.0}, set(), True)
    assert req.estorba(Verbo.COGER, "caja", {"llave": 1.0}) == set()
    req.aprender_requisito(Verbo.COGER, "caja", {"llave": 1.0}, {"llave": 1.0}, set(), True)
    assert req.estorba(Verbo.COGER, "caja", {"llave": 1.0}) == {"llave"}
    assert req.estorba(Verbo.COGER, "caja", {}) == set()           # sin llevarla, no estorba
    req.aprender_requisito(Verbo.COGER, "otra", {"llave": 1.0}, {"llave": 1.0, "caja": 1.0}, set(), True)
    assert req.estorbos == {}


def test_sin_exitos_del_verbo_no_hay_contraste():
    """Sin ningún éxito del verbo no hay con qué contrastar: los fallos solos no hacen estorbar a nada."""
    m = memoria_con_secciones()
    m.aplicar_manual({"inventario": ["llave", "caja"]})
    for _ in range(5):
        requisitos(m).aprender_requisito(Verbo.COGER, "caja", {"llave": 1.0}, {"llave": 1.0}, set(), True)
    assert requisitos(m).estorbos == {}


def test_el_plan_suelta_lo_que_estorba():
    """G3-a: con la llave estorbando a COGER caja, el primer paso es SOLTAR si delante no hay ninguna cosa; si la hay,
    moverse a un lugar contiguo. Si el cuerpo no puede soltar, el plan sigue como antes."""
    m = memoria_con_secciones()
    m.aplicar_manual({"inventario": ["llave", "caja"], "hechos": [{"tipo": "meta", "verbo": "COGER", "objetivo": "caja"}]})
    req = requisitos(m)
    req.aprender_requisito(Verbo.COGER, "llave", {}, {"llave": 1.0}, set(), True)
    for _ in range(3):
        req.aprender_requisito(Verbo.COGER, "caja", {"llave": 1.0}, {"llave": 1.0}, set(), True)
    plan = PerseguirMetas()
    caja = _entidad("caja_1", "caja", 1.0)
    suelo = _entidad("celda_1", "suelo", 1.0, lugar=1.0)
    ctx = _ctx(m, [caja, suelo], {"llave": 1.0}, delante={"id": "vacio_2", "clase": "vacio"})
    assert [(p.verbo, p.objetivo) for p in plan.actuar(ctx, None)] == [(Verbo.SOLTAR, "llave")]
    ctx = _ctx(m, [caja, suelo], {"llave": 1.0}, delante={"id": "caja_1", "clase": "caja"})
    assert [(p.verbo, p.objetivo) for p in plan.actuar(ctx, None)] == [(Verbo.MOVER, "celda_1")]
    ctx = _ctx(m, [caja, suelo], {"llave": 0.0}, delante={"id": "caja_1", "clase": "caja"})
    assert [(p.verbo, p.objetivo) for p in plan.actuar(ctx, None)] == [(Verbo.COGER, "caja_1")]
    ctx = _ctx(m, [caja, suelo], {"llave": 1.0}, delante={"id": "caja_1", "clase": "caja"})
    ctx.verbos = set(Verbo) - {Verbo.SOLTAR}
    assert [(p.verbo, p.objetivo) for p in plan.actuar(ctx, None)] == [(Verbo.COGER, "caja_1")]


# --- G3-b: explorar manipulando -----------------------------------------------------------------------------------
_GIRO = {"izquierda": "left", "derecha": "right", "avanzar": "forward", "COGER": "pickup", "USAR": "toggle"}


def _con_hambre(latido: int = 5, delante: Optional[Dict[str, str]] = None, cuerpo: Optional[Any] = None) -> Any:
    """Encerrado y con hambre: la meta (COGER bola) sacia el hambre, la bola no se ve; al alcance, una pared y una puerta."""
    from ida.nucleo.mundo import Necesidad

    m = memoria_con_secciones()
    m.aplicar_manual({"inventario": ["bola"],
                      "hechos": [{"tipo": "meta", "verbo": "COGER", "objetivo": "bola", "necesidad": "hambre"}]})
    perfil = Perfil(necesidades=(Necesidad("hambre", ("alimentacion",), 100.0, "nutritivo"),))
    cosas = [_entidad("pared_0_-1", "pared", 1.0, pos=(0, -1)), _entidad("puerta_-1_0", "puerta", 1.0, pos=(-1, 0))]
    return _ctx(m, cosas, {}, delante=delante or {"id": "pared_0_-1", "clase": "pared"}, latido=latido, ubicacion="celda_0_0",
                perfil=perfil, cuerpo=cuerpo or Cuadricula(locomocion="giro", primitivas=_GIRO))


def test_sin_plan_para_una_necesidad_prueba_lo_que_hay_al_alcance():
    """G3-b: sin plan para el hambre, PerseguirMetas es elegible para ella (cada ``CADA_EXPLORACION`` latidos) y prueba sobre
    lo que tiene al alcance, la cosa de delante primero, cada (verbo, clase) una vez: lo que aprende la sección «requisitos»
    del resultado (un intento sin efecto, un requisito con él) es el freno."""
    ctx = _con_hambre()
    plan = PerseguirMetas()
    hambre = Pieza(id="S3:perseguir_metas:hambre", tipo="Estrategia", carga={"impulso": "hambre"})
    assert plan.elegible(ctx, "hambre", 0.1)
    assert not plan.elegible(_con_hambre(latido=6), "hambre", 0.1)          # con poca frecuencia
    assert [(p.verbo, p.objetivo) for p in plan.actuar(ctx, hambre)] == [(Verbo.COGER, "pared_0_-1")]
    req = requisitos(ctx.memoria)
    req.aprender_requisito(Verbo.COGER, "pared", {}, {}, set(), False)
    assert [(p.verbo, p.objetivo) for p in plan.actuar(ctx, hambre)] == [(Verbo.USAR, "pared_0_-1")]
    req.aprender_requisito(Verbo.USAR, "pared", {}, {}, set(), True)           # sin efecto: un intento
    req.aprender_requisito(Verbo.COGER, "puerta", {}, {}, set(), False)
    assert [(p.verbo, p.objetivo) for p in plan.actuar(ctx, hambre)] == [(Verbo.USAR, "puerta_-1_0")]
    req.aprender_requisito(Verbo.USAR, "puerta", {}, {}, set(), True, cambio=True)   # se abrió: un requisito
    assert (Verbo.USAR, "puerta") in req.requisitos
    assert plan.actuar(ctx, hambre) == [] and not plan.elegible(ctx, "hambre", 0.1)


def test_el_balbuceo_solo_prueba_lo_que_el_cuerpo_sabe_hacer_sobre_una_cosa():
    """G3-b: con un cuerpo cuyo USAR es solo una receta (cuadrícula directa, como Crafter), USAR no se prueba sobre una cosa;
    sin plan para la meta de «progresar», el balbuceo sigue mirando solo lo que hay delante (como en 5.2 c)."""
    ctx = _con_hambre(cuerpo=Cuadricula())
    plan = PerseguirMetas()
    hambre = Pieza(id="S3:perseguir_metas:hambre", tipo="Estrategia", carga={"impulso": "hambre"})
    requisitos(ctx.memoria).aprender_requisito(Verbo.COGER, "pared", {}, {}, set(), False)
    assert [(p.verbo, p.objetivo) for p in plan.actuar(ctx, hambre)] == [(Verbo.COGER, "puerta_-1_0")]
    requisitos(ctx.memoria).aprender_requisito(Verbo.COGER, "puerta", {}, {}, set(), False)
    assert plan.actuar(ctx, hambre) == []
    assert Cuadricula().motor().actua_sobre_cosa(Verbo.COGER) and not Cuadricula().motor().actua_sobre_cosa(Verbo.USAR)
    giro = Cuadricula(locomocion="giro", primitivas=_GIRO).motor()
    assert giro.actua_sobre_cosa(Verbo.USAR) and not giro.actua_sobre_cosa(Verbo.ATACAR)


def test_el_cambio_en_la_cosa_es_efecto_y_cumple_la_meta():
    """G3-b: USAR con éxito que no cambia el inventario pero cambia la cosa (una puerta que se abre) es un éxito con efecto:
    un requisito, no un intento fallido (antes subía lo que pide a lo que se llevaba + 1), y cumple la meta."""
    m = memoria_con_secciones()
    m.aplicar_manual({"inventario": ["llave"], "hechos": [
        {"tipo": "meta", "verbo": "USAR", "objetivo": "puerta_con_llave"},
        {"tipo": "requisito", "verbo": "USAR", "objetivo": "puerta_con_llave", "requiere_inventario": {"llave": None}}]})
    req = requisitos(m)
    req.aprender_requisito(Verbo.USAR, "puerta_con_llave", {"llave": 1.0}, {"llave": 1.0}, set(), True, cambio=True)
    r = req.requisitos[(Verbo.USAR, "puerta_con_llave")]
    assert r.exitos == 1 and r.fallos == 0 and r.requiere_inventario == {"llave": None}
    assert (Verbo.USAR, "puerta_con_llave") not in req.intentos
    assert not req.registrar_meta(Verbo.USAR, "puerta_con_llave", True, {"llave": 1.0}, {"llave": 1.0}, {})
    assert req.registrar_meta(Verbo.USAR, "puerta_con_llave", True, {"llave": 1.0}, {"llave": 1.0}, {}, cambio=True)


def test_plan_parcial_primero_lo_que_se_lleva():
    """G3-b: USAR puerta pide llevar la llave y estar cerca de la puerta. Con la llave a la vista y la puerta sin ver ni
    recordar, el primer paso es coger la llave (la puerta se deja para la exploración, con el coste de buscarla); sin la
    llave a la vista, ningún paso (ir antes al sitio obligaría a volver)."""
    m = memoria_con_secciones()
    m.aplicar_manual({"inventario": ["llave"], "hechos": [
        {"tipo": "meta", "verbo": "USAR", "objetivo": "puerta"},
        {"tipo": "requisito", "verbo": "USAR", "objetivo": "puerta", "requiere_inventario": {"llave": None},
         "requiere_cerca": ["puerta"]},
        {"tipo": "requisito", "verbo": "COGER", "objetivo": "llave", "efecto": {"llave": 1}}]})
    plan = PerseguirMetas()
    ctx = _ctx(m, [_entidad("llave_1", "llave", 1.0)], {})
    propuestas = plan.actuar(ctx, None)
    assert [(p.verbo, p.objetivo) for p in propuestas] == [(Verbo.COGER, "llave_1")]
    assert "sin plan cerca puerta" in propuestas[0].motivo
    paso = plan._resolver(ctx, (Verbo.USAR, "puerta"), {}, frozenset(), 0)
    assert paso is not None and paso.coste >= Perfil().escala.coste_sin_productor
    assert PerseguirMetas().actuar(_ctx(m, [], {}), None) == []
