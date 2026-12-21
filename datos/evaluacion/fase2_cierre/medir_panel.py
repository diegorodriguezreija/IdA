"""Cierre de la fase 2 (encargo 42): ejecuta una medición del panel sobre un árbol de IdA (la rama o la ablación) y guarda,
por vida, la huella de su trayectoria y los contadores de las memorias. Solo lee: no cambia lo que devuelven los métodos.

Uso (``IDA_RAIZ`` es el árbol que se mide; el directorio de trabajo no importa):
    medir_panel.py <rama|ablacion> <vidas.json> herramienta <evaluar_minigrid|evaluar_crafter> <argumentos de la herramienta>
    medir_panel.py <rama|ablacion> <vidas.json> regresion <mundo> [...]            # las vidas de herramientas/invariancia.py
    medir_panel.py <rama|ablacion> <vidas.json> pradera <semilla> <vidas por semilla> <datos.json>

Antes de ejecutar comprueba que ``ida`` se importa de ``IDA_RAIZ`` y que los tres interruptores son los del árbol pedido.

**La huella:** sha256 de, por latido: verbo, objetivo, primitivas, constantes vitales y, si el mundo las da, la posición real
y los pasos del entorno. Dos vidas con la misma huella son la misma vida.

**Los contadores (solo en la rama; DISENO, §4).** Cada lectura se repite sin las memorias (``nada``) y sin la episódica
(``sin_ep``) y se compara:
- ``lee_*``: latidos en que cambia un valor leído de ``Valoracion``; ``cambia_algo``: su unión;
- ``elige_*``: latidos en que una estrategia elegiría otra cosa u otro lugar; ``elecciones``: su unión; ``ejecutadas``:
  los latidos en que además la acción ejecutada es de esa estrategia;
- los que acaban en ``_ep``, lo que aporta la episódica sobre la de trabajo.
Las vidas se distinguen por organismo, no por ``id`` (PENDIENTES, F2-21)."""
import atexit
import collections
import hashlib
import json
import os
import runpy
import sys

RAIZ = os.path.abspath(os.environ["IDA_RAIZ"])
HERR = os.path.join(RAIZ, "herramientas")
sys.path[:0] = [RAIZ, HERR]
sys.path = [p for p in sys.path if os.path.abspath(p or ".") != os.path.dirname(os.path.abspath(__file__))]
import ida  # noqa: E402
import ida.s1.comun as comun  # noqa: E402
from ida.core.latido import Organismo  # noqa: E402
from ida.core.memoria.memoria_episodica import MemoriaEpisodica  # noqa: E402
from ida.core.memoria.memoria_trabajo import MemoriaTrabajo  # noqa: E402
from ida.nucleo.memoria.activo import Activo  # noqa: E402
from ida.nucleo.memoria.episodios import Episodios  # noqa: E402
from ida.s1.reaccionar.estrategias import alimentarse as m_alim  # noqa: E402
from ida.s1.reaccionar.estrategias.alimentarse import Alimentarse  # noqa: E402
from ida.s1.reaccionar.estrategias.seguir_en_movimiento import SeguirEnMovimiento  # noqa: E402
from ida.s1.sentir.valoracion import Valoracion  # noqa: E402
from ida.s2.reaccionar.estrategias.recordar_comida import RecordarComida  # noqa: E402
from ida.s3.reaccionar.estrategias.comer_lo_nutritivo import ComerLoNutritivo  # noqa: E402

CONF, SALIDA, MODO, RESTO = sys.argv[1], os.path.abspath(sys.argv[2]), sys.argv[3], sys.argv[4:]
INTERRUPTORES = {"MemoriaTrabajo.ACTIVA": MemoriaTrabajo.ACTIVA, "MemoriaEpisodica.ACTIVA": MemoriaEpisodica.ACTIVA,
                 "Alimentarse.GANANCIA_NETA": Alimentarse.GANANCIA_NETA}
ORIGEN = os.path.normcase(os.path.abspath(ida.__file__))
if not ORIGEN.startswith(os.path.normcase(RAIZ) + os.sep):
    raise SystemExit(f"ida se importa de {ORIGEN}, no de {RAIZ}")
