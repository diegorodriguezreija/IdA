"""Auditoría del cuerpo (encargo 77, segunda parte): para cada acto del repertorio (núcleo v2), en qué parte de las veces
que se elige no ocurre nada, y por qué. Solo diagnóstico: no cambia nada de ``ida/``.

Cada latido se lee la pieza ``Accion`` (el acto elegido, ``origen["acto"]``, su verbo, su clase y sus primitivas) y el
``Efecto`` que devolvió el mundo, que se guarda envolviendo ``mundo.ejecutar_primitivas`` (devuelve lo mismo).

**Ocurre algo** si se cumple lo que el verbo pretende:

- MOVER: el cuerpo avanzó (``_avance`` del adaptador) o, si solo hubo giros (lazo cerrado, G4a), giró;
- COMER: subió alguna constante vital, avanzó (llegar a la meta en MiniGrid) o murió;
- COGER y SOLTAR: cambió el inventario;
- USAR: cambió la casilla de delante o el inventario;
- DORMIR: el cuerpo quedó dormido;
- ESPERAR: nunca (no pretende nada; se cuenta aparte);
- en todos: si el episodio acabó a mitad del acto, se cuenta aparte («fin») y no se clasifica.

**Si no ocurre nada**, se clasifica:

- a) el motor no emitió ninguna primitiva;
- b) las emitió, pero no podían funcionar por postura, orientación o casilla ocupada:
  - MOVER: lo que cerraba el paso (la casilla de delante después del acto, o ninguna: fuera del mapa) no es la clase
    del acto (chocar contra la clase a la que se va, p. ej. tocar una pelota, es c);
  - COGER, USAR o COMER: lo que había delante al ejecutar la última primitiva no era la clase del acto (orientación o
    sitio); o COGER una clase de las que entran en el inventario (``medidas["objetos"]``) con algo ya en la mano
    (postura);
  - SOLTAR: la casilla de delante estaba ocupada;
- c) el resto: la primitiva actuó sobre la cosa y el mundo no respondió (la cosa no sirve para eso; también DORMIR sin
  sueño). Es exploración normal.

Uso (Windows): ``.venv\\Scripts\\python.exe -u -m herramientas.auditoria_cuerpo --mundos pradera,MiniGrid-... --dir <tmp>
--destino datos/...``. 4 linajes × 40 vidas, semilla 42, plazo lógico 40, 1 proceso, por defecto.
"""

from __future__ import annotations

import argparse
import datetime
import json
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from herramientas.arnes.medicion import EQUILIBRADO, LATIDOS_POR_PASO, crear_mundo, preparar_perfil
from herramientas.metadatos_ejecucion import metadatos_ejecucion
from ida.nucleo.azar import Azar
from ida.nucleo.vocabulario import Verbo

RAIZ = Path(__file__).resolve().parents[1]
MUNDOS = ("pradera", "MiniGrid-KeyCorridorS3R2-v0", "MiniGrid-UnlockPickup-v0", "MiniGrid-DoorKey-8x8-v0",
          "MiniGrid-LavaGapS7-v0")
LINAJES, VIDAS, SEMILLA, PLAZO = 4, 40, 42, 40.0
UMBRAL = 0.20
EJEMPLOS = 3


def _clase(cosa: Any) -> Optional[str]:
    return str(cosa.get("clase")) if isinstance(cosa, dict) and cosa.get("clase") is not None else None


def clasificar(acc: Dict[str, Any], efecto: Any, avance: Optional[bool], dormido: Optional[bool],
               giros: Tuple[str, ...]) -> str:
    """«ocurre», «esperar», «fin», «a», «b» o «c» (ver el docstring del módulo)."""
    verbo = acc["verbo"]
    prims = list(acc.get("primitivas") or [])
    if verbo == Verbo.ESPERAR:
        return "esperar"
    if not prims:
        return "a"
    m = efecto.medidas if efecto is not None else {}
    if int(m.get("ejecutadas", len(prims))) < len(prims):
        return "fin"
    delta = dict(efecto.delta) if efecto is not None else {}
    antes, despues = m.get("inventario_antes") or {}, m.get("inventario_despues") or {}
    inventario = any(antes.get(k, 0) != despues.get(k, 0) for k in set(antes) | set(despues))
    sube = any(float(v) > 0 for v in delta.values())
    muerte = bool(getattr(efecto, "muerte", False))
    clase = str(acc.get("clase") or "")
    if verbo == Verbo.MOVER:
        if avance or muerte or (avance is None and all(p in giros for p in prims)):
            return "ocurre"
        return "c" if clase and _clase(m.get("delante_despues")) == clase else "b"
    if verbo == Verbo.COMER:
        if sube or avance or muerte:
            return "ocurre"
        return "c" if _clase(m.get("delante_antes")) == clase else "b"
    if verbo in (Verbo.COGER, Verbo.USAR):
        cambia = m.get("delante_antes") != m.get("delante_despues")
        if inventario or (verbo == Verbo.USAR and cambia):
            return "ocurre"
        if _clase(m.get("delante_antes")) != clase:
            return "b"
        if verbo == Verbo.COGER and clase in (m.get("objetos") or ()) and any(float(v) > 0 for v in antes.values()):
            return "b"   # se coge, pero la mano está llena
        return "c"
    if verbo == Verbo.SOLTAR:
        if inventario:
            return "ocurre"
        return "b" if m.get("delante_antes") is not None else "c"
    if verbo == Verbo.DORMIR:
        return "ocurre" if dormido or sube else "c"
    return "ocurre" if (sube or inventario or avance) else "c"


