"""Perfil de la pradera (congelado antes de la primera ejecución de IdA).

Especificación congelada: ``docs/propuestas/pradera.md`` (19/12/2026).
Aclaración del autor (19/12/2026): sin manual; «el Perfil de Crafter» se refiere
solo a las necesidades y sus escalas (hambre, sed, energía y peligro), no al
conocimiento declarado.
"""

from ida.nucleo.mundo import Escala, Necesidad, Perfil

# Necesidades y escalas de Crafter (salud, comida, bebida y energía sobre 9;
# vista diurna de radio 4 → alcance_gradiente = 4 * 4 = 16.0). Sin manual, sin
# rasgos declarados y sin intenciones propias.
PERFIL_PRADERA = Perfil(
    tiempo_real=False,
    frecuencia_ms=1000.0,
    amplitud=120,
    memoria="completa",
    duerme=True,
    hogar=False,
    peso_experiencia=0.15,
    vitales_propios=True,
    necesidades=(
        Necesidad("hambre", ("comida",), 95.0, "nutritivo"),
        Necesidad("sed", ("agua",), 95.0, "nutritivo"),
        Necesidad("cansancio", ("energia",), 60.0),
        Necesidad("salud", ("vitalidad",), 100.0),
    ),
    intenciones=(),
    rasgos_declarados=(),
    escala=Escala(
        dano_previo=100.0 * 2.0 / 9.0,
        golpes_previo=10.0,
        margen_lugar=3,
        reserva=100.0 * 3.0 / 9.0,
        coste_sin_sitio=45.0,
        coste_recordado=15.0,
        coste_por_proximidad=10.0,
        coste_sin_productor=30.0,
        alcance_gradiente=16.0,
    ),
)
