# Paso L2c: lo heredado guía, pero se vive

Encargo del 8/12/2026, autorizado por el autor. Rama `conducta/linaje-l2c` desde `main` (`cc99b16`), con los commits de L2b
traídos con `cherry-pick -x`. Puertas fijadas antes de medir en [`HOJA_DE_RUTA.md`](HOJA_DE_RUTA.md) (`f413e76`).

## Parte A: un requisito heredado no vivido no anula la curiosidad

**Revisión de diseño (escrita antes de medir).**

- *Qué cambia.* `Requisitos.incertidumbre` (`ida/s3/interpretar/requisito.py`) daba 0 a todo par (verbo, clase) con
  requisito, también al heredado. Ahora un requisito heredado y aún no ejecutado en esta vida (`por_vivir`) da 1, como lo
  no probado. La primera ejecución de ese verbo sobre esa clase, con efecto o sin él, lo cierra. `conocidos` (M6-2) no lo
  cuenta hasta entonces: es la otra cara de la misma incertidumbre.
- *Qué no cambia.* El requisito sigue en la sección y guía los planes como hoy (`puede_salir`, `tasa_estimada`, la
  resolución de metas). Lo que declara el manual (en esta vida o en el linaje, `fuente` «manual») es un previo D19 y sigue
  cerrando la incertidumbre. El legado no cambia (`por_vivir` no se escribe en él).
- *Con otra geometría, otros objetos o más distractores.* El estado es por par (verbo, clase): no depende de posiciones ni
  de la forma del mundo. Los distractores no tienen requisito heredado (solo pasa lo que tuvo efecto, `exitos ≥ 1`), así que
  ya se probaban hoy y nada cambia para ellos. El coste añadido está acotado por el número de requisitos heredados: como
  mucho una prueba de curiosidad por cada uno en cada vida, y solo si la curiosidad lo elige (M6b la frena si hay peligro a
  la vista y cede ante la tarea, M6c). En un mundo con muchos objetos útiles heredados, la hija practica cada uno una vez.
- *Sin constante nueva.* Un campo de estado (`por_vivir`) en `RequisitoAccion`; ningún parámetro, Componente ni estrategia.
  Nada propio de ningún mundo.
- *Base biológica.* Lo heredado es una predisposición que guía, pero se ejercita: aprendizaje por instinto (Gould y Marler,
  1987).
