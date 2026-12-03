"""Ejecuta la verificación completa: python verificar.py"""
import subprocess
import sys

PASOS = (['makemigrations'], ['migrate'], ['check'], ['test', 'api'])

for paso in PASOS:
    print(f"\n>>> manage.py {' '.join(paso)}", flush=True)
    if subprocess.run([sys.executable, 'manage.py', *paso]).returncode != 0:
        sys.exit(f"Falló el paso: {' '.join(paso)}")

print('\nVerificación completa sin errores.')
