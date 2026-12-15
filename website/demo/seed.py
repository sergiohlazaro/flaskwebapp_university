"""Carga y borrado de los datos de prueba (ver data.py para el contenido)."""
import mimetypes
import os
import random
import shutil
from datetime import timedelta

import click
from flask import current_app
from sqlalchemy import text
from werkzeug.security import generate_password_hash

from ..extensions import db
from ..models import (
    Comment,
    Course,
    Favorite,
    Material,
    MaterialFile,
    MaterialKind,
    Message,
    Notification,
    Rating,
    Report,
    ReportReason,
    ReportStatus,
    ReportTarget,
    Subject,
    User,
    utcnow,
)
from ..services.notifications import notify_comment, notify_hidden, notify_new_report
from ..services.uploads import KINDS, _new_stored_name, upload_path
from .data import (
    AUTHOR,
    CONVERSATIONS,
    DEMO_DOMAIN,
    DEMO_PASSWORD,
    MATERIALS,
    REPORTS,
    SUBJECTS,
    THREADS,
    USERS,
)

STAR_WEIGHTS = [(1, 1), (2, 2), (3, 6), (4, 12), (5, 14)]  # (estrellas, peso)


def reset_database() -> None:
    """Borra todas las filas de la aplicación, el índice de búsqueda y los ficheros subidos."""
    db.session.rollback()
    for table in reversed(db.metadata.sorted_tables):
        db.session.execute(table.delete())
    db.session.execute(text("DELETE FROM material_fts"))
    db.session.execute(text("DELETE FROM sqlite_sequence"))  # ids de nuevo desde 1
    db.session.commit()

    root = current_app.config["UPLOAD_ROOT"]
    failures = []
    for kind in KINDS:
        path = os.path.join(root, kind)
        try:
            shutil.rmtree(path)
        except FileNotFoundError:
            pass
        except OSError as exc:
            failures.append(f"{path}: {exc}")
    if failures:
        raise click.ClickException(
            "La base de datos se ha vaciado, pero no se pudieron borrar los ficheros subidos:\n  "
            + "\n  ".join(failures))


