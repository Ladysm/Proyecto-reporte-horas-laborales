"""
Rutas del modulo de Registro de Horas de SIRME:
- Registrar un nuevo turno (entrada, salida, pausa, proyecto)
- Ver mis registros (historial del empleado)
- Eliminar un registro propio
"""
from datetime import datetime
from flask import (
    Blueprint, render_template, redirect, url_for, flash, request
)
from flask_login import login_required, current_user

from . import db
from .models import RegistroDeHoras

horas_bp = Blueprint("horas", __name__, url_prefix="/horas")


# ---------- Registrar un nuevo turno ----------
@horas_bp.route("/registrar", methods=["GET", "POST"])
@login_required
def registrar():
    if request.method == "POST":
        fecha_txt = request.form.get("fecha", "")
        entrada_txt = request.form.get("hora_entrada", "")
        salida_txt = request.form.get("hora_salida", "")
        pausa_txt = request.form.get("pausa_minutos", "0")
        proyecto = request.form.get("proyecto", "").strip()
        descripcion = request.form.get("descripcion", "").strip()

        errores = []

        # ---- Convertir y validar los datos ----
        try:
            fecha = datetime.strptime(fecha_txt, "%Y-%m-%d").date()
            hora_entrada = datetime.strptime(entrada_txt, "%H:%M").time()
            hora_salida = datetime.strptime(salida_txt, "%H:%M").time()
        except ValueError:
            errores.append("Revisa la fecha y las horas: el formato no es valido.")
            fecha = hora_entrada = hora_salida = None

        try:
            pausa_minutos = int(pausa_txt or 0)
            if pausa_minutos < 0:
                errores.append("La pausa no puede ser negativa.")
        except ValueError:
            errores.append("La pausa debe ser un numero de minutos.")
            pausa_minutos = 0

        # La salida debe ser posterior a la entrada
        if hora_entrada and hora_salida and hora_salida <= hora_entrada:
            errores.append("La hora de salida debe ser posterior a la de entrada.")

        if errores:
            for e in errores:
                flash(e, "danger")
            return render_template("registrar_hora.html")

        # ---- Guardar el registro asociado al usuario logueado ----
        registro = RegistroDeHoras(
            usuario_id=current_user.id,
            fecha=fecha,
            hora_entrada=hora_entrada,
            hora_salida=hora_salida,
            pausa_minutos=pausa_minutos,
            proyecto=proyecto,
            descripcion=descripcion,
        )
        db.session.add(registro)
        db.session.commit()

        flash("Registro guardado correctamente.", "success")
        return redirect(url_for("horas.mis_registros"))

    return render_template("registrar_hora.html")


# ---------- Ver mis registros ----------
@horas_bp.route("/mis-registros")
@login_required
def mis_registros():
    registros = (
        RegistroDeHoras.query
        .filter_by(usuario_id=current_user.id)
        .order_by(RegistroDeHoras.fecha.desc())
        .all()
    )
    total_horas = round(sum(r.horas_trabajadas() for r in registros), 2)
    return render_template(
        "mis_registros.html", registros=registros, total_horas=total_horas
    )


# ---------- Eliminar un registro propio ----------
@horas_bp.route("/eliminar/<int:registro_id>", methods=["POST"])
@login_required
def eliminar(registro_id):
    registro = RegistroDeHoras.query.get_or_404(registro_id)

    # Solo el dueno del registro (o un admin) puede eliminarlo
    if registro.usuario_id != current_user.id and not current_user.es_admin():
        flash("No tienes permiso para eliminar este registro.", "danger")
        return redirect(url_for("horas.mis_registros"))

    db.session.delete(registro)
    db.session.commit()
    flash("Registro eliminado.", "info")
    return redirect(url_for("horas.mis_registros"))