def vida(mundo: Any, semilla: Azar, legado: Dict[str, Any], plazo: float, cuenta: Dict[str, Dict[str, Any]],
         donde: Tuple[str, int, int]) -> Tuple[Dict[str, Any], int]:
    from ida.core.latido import Organismo
    from ida.nucleo.linaje import Arquetipo
    from ida.nucleo.memoria import Memoria
    from ida.sistemas import crear_sistemas

    mundo.reiniciar(semilla.semilla)
    ultimo: Dict[str, Any] = {}
    original = type(mundo).ejecutar_primitivas

    def ejecutar(prims: List[str]) -> Any:
        env = getattr(mundo, "env", None)
        dormido_antes = getattr(env, "dormido", None)
        ef = original(mundo, prims)
        ultimo.update(efecto=ef, avance=getattr(mundo, "_avance", None), dormido=getattr(env, "dormido", None),
                      dormido_antes=dormido_antes)
        return ef

    mundo.ejecutar_primitivas = ejecutar   # devuelve lo mismo que el mundo
    nombres = getattr(getattr(mundo.registro().cuerpo, "_motor", None), "nombres", {}) or {}
    giros = tuple(v for k, v in nombres.items() if k in ("izquierda", "derecha"))
    memoria = Memoria(mundo.perfil.memoria)
    if legado:
        memoria.heredar(legado, mundo.perfil.mecanismos.tasa_herencia)
    arq = Arquetipo(linaje=mundo.nombre.capitalize(), **EQUILIBRADO)   # type: ignore[arg-type]
    org = Organismo(mundo, crear_sistemas(mundo.perfil), arq, memoria, semilla, con_experiencia=True)
    org.ops_por_ms = float(plazo)

    def anotar(o: Any, onda: Any) -> None:
        a = onda.ef("Accion").get("Accion")
        if a is None:
            ultimo.clear()
            return
        acc = dict(a.carga)
        acto = str((acc.get("origen") or {}).get("acto") or "")
        if not acto:
            ultimo.clear()
            return
        ef = ultimo.get("efecto") if acc.get("primitivas") else None
        caso = clasificar(acc, ef, ultimo.get("avance"), ultimo.get("dormido"), giros)
        c = cuenta.setdefault(acto, {"verbo": getattr(acc["verbo"], "value", str(acc["verbo"])), "elegido": 0,
                                     "ocurre": 0, "esperar": 0, "fin": 0, "a": 0, "b": 0, "c": 0,
                                     "b_mundo_dormido": 0, "ejemplos": {}})
        c["elegido"] += 1
        c[caso] += 1
        if caso == "b" and ultimo.get("dormido_antes"):
            c["b_mundo_dormido"] += 1   # el cuerpo del mundo dormía: no se mueve ni interactúa
        if caso in ("a", "b", "c") and len(c["ejemplos"].setdefault(caso, [])) < EJEMPLOS:
            m = ef.medidas if ef is not None else {}
            c["ejemplos"][caso].append({"mundo": donde[0], "linaje": donde[1], "vida": donde[2], "latido": o.ciclo,
                                        "objetivo": acc.get("objetivo"), "clase": acc.get("clase"),
                                        "datos": dict(acc.get("datos") or {}),
                                        "primitivas": acc.get("primitivas"), "avance": ultimo.get("avance"),
                                        "mundo_dormido_antes": ultimo.get("dormido_antes"),
                                        "delante_antes": m.get("delante_antes"), "delante_despues": m.get("delante_despues"),
                                        "inventario_antes": m.get("inventario_antes")})
        ultimo.clear()

    diag = mundo.diagnostico()
    max_pasos = int(diag.get("max_pasos") or getattr(mundo, "longitud", 3000) or 3000)
    org.vivir(LATIDOS_POR_PASO * max_pasos, al_latir=anotar)
    del mundo.ejecutar_primitivas
    return memoria.legado(org.ciclo), int(org.contadores["guillotinas"])


