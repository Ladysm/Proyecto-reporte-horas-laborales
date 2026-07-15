"""
SIRME - Sistema de Registro y Monitoreo de Empleados
Fabrica de la aplicacion Flask (app factory).
"""
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

# Extensiones (se inicializan dentro de create_app)
db = SQLAlchemy()
login_manager = LoginManager()


def create_app():
    app = Flask(__name__)

    # ---- Configuracion basica ----
    app.config["SECRET_KEY"] = "cambia-esta-clave-en-produccion"
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///sirme.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # ---- Inicializar extensiones ----
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Por favor inicia sesion para continuar."
    login_manager.login_message_category = "warning"

    # ---- Cargar usuario para Flask-Login ----
    from .models import Usuario

    @login_manager.user_loader
    def load_user(user_id):
        return Usuario.query.get(int(user_id))

    # ---- Registrar rutas (blueprints) ----
    from .auth import auth_bp
    from .horas import horas_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(horas_bp)

    # ---- Crear tablas y usuario admin por defecto ----
    with app.app_context():
        db.create_all()
        crear_admin_por_defecto()

    return app


def crear_admin_por_defecto():
    """Crea un usuario administrador inicial si no existe ninguno."""
    from .models import Usuario, Rol
    if Usuario.query.filter_by(rol=Rol.ADMINISTRADOR).first() is None:
        admin = Usuario(
            nombre="Administrador",
            username="admin",
            correo="admin@sirme.com",
            rol=Rol.ADMINISTRADOR,
        )
        admin.set_password("admin123")  # cambiala tras el primer ingreso
        db.session.add(admin)
        db.session.commit()
        print(">> Usuario admin creado (usuario: admin / clave: admin123)")
