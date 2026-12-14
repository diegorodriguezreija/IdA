"""Core · Memoria: los Componentes del Core que solo aprenden (D6, D7), fuera de los módulos y exentos de atención.

Como ``Regulacion``, el Organismo los guarda fuera de los módulos (``Organismo.memoria_core``) y llama directamente a su
gancho ``aprender`` en la fase que declaran: no pasan por ``Modulo.ejecutar``, así que no cuentan operaciones del plazo
lógico ni pueden quedar fuera por la guillotina. ``Memoria`` sigue siendo el almacén; estos Componentes deciden cuándo y
con qué se le llama.
"""