if CONF not in ("rama", "ablacion") or any(v is not (CONF == "rama") for v in INTERRUPTORES.values()):
    raise SystemExit(f"interruptores inesperados para {CONF}: {INTERRUPTORES}")
print(f"[panel] {CONF} ida.__file__={ida.__file__} {INTERRUPTORES}", flush=True)

VIDAS: list = []
actual = [None]   # el registro de la vida en curso
nivel = [None]    # None: la lectura real; «nada»: sin las dos memorias; «sin_ep»: sin la episódica


class Vida:
    def __init__(self, org):
        self.org, self.huella = org, hashlib.sha256()
        self.latidos = collections.defaultdict(set)     # contador -> latidos
        self.estrategias = collections.defaultdict(set)  # latido -> estrategias cuya elección cambia
        self.cuentas = collections.Counter()

    def fila(self):
        f = {"semilla": self.org.azar.semilla, "latidos": self.org.ciclo, "cortados": int(self.org.contadores["guillotinas"]),
             "huella": self.huella.hexdigest()}
        if CONF == "rama":
            f["contadores"] = {**{k: len(v) for k, v in sorted(self.latidos.items()) if v}, **dict(sorted(self.cuentas.items()))}
            if self.latidos["elecciones"]:
                f["primera_eleccion"] = min(self.latidos["elecciones"])
        return f


def cierra():
    """Guarda la fila de la vida que acaba y suelta su organismo (no se acumulan en la memoria del proceso)."""
    if actual[0] is not None:
        VIDAS.append(actual[0].fila())
        actual[0] = None


_init, _latir = Organismo.__init__, Organismo.latir


def init(self, *a, **k):
    _init(self, *a, **k)
    cierra()
    actual[0] = Vida(self)


def latir(self):
    onda = _latir(self)
    v, m = actual[0], self.mundo
    a = onda.reactiva.ef.get("Accion", {}).get("Accion")
    c = a.carga if a is not None else {}
    verbo = getattr(c.get("verbo"), "value", "")
    real = m._posicion_real() if hasattr(m, "_posicion_real") else getattr(getattr(m, "env", None), "pos", None)
    v.huella.update(repr((self.ciclo, verbo, str(c.get("objetivo", "")), list(c.get("primitivas") or ()),
                          sorted((k, round(float(x), 9)) for k, x in self.soma.valores().items()),
                          None if real is None else [int(x) for x in real], getattr(m, "t", None))).encode())
    partes = str((c.get("origen") or {}).get("estrategia", "")).split(":")
    nombre = partes[1] if len(partes) > 1 else partes[0]
    if nombre in v.estrategias.get(self.ciclo, ()):
        v.latidos["ejecutadas"].add(self.ciclo)
    if CONF == "ablacion" and any(len(self.memoria.seccion(s)) for s in ("activo", "episodios") if self.memoria.tiene_seccion(s)):
        raise SystemExit("la ablación ha guardado algo en las memorias")
    return onda


Organismo.__init__, Organismo.latir = init, latir


def sin(que, f, *a):
    nivel[0] = que
    try:
        return f(*a)
    finally:
        nivel[0] = None


def anota(nombre, estrategia=None, *, union="cambia_algo"):
    v = actual[0]
    v.latidos[nombre].add(v.org.ciclo)
    if not nombre.endswith("_ep"):
        v.latidos[union].add(v.org.ciclo)
        if estrategia is not None:
            v.estrategias[v.org.ciclo].add(estrategia)
    else:
        v.latidos[union + "_ep"].add(v.org.ciclo)


def hay_memoria():
    m = actual[0].org.memoria
    return any(m.tiene_seccion(s) and len(m.seccion(s)) for s in ("activo", "episodios"))


def compara(nombre, f, args, igual, estrategia=None, union="cambia_algo"):
    """``f(*args)`` real; si hay algo en las memorias, la repite sin ellas y anota si cambia."""
    r = f(*args)
    if nivel[0] is None and hay_memoria():
        if not igual(r, sin("nada", f, *args)):
            anota(nombre, estrategia, union=union)
        if not igual(r, sin("sin_ep", f, *args)):
            anota(nombre + "_ep", union=union)
    return r