def _write_file(original_name: str, content: str, written: list) -> MaterialFile:
    ext = original_name.rsplit(".", 1)[-1]
    stored_name = _new_stored_name(ext)
    path = upload_path("materials", stored_name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    written.append(path)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(content.strip() + "\n")
    return MaterialFile(
        stored_name=stored_name,
        original_name=original_name,
        mime=mimetypes.guess_type(original_name)[0] or "text/plain",
        size=os.path.getsize(path),
    )


def _after(rng, start, now, min_hours=1, max_hours=72):
    """Instante plausible posterior a `start` y anterior a `now`."""
    when = start + timedelta(hours=rng.randint(min_hours, max_hours), minutes=rng.randint(0, 59))
    return max(start, min(when, now - timedelta(minutes=rng.randint(5, 60))))


def _stamp_notifications(since_id, when, rng, now):
    """Fecha los avisos nuevos con la del evento; los de más de dos días se leen a veces."""
    for note in Notification.query.filter(Notification.id > since_id):
        note.created_at = when
        if now - when > timedelta(days=2) and rng.random() < 0.6:
            note.read_at = when + timedelta(hours=rng.randint(1, 20))


def _last_notification_id():
    return db.session.scalar(db.select(db.func.coalesce(db.func.max(Notification.id), 0)))


def _seed_ratings_and_favorites(rng, now, users, materials):
    members = [u for k, u in users.items() if k != "admin"]  # alumnos y profesores
    stars, weights = zip(*STAR_WEIGHTS, strict=True)
    ratings = favorites = 0
    for material in materials.values():
        candidates = [u for u in members if u is not material.author]
        for user in rng.sample(candidates, rng.randint(2, 7)):
            db.session.add(Rating(user_id=user.id, material_id=material.id, created_at=_after(
                rng, material.created_at, now, 1, 24 * 20), stars=rng.choices(stars, weights)[0]))
            ratings += 1
    for user in members:
        chosen = [m for m in materials.values() if m.author is not user]
        for material in rng.sample(chosen, rng.randint(2, 6)):
            db.session.add(Favorite(user_id=user.id, material_id=material.id, created_at=_after(
                rng, material.created_at, now, 1, 24 * 25)))
            favorites += 1
    return ratings, favorites


def _seed_comments(rng, now, users, materials):
    comments = {}
    for prefix, thread in THREADS:
        material = _find(materials, prefix)
        when = material.created_at
        for author_key, body in thread:
            when = _after(rng, when, now, 2, 36)
            since = _last_notification_id()
            author_id = material.author_id if author_key == AUTHOR else users[author_key].id
            comment = Comment(material_id=material.id, author_id=author_id, body=body,
                              created_at=when)
            db.session.add(comment)
            db.session.flush()
            notify_comment(comment)
            db.session.flush()
            _stamp_notifications(since, when, rng, now)
            comments[(material.id, author_key)] = comment
    return comments


def _find(materials, prefix):
    return next(m for title, m in materials.items() if title.startswith(prefix))


def _seed_moderation(rng, now, users, materials, comments):
    admin = users["admin"]
    reports = 0
    hidden_at = now
    for reporter_key, prefix, reason, details, comment_ref, status in REPORTS:
        material = _find(materials, prefix)
        if comment_ref:
            target_type, item = ReportTarget.COMMENT, comments[(material.id, comment_ref[0])]
            if not item.body.startswith(comment_ref[1]):
                raise ValueError(f"El reporte apunta a un comentario inexistente: {comment_ref!r}")
        else:
            target_type, item = ReportTarget.MATERIAL, material
        reported_at = min(_after(rng, item.created_at, now, 12, 24 * 5), now - timedelta(hours=3))
        if status == "pending":  # los pendientes son recientes
            reported_at = max(reported_at, now - timedelta(days=rng.randint(1, 3), hours=rng.randint(0, 12)))
        report = Report(reporter=users[reporter_key], target_type=target_type, target_id=item.id,
                        reason=ReportReason[reason], details=details, created_at=reported_at)
        since = _last_notification_id()
        db.session.add(report)
        db.session.flush()
        notify_new_report(report)
        db.session.flush()
        _stamp_notifications(since, reported_at, rng, now)
        if status == "resolved":
            resolved_at = min(reported_at + timedelta(hours=rng.randint(2, 20)), now - timedelta(hours=1))
            since = _last_notification_id()
            notify_hidden(target_type, item, admin)  # antes de ocultar
            db.session.flush()
            _stamp_notifications(since, resolved_at, rng, now)
            item.is_hidden = True
            report.status, report.resolved_by, report.resolved_at = ReportStatus.RESOLVED, admin, resolved_at
            hidden_at = resolved_at
        reports += 1
    return reports, hidden_at


def _seed_messages(rng, now, users, hidden_at):
    count = 0
    for key_a, key_b, lines, unread in CONVERSATIONS:
        when = now - timedelta(days=rng.randint(1, 6), hours=rng.randint(0, 12))
        if "admin" in (key_a, key_b):  # el aviso del admin llega después de ocultar el material
            when = max(when, hidden_at + timedelta(minutes=30))
        for i, (sender, content) in enumerate(lines):
            when = min(when + timedelta(minutes=rng.randint(3, 240)), now - timedelta(minutes=5))
            receiver = key_b if sender == key_a else key_a
            is_unread = i >= len(lines) - unread
            db.session.add(Message(
                sender=users[sender], receiver=users[receiver], content=content, created_at=when,
                read_at=None if is_unread else when + timedelta(minutes=rng.randint(1, 90))))
            count += 1
    return count


def seed_demo(rng_seed: int = 42) -> dict[str, int]:
    """Carga usuarios, materiales con ficheros y su actividad. Devuelve un recuento.

    Si algo falla se deshace la transacción y se borran los ficheros escritos.
    """
    written: list[str] = []
    try:
        return _seed_all(rng_seed, written)
    except BaseException:
        db.session.rollback()
        for path in written:
            try:
                os.unlink(path)
            except OSError:
                pass
        raise


def _seed_all(rng_seed: int, written: list) -> dict[str, int]:
    rng = random.Random(rng_seed)
    now = utcnow()
    password_hash = generate_password_hash(DEMO_PASSWORD)

    users = {}
    for key, name, surname, is_teacher, is_admin, bio in USERS:
        users[key] = User(
            name=name, surname=surname, email=f"{key}@{DEMO_DOMAIN}", bio=bio,
            password=password_hash, role=0 if is_admin else 1, is_teacher=is_teacher,
            email_verified_at=now,
            created_at=now - timedelta(days=rng.randint(120, 150)),
        )
    subjects = {name: Subject(name=name) for name in SUBJECTS}
    db.session.add_all([*users.values(), *subjects.values()])

    files = 0
    for item in MATERIALS:
        created = now - timedelta(days=item["days_ago"], hours=rng.randint(0, 23),
                                  minutes=rng.randint(0, 59))
        material = Material(
            title=item["title"], description=item["description"],
            subject=subjects[item["subject"]], course=Course(item["course"]),
            kind=MaterialKind(item["kind"]), author=users[item["author"]],
            created_at=created,
        )
        for original_name, content in item["files"]:
            material.files.append(_write_file(original_name, content, written))
            files += 1
        db.session.add(material)
    db.session.flush()
    by_title = {m.title: m for m in db.session.scalars(db.select(Material))}

    ratings, favorites = _seed_ratings_and_favorites(rng, now, users, by_title)
    comments = _seed_comments(rng, now, users, by_title)
    reports, hidden_at = _seed_moderation(rng, now, users, by_title, comments)
    messages = _seed_messages(rng, now, users, hidden_at)
    db.session.commit()

    teachers = sum(1 for u in USERS if u[3])
    return {
        "users": len(users), "teachers": teachers,
        "students": len(users) - teachers - 1,
        "subjects": len(subjects), "materials": len(MATERIALS), "files": files,
        "ratings": ratings, "favorites": favorites, "comments": Comment.query.count(),
        "messages": messages, "notifications": Notification.query.count(), "reports": reports,
    }
