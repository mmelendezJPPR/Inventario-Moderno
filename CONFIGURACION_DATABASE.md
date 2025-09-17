# Archivo de configuración para credenciales de base de datos
# INSTRUCCIONES DE CONFIGURACIÓN:

# ===== OPCIÓN 1: VARIABLES DE ENTORNO (RECOMENDADO) =====
# Crear archivo .env en la raíz del proyecto con:

# DB_SERVER=tu_servidor_sql_server
# DB_DATABASE=InventarioJP
# DB_USERNAME=tu_usuario_sql
# DB_PASSWORD=tu_contraseña_sql
# DB_DRIVER=ODBC Driver 17 for SQL Server

# ===== OPCIÓN 2: ARCHIVO CONFIG.PY =====
# Crear archivo config.py con la siguiente estructura:

"""
class Config:
    # Configuración de SQL Server
    DB_SERVER = 'localhost\\SQLEXPRESS'  # Cambiar por tu servidor
    DB_DATABASE = 'InventarioJP'
    DB_USERNAME = 'sa'  # Cambiar por tu usuario
    DB_PASSWORD = 'tu_contraseña_aquí'  # IMPORTANTE: Cambiar por tu contraseña
    DB_DRIVER = 'ODBC Driver 17 for SQL Server'
    
    # Configuración de Flask
    SECRET_KEY = 'tu_clave_secreta_muy_segura_aquí'
    
class DevelopmentConfig(Config):
    DEBUG = True
    
class ProductionConfig(Config):
    DEBUG = False
"""

# ===== CONFIGURACIÓN DE SQL SERVER =====
# 1. Instalar SQL Server Express (si no está instalado)
# 2. Habilitar autenticación mixta (Windows + SQL Server)
# 3. Crear usuario para la aplicación:
#    - CREATE LOGIN [inventario_user] WITH PASSWORD = 'password_seguro123!'
#    - USE InventarioJP
#    - CREATE USER [inventario_user] FOR LOGIN [inventario_user]
#    - ALTER ROLE db_datareader ADD MEMBER [inventario_user]
#    - ALTER ROLE db_datawriter ADD MEMBER [inventario_user]
#    - ALTER ROLE db_ddladmin ADD MEMBER [inventario_user]

# ===== INSTALACIÓN DE DEPENDENCIAS =====
# pip install -r requirements.txt

# ===== DRIVERS ODBC REQUERIDOS =====
# Descargar e instalar ODBC Driver 17 for SQL Server desde:
# https://docs.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server

# ===== EJECUCIÓN DE LA APLICACIÓN =====
# python app.py

# ===== ESTRUCTURA DE CARPETAS RECOMENDADA =====
# Inventario-JP/
# ├── app.py
# ├── requirements.txt
# ├── config.py (crear con credenciales)
# ├── .env (crear con variables de entorno)
# ├── templates/
# │   ├── index.html
# │   └── registros.html
# ├── static/
# │   ├── styles.css
# │   ├── registros.css
# │   ├── script.js
# │   └── registros.js
# └── images/
#     ├── JP_V2.png
#     ├── JPlogo.png
#     └── GobiernoPR.png