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


def _plant_upload(app):
    d = os.path.join(app.config["UPLOAD_ROOT"], "materials")
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, "real.txt")
    with open(path, "w") as fh:
        fh.write("datos reales")
    return path


def test_refuses_in_production(app, monkeypatch):
    make_user("real@example.com")
    planted = _plant_upload(app)
    monkeypatch.setenv("APP_ENV", "production")
    result = invoke(app, "--reset", "--yes")
    assert result.exit_code != 0
    assert PROD_MSG in result.output
    assert User.query.filter_by(email="real@example.com").count() == 1
    assert User.query.count() == 1
    assert os.path.exists(planted)


def test_reset_requires_confirmation(app):
    make_user("real@example.com")
    planted = _plant_upload(app)
    result = invoke(app, "--reset", input="n\n")
    assert result.exit_code != 0
    assert User.query.filter_by(email="real@example.com").count() == 1
    assert User.query.count() == 1
    assert os.path.exists(planted)


def test_reset_prompt_shows_user_count_and_database(app):
    make_user("real@example.com")
    result = invoke(app, "--reset", input="n\n")
    assert "TODOS los datos (1 usuarios) de sqlite" in result.output
    assert "y los ficheros subidos. ¿Continuar?" in result.output


def test_redact_uri_hides_password():
    from website.commands import redact_uri
    shown = redact_uri("postgresql://app:s3cret@db.example.com/prod")
    assert "s3cret" not in shown
    assert "db.example.com" in shown


def test_yes_without_reset_prints_hint(app):
    result = invoke(app, "--yes")
    assert result.exit_code == 0, result.output
    assert "--yes solo tiene efecto junto con --reset." in result.output
    assert User.query.count() == 15


def test_reset_reports_upload_deletion_failure(app, monkeypatch):
    import shutil

    from website.demo import seed as seed_module
    make_user("real@example.com")
    real_rmtree = shutil.rmtree

    def failing(path, *args, **kwargs):
        if path.endswith("materials"):
            raise PermissionError("denegado")
        return real_rmtree(path, *args, **kwargs)

    _plant_upload(app)
    monkeypatch.setattr(seed_module.shutil, "rmtree", failing)
    result = invoke(app, "--reset", "--yes")
    assert result.exit_code != 0
    assert "no se pudieron borrar los ficheros subidos" in result.output
    assert "materials" in result.output


def test_failed_seed_leaves_no_orphan_files(app, monkeypatch):
    from website.demo import seed as seed_module

    def boom(*args, **kwargs):
        raise RuntimeError("fallo simulado")

    monkeypatch.setattr(seed_module, "_seed_messages", boom)
    try:
        seed_demo()
    except RuntimeError as exc:
        assert "fallo simulado" in str(exc)
    else:
        raise AssertionError("seed_demo debía fallar")
    assert _upload_files(app) == []
    assert User.query.count() == 0
    assert Material.query.count() == 0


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


# ---------------------------------------------------------------- actividad (Task 2)

def test_seed_creates_activity(app):
    from sqlalchemy import func, select

    from website.models import (
        Comment,
        Favorite,
        Message,
        Notification,
        Rating,
        Report,
        ReportStatus,
    )

    counts = seed_demo()
    for key in ("ratings", "favorites", "comments", "messages", "notifications", "reports"):
        assert counts[key] > 0, key
    assert counts["ratings"] == Rating.query.count()
    assert counts["comments"] == Comment.query.count()
    assert counts["notifications"] == Notification.query.count()

    own = db.session.scalar(select(func.count()).select_from(Rating).join(
        Material, Material.id == Rating.material_id).where(Material.author_id == Rating.user_id))
    assert own == 0
    own_fav = db.session.scalar(select(func.count()).select_from(Favorite).join(
        Material, Material.id == Favorite.material_id).where(Material.author_id == Favorite.user_id))
    assert own_fav == 0

    thread = db.session.execute(
        select(Comment.material_id).group_by(Comment.material_id)
        .having(func.count(func.distinct(Comment.author_id)) >= 2)).first()
    assert thread is not None

    pairs = {frozenset((m.sender_id, m.receiver_id)) for m in Message.query.all()}
    unread_pairs = {frozenset((m.sender_id, m.receiver_id)) for m in Message.query.filter(
        Message.read_at.is_(None))}
    assert len(pairs) >= 2 and len(unread_pairs) >= 2
    assert all(m.file_stored_name is None for m in Message.query.all())

    assert Report.query.filter_by(status=ReportStatus.PENDING).count() >= 1
    assert Material.query.filter_by(is_hidden=True).count() == 1
    kinds = {n.kind for n in Notification.query.all()}
    assert {"comment_on_material", "reply_in_thread", "content_hidden", "new_report"} <= kinds


def _aware(dt):
    from datetime import UTC

    return dt if dt.tzinfo else dt.replace(tzinfo=UTC)


