# Modo oscuro Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Tema Claro / Oscuro / Automático elegible desde la barra superior, guardado por navegador, sin parpadeo y sin relajar la CSP.

**Architecture:** Bootstrap 5.3.3 `data-bs-theme` en `<html>`, fijado por un script propio síncrono en `<head>` que lee `localStorage`; la paleta propia de `app.css` pasa a variables con valores para `[data-bs-theme="dark"]`.

**Tech Stack:** Flask/Jinja2, Bootstrap 5.3.3 + Bootstrap Icons 1.11.3 (CDN con SRI), JS sin dependencias, pytest, Playwright (Node, Chromium preinstalado).

**Spec:** `docs/superpowers/specs/2026-12-15-modo-oscuro-design.md`

## Global Constraints

- CSP sin cambios: nada de `<script>` o `style=` inline, ni `hx-on`; `tests/test_layout.py::test_templates_have_no_inline_styles_or_scripts` y `test_security_headers_present` deben seguir pasando.
- Clave de `localStorage`: `theme`; valores: `light`, `dark`, `auto`; valor por defecto (ausente o inválido): `auto`. Todos los accesos a `localStorage` en `try/catch` (si falla → `auto`, sin error en consola).
- Atributo resultante en `<html>`: `data-bs-theme="light"` o `"dark"` (nunca `auto`).
- Textos del selector (español): botón `aria-label="Cambiar tema"`; opciones "Claro" (`bi-sun-fill`), "Oscuro" (`bi-moon-stars-fill`), "Automático" (`bi-circle-half`); cada opción es un `<button type="button" class="dropdown-item" data-theme-value="light|dark|auto">`.
- El selector se ve con y sin sesión iniciada (un único `partials/theme_toggle.html` incluido fuera de los bloques `{% if current_user.is_authenticated %}` de la barra).
- Contraste AA (≥ 4,5:1) del texto normal y de enlaces sobre su fondo en oscuro.
- Comandos: `/home/user/venv-flask/bin/python -m pytest -q -W error::ResourceWarning` (base 511 passed) y `/home/user/venv-flask/bin/ruff check .`.

## Review Focus

- `localStorage` bloqueado o con un valor basura (`"purple"`) → la página carga en tema del sistema sin error en consola. (Task 1: test JS con Playwright en Task 3.)
- Cambio del tema del sistema con la página abierta en modo Automático → la página cambia; en Claro/Oscuro explícito → no cambia. (Task 3.)
- Contenido cargado por htmx (paginación de Explorar, valoración, favoritos, informes) en oscuro hereda el tema sin manchas blancas. (Task 3.)
- Navegación entre páginas en oscuro → sin destello claro: `data-bs-theme` ya es `dark` antes de pintar (comprobar el atributo en el primer `DOMContentLoaded`). (Task 3.)
- Barra colapsada en móvil (390 px) → el selector es alcanzable y su menú no se sale de la pantalla. (Task 3.)

---

### Task 1: Script de tema y selector en la barra

**Files:**
- Create: `website/static/js/theme.js`, `website/templates/partials/theme_toggle.html`
- Modify: `website/templates/base.html` (cargar `theme.js` en `<head>`, sin `defer`, **antes** de las `<link rel="stylesheet">`), `website/templates/partials/navbar.html` (incluir el selector)
- Test: `tests/test_theme.py`

**Interfaces:**
- Produces: atributo `data-bs-theme` en `<html>`; botones `[data-theme-value]`; el botón del selector lleva `data-theme-toggle` y su icono `data-theme-icon` (Task 3 los usa en Playwright).

- [ ] **Step 1: Tests que fallan** (`tests/test_theme.py`)

```python
def test_theme_script_loaded_in_head_before_styles(client): ...
    # GET /: en <head>, el <script src=".../js/theme.js"> aparece antes del primer <link rel="stylesheet"> y no lleva defer/async
@pytest.mark.parametrize("logged_in", [False, True])
def test_theme_toggle_in_navbar(app, client, logged_in): ...
    # aria-label="Cambiar tema" y los tres data-theme-value light/dark/auto con textos "Claro", "Oscuro", "Automático"
def test_theme_js_served_and_uses_expected_key(client): ...
    # GET /static/js/theme.js → 200, contiene "localStorage", "theme", "prefers-color-scheme", "data-bs-theme"
```

