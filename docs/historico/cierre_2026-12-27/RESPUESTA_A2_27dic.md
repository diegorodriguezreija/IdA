1. Encargo 86 (7f74d9e7): SÍ

He leído el diff de los cuatro arreglos frente a 5b5897d6. Los cuatro son errores reales y los arreglos son correctos.

Arreglo 1, despertar a ciegas: correcto. Solo actúa con la v2 y donde el mundo no informa del sueño. Si _dormir despierta a la mente, ese mismo latido pasa por la cognición.
El test del 82 se cambió con razón. Con el arreglo, al despertar los sistemas valoran, y como dormir valía 2,0, el agente volvía a dormirse. El test solo pasaba gracias al sorteo sin valores. Ahora el montaje da 3,0 a otro acto, y las aserciones no cambian. Es legítimo.
Sigue pendiente, como ya estaba: _dormir despierta leyendo el rasgo peligro del adaptador.
Arreglo 2, daño dormida: correcto, y el riesgo de culpar a algo inocente es menor de lo que parece.
Dormida, el acto previo no tiene acto propio, así que hacia queda vacío. El daño se reparte solo entre bajo y cerca de antes de dormirse, y el hambre o la sed agotadas siguen excluidas (_agotada).
Una cosa inerte junto a la que se durmió no recibe la culpa por hacia, solo por bajo, y eso es correcto: si duerme encima de algo que daña, el daño es suyo.
Un lobo que se acerca mientras duerme sigue sin aprenderse, como dice el aviso. Es aceptable: no hay percepción dormida que lo identifique.
El único residuo: en el primer latido despierto, el reparto usa todavía el cerca de antes de dormirse. Es un latido; puede esperar.
Arreglo 3, llevo: solo de los objetos medidos: correcto. El primer latido de cada vida cuenta todo el inventario, constantes del cuerpo incluidas, y en el segundo desaparecen. Las consecuencias son mínimas: el primer acto cuenta como «con efecto» porque la firma cambia, y los pares de ese latido llevan rasgos falsos. Si un día molesta, el mundo puede declarar sus objetos en el Perfil. Puede esperar.
Arreglo 4, juzgar W antes de cerrar el sueño: correcto en los tres sitios (el camino normal, volver a dormirse y aprender_ultimo). fuera se calcula una vez arriba, con los pesos de cuando se eligió.

Estoy de acuerdo con A1: se adopta porque son errores, no por la cifra. En minimo, −1,4 [−8,2; 5,4] es neutro, y que no se reproduzca el +12,4 de la semilla 7049 confirma que aquel prototipo era ruido.

2. Encargo 85 (acf0245f): SÍ, con dos comprobaciones

Los cambios que pedí están todos:

mover_golpea como dato físico de la Escala, que lee ValorPresente;
recetas en cualquier locomoción, definidas por las primitivas que el cuerpo no conoce;
el tope de jugadas real en el ajedrez;
y la señal del material, declarada.

La decisión sobre done de MiniGrid es correcta, pero está hecha de forma algo forzada. done no hace nada en estas tareas, así que es una espera, no una receta. Mapearlo a ESPERAR en nombres lo saca de las recetas. He comprobado que el motor solo ejecuta nombres para verbos de interacción, y que ESPERAR sigue sin ser verbo del mundo, así que nunca se ejecuta por esa vía.

Comprobaciones antes de fusionar:

Un test que lo blinde: que done no aparezca como receta y que el motor nunca lo ejecute desde nombres. Si un día ESPERAR entra en las interacciones, MiniGrid gastaría pasos sin que nadie lo note.
Recetas en MiniHack con el entorno real. El test de propias usa una lista inventada de primitivas. Si alguna tarea de MiniHack declara más primitivas de NLE que las previstas (buscar, rezar, comer…), aparecerían recetas y la identidad se rompería. Pediría la identidad acto a acto en Room-Monster y KeyRoom-S5 en el WSL, y que el número de recetas sea 0 allí.
test_crafter_fija_la_escala_de_antes: lo que se corrige es el test, que esperaba la escala vieja, no el código.
3. Diseño del 87: el azar al elegir

