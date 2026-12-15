"""Contenido de los datos de prueba: personas, asignaturas y materiales con sus ficheros.

Todo son estructuras simples para que se pueda leer y ampliar sin tocar la lógica
de carga (seed.py). Los ficheros son texto UTF-8 breve pero técnicamente correcto.
"""

DEMO_PASSWORD = "demo12345"
DEMO_DOMAIN = "demo.local"

# (clave, nombre, apellidos, es_profesor, es_admin, biografía). Email: <clave>@demo.local
USERS = [
    ("admin", "Marcos", "Delgado Rivas", False, True,
     ("Administrador de la plataforma. Si algo no funciona o hay un contenido "
     "inadecuado, escríbeme.")),
    ("elena.marin", "Elena", "Marín Soto", True, False,
     ("Profesora de Programación y Estructuras de Datos. Doctora en Informática; "
     "me interesan la docencia con ejemplos pequeños y la algorítmica.")),
    ("javier.ortega", "Javier", "Ortega Ruiz", True, False,
     ("Profesor de Bases de Datos e Ingeniería del Software. Antes trabajé quince "
     "años como arquitecto de datos en banca.")),
    ("carmen.villalba", "Carmen", "Villalba Núñez", True, False,
     ("Profesora de Sistemas Operativos, Redes y Arquitectura de Computadores. "
     "Me gusta que los alumnos abran la terminal y rompan cosas.")),
    ("rafael.cuesta", "Rafael", "Cuesta Ibáñez", True, False,
     ("Profesor de Seguridad Informática, Inteligencia Artificial y Desarrollo Web. "
     "Investigo en aprendizaje automático aplicado a detección de intrusiones.")),
    ("lucia.fernandez", "Lucía", "Fernández Gil", False, False,
     ("Cuarto curso. Me encantan los sistemas operativos y subo mis esquemas de "
     "estudio por si ayudan.")),
    ("pablo.navarro", "Pablo", "Navarro Díaz", False, False,
     ("Segundo de Ingeniería Informática. Apuntes de estructuras de datos y bases "
     "de datos, siempre con ejemplos resueltos.")),
    ("marta.jimenez", "Marta", "Jiménez Castro", False, False,
     "Tercero. Me peleo con las redes y con CSS a partes iguales."),
    ("alvaro.romero", "Álvaro", "Romero Pardo", False, False,
     "Cuarto y algo de máster. Seguridad, CTF y café."),
    ("sara.molina", "Sara", "Molina Vidal", False, False,
     ("Primero. Aprendiendo a programar en Python; comparto los ejercicios que me "
     "han ayudado.")),
    ("daniel.herrero", "Daniel", "Herrero Lara", False, False,
     "Tercero. Desarrollo web y proyectos de ingeniería del software en equipo."),
    ("irene.campos", "Irene", "Campos Prieto", False, False,
     "Segundo. Me gusta resumir: si cabe en una página, se entiende mejor."),
    ("hugo.santana", "Hugo", "Santana Mora", False, False,
     ("Máster en Inteligencia Artificial. Colecciono exámenes antiguos de aprendizaje "
     "automático.")),
    ("laura.benitez", "Laura", "Benítez Cano", False, False,
     "Tercero. Redes, virtualización y un gato llamado Kernel."),
    ("adrian.vega", "Adrián", "Vega Montero", False, False,
     ("Primero. Arquitectura de computadores me ha cambiado la forma de ver el "
     "ordenador.")),
]

SUBJECTS = [
    "Programación I",
    "Estructuras de Datos y Algoritmos",
    "Bases de Datos",
    "Sistemas Operativos",
    "Redes de Computadores",
    "Ingeniería del Software",
    "Arquitectura de Computadores",
    "Seguridad Informática",
    "Inteligencia Artificial",
    "Desarrollo Web",
]


def _m(title, description, subject, course, kind, author, days_ago, *files):
    """Un material: files son tuplas (nombre_original, contenido)."""
    return {
        "title": title, "description": description, "subject": subject,
        "course": course, "kind": kind, "author": author,
        "days_ago": days_ago, "files": list(files),
    }


