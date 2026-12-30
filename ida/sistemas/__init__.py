"""El circuito común de los sistemas (D2): los Componentes que comparten S1, S2 y S3 (``Accion``, ``Anticipacion``,
``Peticion`` y ``Estrategia``) y las lecturas comunes de la Onda (``piezas``, ``motivacion``). Va entre el Core y los
sistemas: importa ``ida.nucleo`` y nada de ``ida.s1``-``ida.s3``, salvo ``crear_sistemas``, que los importa al llamarla."""

from typing import List, Optional

from ida.nucleo.arquitectura import Modulo, Sistema
from ida.nucleo.mundo import Perfil


def crear_sistemas(perfil: Optional[Perfil] = None) -> List[Sistema]:
    """S1, S2 y S3 en su orden fijo: S1 siempre primero; S2 y S3 con lo que sobra. Con ``perfil.nucleo == "v2"`` (D23),
    los del núcleo v2 (``crear_sistemas_v2``); sin perfil o con el núcleo actual, los de siempre
    (con ``perfil.formas_de_buscar``, D24, S2 monta además las tres formas de buscar;
    con ``perfil.probar_hipotesis``, D25, S3 monta ``Hipotesis``)."""
    if perfil is not None and perfil.nucleo == "v2":
        return crear_sistemas_v2()
    from ida.s1 import crear_s1
    from ida.s2 import crear_s2
    from ida.s3 import crear_s3
    return [crear_s1(), crear_s2(perfil), crear_s3(perfil)]


def crear_sistemas_v2() -> List[Sistema]:
    """D23: el núcleo v2. Cada sistema solo valora los actos del repertorio del cuerpo (una pieza cada uno): S1 por lo que
    hay ahora, S2 por lo que se lleva más la novedad y menos el cansancio, S3 nada todavía. Sin estrategias, impulsos ni
    reflejo."""
    from ida.s1.reaccionar.valor_presente import ValorPresente
    from ida.s2.reaccionar.valor_llevado import ValorLlevado
    from ida.s3.reaccionar.valor_plan import ValorPlan
    return [Sistema("S1", "Supervivencia", [Modulo("Reaccionar", [ValorPresente()])], nucleo="v2"),
            Sistema("S2", "Valor", [Modulo("Reaccionar", [ValorLlevado()])], nucleo="v2"),
            Sistema("S3", "Verdad", [Modulo("Reaccionar", [ValorPlan()])], nucleo="v2")]