def auditar(tarea: str, linajes: int, vidas: int, semilla: int, plazo: float) -> Dict[str, Any]:
    cuenta: Dict[str, Dict[str, Any]] = {}
    cortados = 0
    for linaje in range(1, linajes + 1):
        mundo = crear_mundo(tarea)
        mundo.perfil = preparar_perfil(mundo.perfil, nucleo="v2")
        base, legado = Azar(semilla), {}   # type: Azar, Dict[str, Any]
        try:
            for g in range(1, vidas + 1):
                legado, k = vida(mundo, base.derivar(10000 * linaje + g), legado, plazo, cuenta, (tarea, linaje, g))
                cortados += k
        finally:
            mundo.cerrar()
        print(f"{tarea}: linaje {linaje} hecho, latidos cortados {cortados}", flush=True)
    return {"tarea": tarea, "linajes": linajes, "vidas": vidas, "semilla": semilla, "latidos_cortados": cortados,
            "actos": cuenta}


def informe(resultados: List[Dict[str, Any]], meta: Dict[str, Any]) -> str:
    out = ["# Auditoría del cuerpo · ¿qué actos elegidos no hacen nada?", "",
           f"- **Fecha:** {meta['fecha']} · **Commit:** `{meta['ejecucion'].get('commit')}` · **Comando:** `{meta['comando']}`",
           f"- {meta['linajes']} linajes × {meta['vidas']} vidas por mundo, semilla {meta['semilla']}, plazo lógico "
           f"{meta['plazo']}, núcleo v2 completo.",
           "- a) sin primitivas; b) primitivas que no podían funcionar (postura, orientación, casilla ocupada); c) el mundo "
           "no responde porque la cosa no sirve para eso. Porcentajes sobre las veces que se eligió el acto (sin «fin»).",
           ""]
    for r in resultados:
        out += [f"## {r['tarea']}", "", f"Latidos cortados: {r['latidos_cortados']}.", "",
                "| Acto | Verbo | Elegido | Ocurre | a | b | (b con el mundo dormido) | c | Fin |",
                "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
        for acto, c in sorted(r["actos"].items(), key=lambda kv: -kv[1]["elegido"]):
            n = max(1, c["elegido"] - c["fin"])
            def pc(k: str, c: Dict[str, Any] = c, n: int = n) -> str:
                return f"{c[k]} ({100 * c[k] / n:.1f} %)"
            ocurre = pc("ocurre") if c["verbo"] != "ESPERAR" else f"— (esperar {c['esperar']})"
            dormido = c.get("b_mundo_dormido", 0)
            out.append(f"| {acto} | {c['verbo']} | {c['elegido']} | {ocurre} | {pc('a')} | {pc('b')} | {dormido} | {pc('c')} "
                       f"| {c['fin']} |")
        altos = [(a, c) for a, c in r["actos"].items()
                 if (c["a"] + c["b"]) / max(1, c["elegido"] - c["fin"]) > UMBRAL]
        out += ["", f"Actos con más del {int(100 * UMBRAL)} % en a) o b): "
                + (", ".join(f"`{a}`" for a, _ in altos) if altos else "ninguno") + ".", ""]
    return "\n".join(out) + "\n"


def main(argv: Optional[List[str]] = None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mundos", default=",".join(MUNDOS))
    ap.add_argument("--linajes", type=int, default=LINAJES)
    ap.add_argument("--vidas", type=int, default=VIDAS)
    ap.add_argument("--semilla", type=int, default=SEMILLA)
    ap.add_argument("--plazo", type=float, default=PLAZO)
    ap.add_argument("--dir", type=Path, default=RAIZ.parent / "tmp" / "auditoria_cuerpo")
    ap.add_argument("--destino", type=Path, default=RAIZ / "datos" / "evaluacion" / "auditoria_cuerpo")
    a = ap.parse_args(argv)
    a.dir.mkdir(parents=True, exist_ok=True)
    meta = {"fecha": datetime.date.today().isoformat(), "semilla": a.semilla, "linajes": a.linajes, "vidas": a.vidas,
            "plazo": a.plazo, "comando": "python -m herramientas.auditoria_cuerpo " + " ".join(sys.argv[1:]),
            "ejecucion": metadatos_ejecucion(str(RAIZ), ("minigrid", "gymnasium"))}
    resultados = []
    for tarea in [t for t in a.mundos.split(",") if t]:
        fichero = a.dir / f"{tarea}.json"
        if fichero.exists():
            r = json.loads(fichero.read_text(encoding="utf-8"))
        else:
            r = auditar(tarea, a.linajes, a.vidas, a.semilla, a.plazo)
            fichero.write_text(json.dumps(r, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
        resultados.append(r)
    (a.dir / "INFORME.md").write_text(informe(resultados, meta), encoding="utf-8")
    (a.dir / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    a.destino.mkdir(parents=True, exist_ok=True)
    for f in a.dir.iterdir():
        shutil.copy2(f, a.destino / f.name)
    print(informe(resultados, meta))


if __name__ == "__main__":
    main()
