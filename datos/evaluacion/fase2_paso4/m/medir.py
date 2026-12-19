"""Ejecuta una herramienta con el paso 4 en una de sus condiciones y cuenta la ocupación del almacén (decisión 8). No cambia
código de ``ida/``: sustituye atributos en este proceso. Contar solo lee.

Condiciones: ``rama`` (tal cual); ``sin_repasos`` (``CONSOLIDA`` = False: el paso 3); ``sin_episodica`` (``ACTIVA`` = False: antes
del paso 3); ``sin_memoria`` (además, sin la de trabajo: la base del hito); ``azar``, el control de la selección: en cada latido
de calma, por cada suceso valioso nuevo desde el anterior se elige uno al azar entre todos los guardados (el último de cada
pieza) aún sin elegir, valiosos o no, y se repasa lo elegido. Su azar es propio: no gasta el de IdA.

Escribe ``<contadores.json>``: ocupación máxima, sucesos por resultado, repasos, repasos por suceso (al dejar de ser el último
de su pieza o al acabar) y, en ``azar``, cuántos elegidos y cuántos no valiosos.
Uso: medir.py <condición> <contadores.json> <herramienta>.py <argumentos>   (``IDA_RAIZ``: el árbol que se mide)"""
import atexit
import collections
import json
import os
import random
import runpy
import sys

RAIZ = os.environ.get("IDA_RAIZ") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "herramientas")]
from ida.core.memoria.memoria_episodica import MemoriaEpisodica  # noqa: E402
from ida.core.memoria.memoria_trabajo import MemoriaTrabajo  # noqa: E402
from ida.nucleo.memoria import episodios as mod  # noqa: E402

Episodios, VALIOSO = mod.Episodios, mod.VALIOSO
COND, SALIDA, HERR = sys.argv[1:4]
assert COND in ("rama", "sin_repasos", "sin_episodica", "sin_memoria", "azar"), COND
cuentas, reps, maximo, vivos = collections.Counter(), collections.Counter(), [0], []
con_repasos = hasattr(Episodios, "repasar")
assert con_repasos or COND in ("rama", "sin_episodica", "sin_memoria"), "este árbol no tiene el mecanismo"
semilla = sys.argv[sys.argv.index("--semilla") + 1] if "--semilla" in sys.argv else "0"

if COND == "sin_repasos":
    MemoriaEpisodica.CONSOLIDA = False
if COND in ("sin_episodica", "sin_memoria"):
    MemoriaEpisodica.ACTIVA = False
if COND == "sin_memoria":
    MemoriaTrabajo.ACTIVA = False

_init, _registrar = Episodios.__init__, Episodios.registrar


def cierra(s, e):
    """El suceso ``e`` deja de ser el último de su pieza: cuántos repasos tuvo."""
    if con_repasos and e.resultado == VALIOSO:
        reps[s.repasos.get(e.id, 0)] += 1


def init(self, *a, **kw):
    for s in vivos:                       # la vida anterior acabó
        for e in s.ultimo.values():
            cierra(s, e)
    vivos[:] = [self]
    cuentas["almacenes"] += 1
    _init(self, *a, **kw)
    self.rng, self.vistos, self.elegidos = random.Random(f"{semilla}.{cuentas['almacenes']}"), {}, {}


def registrar(self, e):
    if e.id in self.ultimo:
        cierra(self, self.ultimo[e.id])
    _registrar(self, e)
    if self.ultimo.get(e.id) is e:
        cuentas["sucesos_" + e.resultado] += 1
    maximo[0] = max(maximo[0], len(self.sucesos), getattr(self, "maximo", 0))


Episodios.__init__, Episodios.registrar = init, registrar
if con_repasos:
    _repasar, _sale, _repasables = Episodios.repasar, Episodios._sale, Episodios.repasables

    def repasar(self):
        e = _repasar(self)
        cuentas["latidos_de_calma"] += 1
        if e is not None:
            cuentas["repasos"] += 1
            cuentas["repasos_de_no_valiosos"] += e.resultado != VALIOSO
        return e

    def sale(self, e):
        if self.ultimo.get(e.id) is e:
            cierra(self, e)
        _sale(self, e)

    def al_azar(self):
        self.elegidos = {i: e for i, e in self.elegidos.items() if self.ultimo.get(i) is e}
        nuevos = [e for i, e in self.ultimo.items() if self.vistos.get(i) is not e]
        self.vistos = dict(self.ultimo)
        n = sum(e.resultado == VALIOSO for e in nuevos)
        if n:
            for e in self.rng.sample([e for i, e in self.ultimo.items() if i not in self.elegidos], n):
                self.elegidos[e.id] = e
                cuentas["elegidos"] += 1
                cuentas["elegidos_no_valiosos"] += e.resultado != VALIOSO
        return list(self.elegidos.values())

    Episodios.repasar, Episodios._sale = repasar, sale
    if COND == "azar":
        Episodios.repasables = al_azar


@atexit.register
def volcar():
    for s in vivos:
        for e in s.ultimo.values():
            cierra(s, e)
    n = sum(reps.values())
    r = {"condicion": COND, "maximo_guardados": maximo[0], "cota": mod.Mecanismos.CAPACIDAD_DIURNO, **dict(sorted(cuentas.items())),
         "valiosos_cerrados": n, "sin_ningun_repaso": reps[0], "repasos_por_suceso_media": round(sum(k * v for k, v in reps.items()) / n, 3) if n else None,
         "argumentos": sys.argv[1:]}
    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1)


sys.argv = [os.path.join(RAIZ, "herramientas", HERR)] + sys.argv[4:]
runpy.run_path(sys.argv[0], run_name="__main__")