# Cursos: "1º", "2º", "3º", "4º", "Máster". Tipos: "Apuntes", "Ejercicios", "Examen",
# "Resumen", "Otro" (valores de los enums Course y MaterialKind).
MATERIALS = [
    # ---------------------------------------------------------------- Programación I
    _m("Introducción a Python: variables, tipos y control de flujo",
       "Primer tema de la asignatura: tipos básicos, operadores, condicionales y "
       "bucles con ejemplos comentados.",
       "Programación I", "1º", "Apuntes", "elena.marin", 112,
       ("introduccion_python.md", """# Introducción a Python

## Tipos básicos
- `int`: enteros de precisión arbitraria (`2 ** 100` no desborda).
- `float`: coma flotante de 64 bits; `0.1 + 0.2 != 0.3` por la representación binaria.
- `str`: cadenas inmutables; `bool`: `True` / `False`.

## Control de flujo
```python
for n in range(1, 6):
    if n % 2 == 0:
        print(n, "es par")
    else:
        print(n, "es impar")
```
`range(a, b)` incluye `a` y excluye `b`. Un `while` se usa cuando no se sabe de
antemano cuántas iteraciones habrá.
""")),
    _m("Ejercicios de bucles y funciones (con soluciones)",
       "Tres ejercicios graduados: sumas, números primos y cadenas. Incluye "
       "las soluciones al final.",
       "Programación I", "1º", "Ejercicios", "sara.molina", 98,
       ("ejercicios_bucles.md", """# Ejercicios de bucles y funciones

1. Escribe `suma_hasta(n)` que devuelva 1 + 2 + ... + n.
2. Escribe `es_primo(n)`; basta probar divisores hasta la raíz de n.
3. Cuenta cuántas vocales tiene una cadena.

## Soluciones
```python
def suma_hasta(n):
    total = 0
    for i in range(1, n + 1):
        total += i
    return total


def es_primo(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


def cuenta_vocales(texto):
    total = 0
    for letra in texto.lower():
        if letra in "aeiouáéíóú":
            total += 1
    return total
```
La suma también sale en O(1): `n * (n + 1) // 2`.
"""),
       ("pistas.txt", """Pistas
------
- En es_primo, si n < 2 no es primo (0 y 1 tampoco).
- Recorrer hasta la raiz cuadrada basta: si n = a * b, uno de los dos es <= raiz(n).
""")),
    _m("Recursión: del factorial a Fibonacci",
       "Resumen de recursión con casos base, pila de llamadas y por qué Fibonacci "
       "ingenuo es exponencial.",
       "Programación I", "1º", "Resumen", "irene.campos", 75,
       ("recursion_resumen.md", """# Recursión en una página

Una función recursiva necesita **caso base** (para parar) y **paso recursivo**
(que se acerque al caso base).

```python
def factorial(n):
    return 1 if n <= 1 else n * factorial(n - 1)
```
Cada llamada ocupa un marco en la pila; Python limita la profundidad (~1000).

## Fibonacci
`fib(n) = fib(n-1) + fib(n-2)` recalcula los mismos subproblemas: coste O(2^n).
Con memoización (guardar resultados ya calculados) baja a O(n).
""")),
    _m("Examen parcial de Programación I (convocatoria de enero)",
       "Enunciado del parcial con tres problemas de funciones, listas y diccionarios.",
       "Programación I", "1º", "Examen", "elena.marin", 40,
       ("parcial_enero.txt", """PROGRAMACION I - PARCIAL (ENERO)
Duracion: 90 minutos. No se permite material.

Problema 1 (3 puntos). Escribe una funcion que reciba una lista de enteros y
devuelva una nueva lista con los elementos pares, sin modificar la original.

Problema 2 (3 puntos). Dada una cadena, devuelve un diccionario con la
frecuencia de cada palabra (ignorando mayusculas).

Problema 3 (4 puntos). Implementa busqueda binaria sobre una lista ordenada y
razona su coste en el caso peor.
""")),

    # ------------------------------------------ Estructuras de Datos y Algoritmos
    _m("Árboles AVL: rotaciones y equilibrado",
       "Apuntes sobre árboles binarios de búsqueda equilibrados: factor de "
       "equilibrio y las cuatro rotaciones con ejemplos.",
       "Estructuras de Datos y Algoritmos", "2º", "Apuntes", "pablo.navarro", 105,
       ("arboles_avl.md", """# Árboles AVL

Un AVL es un árbol binario de búsqueda donde, para cada nodo, la diferencia de
alturas entre sus subárboles (factor de equilibrio) es -1, 0 o 1.
Garantiza altura O(log n), así que buscar, insertar y borrar cuestan O(log n).

## Rotaciones
- **Izquierda-izquierda (LL)**: rotación simple a la derecha.
- **Derecha-derecha (RR)**: rotación simple a la izquierda.
- **Izquierda-derecha (LR)**: rotación izquierda del hijo y derecha del nodo.
- **Derecha-izquierda (RL)**: rotación derecha del hijo e izquierda del nodo.

Tras insertar se recalculan alturas subiendo hacia la raíz; en cuanto un nodo
queda con |factor| = 2 se aplica la rotación que corresponda.
"""),
       ("ejemplo_insercion.txt", """Insertar 10, 20, 30 en un AVL vacio:

10          10             20
  \\    ->     \\     ->    /  \\
   20          20         10   30
                 \\
                  30

Al insertar 30, el nodo 10 tiene factor -2 (caso RR): rotacion simple a la izquierda.
""")),
    _m("Complejidad algorítmica y notación Big-O",
       "Cómo contar operaciones, órdenes de crecimiento habituales y ejemplos de "
       "cada uno.",
       "Estructuras de Datos y Algoritmos", "2º", "Resumen", "elena.marin", 92,
       ("big_o.md", """# Notación Big-O

`f(n) = O(g(n))` si existen c y n0 tales que f(n) <= c * g(n) para todo n >= n0.

| Orden      | Ejemplo                                   |
|------------|-------------------------------------------|
| O(1)       | acceso a un elemento de un array          |
| O(log n)   | búsqueda binaria                          |
| O(n)       | recorrer una lista                        |
| O(n log n) | mergesort, heapsort                       |
| O(n^2)     | ordenación por burbuja, dos bucles anidados |
| O(2^n)     | Fibonacci recursivo ingenuo               |

Se ignoran constantes y términos de menor orden: 3n^2 + 5n + 7 es O(n^2).
""")),
    _m("Algoritmos de ordenación: ejercicios resueltos",
       "Traza de quicksort y mergesort paso a paso y análisis del caso peor.",
       "Estructuras de Datos y Algoritmos", "2º", "Ejercicios", "pablo.navarro", 66,
       ("ordenacion_ejercicios.md", """# Ordenación: ejercicios

**Ej. 1.** Ordena [5, 2, 9, 1, 7] con mergesort.
Se divide en [5, 2] y [9, 1, 7]; se ordenan por separado ([2, 5] y [1, 7, 9]) y se
fusionan comparando cabezas: [1, 2, 5, 7, 9].

**Ej. 2.** ¿Cuándo degenera quicksort a O(n^2)?
Cuando el pivote es siempre el mínimo o el máximo (p. ej. array ya ordenado con
pivote en un extremo). Elegir el pivote al azar o la mediana de tres lo evita.

**Ej. 3.** Mergesort es estable y usa O(n) memoria auxiliar; quicksort es in situ
pero no estable.
""")),
    _m("Grafos: recorridos BFS y DFS",
       "Resumen de grafos con listas de adyacencia y los dos recorridos "
       "fundamentales, con su coste.",
       "Estructuras de Datos y Algoritmos", "2º", "Apuntes", "irene.campos", 30,
       ("grafos_bfs_dfs.md", """# Recorridos de grafos

Con lista de adyacencia el espacio es O(V + E).

## BFS (anchura)
Usa una **cola**. Visita primero los vecinos a distancia 1, luego a distancia 2...
Calcula caminos mínimos en número de aristas en grafos no ponderados. Coste O(V + E).

## DFS (profundidad)
Usa una **pila** (o recursión). Explora una rama hasta el fondo antes de retroceder.
Sirve para detectar ciclos y para ordenación topológica. Coste O(V + E).

Marca siempre los nodos visitados o el recorrido no termina en grafos con ciclos.
""")),

    # ------------------------------------------------------------ Bases de Datos
    _m("SQL: JOIN, GROUP BY y subconsultas",
       "Guía con ejemplos de los tipos de JOIN y de agregaciones sobre un esquema "
       "de alumnos y asignaturas.",
       "Bases de Datos", "2º", "Apuntes", "javier.ortega", 108,
       ("sql_joins.md", """# SQL: JOIN y agregaciones

```sql
-- INNER JOIN: solo filas con pareja en ambas tablas
SELECT a.nombre, m.titulo
FROM alumno a
JOIN matricula t ON t.alumno_id = a.id
JOIN asignatura m ON m.id = t.asignatura_id;

-- LEFT JOIN: todos los alumnos, aunque no tengan matrícula (NULL)
SELECT a.nombre, COUNT(t.asignatura_id) AS n
FROM alumno a LEFT JOIN matricula t ON t.alumno_id = a.id
GROUP BY a.id, a.nombre
HAVING COUNT(t.asignatura_id) > 3;
```
`WHERE` filtra filas antes de agrupar; `HAVING` filtra los grupos ya agregados.
"""),
       ("esquema_sql.txt", """CREATE TABLE alumno (
    id INTEGER PRIMARY KEY,
    nombre TEXT NOT NULL
);
CREATE TABLE asignatura (
    id INTEGER PRIMARY KEY,
    titulo TEXT NOT NULL
);
CREATE TABLE matricula (
    alumno_id INTEGER REFERENCES alumno(id),
    asignatura_id INTEGER REFERENCES asignatura(id),
    PRIMARY KEY (alumno_id, asignatura_id)
);
""")),
    _m("Normalización: de la 1FN a la forma normal de Boyce-Codd",
       "Dependencias funcionales y descomposición sin pérdida con un ejemplo "
       "completo.",
       "Bases de Datos", "2º", "Resumen", "pablo.navarro", 85,
       ("normalizacion.md", """# Normalización

- **1FN**: atributos atómicos, sin grupos repetidos.
- **2FN**: 1FN y ningún atributo no clave depende de *parte* de la clave.
- **3FN**: 2FN y ningún atributo no clave depende de otro no clave (sin transitivas).
- **BCNF**: para toda dependencia X -> Y no trivial, X es superclave.

Ejemplo: `Pedido(id, cliente, ciudad_cliente)` con `cliente -> ciudad_cliente`
viola 3FN. Se descompone en `Pedido(id, cliente)` y `Cliente(cliente, ciudad)`.
La descomposición debe conservar la información (join sin pérdida).
""")),
    _m("Transacciones y propiedades ACID",
       "Qué garantiza una transacción y cómo los niveles de aislamiento evitan "
       "lecturas sucias y fantasmas.",
       "Bases de Datos", "2º", "Apuntes", "javier.ortega", 61,
       ("transacciones_acid.md", """# Transacciones

- **Atomicidad**: o se aplican todas las operaciones o ninguna (`ROLLBACK`).
- **Consistencia**: la transacción lleva la BD de un estado válido a otro válido.
- **Aislamiento**: transacciones concurrentes no se ven a medio hacer.
- **Durabilidad**: lo confirmado (`COMMIT`) sobrevive a un fallo.

## Anomalías y aislamiento
| Nivel              | Lectura sucia | No repetible | Fantasma |
|--------------------|---------------|--------------|----------|
| READ UNCOMMITTED   | posible       | posible      | posible  |
| READ COMMITTED     | no            | posible      | posible  |
| REPEATABLE READ    | no            | no           | posible  |
| SERIALIZABLE       | no            | no           | no       |
""")),
    _m("Examen de Bases de Datos: modelo entidad-relación y SQL",
       "Examen de la convocatoria ordinaria con diseño E/R y consultas.",
       "Bases de Datos", "2º", "Examen", "javier.ortega", 22,
       ("examen_bd.txt", """BASES DE DATOS - EXAMEN ORDINARIO

Ejercicio 1 (4 p). Una biblioteca presta libros a socios. Un libro tiene varios
ejemplares y un socio puede tener como maximo 3 prestamos activos. Dibuja el
diagrama entidad-relacion y pasalo al modelo relacional.

Ejercicio 2 (3 p). Con el esquema obtenido, escribe una consulta que devuelva
los socios sin ningun prestamo activo.

Ejercicio 3 (3 p). Explica la diferencia entre un indice B+ y un indice hash y
cuando conviene cada uno.
""")),

    # ------------------------------------------------------ Sistemas Operativos
    _m("Planificación de procesos: FCFS, SJF y Round Robin",
       "Comparativa de algoritmos de planificación con diagramas de Gantt y "
       "tiempos medios de espera.",
       "Sistemas Operativos", "2º", "Apuntes", "carmen.villalba", 102,
       ("planificacion.md", """# Planificación de la CPU

| Algoritmo   | Expropiativo | Ventaja                      | Inconveniente              |
|-------------|--------------|------------------------------|----------------------------|
| FCFS        | no           | simple                       | efecto convoy              |
| SJF         | no           | mínimo tiempo medio de espera| inanición de trabajos largos|
| SRTF        | sí           | versión expropiativa de SJF  | necesita predecir ráfagas  |
| Round Robin | sí           | reparto justo, buena respuesta| depende del quantum        |

## Ejemplo
Procesos P1 (6), P2 (3), P3 (1), todos en t = 0.
FCFS: esperas 0, 6, 9 → media 5. SJF (P3, P2, P1): esperas 0, 1, 4 → media 1,67.
Round Robin con quantum pequeño se acerca a un reparto equitativo pero añade
cambios de contexto.

## Round Robin con quantum 3
Mismos procesos P1 (6), P2 (3), P3 (1), todos en t = 0:

```
|  P1  |  P2  | P3 |  P1  |
0      3      6    7      10
```
Esperas: P1 = 4 (de 3 a 7), P2 = 3, P3 = 6 → media 13/3 = 4,33.

## SRTF (SJF expropiativo)
P1 llega en 0 con ráfaga 7, P2 en 2 con 4, P3 en 4 con 1 y P4 en 5 con 4.
Cuando llega un proceso con menos tiempo restante que el que se ejecuta, lo
expropia.

```
| P1 | P2 | P3 | P2 |  P4  |   P1   |
0    2    4    5    7      11       16
```
Esperas (fin - llegada - ráfaga): P1 = 9, P2 = 1, P3 = 0, P4 = 2 → media 12/4 = 3.
""")),
    _m("Gestión de memoria: paginación y memoria virtual",
       "Esquema de direcciones lógicas y físicas, tabla de páginas, TLB y "
       "algoritmos de reemplazo.",
       "Sistemas Operativos", "2º", "Resumen", "lucia.fernandez", 88,
       ("memoria_virtual.md", """# Paginación y memoria virtual

La dirección lógica se divide en (número de página, desplazamiento). La **tabla de
páginas** traduce la página a un marco físico; la **TLB** es una caché de esas
traducciones.

Si la página no está en memoria se produce un **fallo de página**: el SO la trae
del disco y, si no hay marcos libres, elige una víctima:
- **FIFO**: expulsa la más antigua (sufre la anomalía de Belady).
- **LRU**: expulsa la menos recientemente usada.
- **Óptimo**: expulsa la que tardará más en usarse (solo como referencia teórica).

Con páginas de 4 KiB, el desplazamiento ocupa 12 bits.
""")),
    _m("Sincronización: semáforos y el problema productor-consumidor",
       "Ejercicios resueltos de exclusión mutua y sincronización con semáforos.",
       "Sistemas Operativos", "2º", "Ejercicios", "carmen.villalba", 55,
       ("productor_consumidor.md", """# Productor-consumidor con semáforos

Buffer de N posiciones. Semáforos: `huecos = N`, `items = 0`, `mutex = 1`.

```
Productor:                 Consumidor:
  wait(huecos)               wait(items)
  wait(mutex)                wait(mutex)
  insertar(dato)             dato = extraer()
  signal(mutex)              signal(mutex)
  signal(items)              signal(huecos)
```
El orden importa: si el productor hiciera `wait(mutex)` antes de `wait(huecos)` con
el buffer lleno, se bloquearía con el mutex tomado y el consumidor nunca podría
entrar: **interbloqueo**.
"""),
       ("notas_interbloqueo.txt", """Condiciones de Coffman (las cuatro deben darse para un interbloqueo):
1. Exclusion mutua
2. Retencion y espera
3. No expropiacion
4. Espera circular
Basta romper una para evitarlo, por ejemplo ordenando la adquisicion de recursos.
""")),
    _m("Sistema de ficheros y permisos en Linux",
       "Resumen práctico de inodos, enlaces y permisos rwx con ejemplos de chmod.",
       "Sistemas Operativos", "2º", "Resumen", "lucia.fernandez", 18,
       ("ficheros_permisos.md", """# Ficheros y permisos en Linux

Un **inodo** guarda los metadatos (propietario, permisos, tamaño, bloques); el
nombre vive en el directorio. Un *enlace duro* es otro nombre para el mismo inodo;
un *enlace simbólico* es un fichero que contiene una ruta.

Permisos: `rwx` para propietario, grupo y otros. En octal: r=4, w=2, x=1.
- `chmod 755 script.sh` → `rwxr-xr-x`
- `chmod 640 datos.txt` → `rw-r-----`
En un directorio, `x` permite entrar y `w` crear o borrar entradas.
""")),

    # --------------------------------------------------- Redes de Computadores
    _m("Modelo TCP/IP y el saludo de tres vías de TCP",
       "Capas del modelo TCP/IP y cómo se establece y cierra una conexión TCP.",
       "Redes de Computadores", "3º", "Apuntes", "carmen.villalba", 100,
       ("tcp_handshake.md", """# TCP/IP y el saludo de tres vías

Capas: aplicación (HTTP, DNS), transporte (TCP, UDP), red (IP), enlace (Ethernet).

## Establecimiento de conexión
1. Cliente → servidor: `SYN` (seq = x)
2. Servidor → cliente: `SYN, ACK` (seq = y, ack = x + 1)
3. Cliente → servidor: `ACK` (ack = y + 1)

Después los datos fluyen con control de flujo (ventana deslizante) y de
congestión. El cierre usa `FIN` en cada sentido (cuatro segmentos).
UDP no establece conexión ni garantiza entrega ni orden.
""")),
    _m("Direccionamiento IPv4 y subredes: ejercicios",
       "Cálculo de máscaras, direcciones de red y de difusión, y división en "
       "subredes con VLSM.",
       "Redes de Computadores", "3º", "Ejercicios", "laura.benitez", 79,
       ("subredes.md", """# Subredes

**Ej.** Dada 192.168.10.0/24, crear 4 subredes iguales.
Se piden 2 bits más: máscara /26 (255.255.255.192), 64 direcciones por subred, 62
hosts útiles.

| Subred | Red             | Primer host   | Último host    | Difusión       |
|--------|-----------------|---------------|----------------|----------------|
| 1      | 192.168.10.0    | 192.168.10.1  | 192.168.10.62  | 192.168.10.63  |
| 2      | 192.168.10.64   | 192.168.10.65 | 192.168.10.126 | 192.168.10.127 |
| 3      | 192.168.10.128  | 192.168.10.129| 192.168.10.190 | 192.168.10.191 |
| 4      | 192.168.10.192  | 192.168.10.193| 192.168.10.254 | 192.168.10.255 |

Hosts útiles = 2^(bits de host) - 2 (se descuentan red y difusión).
""")),
    _m("DNS y HTTP: qué pasa al escribir una URL",
       "Resumen del recorrido de una petición: resolución DNS, conexión TCP, TLS y "
       "respuesta HTTP.",
       "Redes de Computadores", "3º", "Resumen", "marta.jimenez", 47,
       ("dns_http.md", """# De la URL a la página

1. El navegador consulta su caché y luego al **resolutor DNS**, que resuelve el
   nombre (registros `A`/`AAAA`) recorriendo raíz → TLD → servidor autoritativo.
2. Abre una conexión **TCP** al puerto 443 (saludo de tres vías).
3. Negocia **TLS** y verifica el certificado del servidor.
4. Envía `GET /ruta HTTP/1.1` con cabeceras (`Host`, `Accept`...).
5. La respuesta trae un código: 200 OK, 301 redirección, 404 no encontrado, 500 error
   del servidor.
""")),
    _m("Enrutamiento: RIP, OSPF y BGP",
       "Diferencias entre protocolos de vector de distancias y de estado de "
       "enlace, y el papel de BGP entre sistemas autónomos.",
       "Redes de Computadores", "3º", "Apuntes", "laura.benitez", 14,
       ("enrutamiento.md", """# Enrutamiento

- **RIP**: vector de distancias, métrica = saltos (máximo 15). Converge despacio.
- **OSPF**: estado de enlace; cada router conoce la topología y ejecuta Dijkstra.
  Usa áreas para escalar.
- **BGP**: protocolo entre sistemas autónomos (Internet); decide por políticas y
  atributos de ruta, no solo por coste.

Dijkstra sobre el grafo de enlaces da el camino de menor coste en O(E log V) con una
cola de prioridad.
""")),

    # --------------------------------------------------- Ingeniería del Software
    _m("Requisitos y casos de uso",
       "Cómo elicitar requisitos funcionales y no funcionales y documentarlos con "
       "casos de uso.",
       "Ingeniería del Software", "3º", "Apuntes", "javier.ortega", 96,
       ("requisitos.md", """# Requisitos

- **Funcionales**: lo que el sistema hace ("el usuario puede subir un fichero").
- **No funcionales**: cómo lo hace (rendimiento, seguridad, accesibilidad).

Un buen requisito es verificable y no ambiguo: "responde en menos de 2 s con 100
usuarios" frente a "debe ser rápido".

## Caso de uso: Subir material
Actor: alumno autenticado. Flujo principal: rellena título y asignatura, adjunta
ficheros, confirma. Alternativa: el fichero no es válido → se muestra el error y no
se guarda nada.
""")),
    _m("Patrones de diseño: Observer, Strategy y Factory",
       "Tres patrones habituales con su intención, estructura y un ejemplo en "
       "Python.",
       "Ingeniería del Software", "3º", "Resumen", "daniel.herrero", 83,
       ("patrones_diseno.md", """# Patrones de diseño

- **Observer**: un sujeto notifica a sus observadores cuando cambia (eventos, UI).
- **Strategy**: encapsula algoritmos intercambiables detrás de una interfaz.
- **Factory**: centraliza la creación de objetos para desacoplar al cliente de la
  clase concreta.

```python
class Descuento:
    def aplicar(self, precio): ...

class SinDescuento(Descuento):
    def aplicar(self, precio):
        return precio

class Rebajas(Descuento):
    def aplicar(self, precio):
        return precio * 0.8
```
El cliente recibe un `Descuento` y no necesita `if` por cada caso (Strategy).
""")),
    _m("Pruebas de software: unitarias, de integración y TDD",
       "Pirámide de pruebas y ciclo rojo-verde-refactor con un ejemplo.",
       "Ingeniería del Software", "3º", "Apuntes", "daniel.herrero", 52,
       ("pruebas_tdd.md", """# Pruebas

Pirámide: muchas pruebas **unitarias** (rápidas, aisladas), algunas de
**integración** y pocas de extremo a extremo.

## TDD
1. **Rojo**: escribe una prueba que falla.
2. **Verde**: el código mínimo para que pase.
3. **Refactor**: limpia sin romper las pruebas.

```python
def test_descuento():
    assert aplicar_descuento(100, 20) == 80
```
Una prueba debe fallar por la razón correcta antes de implementar.
"""),
       ("checklist_pruebas.txt", """Checklist antes de dar una prueba por buena
- Falla sin la implementacion y pasa con ella.
- Prueba un solo comportamiento.
- No depende del orden ni de datos de otras pruebas.
- Cubre el caso limite (vacio, cero, maximo).
""")),
    _m("Metodologías ágiles: Scrum y Kanban",
       "Roles, eventos y artefactos de Scrum frente al flujo continuo de Kanban.",
       "Ingeniería del Software", "3º", "Resumen", "marta.jimenez", 9,
       ("scrum_kanban.md", """# Scrum y Kanban

**Scrum** trabaja en *sprints* de 1 a 4 semanas.
- Roles: Product Owner, Scrum Master, equipo de desarrollo.
- Eventos: planificación, reunión diaria, revisión y retrospectiva.
- Artefactos: backlog del producto, backlog del sprint, incremento.

**Kanban** limita el trabajo en curso (WIP) sobre un tablero por columnas y mide el
flujo (tiempo de ciclo). No exige iteraciones de duración fija.
""")),

    # ------------------------------------------- Arquitectura de Computadores
    _m("Representación de números: complemento a dos y coma flotante",
       "Cómo se codifican enteros con signo y reales según IEEE 754, con "
       "ejemplos en 8 y 32 bits.",
       "Arquitectura de Computadores", "1º", "Apuntes", "carmen.villalba", 110,
       ("representacion_numeros.md", """# Representación de números

## Complemento a dos
Con n bits el rango es [-2^(n-1), 2^(n-1) - 1]. En 8 bits: -128..127.
Para negar: invertir bits y sumar 1. Ejemplo: 5 = 00000101 → -5 = 11111011.

## IEEE 754 (simple precisión, 32 bits)
1 bit de signo, 8 de exponente (sesgo 127), 23 de mantisa con 1 implícito.
Valor = (-1)^s · 1,m · 2^(e - 127).
Ejemplo: 0 10000000 10000000000000000000000 = 1,5 · 2^1 = 3,0.
""")),
    _m("Lógica digital: puertas, mapas de Karnaugh y sumadores",
       "Simplificación de funciones booleanas y diseño de un sumador completo.",
       "Arquitectura de Computadores", "1º", "Ejercicios", "adrian.vega", 93,
       ("logica_digital.md", """# Lógica digital

**Sumador completo**: entradas A, B, Cin; salidas
`S = A xor B xor Cin` y `Cout = AB + Cin(A xor B)`.

**Karnaugh** (3 variables): se agrupan unos adyacentes en potencias de dos; cada
grupo elimina las variables que cambian.
Ejemplo: f = Σ m(1, 3, 5, 7) → f = C (los cuatro unos forman un grupo donde solo
C es constante).
"""),
       ("tabla_verdad.txt", """Tabla de verdad del sumador completo
A B Cin | S Cout
0 0  0  | 0 0
0 0  1  | 1 0
0 1  0  | 1 0
0 1  1  | 0 1
1 0  0  | 1 0
1 0  1  | 0 1
1 1  0  | 0 1
1 1  1  | 1 1
""")),
    _m("Jerarquía de memoria y memoria caché",
       "Localidad, tipos de correspondencia (directa, asociativa) y cálculo del "
       "tiempo medio de acceso.",
       "Arquitectura de Computadores", "2º", "Resumen", "irene.campos", 64,
       ("cache.md", """# Memoria caché

Se aprovecha la **localidad temporal** (lo usado se reutiliza) y **espacial** (se
usan datos vecinos).

Tiempo medio de acceso: `T = h · Tc + (1 - h) · (Tc + Tm)`.
Con h = 0,95, Tc = 1 ns y Tm = 100 ns: T = 1 + 0,05 · 100 = 6 ns.

Correspondencia: **directa** (cada bloque a un único lugar, simple pero con
conflictos), **totalmente asociativa** (cualquier lugar, cara) y **asociativa por
conjuntos** (compromiso habitual).
""")),
    _m("Segmentación (pipeline) y riesgos",
       "Etapas del pipeline clásico de cinco etapas y cómo se resuelven los "
       "riesgos de datos, de control y estructurales.",
       "Arquitectura de Computadores", "2º", "Apuntes", "carmen.villalba", 27,
       ("pipeline.md", """# Segmentación

Cinco etapas: IF (búsqueda), ID (decodificación), EX (ejecución), MEM (memoria), WB
(escritura). Idealmente se termina una instrucción por ciclo (CPI = 1).

Riesgos:
- **De datos** (RAW): la instrucción necesita un resultado aún no escrito →
  cortocircuitos (forwarding) o burbujas.
- **De control**: los saltos; se mitigan con predicción de saltos.
- **Estructurales**: dos instrucciones piden el mismo recurso en el mismo ciclo.

Aceleración ideal con k etapas ≈ k, que nunca se alcanza por los riesgos.
""")),

    # ------------------------------------------------- Seguridad Informática
    _m("Criptografía: simétrica, asimétrica y funciones hash",
       "Para qué sirve cada familia, ejemplos (AES, RSA, SHA-256) y cómo se "
       "combinan en TLS.",
       "Seguridad Informática", "4º", "Apuntes", "rafael.cuesta", 107,
       ("criptografia.md", """# Criptografía

- **Simétrica** (AES): misma clave para cifrar y descifrar; rápida. Problema: cómo
  compartir la clave.
- **Asimétrica** (RSA, curvas elípticas): par de claves pública/privada; se usa para
  intercambiar claves y firmar.
- **Hash** (SHA-256): resumen de tamaño fijo, unidireccional, resistente a colisiones.

TLS combina todo: intercambio de claves asimétrico, cifrado simétrico del tráfico y
hashes para integridad. Las contraseñas deben guardarse con hash lento y sal
(bcrypt, scrypt, Argon2), nunca cifradas ni con SHA simple.
""")),
    _m("Vulnerabilidades web: inyección SQL y XSS",
       "Cómo funcionan los dos ataques más habituales y cómo se previenen con "
       "consultas parametrizadas y escape de salida.",
       "Seguridad Informática", "4º", "Resumen", "alvaro.romero", 81,
       ("inyeccion_xss.md", """# Inyección SQL y XSS

## Inyección SQL
Vulnerable: `"SELECT * FROM user WHERE name = '" + nombre + "'"`.
Con `nombre = ' OR '1'='1` la consulta devuelve todos los usuarios.
Defensa: consultas **parametrizadas** (`WHERE name = ?`), nunca concatenar.

## XSS
El atacante consigue que la página de otro usuario ejecute su JavaScript.
Ejemplo: si un comentario `<img src=x onerror="alert(document.cookie)">` se
muestra sin escapar, el navegador ejecuta el JavaScript. Escapado
(`&lt;img src=x ...&gt;`) se ve como texto inofensivo.
Defensa: **escapar la salida** según el contexto, validar la entrada y usar una
política CSP. Las cookies de sesión deben ir con `HttpOnly` y `SameSite`.
""")),
    _m("Examen de Seguridad Informática: modelo de amenazas",
       "Examen con preguntas de modelado de amenazas, cifrado y buenas prácticas.",
       "Seguridad Informática", "4º", "Examen", "rafael.cuesta", 44,
       ("examen_seguridad.txt", """SEGURIDAD INFORMATICA - EXAMEN FINAL

1. (2 p) Define confidencialidad, integridad y disponibilidad y pon un ataque a
   cada una.
2. (3 p) Una aplicacion guarda contrasenas con MD5 sin sal. Enumera dos problemas y
   propon una alternativa.
3. (3 p) Aplica STRIDE a un formulario de login: una amenaza por categoria y su
   contramedida.
4. (2 p) Explica por que la autenticacion de dos factores reduce el riesgo aunque se
   filtre la contrasena.
""")),
    _m("Guía de CTF para principiantes",
       "Categorías habituales (web, cripto, forense), herramientas y un flujo de "
       "trabajo para empezar a resolver retos.",
       "Seguridad Informática", "4º", "Otro", "alvaro.romero", 12,
       ("guia_ctf.md", """# CTF para principiantes

Categorías: **web**, **cripto**, **forense**, **reversing**, **pwn**.

Herramientas útiles: `nmap` (puertos), `curl` y las herramientas del navegador (web),
`strings` y `file` (ficheros desconocidos), un editor hexadecimal, Python para
automatizar.

Flujo: leer el enunciado entero, identificar la categoría, probar lo más simple
primero y tomar notas de cada intento. Practica solo en retos y entornos propios o
con permiso expreso.
""")),

    # ---------------------------------------------- Inteligencia Artificial
    _m("Búsqueda en espacios de estados: A* y heurísticas",
       "Búsqueda no informada e informada; condiciones de admisibilidad y "
       "consistencia de la heurística.",
       "Inteligencia Artificial", "4º", "Apuntes", "rafael.cuesta", 101,
       ("busqueda_a_estrella.md", """# Búsqueda y A*

A* expande el nodo con menor `f(n) = g(n) + h(n)`:
`g` es el coste desde el origen y `h` la estimación hasta el objetivo.

- **Admisible**: `h(n)` nunca sobreestima el coste real → A* es óptimo.
- **Consistente**: `h(n) <= c(n, n') + h(n')` → no hace falta reabrir nodos.

En el 8-puzle, la distancia de Manhattan de las fichas es admisible y consistente.
Con `h = 0` A* se reduce a Dijkstra.
""")),
    _m("Aprendizaje automático: regresión y clasificación",
       "Resumen de aprendizaje supervisado, sobreajuste y validación cruzada.",
       "Inteligencia Artificial", "Máster", "Resumen", "hugo.santana", 72,
       ("aprendizaje_supervisado.md", """# Aprendizaje supervisado

- **Regresión**: predice un valor continuo (mínimos cuadrados: minimizar
  Σ (y - ŷ)^2).
- **Clasificación**: predice una clase (regresión logística, árboles, SVM).

**Sobreajuste**: el modelo memoriza el entrenamiento y generaliza mal. Se detecta
comparando el error de entrenamiento y el de validación.
**Validación cruzada k-fold**: se divide en k partes, se entrena con k-1 y se evalúa en
la restante, repitiendo k veces.
Métricas de clasificación: precisión, exhaustividad (recall) y F1.
""")),
    _m("Redes neuronales: perceptrón y retropropagación",
       "Del perceptrón a las redes multicapa, funciones de activación y descenso "
       "del gradiente.",
       "Inteligencia Artificial", "Máster", "Apuntes", "hugo.santana", 36,
       ("redes_neuronales.md", """# Redes neuronales

Una neurona calcula `a = f(w · x + b)`. Activaciones: sigmoide, tanh, ReLU
(`max(0, z)`).

Una red multicapa se entrena minimizando una función de pérdida con **descenso del
gradiente**: `w ← w - η ∂L/∂w`. La **retropropagación** aplica la regla de la cadena
capa a capa, de la salida hacia la entrada, para obtener todos los gradientes con un
coste similar a una pasada hacia delante.

Un perceptrón simple solo separa clases linealmente separables (no resuelve XOR).
"""),
       ("ejemplo_xor.txt", """XOR no es linealmente separable:
x1 x2 | y
0  0  | 0
0  1  | 1
1  0  | 1
1  1  | 0
Una capa oculta con dos neuronas basta para resolverlo.
""")),
    _m("Examen de Inteligencia Artificial (convocatoria extraordinaria)",
       "Problemas de búsqueda, lógica y aprendizaje automático con criterios de "
       "corrección.",
       "Inteligencia Artificial", "4º", "Examen", "hugo.santana", 5,
       ("examen_ia.txt", """INTELIGENCIA ARTIFICIAL - EXTRAORDINARIA

P1 (3 p). Dado un grafo con costes y una heuristica, ejecuta A* indicando la lista
abierta en cada paso. Justifica si la heuristica es admisible.
P2 (3 p). Convierte a forma clausal: (A -> B) y (B -> C) implican (A -> C), y prueba
la validez por resolucion.
P3 (4 p). Un clasificador obtiene 90 por ciento de exactitud en un conjunto con 95
por ciento de ejemplos negativos. Explica por que no es un buen resultado y que
metricas usarias.
""")),

    # ------------------------------------------------------- Desarrollo Web
    _m("HTML y CSS: maquetación con Flexbox y Grid",
       "Cuándo usar Flexbox y cuándo Grid, con ejemplos de barra de navegación y "
       "rejilla de tarjetas.",
       "Desarrollo Web", "3º", "Apuntes", "rafael.cuesta", 104,
       ("flexbox_grid.md", """# Maquetación moderna

**Flexbox**: una dimensión (fila o columna).
```css
.nav { display: flex; justify-content: space-between; align-items: center; gap: 1rem; }
```
**Grid**: dos dimensiones.
```css
.tarjetas { display: grid; grid-template-columns: repeat(auto-fill, minmax(16rem, 1fr)); gap: 1rem; }
```
Regla práctica: Flexbox para alinear elementos dentro de un componente; Grid para
la estructura de la página. Diseña primero para móvil y añade `@media` para
pantallas grandes.
""")),
    _m("JavaScript asíncrono: callbacks, promesas y async/await",
       "Cómo funciona el bucle de eventos y la evolución de las construcciones "
       "asíncronas.",
       "Desarrollo Web", "3º", "Resumen", "daniel.herrero", 78,
       ("javascript_asincrono.md", """# JavaScript asíncrono

JavaScript ejecuta un solo hilo con un **bucle de eventos**: las operaciones
asíncronas (red, temporizadores) se resuelven fuera y su callback entra en la cola.

```javascript
async function cargar(url) {
  const respuesta = await fetch(url);
  if (!respuesta.ok) throw new Error("HTTP " + respuesta.status);
  return respuesta.json();
}
```
`await` solo pausa la función `async`, no el hilo. `Promise.all([...])` lanza varias
peticiones en paralelo y espera a todas.
""")),
    _m("API REST con Flask: rutas, JSON y códigos de estado",
       "Diseño de una API REST sencilla con Flask y buenas prácticas de códigos HTTP.",
       "Desarrollo Web", "3º", "Ejercicios", "rafael.cuesta", 49,
       ("api_flask.md", """# API REST con Flask

```python
from flask import Flask, jsonify, request

app = Flask(__name__)
tareas = []

@app.get("/tareas")
def listar():
    return jsonify(tareas)

@app.post("/tareas")
def crear():
    datos = request.get_json()
    if not datos or "titulo" not in datos:
        return jsonify(error="falta el título"), 400
    tareas.append(datos)
    return jsonify(datos), 201
```
Códigos: 200 OK, 201 creado, 400 petición inválida, 404 no existe, 409 conflicto.
Los verbos tienen semántica: GET no modifica, PUT reemplaza, DELETE borra.
"""),
       ("ejercicio_extra.txt", """Ejercicio: anade las rutas GET /tareas/<id> y DELETE /tareas/<id>.
Devuelve 404 si el id no existe y 204 (sin cuerpo) al borrar correctamente.
""")),
    _m("Accesibilidad web: WCAG y buenas prácticas",
       "Principios POUR, contraste, navegación por teclado y texto alternativo.",
       "Desarrollo Web", "3º", "Otro", "marta.jimenez", 3,
       ("accesibilidad.md", """# Accesibilidad web

Los principios WCAG son **POUR**: perceptible, operable, comprensible y robusto.

Prácticas básicas:
- Texto alternativo en las imágenes (`alt`); vacío si son decorativas.
- Contraste mínimo 4,5:1 para texto normal (nivel AA).
- Todo debe poder usarse con teclado y con foco visible.
- Usar elementos semánticos (`button`, `nav`, `main`, encabezados en orden) antes que
  `div` con roles añadidos.
- Etiquetar cada campo de formulario con su `label`.
""")),
]


