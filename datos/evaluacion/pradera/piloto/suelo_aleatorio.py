"""Suelo del agente aleatorio en la pradera (semillas 31-33, 30 vidas/semilla)."""

import random
import statistics
from collections import Counter

from ida.mundos.pradera import MundoPradera
from ida.mundos.pradera.entorno import ACCIONES


def resumir(etiqueta: str, filas: list) -> None:
    causas = Counter(f["causa"] for f in filas)
    vueltas_validas = [f["vuelta"] for f in filas if f["vuelta"] is not None]
    tiempos = [t for f in filas for t in f["tiempos"]]
    v_n = sum(f["vueltas_n"] for f in filas)
    d_n = sum(f["desc_n"] for f in filas)
    vi_n = sum(f["vista_n"] for f in filas)
    tot_ll = v_n + d_n + vi_n
    print(f"=== {etiqueta} (n={len(filas)} vidas) ===")
    print(
        f"  vida:     media={statistics.mean(f['vida'] for f in filas):.2f}, "
        f"mediana={statistics.median(f['vida'] for f in filas):.1f}, "
        f"sd={statistics.stdev(f['vida'] for f in filas):.2f}"
    )
    print(
        f"  efi:      media={statistics.mean(f['efi'] for f in filas):.4f}, "
        f"mediana={statistics.median(f['efi'] for f in filas):.4f}, "
        f"sd={statistics.stdev(f['efi'] for f in filas):.4f}"
    )
    print(
        f"  gasto:    media={statistics.mean(f['gasto'] for f in filas):.4f}, "
        f"mediana={statistics.median(f['gasto'] for f in filas):.4f}"
    )
    print(
        f"  llegadas: total={tot_ll} (vueltas={v_n}, desc={d_n}, a_la_vista={vi_n}); "
        f"prop_global={v_n / tot_ll if tot_ll else 0.0:.4f}; "
        f"prop_por_vida(n={len(vueltas_validas)}): media={statistics.mean(vueltas_validas) if vueltas_validas else 0.0:.4f}, "
        f"mediana={statistics.median(vueltas_validas) if vueltas_validas else 0.0:.4f}"
    )
    print(
        f"  vano:     media={statistics.mean(f['vano'] for f in filas):.4f}, "
        f"mediana={statistics.median(f['vano'] for f in filas):.4f}"
    )
    print(
        f"  tiempos:  n={len(tiempos)}, "
        f"media={statistics.mean(tiempos) if tiempos else 0.0:.1f}, "
        f"mediana={statistics.median(tiempos) if tiempos else 0.0:.1f}"
    )
    print(
        f"  alim_desp: media={statistics.mean(f['alim_media'] for f in filas):.2f}, "
        f"mediana={statistics.median(f['alim_media'] for f in filas):.2f}"
    )
    print(f"  causas:   {dict(causas)}")


def main() -> None:
    todos = []
    for s in (31, 32, 33):
        filas = []
        for v in range(30):
            sem_vida = s * 1000 + v
            m = MundoPradera(lobos=3, reposicion=60, longitud=3000, hogar=False)
            m.reiniciar(sem_vida)
            r = random.Random(sem_vida + 55555)
            while not m.terminado():
                m.ejecutar_primitivas([r.choice(ACCIONES)])
            d = m.diagnostico()
            pd = max(1, d["pasos_despierta"])
            n_ll = len(d["llegadas_arbusto_con_bayas"])
            filas.append(
                {
                    "vida": d["pasos"],
                    "efi": d["bayas_comidas"] * 100.0 / pd,
                    "gasto": d["gasto_alimentacion"] * 100.0 / pd,
                    "vuelta": (d["vueltas_a_lo_recordado"] / n_ll) if n_ll > 0 else None,
                    "vueltas_n": d["vueltas_a_lo_recordado"],
                    "desc_n": d["descubrimientos"],
                    "vista_n": d["llegadas_a_la_vista"],
                    "vano": d["interacciones_arbusto_vacio"] * 100.0 / pd,
                    "tiempos": d["tiempos_siguiente_comida"],
                    "alim_media": d["suma_alimentacion_despierta"] / pd,
                    "causa": d["causa_muerte"] or "viva",
                }
            )
        todos.extend(filas)
        resumir(f"Semilla {s}", filas)
    resumir("GLOBAL (31-33)", todos)


if __name__ == "__main__":
    main()
