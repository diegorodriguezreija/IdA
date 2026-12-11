"""Paso 3, etapa 1e: traza de s3.estrategias_completadas en 31h (Crafter con herencia, semilla 31, 3000 pasos, los
parámetros de herramientas/equivalencia.py), con la parte A de L2c (Requisitos.LO_HEREDADO_SE_PRUEBA) encendida o no.

    python traza_31h.py RAIZ_DEL_ARBOL {apagado|parte_a} SALIDA_DIR

Solo lee: envuelve Constantes._s3 para anotar cada estrategia de S3 que se cierra (episodio, latido, id, estado, motivo,
objetivo) y, en cada latido en que cambia, Memoria.saber_conocido y los requisitos por vivir. No modifica ida/."""
import json, os, sys
raiz, modo, salida = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, raiz)
sys.path.insert(0, os.path.join(raiz, "herramientas"))
os.makedirs(salida, exist_ok=True)
from ida.s3.interpretar.requisito import Requisitos
from ida.telemetria import constantes as C
if modo == "parte_a":
    Requisitos.LO_HEREDADO_SE_PRUEBA = True
cierres, ep = [], {"n": 0}
orig_s3, orig_init = C.Constantes._s3, C.Constantes.__init__
def init(self, org, *a, **k):
    ep["n"] += 1
    orig_init(self, org, *a, **k)
saber_serie = []
def s3(self, org, onda):
    it = None
    for tipo in ("Intencion",):
        for q in list(onda.ev(tipo).values()) + list(onda.ef(tipo).values()):
            if q.carga.get("objetivo") == 0.0 and q.id.endswith("saber"):
                it = q.carga.get("intensidad")
    req = org.memoria.seccion("requisitos") if org.memoria.tiene_seccion("requisitos") else None
    estudiar = [q.carga.get("estado") for q in onda.ef("Estrategia").values() if q.sistema == "S3" and "estudiar" in q.id]
    saber_serie.append({"episodio": ep["n"], "latido": org.ciclo, "saber": it, "estudiar": estudiar,
                        "por_vivir": len([1 for r in req.requisitos.values() if getattr(r, "por_vivir", False)]) if req else None,
                        "heredados": len([1 for r in req.requisitos.values() if r.heredado]) if req else None})
    vistas = set()
    for p in onda.ef("Estrategia").values():
        estado = p.carga.get("estado")
        if p.sistema != "S3" or estado == C.ACTIVA or p.id in vistas:
            continue
        vistas.add(p.id)
        req = org.memoria.seccion("requisitos") if org.memoria.tiene_seccion("requisitos") else None
        cierres.append({"episodio": ep["n"], "latido": org.ciclo, "id": p.id, "estado": estado,
                        "carga": {k: str(v) for k, v in p.carga.items() if k in ("estado", "objetivo", "impulso", "motivo", "inicio", "paso", "progreso")},
                        "saber_conocido": org.memoria.saber_conocido(),
                        "por_vivir": sorted(f"{v.name} {o}" for (v, o), r in req.requisitos.items() if getattr(r, "por_vivir", False)) if req else None})
    return orig_s3(self, org, onda)
C.Constantes.__init__, C.Constantes._s3 = init, s3
import evaluar_crafter
evaluar_crafter.main(["--pasos", "3000", "--semilla", "31", "--vista", "oficial", "--manual", "estricto", "--plazo-logico", "40",
                      "--contar", "latidos", "--quiet", "--salida", os.path.join(salida, f"31h_{modo}.json"),
                      "--legado-salida", os.path.join(salida, f"legado_31h_{modo}.json")])
with open(os.path.join(salida, f"cierres_s3_{modo}.json"), "w", encoding="utf-8") as f:
    json.dump(cierres, f, ensure_ascii=False, indent=1)
with open(os.path.join(salida, f"saber_{modo}.json"), "w", encoding="utf-8") as f:
    json.dump(saber_serie, f, ensure_ascii=False)
print(modo, "cierres S3:", len(cierres))