# ------------------------------------------------------------------ Actividad
# Clave de autor en un hilo = respuesta del autor del material (seed.py la resuelve).
AUTHOR = "@autor"

# Los materiales se identifican por el comienzo de su título.

# (material, [(autor, comentario), ...]) en orden cronológico. Los comentarios los
# crea y notifica seed.py con los servicios de la aplicación.
THREADS = [
    ("Introducción a Python", [
        ("sara.molina", "Muy claro, sobre todo la parte de tipos. ¿Tienes más ejercicios de condicionales?"),
        ("pablo.navarro", "A mí me sirvió para repasar antes del parcial, gracias."),
        (AUTHOR, "Me alegra que os sirva. Subiré más ejercicios de condicionales esta semana."),
    ]),
    ("Ejercicios de bucles", [
        ("irene.campos", "El ejercicio de los primos me costó, ¿cómo lo resolviste sin criba?"),
        (AUTHOR, "Probando divisores hasta la raíz cuadrada; el código está en las soluciones del final."),
    ]),
    ("Árboles AVL", [
        ("elena.marin", "Las rotaciones dobles están muy bien explicadas, buen trabajo."),
        ("irene.campos", "¿Podrías añadir el caso de borrado? Es donde más me pierdo."),
        (AUTHOR, "Buena idea, lo añadiré en la próxima versión de los apuntes."),
        ("hugo.santana", "Confirmo que el factor de equilibrio del ejemplo de inserción es correcto."),
    ]),
    ("Complejidad algorítmica", [
        ("daniel.herrero", "Resumen perfecto para repasar Big-O en diez minutos."),
    ]),
    ("SQL: JOIN", [
        ("daniel.herrero", "El diagrama de los JOIN es justo lo que necesitaba."),
        ("marta.jimenez", "¿El LEFT JOIN con condición en el WHERE no lo convierte en INNER?"),
        (AUTHOR, "Exacto, Marta: la condición va en el ON si quieres conservar las filas sin pareja."),
    ]),
    ("Normalización", [
        ("irene.campos", "Con el ejemplo del pedido entendí la 3FN por primera vez."),
    ]),
    ("Planificación de procesos", [
        ("lucia.fernandez", "Gracias, el Gantt de Round Robin con quantum 3 me sacó de dudas."),
        ("laura.benitez", "En el ejemplo de SRTF me sale un tiempo medio de espera de 3,5 y no de 3."),
        (AUTHOR, "Gracias, Laura: lo reviso con calma y te confirmo si hay que corregirlo."),
    ]),
    ("Gestión de memoria", [
        ("adrian.vega", "¿La TLB se vacía en cada cambio de contexto?"),
        (AUTHOR, "Depende: con identificadores de espacio de direcciones no hace falta."),
    ]),
    ("Sistema de ficheros y permisos", [
        ("laura.benitez", "El apartado de chmod octal es oro."),
    ]),
    ("Modelo TCP/IP", [
        ("marta.jimenez", "Muy útil el esquema del saludo de tres vías."),
        ("alvaro.romero", "Falta mencionar SYN cookies, pero para empezar está genial."),
    ]),
    ("Direccionamiento IPv4", [
        ("marta.jimenez", "Hice el ejercicio de las cuatro subredes y me salen las mismas direcciones. Gracias."),
    ]),
    ("Patrones de diseño", [
        ("marta.jimenez", "Strategy y Observer explicados con un ejemplo real, se agradece."),
        ("javier.ortega", "Os recomiendo implementarlos una vez a mano antes de usar un framework."),
        (AUTHOR, "Gracias, Javier: añadiré un ejercicio para implementarlos sin framework."),
    ]),
    ("Pruebas de software", [
        ("sara.molina", "El ciclo rojo-verde-refactor bien resumido."),
    ]),
    ("Representación de números", [
        ("adrian.vega", "Ahora entiendo por qué 0,1 + 0,2 no da 0,3."),
        ("sara.molina", "Yo tampoco lo sabía, gracias por el resumen."),
    ]),
    ("Jerarquía de memoria", [
        ("adrian.vega", "¿Hay solucionario de los ejercicios de correspondencia directa?"),
        (AUTHOR, "Lo subiré como material aparte esta semana."),
    ]),
    ("Criptografía", [
        ("alvaro.romero", "Buen resumen. Añadiría una nota sobre modos de operación de AES."),
        (AUTHOR, "Cierto, Álvaro, el modo ECB merece un aviso en rojo."),
    ]),
    ("Vulnerabilidades web", [
        ("daniel.herrero", "Probé los ejemplos de XSS en un entorno local: funcionan como se describe."),
        (AUTHOR, "Recordad hacerlo siempre en un laboratorio propio."),
    ]),
    ("Guía de CTF", [
        ("hugo.santana", "¿Recomiendas alguna plataforma para empezar con retos de criptografía?"),
        (AUTHOR, "Para empezar, los retos de nivel básico de cualquier CTF de universidades."),
    ]),
    ("Aprendizaje automático", [
        ("irene.campos", "La parte de validación cruzada está muy bien explicada."),
    ]),
    ("Redes neuronales", [
        ("rafael.cuesta", "Faltan las derivadas de la retropropagación, pero la intuición es clara."),
        (AUTHOR, "Las derivadas completas irán en un segundo documento."),
    ]),
    ("HTML y CSS", [
        ("marta.jimenez", "Por fin distingo cuándo usar Grid y cuándo Flexbox."),
    ]),
    ("API REST con Flask", [
        ("marta.jimenez", "¿Usarías Blueprints desde el principio o al crecer el proyecto?"),
        ("daniel.herrero", "Yo empiezo con uno y separo por dominios cuando hay más de cinco rutas."),
        (AUTHOR, "Coincido con Daniel: no hace falta complicarlo antes de tiempo."),
    ]),
]

