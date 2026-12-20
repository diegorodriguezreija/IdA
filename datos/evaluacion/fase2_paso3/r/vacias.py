"""Diagnóstico (no es una medida de la prueba): IdA de ``main`` en el aparato con otro número de sucesos vacíos, para ver
la edad de las recogidas. No cambia la especificación. Uso: python vacias.py <valiosos> <vacíos> <semilla> <vidas> <salida>"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "herramientas"))
import laboratorio_rd as lrd  # noqa: E402
from datos_json import escribir_episodios  # noqa: E402

e = lrd.leer_espec("minigrid", lrd.PRUEBA_SUCESOS)
e["mundo"]["config"]["sucesos"] = [int(sys.argv[1]), int(sys.argv[2])]
escribir_episodios(sys.argv[5], {"sucesos": e["mundo"]["config"]["sucesos"], "semilla": int(sys.argv[3]),
                                 "vidas_filas": lrd.ejecutar(e, "minigrid", "ida", int(sys.argv[3]), int(sys.argv[4]), 40.0, quiet=True)})