Hay que separar las tres piezas, y una tiene un problema de principio.

El «rumbo» lee justo lo que prohibimos en el 80. «Ir al sitio con más o menos de cada rasgo declarado» usa rasgos_declarados. En la pradera y en minimo, esos rasgos son nutritivo y peligro, que calcula el adaptador y casi dan la respuesta. En Snake, si el adaptador da a cada casilla un rasgo de cercanía a la comida, «ir a más» es que el adaptador navega por IdA. Puede que buena parte del salto de Snake (2,3 → 22,2) venga de ahí y no de la temperatura. Nadie ha medido el rumbo por separado en Snake.

Mi propuesta: NO al rumbo hasta ver qué rasgos usa en cada mundo. Solo se admitiría con rasgos perceptivos, nunca con los cuatro prohibidos.

La amenaza (novedad 0 con un agente en cerca): bien por principio. Coincide con lo que ya defendí para el motivo: explorar se apaga ante una amenaza. Es una pieza propia, con su propia medida (sola, la pradera da 1191 frente a 1215, neutra).

La temperatura es lo importante, y el diagnóstico de A1 me parece correcto. Con huecos de 0,003 a 0,024 entre los dos mejores actos y T = 0,03, la elección es casi al azar entre ellos: lo aprendido no se nota. Eso encaja con los linajes largos.

¿Por qué ayuda el azar en la pradera? La hipótesis de A1 tiene base teórica fuerte. Cuando el agente no distingue situaciones distintas (observabilidad parcial o confusión de estados), una política sin memoria estocástica puede ser mejor que cualquier determinista (Singh, Jaakkola y Jordan, 1994). Con el valor lineal sin posiciones, la pradera es el caso típico: dos sitios con los mismos rasgos piden actos distintos, y elegir siempre lo mismo atasca. Veo otras dos hipótesis:

La estufa caliente amplificada: con T baja, lo que parece un poco peor no se vuelve a probar. Se vería en más linajes hundidos.
La novedad manda: con T baja, el bono de novedad, que llega hasta 0,25, decide frente a huecos de 0,02, y el agente explora de forma sistemática en lugar de ir a beber.

Cómo distinguirlas, con los datos de la semilla 7069, sin medir nada:

Medida	Confusión de estados	Estufa caliente	Manda la novedad
Bucles: misma secuencia de posiciones y actos repetida	Muchos más con T baja	Pocos	Pocos
Linajes por debajo de 400	Igual	Muchos más	Igual
Decisiones en que gana un acto por su novedad	Igual	Igual	Muchas más

¿Es la sorpresa la señal correcta, o el cociente entre el hueco y la sorpresa? Lo que debería decidir es si el hueco entre opciones supera la incertidumbre de esos valores, es decir, el cociente. Un softmax con T = σ hace exactamente eso: la probabilidad depende de (hueco)/σ. Por tanto, la versión regulada es la correcta, pero con factor 1, no 0,7: T es del orden del error de predicción por principio, y el 0,7 se eligió mirando los datos. Su base biológica: la noradrenalina sube la exploración cuando aumenta la incertidumbre (Aston-Jones y Cohen, 2005; Yu y Dayan, 2005, ya citados en el proyecto).

Una pega honesta a la señal: en la pradera, |δ| es grande porque las necesidades suben de forma imprevisible, no porque los valores sean inciertos. Por eso allí la versión regulada sigue siendo casi tan aleatoria como hoy, y en minimo igual: así se explica que minimo no mejore con ella (58). Lo ideal sería una σ por acto (ruido al estilo del muestreo de Thompson), que reutilizaría la traza de error por par del «valor con confianza» que tenemos aparcado. Eso es más complejo: lo dejaría para después.