def test_activity_timestamps_are_plausible(app):
    from website.models import (
        Comment,
        Favorite,
        Message,
        Notification,
        Rating,
        Report,
        utcnow,
    )

    seed_demo()
    now = utcnow()
    for model in (Comment, Rating, Favorite, Notification, Message, Report):
        for row in model.query.all():
            assert _aware(row.created_at) <= now, model
    for model in (Rating, Favorite):
        for row in model.query.all():
            material, user = db.session.get(Material, row.material_id), db.session.get(User, row.user_id)
            assert _aware(row.created_at) >= _aware(material.created_at)
            assert _aware(row.created_at) >= _aware(user.created_at)
    last = {}
    for comment in Comment.query.order_by(Comment.id).all():
        material = db.session.get(Material, comment.material_id)
        assert _aware(comment.created_at) >= _aware(material.created_at)
        assert _aware(comment.created_at) >= last.get(comment.material_id, _aware(material.created_at))
        last[comment.material_id] = _aware(comment.created_at)
    for msg in Message.query.all():
        assert msg.read_at is None or _aware(msg.read_at) >= _aware(msg.created_at)
    for note in Notification.query.all():
        assert note.read_at is None or _aware(note.created_at) <= _aware(note.read_at) <= now
    for report in Report.query.all():
        if report.resolved_at:
            assert _aware(report.created_at) <= _aware(report.resolved_at) <= now


def test_unread_messages_are_a_trailing_run_from_one_sender(app):
    seed_demo()
    from website.models import Message

    for user_a, user_b in {tuple(sorted((m.sender_id, m.receiver_id))) for m in Message.query.all()}:
        msgs = Message.query.filter(
            ((Message.sender_id == user_a) & (Message.receiver_id == user_b))
            | ((Message.sender_id == user_b) & (Message.receiver_id == user_a))
        ).order_by(Message.created_at, Message.id).all()
        flags = [m.read_at is None for m in msgs]
        first = flags.index(True) if True in flags else len(flags)
        assert all(flags[first:]), "unread messages must be a trailing run"
        assert len({m.sender_id for m in msgs[first:]}) <= 1


def test_admin_message_comes_after_hiding(app):
    from website.models import Message, Report

    seed_demo()
    resolved = Report.query.filter(Report.resolved_at.isnot(None)).one()
    admin = User.query.filter_by(email="admin@demo.local").one()
    for msg in Message.query.filter_by(sender_id=admin.id):
        assert _aware(msg.created_at) >= _aware(resolved.resolved_at)


def test_comment_threads_are_coherent_with_authorship(app):
    from website.demo.data import MATERIALS, THREADS
    from website.models import Comment

    author_of = {m["title"]: m["author"] for m in MATERIALS}
    author_lines = set()
    for prefix, thread in THREADS:
        title = next(t for t in author_of if t.startswith(prefix))
        for key, body in thread:
            assert key == "@autor" or key != author_of[title], (prefix, key)
            if key == "@autor":
                author_lines.add(body)
    seed_demo()
    for comment in Comment.query.all():
        material = db.session.get(Material, comment.material_id)
        if comment.author_id == material.author_id:
            assert comment.body in author_lines, comment.body


def test_notifications_point_to_existing_targets(app):
    from website.models import Comment, Notification

    seed_demo()
    for note in Notification.query.all():
        assert db.session.get(Material, note.material_id) is not None
        if note.comment_id:
            comment = db.session.get(Comment, note.comment_id)
            assert comment is not None and comment.material_id == note.material_id
    for user in User.query.all():
        client = app.test_client()
        assert login(client, user.email, DEMO_PASSWORD).status_code == 200
        for note in Notification.query.filter_by(user_id=user.id).all():
            response = client.get(f"/notificaciones/{note.id}/abrir")
            assert response.status_code in (302, 303), (user.email, note.id, response.status_code)


def test_search_finds_demo_material_without_accents(app, client):
    seed_demo()
    login(client, "sara.molina@demo.local", DEMO_PASSWORD)
    html = client.get("/explorar?q=arboles").get_data(as_text=True)
    assert "Árboles AVL" in html
    html = client.get("/explorar?q=introduccion").get_data(as_text=True)
    assert "Introducción a Python" in html
    hidden = Material.query.filter_by(is_hidden=True).one()
    word = hidden.title.split()[-1].strip("()")  # "extraordinaria"
    html = client.get(f"/explorar?q={word}").get_data(as_text=True)
    assert hidden.title not in html


def test_seed_is_deterministic(app):
    from website.models import Comment, Favorite, Message, Notification, Rating, Report

    def snapshot(counts):
        titles = sorted(m.title for m in Material.query.all())
        hidden = [m.title for m in Material.query.filter_by(is_hidden=True)]
        rows = [model.query.count() for model in (Rating, Favorite, Comment, Message, Notification, Report)]
        title = {m.id: m.title for m in Material.query.all()}
        who = {u.id: u.email for u in User.query.all()}
        pairs = (
            sorted((who[c.author_id], title[c.material_id], c.body) for c in Comment.query.all()),
            sorted((who[r.user_id], title[r.material_id], r.stars) for r in Rating.query.all()),
            sorted((who[f.user_id], title[f.material_id]) for f in Favorite.query.all()),
            sorted((who[m.sender_id], who[m.receiver_id], m.content, m.read_at is None)
                   for m in Message.query.all()),
        )
        return titles, hidden, rows, pairs, counts

    first = snapshot(seed_demo())
    reset_database()
    second = snapshot(seed_demo())
    assert first == second


def test_cli_summary_mentions_activity(app):
    result = invoke(app)
    assert result.exit_code == 0, result.output
    assert "valoraciones" in result.output and "comentarios" in result.output
