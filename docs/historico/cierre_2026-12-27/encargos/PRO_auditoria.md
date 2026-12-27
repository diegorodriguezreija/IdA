# Encargo PRO · Auditoría a fondo del núcleo v2 de IdA

**Para:** Fable 5.2, en una conversación nueva con entorno propio. **Repositorio público:** https://github.com/diegorodriguezreija/IdA. **Rama:** `nucleo/sueno-ineludible`. Diego te adjunta `ESTADO.md`: léelo primero.

## Qué es IdA

Un organismo artificial que vive en mundos distintos (cuadrículas, Snake, ajedrez, Crafter) y aprende solo de las consecuencias para su cuerpo. No es un agente de aprendizaje por refuerzo afinado para una tarea: **nada puede estar hecho a medida de un mundo.** Lo que debe prosperar es el linaje, generación tras generación. No tiene que ser el mejor: basta con que sea competente en muchos mundos.

## Por qué te llamamos

Hoy hemos encontrado, casi por casualidad, cuatro fallos serios del núcleo nuevo, que llevaba días dando cifras. Tres eran del sueño. El cuarto: el cuerpo pedía dormir por agotamiento y el tribunal no lo escuchaba (18 974 peticiones, 13 sueños). Arreglarlo sube la pradera de 656 a 1077 pasos. **Creemos que quedan más.** Queremos encontrarlos leyendo, no tropezando.

## Qué te pedimos

**1. Fallos.** Lee el camino completo de un latido con `nucleo="v2"`: percepción, repertorio, S1, S2, tribunal, acción, aprendizaje, muerte y herencia. Busca:
- señales que alguien emite y nadie lee, o que se leen a destiempo;
- actos que se aprenden sin haber ocurrido, o que ocurren y no se aprenden;
- cuentas, trazas o escalas incoherentes entre sí;
- lo que se hereda y no debería, o al revés;
- diferencias entre lo que dice la documentación (D23 en `docs/DISENO_COMPONENTES.md`) y lo que hace el código.

Demuestra cada fallo con una prueba mínima que se pueda ejecutar. Di cuánto crees que cuesta y en qué mundos.

**2. La pregunta de fondo.** El linaje pierde conductas útiles que no dan alivio inmediato. En Crafter, hacer una mesa cae del 50 % al 8 % de las vidas al heredar. Con un premio artificial, y sin heredar el recuento de novedad, sube al 79 %. ¿Es un problema de motivo, de cómo se asigna el mérito, de cómo se hereda, o de la forma misma de valorar (Q lineal por rasgos, TD con γ = 0,97 y λ = 0,8)? Di qué dato separaría esas causas.

**3. Lo que cambiarías.** Como mucho tres cambios, por orden. Para cada uno: por qué es general, qué se rompería y la prueba más barata que lo refute, con su cifra fijada de antemano.

## Cómo

- Empieza por el código, **antes** de leer nuestras explicaciones de los encargos: queremos una mirada propia.
- Separa siempre lo comprobado de lo supuesto. Si no puedes ejecutar algo, dilo.
- No subas nada ni cambies el núcleo. Puedes ejecutar lo que quieras en tu entorno. Semillas: de la 7050 a la 7059.
- No propongas lo que `ESTADO.md` da por descartado sin un dato nuevo.
- Prefiere tres hallazgos sólidos a quince dudosos.

**Entrega:** dos páginas como mucho, con los fallos ordenados por gravedad, y las pruebas en ficheros aparte.
