import os
import jinja2
from flask import Flask, render_template, redirect, url_for
from flask_login import LoginManager, login_required
from sqlalchemy import text

from extensions import db
from strings_configuracion import StringsConfiguracion
from models.usuario import Usuario


def create_app():
    app = Flask(__name__)
    app.jinja_env.undefined = jinja2.StrictUndefined

    app.config.from_object(StringsConfiguracion)

    # Carpetas de uploads
    app.config["UPLOAD_FOLDER"] = os.path.join(app.root_path, "static", "uploads", "fotos")
    app.config["UPLOAD_FOLDER_PERFILES"] = os.path.join(app.root_path, "static", "uploads", "perfiles")
    app.config["MAX_CONTENT_LENGTH"] = 4 * 1024 * 1024  # 4 MB
    app.config["ALLOWED_EXTENSIONS"] = {"jpg", "jpeg", "png", "gif", "webp"}

    db.init_app(app)

    # Gestor de sesiones
    login_manager = LoginManager(app)
    login_manager.login_view = "auth.pagina_login"

    @login_manager.user_loader
    def cargar_usuario(id_usuario):
        return db.session.get(Usuario, int(id_usuario))

    # Registrar blueprints
    from blueprints.auth import auth_bp
    from blueprints.contactos import contactos_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(contactos_bp)

    # Rutas principales
    @app.route("/")
    @app.route("/home")
    @login_required
    def pantalla_apps():
        return render_template("principal/apps.html")

    @app.errorhandler(404)
    def pagina_error_404(e):
        return render_template("not_found.html"), 404

    # Crear tablas y migrar columnas nuevas
    with app.app_context():
        from models.contacto import Contacto  # noqa: F401
        db.create_all()

        # Añadir columnas nuevas si no existen (migración manual para tablas ya creadas)
        with db.engine.connect() as conn:
            conn.execute(text(
                "ALTER TABLE usuario ADD COLUMN IF NOT EXISTS foto_perfil VARCHAR(255)"
            ))
            conn.execute(text(
                "ALTER TABLE contactos ADD COLUMN IF NOT EXISTS "
                "favorito BOOLEAN NOT NULL DEFAULT FALSE"
            ))
            conn.commit()

        # Crear carpetas de uploads si no existen
        os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
        os.makedirs(app.config["UPLOAD_FOLDER_PERFILES"], exist_ok=True)

    return app
