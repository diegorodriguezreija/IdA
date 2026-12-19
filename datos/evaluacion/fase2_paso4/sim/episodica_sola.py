"""La capacidad limitada con la memoria episódica sola (sin memoria de trabajo), en el aparato del paso 2: comprueba qué
pone la bajada con la carga (F2-13). Uso: python episodica_sola.py [réplicas] [vidas]"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "fase2_paso3", "sim"))
import sim_ep as S  # noqa: E402

S.AGENTES["episodica_sola"] = lambda r: S.Organismo(r, None, S.Episodios("cuota_c", caduca=True, nulos=True))
S.lote("hito", int(sys.argv[1]) if len(sys.argv) > 1 else 10, int(sys.argv[2]) if len(sys.argv) > 2 else 120,
       ["episodica_sola", "p3_todo", "main"])