# Material que el administrador oculta tras un reporte resuelto.
HIDDEN_MATERIAL = "Examen de Inteligencia Artificial"

# (quien reporta, material, motivo, detalles, comentario_que_se_reporta_o_None, estado)
# motivo: nombre de ReportReason. Estado: "pending" o "resolved".
REPORTS = [
    ("sara.molina", HIDDEN_MATERIAL, "COPYRIGHT",
     "Parece el examen oficial del departamento publicado sin permiso.", None, "resolved"),
    ("lucia.fernandez", "Planificación de procesos", "WRONG",
     "El cálculo del tiempo medio de espera en el ejemplo de SRTF parece incorrecto.", None, "pending"),
    ("irene.campos", "Vulnerabilidades web", "INAPPROPRIATE",
     "Un comentario habla de probar los ataques sin aclarar que solo deben hacerse en laboratorios propios.",
     ("daniel.herrero", "Probé los ejemplos"), "pending"),
]

# (a, b, [(quien_escribe, texto), ...], nº de mensajes finales sin leer (todos del último remitente)).
# Las conversaciones se reparten en los días recientes.
CONVERSATIONS = [
    ("sara.molina", "elena.marin", [
        ("sara.molina", "Hola profesora, ¿los ejercicios de bucles entran en el parcial?"),
        ("elena.marin", "Hola Sara. Sí, los de bucles y funciones; las listas entran en el segundo parcial."),
        ("sara.molina", "Perfecto, gracias. Repasaré mis propias soluciones antes del parcial."),
    ], 0),
    ("adrian.vega", "javier.ortega", [
        ("adrian.vega", "Buenas, tengo una duda sobre la 3FN en el ejemplo del pedido."),
        ("javier.ortega", "Dime qué dependencia no te cuadra y lo vemos en tutoría."),
        ("adrian.vega", "La de cliente -> ciudad_cliente, ¿es transitiva?"),
    ], 1),
    ("lucia.fernandez", "carmen.villalba", [
        ("lucia.fernandez", "Profesora, creo que el ejemplo de SRTF tenía un error en el tiempo medio."),
        ("carmen.villalba", "Lo reviso y te digo, gracias por avisar."),
    ], 0),
    ("alvaro.romero", "rafael.cuesta", [
        ("alvaro.romero", "¿Puedo proponer un CTF interno para la asignatura de Seguridad?"),
        ("rafael.cuesta", "Me encanta la idea. Prepara una propuesta de una página y la vemos."),
        ("alvaro.romero", "Hecho, te la mando mañana."),
    ], 1),
    ("marta.jimenez", "daniel.herrero", [
        ("marta.jimenez", "¿Tienes algún repositorio de ejemplo con Blueprints en Flask?"),
        ("daniel.herrero", "Sí, te paso uno pequeño esta tarde."),
    ], 0),
    ("hugo.santana", "irene.campos", [
        ("hugo.santana", "Irene, ¿tienes algún ejercicio resuelto de BFS y DFS para practicar?"),
    ], 1),
    ("admin", "sara.molina", [
        ("admin", "Hola Sara, hemos revisado tu reporte del examen de IA y lo hemos ocultado. Gracias."),
        ("sara.molina", "Gracias a vosotros por la rapidez."),
    ], 0),
]
