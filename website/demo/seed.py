"""Carga y borrado de los datos de prueba (ver data.py para el contenido)."""
import mimetypes
import os
import random
import shutil
from datetime import timedelta

from flask import current_app
from sqlalchemy import text
from werkzeug.security import generate_password_hash

from ..extensions import db
from ..models import (
    Course,
    Material,
    MaterialFile,
    MaterialKind,
    Subject,
    User,
    utcnow,
)
from ..services.uploads import KINDS, _new_stored_name, upload_path
from .data import DEMO_DOMAIN, DEMO_PASSWORD, MATERIALS, SUBJECTS, USERS


def reset_database() -> None:
    """Borra todas las filas de la aplicación, el índice de búsqueda y los ficheros subidos."""
    db.session.rollback()
    for table in reversed(db.metadata.sorted_tables):
        db.session.execute(table.delete())
    db.session.execute(text("DELETE FROM material_fts"))
    db.session.execute(text("DELETE FROM sqlite_sequence"))  # ids de nuevo desde 1
    db.session.commit()

    root = current_app.config["UPLOAD_ROOT"]
    for kind in KINDS:
        shutil.rmtree(os.path.join(root, kind), ignore_errors=True)


def _write_file(original_name: str, content: str) -> MaterialFile:
    ext = original_name.rsplit(".", 1)[-1]
    stored_name = _new_stored_name(ext)
    path = upload_path("materials", stored_name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(content.strip() + "\n")
    return MaterialFile(
        stored_name=stored_name,
        original_name=original_name,
        mime=mimetypes.guess_type(original_name)[0] or "text/plain",
        size=os.path.getsize(path),
    )


def seed_demo(rng_seed: int = 42) -> dict[str, int]:
    """Carga usuarios, asignaturas y materiales con ficheros. Devuelve un recuento."""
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
            material.files.append(_write_file(original_name, content))
            files += 1
        db.session.add(material)
    db.session.commit()

    teachers = sum(1 for u in USERS if u[3])
    return {
        "users": len(users), "teachers": teachers,
        "students": len(users) - teachers - 1,
        "subjects": len(subjects), "materials": len(MATERIALS), "files": files,
    }