def contar():
    almacen, epis = Valoracion._almacen, Valoracion._episodicas.__func__
    Valoracion._almacen = staticmethod(lambda ctx: None if nivel[0] == "nada" else almacen(ctx))
    Valoracion._episodicas = classmethod(lambda cls, ctx: {} if nivel[0] is not None else epis(cls, ctx))

    def mismo(a, b):
        return a == b

    def misma_pieza(a, b):
        return (a.id if a is not None else None) == (b.id if b is not None else None)

    def misma_propuesta(a, b):
        return (a and (a.verbo, a.objetivo)) == (b and (b.verbo, b.objetivo))

    for metodo in ("activacion_de", "orden_cosa", "orden_lugares", "recordadas"):
        f = getattr(Valoracion, metodo).__func__
        setattr(Valoracion, metodo, classmethod(
            lambda cls, *a, _f=f, _n=metodo: compara("lee_" + _n, _f, (cls, *a), mismo)))

    eleccion = {"union": "elecciones"}
    destino = comun._destino_comida
    comun._destino_comida = m_alim._destino_comida = lambda ctx: compara(
        "elige_destino", destino, (ctx,), misma_pieza, "alimentarse", **eleccion)
    mejor = m_alim.mejor
    m_alim.mejor = lambda piezas, clave: compara("elige_a_la_vista", mejor, (list(piezas), clave), misma_pieza, "alimentarse", **eleccion)
    lejos = Alimentarse._vale_mas_lejos
    Alimentarse._vale_mas_lejos = lambda self, ctx, cerca: compara("elige_mas_lejos", lejos, (self, ctx, cerca), mismo, "alimentarse", **eleccion)
    mejores = SeguirEnMovimiento._mejores.__func__
    SeguirEnMovimiento._mejores = classmethod(lambda cls, ctx: compara(
        "elige_seguir", mejores, (cls, ctx), lambda a, b: [p.id for p in a] == [p.id for p in b], "seguir_en_movimiento", **eleccion))
    s3 = ComerLoNutritivo.actuar
    ComerLoNutritivo.actuar = lambda self, ctx, e: compara("elige_s3", s3, (self, ctx, e), misma_propuesta, ComerLoNutritivo.nombre, **eleccion)
    ordenar = RecordarComida._ordenar
    RecordarComida._ordenar = staticmethod(lambda *a: compara("elige_recordar_comida", ordenar, a, misma_pieza, "recordar_comida", **eleccion))

    actuar = Alimentarse._actuar_por_necesidad
    recordada = Alimentarse._recordada

    def recordada_(ctx, impulso):
        r = recordada(ctx, impulso)
        if r is not None and nivel[0] is None:
            actual[0].latidos["candidato_recordado"].add(actual[0].org.ciclo)
        return r

    def actuar_(self, ctx, estrategia):
        r = actuar(self, ctx, estrategia)
        if r is not None and str(getattr(r, "motivo", "")).endswith("(recordada)"):
            anota("elige_recordada", "alimentarse", union="elecciones")
        return r

    Alimentarse._recordada, Alimentarse._actuar_por_necesidad = staticmethod(recordada_), actuar_

    reg_mt, reg_ep, sale = Activo.registrar, Episodios.registrar, Episodios._sale

    def registrar_mt(self, *a, **k):
        actual[0].cuentas["guardados_trabajo"] += 1
        return reg_mt(self, *a, **k)

    def registrar_ep(self, e, *a, **k):
        actual[0].cuentas["suceso_" + str(e.resultado)] += 1
        return reg_ep(self, e, *a, **k)

    def sale_(self):
        actual[0].cuentas["sucesos_caducados_o_desplazados"] += 1
        return sale(self)

    Activo.registrar, Episodios.registrar, Episodios._sale = registrar_mt, registrar_ep, sale_


