"""Perfil de MiniHack (congelado antes de la primera ejecución de IdA; encargo 63, parte B).

Prueba de generalidad del cierre de la fase 2 (``docs/HOJA_MEDIO_PLAZO.md``, 5.0, punto 5): solo se escriben el adaptador
y el Perfil, y el Perfil no se toca después de la primera ejecución.

- **Necesidades desde blstats** (encargo): el hambre, del estado de hambre de NetHack (``NLE_BL_HUNGER``), y la salud, de
  los puntos de golpe (``NLE_BL_HP`` / ``NLE_BL_HPMAX``). Las dos con las escalas de Crafter (hambre con confort 95 y rasgo
  ``nutritivo``; salud con confort 100). No hay sed, cansancio ni cobijo: NetHack no los marca en blstats para estas
  tareas (``NLE_BL_ENE`` es la energía mágica, no el cansancio), así que no se declaran.
- **Escala de Crafter** (D15) en lo que aplica: la vitalidad va de 0 a 100, como en Crafter, así que el daño previo de un
  golpe desconocido (2 de 9), la reserva de una lucha (3 de 9) y los costes en pasos se copian tal cual. El alcance del
  gradiente hacia lo nutritivo (16) es el de Crafter con radio 4; no se calibra.
- **Intención «progresar»**, la de Crafter: el manual declara la meta (llegar a la escalera de bajada) sin necesidad que
  la sacie (ninguna de blstats lo hace), y es la intención la que la persigue (``PerseguirMetas``). Sin manual no hay
  metas y la intención no tiene nada que perseguir.
- Sin sueño ni hogar (no hay descanso ni refugio en estas tareas) y sin rasgos declarados: el mundo no valora nada.
"""

from ida.nucleo.mundo import Escala, Necesidad, Perfil

PERFIL_MINIHACK = Perfil(
    tiempo_real=False,
    frecuencia_ms=1000.0,
    amplitud=120,
    memoria="completa",
    duerme=False,
    hogar=False,
    peso_experiencia=0.15,
    vitales_propios=True,
    necesidades=(
        Necesidad("hambre", ("comida",), 95.0, "nutritivo"),
        Necesidad("salud", ("vitalidad",), 100.0),
    ),
    intenciones=("progresar",),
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
