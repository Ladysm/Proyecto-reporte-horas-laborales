# SIRME – Sistema de Registro y Monitoreo de Empleados

MVP en **Python + Flask**. Módulos incluidos:

### 1. Autenticación y gestión de usuarios
- Registro de usuarios con roles (Empleado, Gerente, Administrador)
- Inicio y cierre de sesión (login / logout)
- Contraseñas cifradas (hash seguro)
- Control de acceso por rol
- Panel de usuarios (solo Administrador)

### 2. Registro de horas
- Registro manual de entrada, salida y pausas
- Asociación de horas a un proyecto o tarea
- Cálculo automático de horas netas trabajadas
- Historial personal ("Mis registros") con total de horas
- Eliminación de registros propios

---

## 📁 Estructura del proyecto

```
sirme/
├── run.py
├── requirements.txt
├── .gitignore
├── README.md
└── app/
    ├── __init__.py         # App factory (registra los blueprints)
    ├── models.py           # Usuario, Rol, RegistroDeHoras
    ├── auth.py             # Rutas de autenticación
    ├── horas.py            # Rutas de registro de horas
    ├── static/
    │   └── css/style.css
    └── templates/
        ├── base.html
        ├── login.html
        ├── registro.html
        ├── dashboard.html
        ├── usuarios.html
        ├── registrar_hora.html
        └── mis_registros.html
```

---

## 🚀 Cómo ejecutarlo

```bash
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
python run.py
```

Abre **http://localhost:5000** e ingresa con `admin` / `admin123`.

> ⚠️ Si agregas nuevos modelos y ya tenías una base `sirme.db` vieja, bórrala para que se vuelva a crear con las tablas nuevas.

---

## ☁️ Desplegar en Render

- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `gunicorn run:app`

> En producción usa variables de entorno para `SECRET_KEY` y PostgreSQL en lugar de SQLite.

---

## 🔜 Próximos módulos

- Proyectos y tareas (gestionados por el Gerente)
- Reportes y exportación a Excel