def volcar():
    from herramientas.metadatos_ejecucion import metadatos_ejecucion
    cierra()
    res = {"conf": CONF, "ida": ida.__file__, "interruptores": INTERRUPTORES, "argumentos": [MODO, *RESTO],
           **metadatos_ejecucion(RAIZ, ()), "cortados": sum(v["cortados"] for v in VIDAS),
           "vidas": VIDAS}
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False)
    print(f"[panel] vidas={len(VIDAS)} cortados={res['cortados']}", flush=True)


def regresion(mundos):
    import invariancia as inv
    inv._congelar_reloj()
    inv._apagar_mecanismos(mundos)
    with open(inv.REFERENCIA, encoding="utf-8") as f:
        referencia = json.load(f)
    datos = {}
    for m in mundos:
        for s in inv.SEMILLAS:
            v = json.loads(json.dumps(inv.vida(m, s)))
            datos[f"{m}:{s}"] = v
            print(f"{m}:{s} latidos={len(v['latidos'])} frente a la referencia: {inv.primera_diferencia(referencia[f'{m}:{s}'], v) or 'OK'}")
    with open(SALIDA.replace(".json", "_latidos.json"), "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False)


def pradera(semilla, n, salida):
    """Vidas con la configuración congelada. ``registro``: una fila por latido (paso al acabar, verbo, estrategia, posición,
    comida, agua, energía, salud, dormida, agua a la vista, bayas a la vista, primitivas)."""
    from datos_json import escribir_episodios
    from ida.mundos.pradera import MundoPradera
    from ida.nucleo.azar import Azar
    from ida.nucleo.linaje import Arquetipo
    from ida.nucleo.memoria import Memoria
    from ida.sistemas import crear_sistemas
    filas = []
    for k in range(n):
        sem = semilla * 1000 + k
        m = MundoPradera(lobos=3, reposicion=60, longitud=3000, manual=True, hogar=False)
        m.reiniciar(sem)
        mem = Memoria(m.perfil.memoria)
        mem.aplicar_manual(m.manual())
        org = Organismo(m, crear_sistemas(), Arquetipo(), mem, Azar(sem))
        org.ops_por_ms = 40.0
        registro = []

        def anotar(o, onda, m=m, registro=registro):
            a = onda.reactiva.ef.get("Accion", {}).get("Accion")
            c = a.carga if a is not None else {}
            e, v = m.env, actual[0]
            registro.append([e.paso, getattr(c.get("verbo"), "value", ""), str((c.get("origen") or {}).get("estrategia", "")),
                             list(e.pos), e.comida, e.agua, e.energia, e.salud, int(e.dormido), int(e._hay_agua_en_ventana()),
                             int(e._hay_baya_en_ventana()), list(c.get("primitivas") or ()),
                             int(o.ciclo in v.latidos["cambia_algo"]), int(o.ciclo in v.latidos["elecciones"])])
        if os.environ.get("PRADERA_BUCLE") == "latir":      # el bucle del piloto, sin la fase de descanso (solo para comparar)
            while not m.terminado() and org.soma.esta_vivo:
                anotar(org, org.latir())
        else:
            org.vivir(20 * m.longitud, al_latir=anotar)
        filas.append({"semilla": semilla, "sem_vida": sem, **m.diagnostico(), "latidos": org.ciclo,
                      "cortados": int(org.contadores["guillotinas"]), "terminada": m.terminado(), "registro": registro})
    escribir_episodios(salida, {"config": {"lobos": 3, "reposicion": 60, "longitud": 3000, "manual": True, "plazo_logico": 40.0},
                                "conf": CONF, "semilla": semilla, "vidas": filas}, ensure_ascii=False)


if CONF == "rama" and not os.environ.get("SIN_CONTADORES"):
    contar()
if MODO == "herramienta":
    atexit.register(volcar)
    ruta = os.path.join(HERR, RESTO[0] + ".py")
    sys.argv = [ruta, *RESTO[1:]]
    runpy.run_path(ruta, run_name="__main__")
elif MODO == "regresion":
    regresion(RESTO)
    volcar()
elif MODO == "pradera":
    pradera(int(RESTO[0]), int(RESTO[1]), os.path.abspath(RESTO[2]))
    volcar()
else:
    raise SystemExit(f"modo desconocido: {MODO}")
