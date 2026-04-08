from flask_login import UserMixin
from extensions import db


class Usuario(db.Model, UserMixin):
    id              = db.Column(db.Integer, primary_key=True)
    nombre_usuario  = db.Column(db.String(150), unique=True, nullable=False)
    email           = db.Column(db.String(150), unique=True, nullable=False)
    hash_password   = db.Column(db.String(150), unique=True)
    foto_perfil     = db.Column(db.String(255), nullable=True)

    @property
    def iniciales(self):
        partes = self.nombre_usuario.split()
        if len(partes) >= 2:
            return (partes[0][0] + partes[-1][0]).upper()
        return self.nombre_usuario[0].upper()
