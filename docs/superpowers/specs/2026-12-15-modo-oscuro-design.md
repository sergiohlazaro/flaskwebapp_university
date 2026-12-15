# Modo oscuro — diseño corto

Estado: aprobado por el usuario el 2026-12-15 ("Por navegador, me parece bien así, adelante").

## Intención
Ofrecer un tema oscuro en toda la interfaz para trabajar con poca luz y dar un aspecto actual, sin romper la política de seguridad (CSP estricta) ni la accesibilidad.

## Objetivos
- Selector en la barra superior (icono sol/luna) con un menú de tres opciones: **Claro**, **Oscuro**, **Automático**. Automático sigue `prefers-color-scheme` del sistema o navegador y es el valor inicial.
- La elección se guarda **por navegador** (no por cuenta): funciona sin sesión y no toca la base de datos.
- Sin parpadeo de tema al cargar: el tema se aplica antes de pintar la página.
- Todas las páginas que extienden `base.html` (incluidos admin, mensajería y la página de error) se ven bien en oscuro: sin manchas blancas y con contraste AA (4,5:1 en texto normal).
- En modo Automático, si el usuario cambia el tema del sistema con la página abierta, la página cambia sola.

## No objetivos
- Guardar la preferencia en la cuenta o sincronizarla entre dispositivos.
- Emails (son texto plano).
- Rediseñar la paleta clara existente.

## Antiobjetivos
- JavaScript o estilos inline, `hx-on` o relajar la CSP.
- Un parpadeo blanco visible al navegar en oscuro.
- Que la falta de JavaScript rompa la página: sin JS se ve en tema claro (el actual) y el selector simplemente no hace nada.

## Enfoques considerados
1. **Por navegador (elegido)**: preferencia en `localStorage`; un script propio pequeño cargado de forma síncrona en `<head>` pone `data-bs-theme` en `<html>` antes del primer pintado. Simple, sin migración, funciona en páginas públicas.
2. **Por cuenta**: columna nueva en `User` + migración; se renderiza el atributo en el servidor. Sigue al usuario entre dispositivos, pero no funciona sin sesión y añade migración. Descartado por el usuario.
3. **Solo automático (CSS `prefers-color-scheme`)**: sin selector. Descartado: el usuario no podría elegir.

## Cómo (decisiones)
- Bootstrap 5.3.3 ya soporta `data-bs-theme="light|dark"` en `<html>`; se usa ese mecanismo.
- Nuevo `website/static/js/theme.js` cargado **sin `defer`** en `<head>` (CSP `script-src 'self'` lo permite): lee `localStorage` (clave `theme`, valores `light|dark|auto`; accesos en `try/catch`), resuelve `auto` con `matchMedia`, fija `data-bs-theme`, escucha cambios del sistema y gestiona los clics del menú (`data-theme-value`), marcando la opción activa (`aria-pressed`/`active`) y el icono del botón.
- `app.css`: las variables `--app-*` y las `--bs-*` sobrescritas pasan a tener una versión `[data-bs-theme="dark"]`; los colores fijos (estrellas, insignias, banner de cookies, mensajes propios/ajenos, filtros, badge de notificaciones) se pasan a variables con su valor oscuro.
- Las clases `bg-white` / `text-bg-light` fijas de las plantillas (`partials/navbar.html`, `partials/message_thread.html`, `admin/reports.html`) se sustituyen por `bg-body` / `bg-body-tertiary` / `text-bg-secondary` u otras que respeten el tema.
- Sin JS: `<html>` queda sin atributo y se ve en claro (decisión mía, por simplicidad: el selector no funciona pero la página es usable).

## Verificación
- Tests: el selector aparece en la barra con las tres opciones y etiquetas accesibles; `base.html` carga `theme.js` en `<head>` sin `defer` y antes de las hojas de estilo propias; no hay `style=`/`<script>` inline nuevos; la cabecera CSP no cambia; ninguna plantilla conserva `bg-white`/`text-bg-light`.
- Recorrido con Playwright a 390×844 y 1280×800 en claro y oscuro (explorar, detalle de material, mensajes, notificaciones, admin, login, error 404): sin errores de CSP en consola, sin parpadeo (el atributo está puesto en el primer `DOMContentLoaded`) y comprobación de contraste de los colores nuevos.

## Lo que queda al implementador
Valores exactos de la paleta oscura (respetando AA), el icono concreto y su posición dentro de la barra en móvil.
