"""Envoltorio de ejecución para los pilotos del panel de rendimiento (fase 2, F2-12, KeyCorridor).

Dos modos sin tocar el código de ``ida/``:
- ``main``: ejecuta ``herramientas/evaluar_minigrid.py`` con las dos memorias de la fase 2 activas y contadores
  combinados de solo lectura de los pasos 2 y 3 (sin cambiar ningún valor devuelto).
- ``apagado``: fija en memoria ``MemoriaTrabajo.ACTIVA = False`` y ``MemoriaEpisodica.ACTIVA = False`` y ejecuta
  ``herramientas/evaluar_minigrid.py`` (ablación sin commit).

Uso:
    python datos/evaluacion/fase2_panel/ejecutar_piloto.py --modo main --contadores <cont.json> -- <args evaluar_minigrid>
    python datos/evaluacion/fase2_panel/ejecutar_piloto.py --modo apagado -- <args evaluar_minigrid>
"""
import argparse
import atexit
import collections
import json
import os
import runpy
import sys
from typing import Any, Dict, Set

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)


def instalar_contadores(ruta_salida: str) -> None:
    """Instala los contadores de solo lectura de los pasos 2 y 3 sobre el proceso actual."""
    import ida.s1.comun as comun
    from ida.core.memoria.memoria_episodica import MemoriaEpisodica
    from ida.core.memoria.memoria_trabajo import MemoriaTrabajo
    from ida.nucleo.memoria.activo import Activo
    from ida.nucleo.memoria.episodios import VALIOSO, Episodios
    from ida.s1.reaccionar.estrategias import alimentarse as mod_alimentarse
    from ida.s1.reaccionar.estrategias.alimentarse import Alimentarse
    from ida.s1.sentir.valoracion import DESEABLE, Valoracion
    from ida.s2.reaccionar.estrategias.recordar_comida import RecordarComida
    from ida.sistemas.piezas import mejor

    CLAVES_P2 = ("p2_comparacion", "p2_orden_lugares", "p2_destino_cambiado", "p2_orden_cosa",
                 "p2_lector_gradiente", "p2_lector_necesidad", "p2_rc_ordena", "p2_reaferente")
    CLAVES_P3 = ("p3_lugares", "p3_destino", "p3_cosa", "p3_recordadas", "p3_compite_nulo", "p3_umbral")
    CLAVES_EFECTO = ("p2_comparacion", "p2_orden_lugares", "p2_destino_cambiado", "p2_orden_cosa",
                     "p2_lector_gradiente", "p2_lector_necesidad", "p2_rc_ordena",
                     "p3_lugares", "p3_destino", "p3_cosa", "p3_recordadas")

    latidos: Dict[str, Set[Any]] = {k: set() for k in CLAVES_P2 + CLAVES_P3}
    cuentas: collections.Counter = collections.Counter()
    maximo_ep = [0]
    apagado_p3 = [False]
    ultimo_rec: Dict[str, Any] = {"recordadas": []}

    def clave(ctx: Any) -> Any:
        return (id(ctx.memoria), ctx.latido)

    _epis = Valoracion._episodicas.__func__  # type: ignore[attr-defined]

    def episodicas(cls: Any, ctx: Any) -> Any:
        return {} if apagado_p3[0] else _epis(cls, ctx)

    Valoracion._episodicas = classmethod(episodicas)  # type: ignore[method-assign,assignment]

    def sin_p3(f: Any, *a: Any) -> Any:
        apagado_p3[0] = True
        try:
            return f(*a)
        finally:
            apagado_p3[0] = False

    # --- Ganchos compartidos (paso 2 y paso 3) ---
    _orden_lugares = Valoracion.orden_lugares.__func__  # type: ignore[attr-defined]

    def orden_lugares(cls: Any, ctx: Any, lugares: Any) -> Any:
        r = _orden_lugares(cls, ctx, lugares)
        if not apagado_p3[0] and r != sin_p3(_orden_lugares, cls, ctx, lugares):
            latidos["p3_lugares"].add(clave(ctx))
        return r

    _orden_cosa = Valoracion.orden_cosa.__func__  # type: ignore[attr-defined]

    def orden_cosa(cls: Any, ctx: Any, o: Any) -> float:
        r = _orden_cosa(cls, ctx, o)
        if not apagado_p3[0]:
            if r != o.rasgo("nutritivo"):
                latidos["p2_orden_cosa"].add(clave(ctx))
            if r != sin_p3(_orden_cosa, cls, ctx, o):
                latidos["p3_cosa"].add(clave(ctx))
        return r

    _recordadas = Valoracion.recordadas.__func__  # type: ignore[attr-defined]

    def recordadas(cls: Any, ctx: Any, vistas: Any) -> Any:
        r = _recordadas(cls, ctx, vistas)
        if not apagado_p3[0]:
            ultimo_rec["recordadas"] = r
            if r != sin_p3(_recordadas, cls, ctx, vistas):
                latidos["p3_recordadas"].add(clave(ctx))
        return r

    _destino = comun._destino_comida

    def destino_comida(ctx: Any) -> Any:
        r = _destino(ctx)
        if not apagado_p3[0]:
            candidatos = comun._lugares_permitidos(ctx)
            m = mejor(candidatos, lambda lugar: lugar.rasgo("nutritivo") - 1.5 * lugar.rasgo("peligro"))
            m = m if m is not None and m.rasgo("nutritivo") > 0.0 and m.rasgo("peligro") < 0.8 else None
            if (r.id if r is not None else None) != (m.id if m is not None else None):
                latidos["p2_destino_cambiado"].add(clave(ctx))
            s = sin_p3(_destino, ctx)
            if (r.id if r is not None else None) != (s.id if s is not None else None):
                latidos["p3_destino"].add(clave(ctx))
        return r

    # --- Ganchos exclusivos del paso 2 ---
    _vale = Alimentarse._vale_mas_lejos

    def vale_mas_lejos(self: Any, ctx: Any, cerca: Any) -> bool:
        r = _vale(self, ctx, cerca)
        if not apagado_p3[0] and r:
            latidos["p2_comparacion"].add(clave(ctx))
        return r

    _fuentes = Valoracion._fuentes.__func__  # type: ignore[attr-defined]

    def fuentes(cls: Any, ctx: Any) -> Any:
        r = _fuentes(cls, ctx)
        if not apagado_p3[0] and r is not None:
            latidos["p2_orden_lugares"].add(clave(ctx))
        return r

    _sin_amb = Valoracion._nutritivo_sin_ambiguedad

    def sin_ambiguedad(ctx: Any) -> bool:
        r = _sin_amb(ctx)
        if not apagado_p3[0]:
            if r and any(v > DESEABLE for _, _, _, v, _ in ultimo_rec["recordadas"]):
                latidos["p2_lector_gradiente"].add(clave(ctx))
            ultimo_rec["recordadas"] = []
        return r

    _rec = Alimentarse._recordada

    def recordada(ctx: Any, impulso: str) -> Any:
        r = _rec(ctx, impulso)
        if not apagado_p3[0] and r is not None:
            latidos["p2_lector_necesidad"].add(clave(ctx))
        return r

    _actuar = Alimentarse._actuar_por_necesidad

    def actuar_por_necesidad(self: Any, ctx: Any, estrategia: Any) -> Any:
        r = _actuar(self, ctx, estrategia)
        if not apagado_p3[0] and r is not None and str(getattr(r, "motivo", "")).endswith("(recordada)"):
            cuentas["propuestas_recordada"] += 1
        return r

    _ordenar = RecordarComida._ordenar

    def ordenar(ctx: Any, puerta: Any, clase: str, destino: str, impulso: str) -> Any:
        r = _ordenar(ctx, puerta, clase, destino, impulso)
        if not apagado_p3[0] and r is not puerta:
            latidos["p2_rc_ordena"].add(clave(ctx))
        return r

    _reaf = MemoriaTrabajo._reaferente

    def reaferente(ctx: Any, almacen: Any, percibidas: Any) -> None:
        antes = len(almacen)
        _reaf(ctx, almacen, percibidas)
        if not apagado_p3[0] and len(almacen) < antes:
            latidos["p2_reaferente"].add(clave(ctx))
            cuentas["entradas_borradas_reaferente"] += antes - len(almacen)

    _reg_mt = Activo.registrar

    def registrar_mt(self: Any, *a: Any, **kw: Any) -> Any:
        cuentas["registros_mt"] += 1
        return _reg_mt(self, *a, **kw)

    # --- Ganchos exclusivos del paso 3 ---
    _act_ep = Episodios.activaciones

    def activaciones_ep(self: Any, relacion: Any, vistas: Any, ahora: Any, deseada: Any) -> Any:
        r = _act_ep(self, relacion, vistas, ahora, deseada)
        if not apagado_p3[0]:
            for e in self.ultimo.values():
                if e.resultado != VALIOSO and vistas.get(e.id) == e.clase and any(c == e.clase for c, _, _ in r.values()):
                    latidos["p3_compite_nulo"].add((id(self), ahora))
        return r

    _apr_ep = MemoriaEpisodica.aprender

    def aprender_ep(self: Any, ctx: Any) -> None:
        s = ctx.memoria.seccion("episodios")
        antes = s.sucesos[-1] if s.sucesos else None
        _apr_ep(self, ctx)
        if s.sucesos and s.sucesos[-1] is not antes:
            cuentas["suceso_" + s.sucesos[-1].resultado] += 1
        maximo_ep[0] = max(maximo_ep[0], len(s.sucesos))
        cuentas["latidos"] += 1

    _sale_ep = Episodios._sale

    def sale_ep(self: Any) -> None:
        cuentas["caducados_o_desplazados"] += 1
        _sale_ep(self)

    _reac = Valoracion.reactiva

    def reactiva(self: Any, ctx: Any) -> None:
        _reac(self, ctx)
        if "nutritivo" not in ctx.perfil.rasgos_declarados:
            for p in ctx.onda.ev("Exterocepcion").values():
                if p.rasgo("lugar") < 0.5 and p.rasgo("nutritivo") not in (0.0, self.VALOR_NUTRITIVO):
                    latidos["p3_umbral"].add(clave(ctx))

    Valoracion.orden_lugares = classmethod(orden_lugares)  # type: ignore[method-assign,assignment]
    Valoracion.orden_cosa = classmethod(orden_cosa)  # type: ignore[method-assign,assignment]
    Valoracion.recordadas = classmethod(recordadas)  # type: ignore[method-assign,assignment]
    comun._destino_comida = destino_comida
    mod_alimentarse._destino_comida = destino_comida  # type: ignore[attr-defined]
    Alimentarse._vale_mas_lejos = vale_mas_lejos  # type: ignore[method-assign]
    Valoracion._fuentes = classmethod(fuentes)  # type: ignore[method-assign,assignment]
    Valoracion._nutritivo_sin_ambiguedad = staticmethod(sin_ambiguedad)  # type: ignore[method-assign,assignment]
    Alimentarse._recordada = staticmethod(recordada)  # type: ignore[method-assign,assignment]
    Alimentarse._actuar_por_necesidad = actuar_por_necesidad  # type: ignore[method-assign]
    RecordarComida._ordenar = staticmethod(ordenar)  # type: ignore[method-assign,assignment]
    MemoriaTrabajo._reaferente = staticmethod(reaferente)  # type: ignore[method-assign,assignment]
    Activo.registrar = registrar_mt  # type: ignore[method-assign]
    Episodios.activaciones = activaciones_ep  # type: ignore[method-assign]
    MemoriaEpisodica.aprender = aprender_ep  # type: ignore[method-assign]
    Episodios._sale = sale_ep  # type: ignore[method-assign]
    Valoracion.reactiva = reactiva  # type: ignore[method-assign]

    @atexit.register
    def volcar() -> None:
        union_efecto: Set[Any] = set()
        for k in CLAVES_EFECTO:
            union_efecto |= latidos[k]
        res: Dict[str, Any] = {k: len(latidos[k]) for k in CLAVES_P2 + CLAVES_P3}
        res["latidos_efecto"] = len(union_efecto)
        res.update(cuentas)
        res["maximo_guardados"] = maximo_ep[0]
        res["pct_latidos_efecto"] = round(100.0 * len(union_efecto) / max(1, cuentas["latidos"]), 6)
        os.makedirs(os.path.dirname(os.path.abspath(ruta_salida)), exist_ok=True)
        with open(ruta_salida, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=1)


