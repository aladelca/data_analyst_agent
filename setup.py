#!/usr/bin/env python
"""
Script de configuración inicial para Data Analyst Agent
"""
import os
import sys
import django
from django.core.management import execute_from_command_line

def setup_project():
    """Configura el proyecto Django inicial"""
    print("🚀 Configurando Data Analyst Agent...")
    
    # Configurar Django
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'data_analyst_agent.settings')
    django.setup()
    
    # Crear migraciones
    print("📝 Creando migraciones...")
    execute_from_command_line(['manage.py', 'makemigrations'])
    
    # Aplicar migraciones
    print("🗄️ Aplicando migraciones...")
    execute_from_command_line(['manage.py', 'migrate'])
    
    # Crear directorios necesarios
    print("📁 Creando directorios...")
    os.makedirs('media/datasets', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    os.makedirs('staticfiles', exist_ok=True)
    
    print("✅ Configuración completada!")
    print("\n📋 Próximos pasos:")
    print("1. Edita el archivo .env y configura tu OPENAI_API_KEY")
    print("2. Crea un superusuario: python manage.py createsuperuser")
    print("3. Ejecuta el servidor: python manage.py runserver")
    print("4. Visita http://localhost:8000")

if __name__ == '__main__':
    setup_project()