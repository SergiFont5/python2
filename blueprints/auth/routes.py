import hashlib
import binascii
import os

from werkzeug.utils import secure_filename
from flask import render_template, request, redirect, url_for, flash, current_app
from flask_login import login_user, logout_user, login_required, current_user

from . import auth_bp
from extensions import db
from models.usuario import Usuario


def get_hash_password(password_str: str) -> str:
    salt = os.urandom(16)
    hash_en_bytes = hashlib.sha256(salt + password_str.encode("utf-8")).digest()
    salt_y_hash_en_bytes = salt + hash_en_bytes
    return binascii.hexlify(salt_y_hash_en_bytes).decode("utf-8")


def verificar_password(hash_db_str: str, password_a_comprobar: str) -> bool:
    hash_bd_bytes = binascii.unhexlify(hash_db_str.encode("utf-8"))
    salt_bd = hash_bd_bytes[:16]
    hash_bd = hash_bd_bytes[16:]
    hash_password_a_comprobar = hashlib.sha256(
        salt_bd + password_a_comprobar.encode("utf-8")
    ).digest()
    return hash_bd == hash_password_a_comprobar


def _extension_permitida(nombre_archivo: str) -> bool:
    extensiones = current_app.config.get("ALLOWED_EXTENSIONS", set())
    return "." in nombre_archivo and nombre_archivo.rsplit(".", 1)[1].lower() in extensiones


@auth_bp.route("/login", methods=["GET", "POST"])
def pagina_login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        usuario = Usuario.query.filter_by(email=email).first()
        if usuario and verificar_password(usuario.hash_password, password):
            login_user(usuario)
            return redirect(url_for("pantalla_apps"))

        flash("Email o contraseña incorrectos.", "danger")

    return render_template("auth/login.html")


@auth_bp.route("/registro", methods=["GET", "POST"])
def pagina_registro():
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        password2 = request.form.get("password2", "")

        if password != password2:
            flash("Las contraseñas no coinciden.", "danger")
            return render_template("auth/registro.html")

        if Usuario.query.filter_by(email=email).first():
            flash("Este email ya está registrado.", "danger")
            return render_template("auth/registro.html")

        if Usuario.query.filter_by(nombre_usuario=nombre).first():
            flash("Este nombre de usuario ya está en uso.", "danger")
            return render_template("auth/registro.html")

        hash_password = get_hash_password(password)
        usuario = Usuario(nombre_usuario=nombre, email=email, hash_password=hash_password)
        db.session.add(usuario)
        db.session.commit()

        flash("Cuenta creada correctamente. Inicia sesión.", "success")
        return redirect(url_for("auth.pagina_login"))

    return render_template("auth/registro.html")


@auth_bp.route("/perfil", methods=["GET", "POST"])
@login_required
def perfil():
    if request.method == "POST":
        accion = request.form.get("accion", "")

        if accion == "nombre":
            nuevo_nombre = request.form.get("nombre_usuario", "").strip()
            if not nuevo_nombre:
                flash("El nombre no puede estar vacío.", "danger")
            elif nuevo_nombre != current_user.nombre_usuario and \
                    Usuario.query.filter_by(nombre_usuario=nuevo_nombre).first():
                flash("Ese nombre de usuario ya está en uso.", "danger")
            else:
                current_user.nombre_usuario = nuevo_nombre
                db.session.commit()
                flash("Nombre actualizado correctamente.", "success")

        elif accion == "password":
            password_actual = request.form.get("password_actual", "")
            password_nueva = request.form.get("password_nueva", "")
            password_nueva2 = request.form.get("password_nueva2", "")

            if not verificar_password(current_user.hash_password, password_actual):
                flash("La contraseña actual no es correcta.", "danger")
            elif password_nueva != password_nueva2:
                flash("Las nuevas contraseñas no coinciden.", "danger")
            elif len(password_nueva) < 4:
                flash("La nueva contraseña es demasiado corta.", "danger")
            else:
                current_user.hash_password = get_hash_password(password_nueva)
                db.session.commit()
                flash("Contraseña actualizada correctamente.", "success")

        elif accion == "foto":
            archivo = request.files.get("foto_perfil")
            if archivo and archivo.filename and _extension_permitida(archivo.filename):
                ext = archivo.filename.rsplit(".", 1)[1].lower()
                nombre_foto = secure_filename(f"perfil_{current_user.id}.{ext}")
                carpeta = current_app.config["UPLOAD_FOLDER_PERFILES"]
                # Eliminar foto anterior si existe
                if current_user.foto_perfil:
                    ruta_anterior = os.path.join(carpeta, current_user.foto_perfil)
                    if os.path.exists(ruta_anterior):
                        os.remove(ruta_anterior)
                archivo.save(os.path.join(carpeta, nombre_foto))
                current_user.foto_perfil = nombre_foto
                db.session.commit()
                flash("Foto de perfil actualizada.", "success")
            else:
                flash("Formato de imagen no válido.", "danger")

        return redirect(url_for("auth.perfil"))

    return render_template("auth/perfil.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.pagina_login"))
