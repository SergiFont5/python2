from datetime import datetime
from extensions import db


class Contacto(db.Model):
    __tablename__ = "contactos"

    id             = db.Column(db.Integer, primary_key=True)
    nombre         = db.Column(db.String(100), nullable=False)
    apellidos      = db.Column(db.String(100), nullable=True)
    empresa        = db.Column(db.String(150), nullable=True)
    email          = db.Column(db.String(150), nullable=True)
    telefono       = db.Column(db.String(30),  nullable=True)
    movil          = db.Column(db.String(30),  nullable=True)
    direccion      = db.Column(db.String(200), nullable=True)
    ciudad         = db.Column(db.String(100), nullable=True)
    codigo_postal  = db.Column(db.String(20),  nullable=True)
    pais           = db.Column(db.String(100), nullable=True)
    notas          = db.Column(db.Text,        nullable=True)
    es_empresa     = db.Column(db.Boolean,     default=False, nullable=False)
    favorito       = db.Column(db.Boolean,     default=False, nullable=False)
    foto           = db.Column(db.String(255), nullable=True)
    fecha_creacion = db.Column(db.DateTime,    default=datetime.utcnow, nullable=False)

    @property
    def nombre_completo(self):
        if self.apellidos:
            return f"{self.nombre} {self.apellidos}"
        return self.nombre

    @property
    def iniciales(self):
        partes = self.nombre_completo.split()
        if len(partes) >= 2:
            return (partes[0][0] + partes[-1][0]).upper()
        return self.nombre[0].upper()
