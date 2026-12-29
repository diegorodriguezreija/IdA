"""Estrategias de S2."""

from ida.s2.reaccionar.estrategias.buscar import BuscarFrontera, BuscarPista, BuscarRecto
from ida.s2.reaccionar.estrategias.explorar import Explorar
from ida.s2.reaccionar.estrategias.recordar_comida import RecordarComida
from ida.s2.reaccionar.estrategias.refugiarse import Refugiarse

__all__ = ["BuscarFrontera", "BuscarPista", "BuscarRecto", "Explorar", "RecordarComida", "Refugiarse"]
