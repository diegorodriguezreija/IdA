"""Perfil del prado solar (encargo 98): batería de 0 a 100 satisfecha por el sol, sin necesidad de dormir."""

from ida.nucleo.mundo import Escala, Necesidad, Perfil

PERFIL_PRADO_SOLAR = Perfil(
    tiempo_real=False,
    frecuencia_ms=50.0,
    amplitud=100,
    memoria="completa",
    duerme=False,
    hogar=False,
    peso_experiencia=0.15,
    vitales_propios=True,
    umbral_apertura_episodio=0.65,
    latidos_por_episodio=6,
    corto_plazo=8,
    necesidades=(
        Necesidad("bateria", ("bateria",), 95.0, "nutritivo"),
    ),
    escala=Escala(
        dano_previo=0.0,
        golpes_previo=10.0,
        margen_lugar=3,
        reserva=0.0,
        coste_sin_sitio=45.0,
        coste_recordado=15.0,
        coste_por_proximidad=10.0,
        coste_sin_productor=30.0,
        alcance_gradiente=16.0,
    ),
)
