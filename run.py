"""
Punto de entrada de SIRME.
Ejecuta:  python run.py
"""
from app import create_app

app = create_app()

if __name__ == "__main__":
    # debug=True solo para desarrollo
    app.run(debug=True)
