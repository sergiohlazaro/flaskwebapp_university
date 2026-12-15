# Datos de prueba Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Comando `flask --app main seed-demo [--reset] [--yes]` que carga datos de prueba realistas de Ingeniería Informática en una base de datos vacía.

**Architecture:** Paquete `website/demo/` con el contenido (`data.py`) y la carga (`seed.py`); comando Click registrado como los existentes. Todo por ORM y servicios existentes, para que índice FTS y notificaciones queden coherentes.

**Tech Stack:** Flask 3, Flask-SQLAlchemy, Click, pytest. Sin dependencias nuevas.

**Spec:** `docs/superpowers/specs/2026-12-15-datos-demo-design.md`

## Global Constraints

- Contraseña de todas las cuentas demo: `demo12345`; dominio de email: `@demo.local`; todas con `email_verified_at` puesto.
- Cuentas: 1 admin (`admin@demo.local`, `role=0`), 4 profesores (`is_teacher=True`), 10 alumnos.
- ~10 asignaturas, ~40 materiales (entre 36 y 44), cada uno con 1-2 ficheros `.md` o `.txt`.
- Mensajes de error exactos (en español):
  - BD no vacía: `La base de datos ya tiene usuarios. Usa --reset para borrarla y cargar los datos de prueba.`
  - Producción: `seed-demo no se puede usar en producción (APP_ENV=production).`
- `--reset` pide confirmación con `click.confirm("Esto borrará TODOS los datos (N usuarios) de <uri> y los ficheros subidos. ¿Continuar?", abort=True)` salvo `--yes`.
- Semilla aleatoria fija (`random.Random(42)`); fechas relativas a `utcnow()`.
- Ficheros: texto UTF-8 válido, que pase `services/uploads.validate_upload` para su extensión (sin el código prohibido que esa función rechaza).
- Comandos de verificación: `/home/user/venv-flask/bin/python -m pytest -q -W error::ResourceWarning` (base 523 passed) y `/home/user/venv-flask/bin/ruff check .`.

## Review Focus

- Ejecutar `seed-demo` dos veces seguidas → la segunda se niega sin tocar nada (mensaje exacto, código de salida ≠ 0). (Task 1.)
- `--reset` sin `--yes` y respondiendo "n" → no borra nada. (Task 1.)
- `--reset` borra también los ficheros de `UPLOAD_ROOT` (materials, messages, avatars) y no deja ficheros huérfanos. (Task 1.)
- Tras cargar, la búsqueda encuentra material sin tildes (p. ej. "arbol" → apuntes de árboles) y el material oculto no aparece. (Task 2.)
- Las notificaciones generadas apuntan a materiales/comentarios existentes y se abren sin 404. (Task 2.)

---

### Task 1: Comando, protecciones, usuarios, asignaturas y materiales con ficheros

**Files:**
- Create: `website/demo/__init__.py`, `website/demo/data.py`, `website/demo/seed.py`
- Modify: `website/commands.py` (comando `seed-demo`), `website/__init__.py` (registrarlo si los comandos se registran ahí)
- Test: `tests/test_seed_demo.py`

**Interfaces:**
- Produces: `seed_demo(rng_seed: int = 42) -> dict[str, int]` (claves al menos `users`, `teachers`, `students`, `subjects`, `materials`, `files`); `reset_database() -> None`; `DEMO_PASSWORD = "demo12345"` en `website/demo/data.py`.

- [ ] **Step 1: Tests que fallan**

```python
def test_seed_demo_loads_users_subjects_materials(app): ...
    # CLI seed-demo → exit 0; 15 usuarios @demo.local verificados (1 admin role=0, 4 is_teacher, 10 alumnos);
    # ~10 asignaturas; 36-44 materiales, todos con 1-2 ficheros que existen en disco y pasan validate_upload
def test_demo_password_works_for_login(app, client): ...   # login como un alumno y un profesor con demo12345
def test_refuses_when_users_exist(app): ...                # mensaje exacto, exit ≠ 0, nada cambia
def test_refuses_in_production(app, monkeypatch): ...      # APP_ENV=production → mensaje exacto
def test_reset_requires_confirmation(app): ...             # input "n" → abort, datos intactos
def test_reset_yes_wipes_data_and_uploads(app): ...        # usuario y fichero previos desaparecen; recarga ok
def test_output_lists_accounts_and_password(app): ...      # salida contiene "demo12345" y emails de profesor y alumno
```

- [ ] **Step 2: Ejecutar y ver que fallan.**
- [ ] **Step 3: Implementar.** `reset_database`: borrar filas de todas las tablas de la app (orden respetando FKs o `PRAGMA foreign_keys` + `db.metadata.sorted_tables` en reverso), vaciar el índice FTS y los directorios de `UPLOAD_ROOT`. Ficheros con `uploads._new_stored_name`/`upload_path` (o equivalente público) y `MaterialFile` con `mime` y `size` reales.
- [ ] **Step 4: Suite completa y ruff.**
- [ ] **Step 5: Commit** (`feat(demo): seed-demo command with users, subjects and materials`).

### Task 2: Actividad (valoraciones, favoritos, comentarios, mensajes, notificaciones, moderación)

**Files:**
- Modify: `website/demo/data.py`, `website/demo/seed.py`
- Test: `tests/test_seed_demo.py`

**Interfaces:**
- Consumes: `seed_demo` de Task 1. Servicios `notify_comment`, `notify_hidden`, `notify_new_report` de `website/services/notifications.py`.
- Produces: claves nuevas en el dict de `seed_demo`: `ratings`, `favorites`, `comments`, `messages`, `notifications`, `reports`.

- [ ] **Step 1: Tests que fallan**

```python
def test_seed_creates_activity(app): ...
    # ratings > 0 (sin autovaloración), favorites > 0, comments > 0 con al menos un hilo de ≥2 personas,
    # ≥2 conversaciones con algún mensaje sin leer, ≥1 reporte PENDING, exactamente 1 material is_hidden
def test_notifications_point_to_existing_targets(app, client): ...   # abrir cada notificación de un usuario demo → 302, nunca 404
def test_search_finds_demo_material_without_accents(app, client): ... # login, /explorar?q=<término sin tilde> encuentra el material; el oculto no aparece
def test_seed_is_deterministic(app): ...                              # dos cargas con --reset → mismos títulos y mismos recuentos
```

- [ ] **Step 2: Ejecutar y ver que fallan.**
- [ ] **Step 3: Implementar.** Comentarios creados y notificados con los servicios (no insertar notificaciones a mano). El material oculto lo oculta el admin con `notify_hidden` antes de poner `is_hidden`.
- [ ] **Step 4: Suite completa y ruff.**
- [ ] **Step 5: Commit** (`feat(demo): realistic activity in demo data`).

### Task 3: README y comprobación real

**Files:**
- Modify: `README.md` (sección "Datos de prueba": comando, `--reset`/`--yes`, tabla de cuentas, aviso de no usar en producción; enlace desde "Instalación rápida")

- [ ] **Step 1: README.**
- [ ] **Step 2: Comprobación real** en una copia limpia bajo el scratchpad: instalación según el README, `db upgrade`, `seed-demo`, arrancar y recorrer con Playwright (1280×800) explorar, buscar, un material con ficheros (descargar uno), notificaciones, mensajes y admin/reportes como alumno, profesor y admin; 0 errores de consola. Segundo `seed-demo` → se niega; `seed-demo --reset --yes` → recarga.
- [ ] **Step 3: Suite completa y ruff.**
- [ ] **Step 4: Commit** (`docs: demo data section in README`).
