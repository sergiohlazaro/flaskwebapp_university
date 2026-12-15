import io
import os

from werkzeug.datastructures import FileStorage

from tests.conftest import login, make_user
from website import db
from website.demo.data import DEMO_PASSWORD
from website.demo.seed import reset_database, seed_demo
from website.models import Material, MaterialFile, Subject, User
from website.services.uploads import (
    ALLOWED_MATERIAL_EXTENSIONS,
    upload_path,
    validate_upload,
)

EXISTS_MSG = "La base de datos ya tiene usuarios. Usa --reset para borrarla y cargar los datos de prueba."
PROD_MSG = "seed-demo no se puede usar en producción (APP_ENV=production)."


def invoke(app, *args, **kwargs):
    return app.test_cli_runner().invoke(args=["seed-demo", *args], **kwargs)


def _upload_files(app):
    root = app.config["UPLOAD_ROOT"]
    return [os.path.join(d, f) for d, _, fs in os.walk(root) for f in fs]


def test_seed_demo_loads_users_subjects_materials(app):
    result = invoke(app)
    assert result.exit_code == 0, result.output

    users = User.query.all()
    assert len(users) == 15
    assert all(u.email.endswith("@demo.local") and u.email_verified_at for u in users)
    assert User.query.filter_by(role=0).count() == 1
    assert User.query.filter_by(email="admin@demo.local", role=0).count() == 1
    assert User.query.filter_by(is_teacher=True).count() == 4
    assert User.query.filter_by(role=1, is_teacher=False).count() == 10
    assert Subject.query.count() == 10
    materials = Material.query.all()
    assert 36 <= len(materials) <= 44
    for material in materials:
        assert 1 <= len(material.files) <= 2
        for mfile in material.files:
            path = upload_path("materials", mfile.stored_name)
            assert os.path.getsize(path) == mfile.size
            with open(path, "rb") as fh:
                data = fh.read()
            data.decode("utf-8")
            storage = FileStorage(io.BytesIO(data), filename=mfile.original_name)
            assert validate_upload(storage, ALLOWED_MATERIAL_EXTENSIONS) in {"md", "txt"}
    assert any("Árboles" in m.title for m in materials)
    assert any("Introducción" in m.title for m in materials)
    assert len(_upload_files(app)) == MaterialFile.query.count()


def test_search_index_matches_materials(app):
    from sqlalchemy import text
    seed_demo()
    count = db.session.execute(text("SELECT COUNT(*) FROM material_fts")).scalar_one()
    assert count == Material.query.count()


def test_demo_password_works_for_login(app, client):
    seed_demo()
    assert DEMO_PASSWORD == "demo12345"
    for email in ("lucia.fernandez@demo.local", "elena.marin@demo.local"):
        login(client, email, password=DEMO_PASSWORD)
        assert client.get("/cuenta").status_code == 200
        client.post("/logout")
        assert client.get("/cuenta").status_code == 302


def test_refuses_when_users_exist(app):
    make_user("real@example.com")
    result = invoke(app)
    assert result.exit_code != 0
    assert EXISTS_MSG in result.output
    assert User.query.count() == 1
    assert Material.query.count() == 0


def test_second_run_refuses_without_changes(app):
    assert invoke(app).exit_code == 0
    names = sorted(os.path.basename(p) for p in _upload_files(app))
    result = invoke(app)
    assert result.exit_code != 0
    assert EXISTS_MSG in result.output
    assert User.query.count() == 15
    assert sorted(os.path.basename(p) for p in _upload_files(app)) == names


def test_refuses_in_production(app, monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    result = invoke(app, "--reset", "--yes")
    assert result.exit_code != 0
    assert PROD_MSG in result.output
    assert User.query.count() == 0


def test_reset_requires_confirmation(app):
    make_user("real@example.com")
    result = invoke(app, "--reset", input="n\n")
    assert result.exit_code != 0
    assert User.query.filter_by(email="real@example.com").count() == 1
    assert User.query.count() == 1


def test_reset_yes_wipes_data_and_uploads(app):
    make_user("real@example.com")
    for kind in ("materials", "messages", "avatars"):
        d = os.path.join(app.config["UPLOAD_ROOT"], kind)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "viejo.txt"), "w") as fh:
            fh.write("x")
    result = invoke(app, "--reset", "--yes")
    assert result.exit_code == 0, result.output
    assert User.query.filter_by(email="real@example.com").count() == 0
    assert User.query.count() == 15
    assert not [p for p in _upload_files(app) if p.endswith("viejo.txt")]
    assert len(_upload_files(app)) == MaterialFile.query.count()


def test_reset_confirmation_yes_proceeds(app):
    make_user("real@example.com")
    result = invoke(app, "--reset", input="y\n")
    assert result.exit_code == 0, result.output
    assert User.query.count() == 15


def test_reset_database_is_idempotent_on_empty(app):
    reset_database()
    reset_database()
    assert User.query.count() == 0


def test_output_lists_accounts_and_password(app):
    result = invoke(app)
    assert "demo12345" in result.output
    assert "elena.marin@demo.local" in result.output
    assert "lucia.fernandez@demo.local" in result.output
    assert "admin@demo.local" in result.output
