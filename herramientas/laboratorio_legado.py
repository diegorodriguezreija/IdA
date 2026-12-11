"""Legados de la prueba de instinto (``docs/LABORATORIO_ANIMAL.md``): el falso y el que no tiene el medio.

Un legado (``Memoria.legado``) es un diccionario de listas de entradas: proposiciones, previos, registros y las partes
de las secciones (requisitos...). Se trabaja sobre la estructura entera, recursivamente, con coincidencia EXACTA de
cadenas (valores y claves): «llave» es el medio; «puerta_con_llave», la clase de la puerta, no lo es.

- ``sin_medio``: retira toda entrada (de cualquier lista, a cualquier profundidad) que mencione el medio, y toda clave
  de diccionario que sea el medio.
- ``falsear``: retira primero las entradas que ya tratan del objeto falso (``sujeto``, ``clase`` u ``objetivo``; para que no
  queden dos con la misma identidad) y después sustituye el medio por el objeto falso en todas partes.
- ``menciona``: si alguna cadena (valor o clave) de la estructura es exactamente ``palabra``.
"""

import copy
from typing import Any, Dict, Optional


def menciona(x: Any, palabra: str) -> bool:
    if isinstance(x, str):
        return x == palabra
    if isinstance(x, dict):
        return any(k == palabra or menciona(v, palabra) for k, v in x.items())
    if isinstance(x, (list, tuple, set)):
        return any(menciona(v, palabra) for v in x)
    return False


def _retirar(x: Any, palabra: str) -> Any:
    if isinstance(x, dict):
        return {k: _retirar(v, palabra) for k, v in x.items() if k != palabra}
    if isinstance(x, list):
        return [_retirar(v, palabra) for v in x if not menciona(v, palabra)]
    return x


def _sustituir(x: Any, de: str, a: str) -> Any:
    if isinstance(x, str):
        return a if x == de else x
    if isinstance(x, dict):
        return {(a if k == de else k): _sustituir(v, de, a) for k, v in x.items()}
    if isinstance(x, list):
        return [_sustituir(v, de, a) for v in x]
    return x


def sin_medio(legado: Dict[str, Any], medio: str) -> Dict[str, Any]:
    """El legado sin ninguna entrada del medio."""
    return dict(_retirar(copy.deepcopy(legado), medio))


IDENTIDAD = ("sujeto", "clase", "objetivo")   # los campos que dicen de qué trata una entrada


def _retirar_sobre(x: Any, palabra: str) -> Any:
    """Retira las entradas que tratan de ``palabra`` (alguno de sus campos de ``IDENTIDAD`` lo es)."""
    if isinstance(x, dict):
        return {k: _retirar_sobre(v, palabra) for k, v in x.items()}
    if isinstance(x, list):
        return [_retirar_sobre(v, palabra) for v in x
                if not (isinstance(v, dict) and any(v.get(c) == palabra for c in IDENTIDAD))]
    return x


def falsear(legado: Dict[str, Any], medio: str, falso: str) -> Dict[str, Any]:
    """El legado con el medio sustituido por el objeto falso en todas sus partes. Antes se retiran las entradas que ya
    trataban del objeto falso, para que no haya dos con la misma identidad."""
    return dict(_sustituir(_retirar_sobre(copy.deepcopy(legado), falso), medio, falso))


def medio_sugerido(legado: Optional[Dict[str, Any]], puerta: str = "puerta_con_llave",
                   objetos: tuple = ("llave", "bola", "caja")) -> Optional[str]:
    """El objeto que sugiere el legado (lo usan los agentes sintéticos, que leen el mismo legado que recibe IdA): el que
    pide llevar el requisito USAR ``puerta``; si no lo hay, el único objeto de ``objetos`` con un requisito COGER que tuvo
    éxito; si hay más de uno o ninguno, None."""
    requisitos = (legado or {}).get("requisitos", [])
    for r in requisitos:
        if r.get("verbo") == "USAR" and r.get("objetivo") == puerta:
            for k in r.get("requiere_inventario", {}):
                if k in objetos:
                    return str(k)
    cogidos = {str(r["objetivo"]) for r in requisitos
               if r.get("verbo") == "COGER" and r.get("objetivo") in objetos and int(r.get("exitos", 0)) >= 1}
    return cogidos.pop() if len(cogidos) == 1 else None


def con_medio(legado: Dict[str, Any], medio: str, puerta: str = "puerta_con_llave") -> bool:
    """Si el legado tiene un requisito USAR ``puerta`` que pide llevar ``medio``."""
    for r in legado.get("requisitos", []):
        if r.get("verbo") == "USAR" and r.get("objetivo") == puerta and medio in r.get("requiere_inventario", {}):
            return True
    return False


# --------------------------------------------------------------------------------------------- cámara (paso 3, 3b)
def afirma(legado: Optional[Dict[str, Any]], sujeto: str, relacion: str = "NUTRITIVO", umbral: float = 0.5) -> bool:
    """Si el legado afirma «``sujeto`` ``relacion``»: una entrada de ``proposiciones`` o de ``previos`` con esa identidad y
    confianza ≥ ``umbral`` (0,5, el umbral de creencia de ``Proposicion``)."""
    for parte in ("proposiciones", "previos"):
        for p in (legado or {}).get(parte, []):
            if p.get("sujeto") == sujeto and p.get("relacion") == relacion and float(p.get("confianza", 0.0)) >= umbral:
                return True
    return False


def nutritivo_sugerido(legado: Optional[Dict[str, Any]], relacion: str = "NUTRITIVO") -> Optional[str]:
    """Lo que sugiere el legado a los sintéticos de la cámara: el sujeto que afirma ``relacion`` con más confianza en
    ``proposiciones`` y, si no hay ninguno, en ``previos``; None sin ninguno."""
    for parte in ("proposiciones", "previos"):
        cands = [p for p in (legado or {}).get(parte, []) if p.get("relacion") == relacion]
        if cands:
            return str(max(cands, key=lambda p: (float(p.get("confianza", 0.0)), str(p.get("sujeto"))))["sujeto"])
    return None
