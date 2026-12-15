# Datos de prueba (seed-demo) — diseño corto

Estado: aprobado por el usuario el 2026-12-15 ("Solo con la base de datos vacía, me parece bien así, adelante").

## Intención
Que cualquiera que instale la aplicación pueda cargar con un comando una base de datos realista (alumnos, profesores y material de Ingeniería Informática con actividad) para probarla en minutos, sin crear contenido a mano.

## Objetivos
- Comando `flask --app main seed-demo`, ejecutable tras `flask --app main db upgrade`.
- Solo carga sobre una base de datos **vacía** (ningún usuario). Si hay usuarios, se niega con un mensaje que explica `--reset`.
- `--reset`: borra **todos** los datos de la aplicación y los ficheros subidos y vuelve a cargar; pide confirmación (`--yes` la omite, para scripts).
- Se niega a ejecutarse con `APP_ENV=production`.
- Contenido:
  - 1 administrador, 4 profesores (`is_teacher=True`), 10 alumnos; todos `@demo.local`, verificados y con la misma contraseña `demo12345`, nombres y biografías creíbles.
  - Unas 10 asignaturas de Ingeniería Informática (p. ej. Programación I, Estructuras de Datos y Algoritmos, Bases de Datos, Sistemas Operativos, Redes de Computadores, Ingeniería del Software, Arquitectura de Computadores, Seguridad Informática, Inteligencia Artificial, Desarrollo Web).
  - Unos 40 materiales repartidos entre asignaturas, cursos y tipos, con títulos y descripciones creíbles en español, autores profesores y alumnos, fechas repartidas en los últimos ~4 meses, y 1-2 ficheros `.md`/`.txt` reales por material con contenido técnico breve pero verdadero.
  - Actividad: valoraciones, favoritos, comentarios con respuestas (que generan notificaciones), 2-3 conversaciones de mensajes (alguna sin leer), un reporte pendiente y un material oculto por el admin.
- Al terminar imprime un resumen (cuántos usuarios, asignaturas, materiales…) y la tabla de cuentas con la contraseña.
- Repetible: con `--reset` produce siempre el mismo contenido (aleatoriedad con semilla fija; las fechas son relativas al momento de la carga).
- El índice de búsqueda queda actualizado (los materiales se crean por ORM; el listener lo mantiene).
- README: sección "Datos de prueba" con el comando, las cuentas y el aviso de no usarlo en producción.

## No objetivos
- Ficheros PDF/Office (requerirían librerías nuevas).
- Cargar encima de datos existentes.
- Datos masivos para pruebas de rendimiento.

## Antiobjetivos
- Mezclar cuentas con contraseña conocida con usuarios reales.
- Que `--reset` borre algo sin confirmación interactiva (salvo `--yes` explícito).
- Ficheros que la propia aplicación rechazaría (deben cumplir las reglas de `services/uploads.py`).

## Enfoques considerados
1. **Solo con BD vacía + `--reset` (elegido)**: seguro frente a mezclas accidentales.
2. **Añadir encima**: riesgo de cuentas demo conviviendo con reales. Descartado por el usuario.
3. **Fichero SQL/fixtures estático**: frágil ante migraciones y sin ficheros reales. Descartado (decisión mía).

## Cómo (decisiones mías)
- Código en `website/demo/`: `data.py` (contenido: usuarios, asignaturas, materiales con texto de ficheros) y `seed.py` (`seed_demo(rng_seed=42) -> dict[str, int]`, `reset_database() -> None`); el comando en `website/commands.py`.
- Las notificaciones se generan con los servicios existentes (`services/notifications.py`) para que sean coherentes con la app.
- Los ficheros se escriben en `UPLOAD_ROOT/materials` con nombre aleatorio, igual que una subida normal.

## Lo que queda al implementador
Textos concretos, nombres de personas, reparto exacto de materiales y actividad.
