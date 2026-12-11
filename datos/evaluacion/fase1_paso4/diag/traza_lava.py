"""Etapa 1 (F1-10): traza de los actos sobre la lava en linajes de LavaGapS7 con P02 invertido.
Uso (desde el worktree): python traza_lava.py <semilla> <generaciones> [apagar ...]
apagar: req (Requisitos.HERENCIA_COMO_PREVIO), acum (Proposicion.PREVIO_SIN_ACUMULAR), soltar (SOLTAR_PARA_PROBAR)."""
import json, sys, os
sys.path.insert(0, os.getcwd()); sys.path.insert(0, os.path.join(os.getcwd(), "herramientas"))
import evaluar_minigrid as em
from ida.nucleo.memoria import proposiciones as P
from ida.s3.interpretar.requisito import Requisitos
from ida.s3.reaccionar.estrategias.perseguir_metas import PerseguirMetas

sem, gens = int(sys.argv[1]), int(sys.argv[2])
apagar = set(sys.argv[3:])
if "req" in apagar: Requisitos.HERENCIA_COMO_PREVIO = False
if "acum" in apagar: P.Proposicion.PREVIO_SIN_ACUMULAR = False
if "sinfiltro" in apagar:
    import ida.s3.interpretar.requisito as RQ, ida.s3.reaccionar.estrategias.perseguir_metas as PM
    RQ.temida = PM.temida = lambda ctx, clase: False
if "sindecae" in apagar: P.Proposicion.preparada = property(lambda self: False)
if "sinmiedo" in apagar: P.Proposicion.MIEDO_PREPARADO = False
if "soltar" in apagar: PerseguirMetas.SOLTAR_PARA_PROBAR = False

LOG = []
_apr = P.Proposiciones.aprender
def aprender(self, verbo, clase, delta, causa, obtenido, exito, ahora, **kw):
    if verbo is not None and ("lava" in (clase, kw.get("sobre"))):
        LOG.append({"ahora": ahora, "verbo": verbo.name, "clase": clase, "sobre": kw.get("sobre"), "exito": exito,
                    "juicio": kw.get("juicio")})
    return _apr(self, verbo, clase, delta, causa, obtenido, exito, ahora, **kw)
P.Proposiciones.aprender = aprender

_prop = PerseguirMetas.proponer
def proponer(self, ctx, verbo, objetivo, *a, **kw):
    if kw.get("clase") == "lava" or "lava" in str(objetivo):
        mem = ctx.memoria
        req = mem._secciones.get("requisitos")
        req = req[1] if req else None
        r = req.requisitos.get((verbo, "lava")) if req is not None and hasattr(verbo, "name") else None
        p = mem.saber.get(("lava", P.Relacion.PELIGROSO))
        LOG.append({"propone": f"{verbo.name} {objetivo}", "motivo": a[2] if len(a) > 2 else None, "latido": ctx.latido,
                    "incert": mem.incertidumbre(verbo, "lava", None) if hasattr(verbo, "name") else None,
                    "req": None if r is None else {"por_vivir": r.por_vivir, "exitos": r.exitos, "heredado": r.heredado},
                    "intentos": None if req is None else len(req.intentos.get((verbo, "lava"), [])),
                    "lava_PELIGROSO": None if p is None else round(p.confianza, 3)})
    return _prop(self, ctx, verbo, objetivo, *a, **kw)
PerseguirMetas.proponer = proponer

from ida.nucleo import linaje as L
_reg = L.Linaje.registrar
def registrar(self, arq, vida, legado):
    lav = [p for p in legado.get("proposiciones", []) + legado.get("previos", []) if p["sujeto"] == "lava"]
    LOG.append({"FIN": vida.get("causa_fin"), "lava_transmitida": lav})
    return _reg(self, arq, vida, legado)
L.Linaje.registrar = registrar
from ida.mundos.minigrid.adaptador import cargar_manual
manual, _ = em.manual_ablacion(cargar_manual(), "falso")
em.evaluar_entorno("MiniGrid-LavaGapS7-v0", gens, sem, plazo_logico=40, quiet=True, manual=manual, herencia=True)
g = 1
for e in LOG:
    if "FIN" in e:
        print(f"== g{g} fin={e['FIN']} transmite={e["lava_transmitida"]}"); g += 1
    else:
        print("  ", json.dumps(e, ensure_ascii=False))