El 87 que propongo:

Solo la temperatura. El rumbo y la amenaza, aparte.
Condiciones: hoy (T = 0,03), T fija en 0,003, y T = σ con σ = media móvil de |δ| del linaje. Factor 1, paso 0,001 y límites [0,003; 0,03], que son los dos valores ya conocidos. Todo fijado ahora.
Mundos: Snake, KeyCorridorS4R3, Room-Monster, minimo y la pradera como mundos objetivo; KeyCorridorS3R2, UnlockPickup y Crafter como control.
Semillas: desde la 7070, una por mundo, con los mismos sorteos.
Regla, fijada antes: una variante se adopta si mejora al menos 3 de los 4 mundos objetivo distintos de la pradera con el IC por encima de 0, si en la pradera la media no baja más de 100 pasos y el límite inferior del IC no baja de −250, y si ningún control baja más de 5 puntos.
Si valen las dos, se elige la regulada solo si gana en la pradera con el IC por encima de 0. Si no, la fija, que es más simple.
Si no vale ninguna, todo sigue como hoy.
Predicción: la T fija falla en la pradera. La regulada con factor 1 pasa en la pradera, pero no mejora minimo, así que cumple la regla solo si mejora Snake, KeyCorridorS4R3 y Room-Monster.
4. El reflejo, aparte

La auditoría de la pradera no me ha llegado: solo la revisión. Me baso en el resumen de A1.

La propuesta de A1 (que el reflejo mande solo si ningún acto supera claramente su error) tiene tres problemas:

Mezcla dos piezas. El reflejo dependería de la señal de la temperatura, y no sabríamos cuál de las dos ayuda.
Puede funcionar por casualidad de escala, no por principio. σ es grande en la pradera (el reflejo se activaría casi siempre) y pequeña al final de las cadenas de MiniGrid (casi nunca). Daría el resultado buscado en estos dos mundos, pero por razones ajenas al reflejo.
Sigue siendo un interruptor de todo o nada, y la pérdida en KeyCorridorS3R2 (−8,5) viene justo de interrumpir.

Mi alternativa: un reflejo graduado, no un interruptor. La urgencia suma al valor del acto «ir hacia lo que alivió esa necesidad» un empuje que crece con el déficit por encima del umbral. Es la misma forma que la defensa innata, y lo aprendido puede ganarle si vale claramente más.

Base biológica: el hambre o la sed sesgan la conducta hacia la fuente conocida en proporción a la necesidad, sin anular por completo el hábito (Richter, 1922, ya citado en la IdA anterior).
Predicción: conserva la mayor parte de la mejora en la pradera, porque allí no hay cadenas valiosas que interrumpir, y en KeyCorridorS3R2 baja menos de 3 puntos, porque los actos de la cadena tienen valor aprendido alto y siguen ganando.
Un punto a vigilar: la necesidad del tiempo de MiniGrid solo se alivia en la meta. Si el reflejo se activa por ella al final de la vida, empujará hacia la meta aunque esté tras la puerta cerrada, y eso explica probablemente el −8,5. Si el graduado no lo corrige, el siguiente paso sería que el empuje se apague cuando ir hacia la fuente no produce progreso.
5. Orden
Fusionar el 86 ya.
El 85, cuando estén el test corregido y la identidad de MiniHack con 0 recetas.
El diagnóstico de la pradera con T baja, con los datos de la semilla 7069. Cuesta poco y dice si el problema es confusión de estados, estufa caliente o novedad.
El 87, solo la temperatura, con semillas nuevas.
El reflejo graduado, medido aparte. Si los dos pasan, se mide juntos al final.
El rumbo, solo después de comprobar qué rasgos lee en cada mundo, y sin los cuatro prohibidos.
Crafter: espero los datos de esta noche de «nada es verdad» antes de opinar.