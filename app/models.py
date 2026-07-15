"""
Modelos de datos de SIRME.
- Usuario y Rol (modulo de autenticacion)
- RegistroDeHoras (modulo de registro de horas)
"""
from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from . import db


class Rol:
    """Roles disponibles en el sistema (constantes)."""
    EMPLEADO = "Empleado"
    GERENTE = "Gerente"
    ADMINISTRADOR = "Administrador"

    LISTA = [EMPLEADO, GERENTE, ADMINISTRADOR]


class Usuario(UserMixin, db.Model):
    __tablename__ = "usuarios"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(120), nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False)
    correo = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    rol = db.Column(db.String(20), nullable=False, default=Rol.EMPLEADO)
    activo = db.Column(db.Boolean, default=True)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)

    # Relacion: un usuario tiene muchos registros de horas
    registros = db.relationship(
        "RegistroDeHoras", backref="usuario", lazy=True,
        cascade="all, delete-orphan"
    )

    # ---- Manejo seguro de contrasenas ----
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    # ---- Ayudas de rol ----
    def es_admin(self):
        return self.rol == Rol.ADMINISTRADOR

    def es_gerente(self):
        return self.rol == Rol.GERENTE

    def __repr__(self):
        return f"<Usuario {self.username} ({self.rol})>"


class RegistroDeHoras(db.Model):
    __tablename__ = "registros_horas"

    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=False)

    fecha = db.Column(db.Date, nullable=False)
    hora_entrada = db.Column(db.Time, nullable=False)
    hora_salida = db.Column(db.Time, nullable=False)
    pausa_minutos = db.Column(db.Integer, default=0)   # tiempo de descanso en minutos
    proyecto = db.Column(db.String(120))               # proyecto o tarea asociada
    descripcion = db.Column(db.String(255))            # nota opcional

    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)

    def horas_trabajadas(self):
        """Calcula las horas netas trabajadas (descontando las pausas)."""
        inicio = datetime.combine(self.fecha, self.hora_entrada)
        fin = datetime.combine(self.fecha, self.hora_salida)
        total_minutos = (fin - inicio).total_seconds() / 60
        total_minutos -= (self.pausa_minutos or 0)
        if total_minutos < 0:
            total_minutos = 0
        return round(total_minutos / 60, 2)

    def __repr__(self):
        return f"<RegistroDeHoras {self.fecha} usuario={self.usuario_id}>"
