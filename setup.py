#!/usr/bin/env python3
"""
Script de inicialización del Sistema de Inventario JP
Ayuda a configurar el entorno y verificar la conexión a la base de datos
"""

import os
import sys
import subprocess
from pathlib import Path

def print_header():
    print("=" * 60)
    print(" SISTEMA DE INVENTARIO - JUNTA DE PLANIFICACIÓN")
    print(" Script de Inicialización")
    print("=" * 60)

def check_python_version():
    """Verificar versión de Python"""
    print("\n📋 Verificando versión de Python...")
    if sys.version_info < (3, 8):
        print("❌ ERROR: Se requiere Python 3.8 o superior")
        print(f"   Versión actual: {sys.version}")
        return False
    print(f"✅ Python {sys.version.split()[0]} - OK")
    return True

def check_dependencies():
    """Verificar e instalar dependencias"""
    print("\n📦 Verificando dependencias...")
    
    requirements_file = Path("requirements.txt")
    if not requirements_file.exists():
        print("❌ ERROR: Archivo requirements.txt no encontrado")
        return False
    
    try:
        print("📥 Instalando dependencias...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencias instaladas correctamente")
        return True
    except subprocess.CalledProcessError:
        print("❌ ERROR: Falló la instalación de dependencias")
        return False

def check_env_file():
    """Verificar archivo de configuración"""
    print("\n🔧 Verificando configuración...")
    
    env_file = Path(".env")
    env_example = Path("env.example")
    
    if not env_file.exists():
        if env_example.exists():
            print("⚠️  Archivo .env no encontrado")
            create_env = input("¿Desea crear .env desde env.example? (s/n): ").lower()
            if create_env == 's':
                env_example.rename(".env")
                print("✅ Archivo .env creado desde env.example")
                print("⚠️  IMPORTANTE: Edite .env con sus credenciales reales")
                return True
            else:
                print("❌ Configuración incompleta")
                return False
        else:
            print("❌ ERROR: No se encontró archivo de configuración")
            return False
    else:
        print("✅ Archivo .env encontrado")
        return True

def check_database_config():
    """Verificar configuración de base de datos"""
    print("\n🗄️  Verificando configuración de base de datos...")
    
    try:
        from dotenv import load_dotenv
        load_dotenv()
        
        required_vars = ['DB_SERVER', 'DB_DATABASE', 'DB_USERNAME', 'DB_PASSWORD']
        missing_vars = []
        
        for var in required_vars:
            if not os.getenv(var):
                missing_vars.append(var)
        
        if missing_vars:
            print(f"❌ Variables faltantes en .env: {', '.join(missing_vars)}")
            print("   Edite el archivo .env con sus credenciales")
            return False
        
        print("✅ Variables de configuración encontradas")
        return True
        
    except ImportError:
        print("❌ ERROR: python-dotenv no instalado")
        return False

def test_database_connection():
    """Probar conexión a la base de datos"""
    print("\n🔌 Probando conexión a base de datos...")
    
    try:
        # Importar después de verificar dependencias
        sys.path.insert(0, '.')
        from app import get_db_connection
        
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            cursor.fetchone()
            cursor.close()
            conn.close()
            print("✅ Conexión a base de datos exitosa")
            return True
        else:
            print("❌ ERROR: No se pudo conectar a la base de datos")
            return False
            
    except Exception as e:
        print(f"❌ ERROR de conexión: {e}")
        print("\nSugerencias:")
        print("1. Verificar que SQL Server esté ejecutándose")
        print("2. Verificar credenciales en .env")
        print("3. Verificar que la base de datos existe")
        print("4. Instalar ODBC Driver 17 for SQL Server")
        return False

def create_directories():
    """Crear estructura de directorios para Flask"""
    print("\n📁 Creando estructura de directorios...")
    
    directories = ['templates', 'static', 'static/images']
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"   📂 {directory}/")
    
    print("✅ Estructura de directorios creada")

def check_flask_structure():
    """Verificar estructura para Flask"""
    print("\n🌶️  Verificando estructura Flask...")
    
    required_files = {
        'templates/': ['index.html', 'registros.html'],
        'static/': ['styles.css', 'registros.css', 'script.js', 'registros.js']
    }
    
    missing_files = []
    
    for directory, files in required_files.items():
        for file in files:
            if not Path(directory + file).exists():
                missing_files.append(directory + file)
    
    if missing_files:
        print("⚠️  Archivos faltantes para Flask:")
        for file in missing_files:
            print(f"   - {file}")
        print("\n📝 Para completar la configuración:")
        print("1. Mover archivos HTML a templates/")
        print("2. Mover archivos CSS/JS a static/")
        print("3. Actualizar rutas en HTML para Flask")
        return False
    else:
        print("✅ Estructura Flask completa")
        return True

def show_next_steps():
    """Mostrar próximos pasos"""
    print("\n🚀 PRÓXIMOS PASOS:")
    print("1. Configurar credenciales en .env")
    print("2. Crear base de datos en SQL Server")
    print("3. Mover archivos HTML/CSS a estructura Flask")
    print("4. Ejecutar: python app.py")
    print("5. Abrir navegador en: http://localhost:5000")
    
    print("\n📖 Documentación:")
    print("- README.md - Documentación completa")
    print("- CONFIGURACION_DATABASE.md - Configuración de BD")

def main():
    """Función principal"""
    print_header()
    
    checks = [
        ("Versión de Python", check_python_version),
        ("Dependencias", check_dependencies),
        ("Archivo de configuración", check_env_file),
        ("Configuración de BD", check_database_config),
        ("Conexión a BD", test_database_connection)
    ]
    
    all_passed = True
    
    for name, check_func in checks:
        if not check_func():
            all_passed = False
    
    # Crear directorios independientemente
    create_directories()
    check_flask_structure()
    
    print("\n" + "=" * 60)
    if all_passed:
        print("🎉 ¡CONFIGURACIÓN COMPLETADA EXITOSAMENTE!")
        print("   El sistema está listo para usar")
    else:
        print("⚠️  CONFIGURACIÓN INCOMPLETA")
        print("   Revisar errores anteriores")
    
    show_next_steps()
    print("=" * 60)

if __name__ == "__main__":
    main()