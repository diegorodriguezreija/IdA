"""S3 · Verdad: comunicación, razonamiento y lenguaje formal interno. Trabaja con lo que le sobra a S2."""

from typing import List, Optional

from ida.nucleo.arquitectura import Modulo, Sistema
from ida.nucleo.estrategia import Catalogo, Definicion
from ida.nucleo.mundo import Perfil
from ida.s3.actuar.accion import Accion
from ida.s3.actuar.hipotesis import Hipotesis
from ida.s3.interpretar.agente import Agente
from ida.s3.interpretar.creencia import Creencia
from ida.s3.interpretar.logica import Logica
from ida.s3.interpretar.predicado import Predicado
from ida.s3.interpretar.prevision import Prevision
from ida.s3.interpretar.proposicion import Proposicion
from ida.s3.interpretar.requisito import Requisito
from ida.s3.interpretar.sentencia import Sentencia
from ida.s3.reaccionar.estrategia import Estrategia
from ida.s3.reaccionar.estrategias import (
    CogerLoUtil,
    ComerLoNutritivo,
    Estudio,
    EvitarLoPeligroso,
    PerseguirMetas,
)
from ida.s3.reaccionar.feedback import Feedback
from ida.s3.reaccionar.impulso import Impulso
from ida.s3.reaccionar.intencion import Intencion
from ida.s3.sentir.comunicacion import Comunicacion


def estrategias_s3() -> List[Definicion]:
    return [EvitarLoPeligroso(), ComerLoNutritivo(), CogerLoUtil(), Estudio(), PerseguirMetas()]


def _hipotesis() -> Hipotesis:
    """Con las tres valoraciones de D23. Se importan al llamarla: S1 y S2 importan S3."""
    from ida.s1.reaccionar.valor_presente import ValorPresente
    from ida.s2.reaccionar.valor_llevado import ValorLlevado
    from ida.s3.reaccionar.valor_plan import ValorPlan
    return Hipotesis((ValorPresente(), ValorLlevado(), ValorPlan()))


def crear_s3(perfil: Optional[Perfil] = None) -> Sistema:
    """El de siempre; con ``Perfil.probar_hipotesis`` (D25), además ``Hipotesis``, la última en proponer; con
    ``Perfil.proactiva_s3`` (D29), también ``Prevision``, que planea antes de que ella decida."""
    catalogo = Catalogo(estrategias_s3())
    hipotesis = [_hipotesis()] if perfil is not None and perfil.probar_hipotesis else []
    prevision = [Prevision()] if perfil is not None and perfil.proactiva_s3 else []
    return Sistema("S3", "Verdad", [
        Modulo("Sentir", [Comunicacion()]),
        Modulo("Interpretar", [Agente(), Predicado(), Proposicion(), Sentencia(), Logica(), Creencia(), Requisito(), *prevision]),
        Modulo("Reaccionar", [Intencion(), Impulso(), Feedback(), Estrategia(catalogo)]),
        Modulo("Actuar", [Accion(catalogo), *hipotesis]),
    ])


__all__ = ["crear_s3", "estrategias_s3"]
