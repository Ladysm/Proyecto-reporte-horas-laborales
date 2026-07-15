"""
Rutas de autenticacion de SIRME:
- Registro de usuarios
- Inicio de sesion (login)
- Cierre de sesion (logout)
- Dashboard protegido
"""
from functools import wraps
from flask import (
    Blueprint, render_template, redirect, url_for, flash, request, abort
)
from flask_login import (
    login_user, logout_user, login_required, current_user
)

from . import db
from .models import Usuario, Rol

auth_bp = Blueprint("auth", __name__)


# ---------- Decorador para restringir por rol ----------
def rol_requerido(*roles):
    def decorador(f):
        @wraps(f)
        def envoltura(*args, **kwargs):
            if not current_user.is_authenticated:
                return redirect(url_for("auth.login"))
            if current_user.rol not in roles:
                abort(403)  # acceso prohibido
            return f(*args, **kwargs)
        return envoltura
    return decorador


# ---------- Pagina de inicio ----------
@auth_bp.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("auth.dashboard"))
    return redirect(url_for("auth.login"))


# ---------- Registro ----------
@auth_bp.route("/registro", methods=["GET", "POST"])
def registro():
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        username = request.form.get("username", "").strip()
        correo = request.form.get("correo", "").strip().lower()
        password = request.form.get("password", "")
        password2 = request.form.get("password2", "")
        rol = request.form.get("rol", Rol.EMPLEADO)

        # ---- Validaciones ----
        errores = []
        if not nombre or not username or not correo or not password:
            errores.append("Todos los campos son obligatorios.")
        if password != password2:
            errores.append("Las contrasenas no coinciden.")
        if len(password) < 6:
            errores.append("La contrasena debe tener al menos 6 caracteres.")
        if Usuario.query.filter_by(username=username).first():
            errores.append("Ese nombre de usuario ya esta en uso.")
        if Usuario.query.filter_by(correo=correo).first():
            errores.append("Ese correo ya esta registrado.")
        if rol not in Rol.LISTA:
            rol = Rol.EMPLEADO

        if errores:
            for e in errores:
                flash(e, "danger")
            return render_template("registro.html", roles=Rol.LISTA)

        # ---- Crear usuario ----
        nuevo = Usuario(nombre=nombre, username=username, correo=correo, rol=rol)
        nuevo.set_password(password)
        db.session.add(nuevo)
        db.session.commit()

        flash("Cuenta creada con exito. Ya puedes iniciar sesion.", "success")
        return redirect(url_for("auth.login"))

    return render_template("registro.html", roles=Rol.LISTA)


# ---------- Login ----------
@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("auth.dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        recordar = bool(request.form.get("recordar"))

        usuario = Usuario.query.filter_by(username=username).first()

        if usuario is None or not usuario.check_password(password):
            flash("Usuario o contrasena incorrectos.", "danger")
            return render_template("login.html")

        if not usuario.activo:
            flash("Tu cuenta esta desactivada. Contacta al administrador.", "warning")
            return render_template("login.html")

        login_user(usuario, remember=recordar)
        flash(f"Bienvenido(a), {usuario.nombre}!", "success")
        return redirect(url_for("auth.dashboard"))

    return render_template("login.html")


# ---------- Logout ----------
@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Sesion cerrada correctamente.", "info")
    return redirect(url_for("auth.login"))


# ---------- Dashboard (protegido) ----------
@auth_bp.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html")


# ---------- Panel solo para administradores ----------
@auth_bp.route("/usuarios")
@rol_requerido(Rol.ADMINISTRADOR)
def lista_usuarios():
    usuarios = Usuario.query.order_by(Usuario.fecha_creacion.desc()).all()
    return render_template("usuarios.html", usuarios=usuarios)
