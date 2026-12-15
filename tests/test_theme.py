import re
from pathlib import Path

import pytest

from tests.conftest import login, make_user


def test_theme_script_loaded_in_head_before_styles(client):
    html = client.get("/").get_data(as_text=True)
    head = html.split("</head>")[0]
    tag = re.search(r'<script\b[^>]*js/theme\.js[^>]*>', head)
    assert tag, "theme.js must be loaded in <head>"
    assert "defer" not in tag.group(0) and "async" not in tag.group(0)
    assert tag.start() < head.index('rel="stylesheet"')


@pytest.mark.parametrize("logged_in", [False, True])
def test_theme_toggle_in_navbar(app, client, logged_in):
    if logged_in:
        make_user("t@example.com")
        login(client, "t@example.com")
    html = client.get("/sobre").get_data(as_text=True)
    assert 'aria-label="Cambiar tema"' in html
    for value, label in (("light", "Claro"), ("dark", "Oscuro"), ("auto", "Automático")):
        assert re.search(
            rf'<button type="button" class="dropdown-item[^"]*" data-theme-value="{value}"[^>]*>.*?{label}',
            html,
            re.DOTALL,
        )


def test_theme_js_served_and_uses_expected_key(client):
    r = client.get("/static/js/theme.js")
    assert r.status_code == 200
    js = r.get_data(as_text=True)
    for needle in ("localStorage", "theme", "prefers-color-scheme", "data-bs-theme"):
        assert needle in js


ROOT = Path(__file__).resolve().parent.parent
HARDCODED_LIGHT = ("bg-white", "bg-light", "text-bg-light", "btn-light", "navbar-light")


def test_no_hardcoded_light_classes_in_templates():
    offenders = []
    for path in (ROOT / "website" / "templates").rglob("*.html"):
        text = path.read_text(encoding="utf-8")
        for cls in HARDCODED_LIGHT:
            if re.search(rf'(?<![\w-]){re.escape(cls)}(?![\w-])', text):
                offenders.append(f"{path.name}: {cls}")
    assert not offenders, offenders


def _css():
    return (ROOT / "website" / "static" / "css" / "app.css").read_text(encoding="utf-8")


def _blocks(css, selector):
    return re.findall(re.escape(selector) + r"\s*\{(.*?)\}", css, re.DOTALL)


def test_app_css_defines_dark_palette():
    blocks = _blocks(_css(), '[data-bs-theme="dark"]')
    assert blocks, 'app.css needs a [data-bs-theme="dark"] block'
    body = "\n".join(blocks)
    for var in ("--app-bg", "--app-surface", "--app-border", "--app-text", "--app-muted",
                "--app-primary", "--app-badge-bg", "--bs-primary-rgb", "--bs-link-color"):
        assert re.search(rf"{re.escape(var)}\s*:", body), var


def test_app_css_has_no_raw_colors_outside_variable_blocks():
    css = _css()
    for selector in (":root", '[data-bs-theme="dark"]'):
        for block in _blocks(css, selector):
            css = css.replace(block, "")
    assert not re.findall(r"#[0-9a-fA-F]{3,8}\b", css)


def test_app_css_dark_overrides_secondary_and_danger_buttons():
    css = _css()
    body = "\n".join(_blocks(css, '[data-bs-theme="dark"] .btn-outline-secondary'))
    assert body, 'app.css needs a [data-bs-theme="dark"] .btn-outline-secondary rule'
    for var in ("--bs-btn-color", "--bs-btn-border-color", "--bs-btn-hover-bg", "--bs-btn-active-bg"):
        assert re.search(rf"{re.escape(var)}\s*:", body), var
    assert _blocks(css, '[data-bs-theme="dark"] .btn-outline-danger')
    assert "--app-btn-secondary-hover-bg" in "\n".join(_blocks(css, '[data-bs-theme="dark"]'))


def _norm(css):
    return re.sub(r"\s+", " ", css)


def test_thread_card_header_and_footer_keep_surface_background():
    css = _norm(_css())
    assert re.search(
        r"\.thread-card > \.card-header, \.thread-card > \.card-footer \{[^}]*background: var\(--app-surface\)", css
    )


def test_dark_info_toast_close_button_is_not_inverted():
    css = _norm(_css())
    assert re.search(r'\[data-bs-theme="dark"\] \.text-bg-primary \.btn-close \{[^}]*filter: none', css)


def test_admin_reports_target_badge_differs_from_reason_badge():
    path = Path(__file__).resolve().parent.parent / "website/templates/admin/reports.html"
    badges = re.findall(r'<span class="(badge [^"]*)">', path.read_text(encoding="utf-8"))
    assert len(badges) >= 2
    assert "badge text-bg-secondary" == badges[0]
    assert badges[1] == "badge bg-body-tertiary text-body-emphasis"


def test_readme_structure_lists_theme_js():
    readme = (Path(__file__).resolve().parent.parent / "README.md").read_text(encoding="utf-8")
    assert "js/theme.js" in readme