- [ ] **Step 2: Ejecutar y ver que fallan.** `pytest tests/test_theme.py -v` → FAIL.
- [ ] **Step 3: Implementar.** `theme.js` (IIFE, `"use strict"`): `read()` → valor válido o `"auto"`; `resolve(v)` → `light|dark` con `matchMedia("(prefers-color-scheme: dark)")`; `apply(v)` fija `document.documentElement.dataset.bsTheme`; escucha `change` de `matchMedia` solo si el valor guardado es `auto`; en `DOMContentLoaded` engancha los clics de `[data-theme-value]` (guardar, aplicar, marcar `active` + `aria-pressed="true"` en la opción elegida, cambiar la clase del icono del botón a la de la opción). Selector: dropdown de Bootstrap (`dropdown-menu-end`).
- [ ] **Step 4: Suite completa y ruff** (comandos de Global Constraints).
- [ ] **Step 5: Commit** (`feat(ui): theme switcher (light/dark/auto) stored per browser`).

### Task 2: Paleta oscura y plantillas sin colores fijos

**Files:**
- Modify: `website/static/css/app.css`, `website/templates/partials/navbar.html` (`bg-white`), `website/templates/partials/message_thread.html` (`bg-white` ×2), `website/templates/admin/reports.html` (`text-bg-light`), y cualquier otra plantilla que el grep del test encuentre
- Test: `tests/test_theme.py`

**Interfaces:**
- Consumes: `data-bs-theme` de Task 1.

- [ ] **Step 1: Tests que fallan**

```python
def test_no_hardcoded_light_classes_in_templates(): ...
    # ninguna plantilla bajo website/templates contiene las clases bg-white, bg-light, text-bg-light, btn-light, navbar-light
def test_app_css_defines_dark_palette(): ...
    # app.css contiene un bloque [data-bs-theme="dark"] que redefine --app-bg, --app-surface, --app-border, --app-text, --app-muted, --app-primary, --app-badge-bg, --bs-primary-rgb, --bs-link-color
def test_app_css_has_no_raw_colors_outside_variable_blocks(): ...
    # fuera de los bloques :root y [data-bs-theme="dark"], app.css no usa literales #rrggbb/#rgb ni "#fff" (todo vía var(--...))
```

- [ ] **Step 2: Ejecutar y ver que fallan.**
- [ ] **Step 3: Implementar.** Mover los colores fijos de `app.css` (estrellas `.rating-star`, insignias, `.unread-dot`, banner de cookies, etiquetas de filtros, `.message-own`/`.message-other`, botones primarios) a variables `--app-*` en `:root` con su valor oscuro en `[data-bs-theme="dark"]`. Sustituir las clases fijas por `bg-body` / `bg-body-tertiary` / `text-bg-secondary` (o equivalentes que respeten el tema). Valores oscuros a elección del implementador con contraste AA; anotarlos en el informe con la razón de contraste calculada.
- [ ] **Step 4: Suite completa y ruff.**
- [ ] **Step 5: Commit** (`feat(ui): dark palette and theme-aware templates`).

### Task 3: Verificación en navegador, README y cierre

**Files:**
- Modify: `README.md` (una línea en "Qué se puede hacer" sobre el modo oscuro)
- Create (solo scratchpad, no se commitea): script Playwright y capturas

- [ ] **Step 1: Recorrido Playwright** con el servidor en un puerto libre y BD temporal, a 390×844 y 1280×800, con `colorScheme` `light` y `dark`:
  - Páginas: `/`, `/login`, `/explorar` (+ paginación htmx), detalle de material (valoración y favorito por htmx), `/mensajes` (conversación), `/notificaciones`, `/admin/reportes`, una 404.
  - Comprobar: 0 errores de consola/CSP; `data-bs-theme` correcto en el primer `DOMContentLoaded` (sin destello); elegir "Oscuro" persiste al navegar y al recargar; "Automático" sigue `page.emulateMedia({colorScheme})` en caliente y "Claro"/"Oscuro" no; `localStorage` con `"purple"` → tema del sistema sin errores; con `localStorage` lanzando (inyectar `Object.defineProperty(window, "localStorage", {get(){throw new Error()}})` con `addInitScript`) → carga sin errores; en 390 px el selector es alcanzable tras abrir la barra.
  - Contraste: calcular con `getComputedStyle` la razón texto/fondo de `body`, enlaces, `.text-secondary`, `.card` y `.btn-primary` en oscuro → todas ≥ 4,5.
- [ ] **Step 2: README** — añadir el modo oscuro a la lista de funciones.
- [ ] **Step 3: Suite completa y ruff.**
- [ ] **Step 4: Commit** (`docs: mention dark mode in README`); listar en el informe los resultados del recorrido y las capturas.