def main() -> None:
    parser = argparse.ArgumentParser(description="Lanzador del piloto KeyCorridor (fase 2, panel de rendimiento)")
    parser.add_argument("--modo", choices=("main", "apagado"), required=True)
    parser.add_argument("--contadores", default=None, help="JSON de salida de contadores (solo en modo main)")
    parser.add_argument("args_herramienta", nargs=argparse.REMAINDER)
    args = parser.parse_args()

    resto = list(args.args_herramienta)
    if resto and resto[0] == "--":
        resto = resto[1:]
    if not resto:
        parser.error("faltan los argumentos de evaluar_minigrid.py tras --")

    if args.modo == "apagado":
        from ida.core.memoria.memoria_episodica import MemoriaEpisodica
        from ida.core.memoria.memoria_trabajo import MemoriaTrabajo
        MemoriaTrabajo.ACTIVA = False
        MemoriaEpisodica.ACTIVA = False
    elif args.contadores:
        instalar_contadores(args.contadores)

    herramienta = os.path.join(RAIZ, "herramientas", "evaluar_minigrid.py")
    sys.argv = [herramienta] + resto
    sys.path.insert(0, os.path.dirname(herramienta))
    runpy.run_path(herramienta, run_name="__main__")


if __name__ == "__main__":
    main()
