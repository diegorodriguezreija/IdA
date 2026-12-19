"""La calma de E6 en otro mundo (D20): fracción de latidos en calma, potencia libre y espera desde cada suceso hasta el primer
latido de calma. Solo lee. Uso: python calma_mundo.py herramientas/<herramienta>.py <argumentos>"""
import atexit
import collections
import os
import runpy
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, RAIZ)
from ida.core.memoria.memoria_episodica import MemoriaEpisodica  # noqa: E402
from ida.s2.sentir.recuerdo import Recuerdo  # noqa: E402

afectos, baja, esperas, pend, res = collections.Counter(), [0], [], [], collections.Counter()
sin, ultimo, vidas = [0], [0], [1]
_apr, _act = MemoriaEpisodica.aprender, Recuerdo.activa


def aprender(self, ctx):
    if ctx.latido < ultimo[0]:
        sin[0] += len(pend); pend.clear(); vidas[0] += 1; ultimo[0] = ctx.latido
    s = ctx.memoria.seccion("episodios")
    antes = s.sucesos[-1] if s.sucesos else None
    _apr(self, ctx)
    if s.sucesos and s.sucesos[-1] is not antes:
        pend.append(ctx.latido); res[s.sucesos[-1].resultado] += 1


def activa(self, ctx):
    if ctx.latido < ultimo[0]:          # otra vida: lo pendiente murió sin calma
        sin[0] += len(pend); pend.clear(); vidas[0] += 1
    ultimo[0] = ctx.latido
    o, calma = ctx.onda, ctx.soma.afecto.name == "CALMA"
    afectos[ctx.soma.afecto.name] += 1
    poca = o.potencia_restante() < 0.5 * o.potencia_max
    baja[0] += calma and poca
    if calma and not poca and pend:
        esperas.extend(ctx.latido - t for t in pend); pend.clear()
    _act(self, ctx)


MemoriaEpisodica.aprender, Recuerdo.activa = aprender, activa


@atexit.register
def fin():
    n, e = sum(afectos.values()), sorted(esperas)
    print(f"latidos despierto {n}; afectos { {k: round(v / n, 3) for k, v in afectos.most_common()} }; en calma con menos de la mitad de la "
          f"potencia: {baja[0]}; sucesos {dict(res)}; espera hasta la calma p50 {e[len(e) // 2] if e else None}, p90 "
          f"{e[int(.9 * len(e))] if e else None}, sin llegar {sin[0] + len(pend)} de {sum(res.values())}; vidas {vidas[0]}", file=sys.stderr)


herramienta = os.path.join(RAIZ, sys.argv[1])
sys.argv = [herramienta] + sys.argv[2:]
sys.path.insert(0, os.path.dirname(herramienta))
runpy.run_path(herramienta, run_name="__main__")
