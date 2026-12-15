"""Comandos de línea de órdenes de la aplicación (flask --app main <comando>)."""
import os

import click
from email_validator import EmailNotValidError, validate_email
from flask import current_app
from sqlalchemy import func
from sqlalchemy.engine import make_url
from werkzeug.security import generate_password_hash

from .demo.data import DEMO_DOMAIN, DEMO_PASSWORD, USERS
from .demo.seed import reset_database, seed_demo
from .extensions import db
from .models import User, utcnow
from .services.retention import purge_expired
from .services.search import reindex_all

MIN_PASSWORD_LENGTH = 8
MAX_EMAIL_LENGTH = 100  # tamaño de la columna user.email


@click.command("create-admin")
@click.option("--email", prompt=True, help="Email del administrador.")
@click.option("--name", default="Admin", show_default=True, help="Nombre.")
@click.option("--surname", default="Admin", show_default=True, help="Apellido.")
@click.password_option(help="Contraseña (se pide por teclado si no se indica).")
def create_admin_command(email, name, surname, password):
    """Crea una cuenta de administrador con la contraseña indicada."""
    if len(password) < MIN_PASSWORD_LENGTH:
        raise click.ClickException(f"Password must be at least {MIN_PASSWORD_LENGTH} characters long")
    email = email.strip().lower()
    try:
        validate_email(email, check_deliverability=False)
    except EmailNotValidError as exc:
        raise click.ClickException(f"Invalid email: {exc}") from None
    if len(email) > MAX_EMAIL_LENGTH:
        raise click.ClickException("Invalid email: it is too long")
    if User.query.filter(func.lower(User.email) == email).first():
        raise click.ClickException("A user with this email already exists")

    admin = User(
        name=name,
        surname=surname,
        email=email,
        password=generate_password_hash(password),
        role=0,
        is_blocked=False,
        email_verified_at=utcnow(),
    )
    db.session.add(admin)
    db.session.commit()
    click.echo(f"Admin {email} created.")


@click.command("reindex-search")
def reindex_search_command():
    """Reconstruye el índice de búsqueda de texto completo."""
    count = reindex_all()
    db.session.commit()
    click.echo(f"Reindexed {count} materials.")


@click.command("purge-data")
def purge_data_command():
    """Borra los datos caducados según la política de retención."""
    result = purge_expired()
    click.echo(f"Registros de acceso: {result['login_records']} · Notificaciones: {result['notifications']}"
               f" · Intentos: {result['throttle']}")


def redact_uri(uri: str) -> str:
    """La URI de la base de datos sin la contraseña, para mostrarla al usuario."""
    return make_url(uri).render_as_string(hide_password=True)


@click.command("seed-demo")
@click.option("--reset", is_flag=True, help="Borra TODOS los datos y ficheros subidos antes de cargar.")
@click.option("--yes", is_flag=True, help="No pedir confirmación con --reset.")
def seed_demo_command(reset, yes):
    """Carga datos de prueba de Ingeniería Informática (solo con la base de datos vacía)."""
    if os.environ.get("APP_ENV", "").lower() == "production":
        raise click.ClickException("seed-demo no se puede usar en producción (APP_ENV=production).")
    if yes and not reset:
        click.echo("--yes solo tiene efecto junto con --reset.")
    if reset:
        if not yes:
            uri = redact_uri(current_app.config["SQLALCHEMY_DATABASE_URI"])
            click.confirm(f"Esto borrará TODOS los datos ({User.query.count()} usuarios) de {uri} "
                          "y los ficheros subidos. ¿Continuar?", abort=True)
        reset_database()
    elif User.query.first() is not None:
        raise click.ClickException(
            "La base de datos ya tiene usuarios. Usa --reset para borrarla y cargar los datos de prueba.")

    counts = seed_demo()
    click.echo(f"Cargados {counts['users']} usuarios ({counts['teachers']} profesores, "
               f"{counts['students']} alumnos, 1 administrador), {counts['subjects']} asignaturas, "
               f"{counts['materials']} materiales y {counts['files']} ficheros.")
    click.echo(f"Actividad: {counts['ratings']} valoraciones, {counts['favorites']} favoritos, "
               f"{counts['comments']} comentarios, {counts['messages']} mensajes, "
               f"{counts['reports']} reportes y {counts['notifications']} avisos.")
    click.echo(f"\nCuentas (contraseña de todas: {DEMO_PASSWORD})")
    for key, name, surname, is_teacher, is_admin, _bio in USERS:
        role = "administrador" if is_admin else "profesor" if is_teacher else "alumno"
        click.echo(f"  {key}@{DEMO_DOMAIN:<11} {role:<13} {name} {surname}")
