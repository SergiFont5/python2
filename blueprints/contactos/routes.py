import os
from werkzeug.utils import secure_filename
from flask import (
    render_template, request, redirect, url_for, flash, current_app
)
from flask_login import login_required

from . import contactos_bp
from extensions import db
from models.contacto import Contacto


def _extension_permitida(nombre_archivo: str) -> bool:
    extensiones = current_app.config.get("ALLOWED_EXTENSIONS", set())
    return "." in nombre_archivo and nombre_archivo.rsplit(".", 1)[1].lower() in extensiones


def _guardar_foto(archivo, id_contacto: int) -> str | None:
    """Guarda la foto subida y devuelve el nombre de archivo, o None si no hay foto."""
    if archivo and archivo.filename and _extension_permitida(archivo.filename):
        ext = archivo.filename.rsplit(".", 1)[1].lower()
        nombre = secure_filename(f"contacto_{id_contacto}.{ext}")
        ruta = os.path.join(current_app.config["UPLOAD_FOLDER"], nombre)
        archivo.save(ruta)
        return nombre
    return None


@contactos_bp.route("/")
@login_required
def lista_contactos():
    q = request.args.get("q", "").strip()
    vista = request.args.get("vista", "kanban")  # kanban | lista
    solo_favoritos = request.args.get("favoritos", "") == "1"

    consulta = Contacto.query

    if solo_favoritos:
        consulta = consulta.filter_by(favorito=True)

    if q:
        filtro = (
            Contacto.nombre.ilike(f"%{q}%")
            | Contacto.apellidos.ilike(f"%{q}%")
            | Contacto.empresa.ilike(f"%{q}%")
            | Contacto.email.ilike(f"%{q}%")
        )
        consulta = consulta.filter(filtro)

    contactos = consulta.order_by(Contacto.nombre).all()

    return render_template(
        "contactos/lista.html",
        contactos=contactos,
        q=q,
        vista=vista,
        solo_favoritos=solo_favoritos,
    )


@contactos_bp.route("/<int:id>/favorito", methods=["POST"])
@login_required
def toggle_favorito(id):
    contacto = db.get_or_404(Contacto, id)
    contacto.favorito = not contacto.favorito
    db.session.commit()
    # Redirigir de vuelta conservando parámetros de la página anterior
    return redirect(request.referrer or url_for("contactos.lista_contactos"))


@contactos_bp.route("/nuevo", methods=["GET", "POST"])
@login_required
def nuevo_contacto():
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        if not nombre:
            flash("El nombre es obligatorio.", "danger")
            return render_template("contactos/formulario.html", contacto=None)

        contacto = Contacto(
            nombre=nombre,
            apellidos=request.form.get("apellidos", "").strip() or None,
            empresa=request.form.get("empresa", "").strip() or None,
            email=request.form.get("email", "").strip() or None,
            telefono=request.form.get("telefono", "").strip() or None,
            movil=request.form.get("movil", "").strip() or None,
            direccion=request.form.get("direccion", "").strip() or None,
            ciudad=request.form.get("ciudad", "").strip() or None,
            codigo_postal=request.form.get("codigo_postal", "").strip() or None,
            pais=request.form.get("pais", "").strip() or None,
            notas=request.form.get("notas", "").strip() or None,
            es_empresa=bool(request.form.get("es_empresa")),
        )
        db.session.add(contacto)
        db.session.flush()  # obtener el ID antes de guardar la foto

        archivo = request.files.get("foto")
        nombre_foto = _guardar_foto(archivo, contacto.id)
        if nombre_foto:
            contacto.foto = nombre_foto

        db.session.commit()
        flash("Contacto creado correctamente.", "success")
        return redirect(url_for("contactos.lista_contactos"))

    return render_template("contactos/formulario.html", contacto=None)


@contactos_bp.route("/<int:id>/editar", methods=["GET", "POST"])
@login_required
def editar_contacto(id):
    contacto = db.get_or_404(Contacto, id)

    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        if not nombre:
            flash("El nombre es obligatorio.", "danger")
            return render_template("contactos/formulario.html", contacto=contacto)

        contacto.nombre = nombre
        contacto.apellidos = request.form.get("apellidos", "").strip() or None
        contacto.empresa = request.form.get("empresa", "").strip() or None
        contacto.email = request.form.get("email", "").strip() or None
        contacto.telefono = request.form.get("telefono", "").strip() or None
        contacto.movil = request.form.get("movil", "").strip() or None
        contacto.direccion = request.form.get("direccion", "").strip() or None
        contacto.ciudad = request.form.get("ciudad", "").strip() or None
        contacto.codigo_postal = request.form.get("codigo_postal", "").strip() or None
        contacto.pais = request.form.get("pais", "").strip() or None
        contacto.notas = request.form.get("notas", "").strip() or None
        contacto.es_empresa = bool(request.form.get("es_empresa"))

        archivo = request.files.get("foto")
        nombre_foto = _guardar_foto(archivo, contacto.id)
        if nombre_foto:
            if contacto.foto:
                ruta_anterior = os.path.join(current_app.config["UPLOAD_FOLDER"], contacto.foto)
                if os.path.exists(ruta_anterior):
                    os.remove(ruta_anterior)
            contacto.foto = nombre_foto

        db.session.commit()
        flash("Contacto actualizado correctamente.", "success")
        return redirect(url_for("contactos.lista_contactos"))

    return render_template("contactos/formulario.html", contacto=contacto)


@contactos_bp.route("/<int:id>/eliminar", methods=["POST"])
@login_required
def eliminar_contacto(id):
    contacto = db.get_or_404(Contacto, id)

    if contacto.foto:
        ruta_foto = os.path.join(current_app.config["UPLOAD_FOLDER"], contacto.foto)
        if os.path.exists(ruta_foto):
            os.remove(ruta_foto)

    db.session.delete(contacto)
    db.session.commit()
    flash("Contacto eliminado.", "success")
    return redirect(url_for("contactos.lista_contactos"))
