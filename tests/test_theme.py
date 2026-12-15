import re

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
