"""
Sistema de Inventario de Activos - Junta de Planificación de Puerto Rico
Backend Flask con conexión a SQL Server
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for
import pyodbc
import os
from datetime import datetime
from werkzeug.utils import secure_filename
import logging
from functools import wraps

# Configuración de la aplicación
app = Flask(__name__)
app.secret_key = 'tu_clave_secreta_aqui'  # CAMBIAR: Usar variable de entorno en producción

# Configuración de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ===== CONFIGURACIÓN DE BASE DE DATOS =====
# IMPORTANTE: Crear un archivo config.py o usar variables de entorno para credenciales
# No incluir credenciales reales en el código fuente

class DatabaseConfig:
    """
    Configuración de la base de datos SQL Server
    INSTRUCCIONES PARA CONFIGURAR CREDENCIALES:
    
    Opción 1 - Variables de entorno (RECOMENDADO):
    1. Crear archivo .env en la raíz del proyecto
    2. Agregar las siguientes líneas:
       DB_SERVER=tu_servidor_sql
       DB_DATABASE=InventarioJP
       DB_USERNAME=tu_usuario
       DB_PASSWORD=tu_contraseña
       DB_DRIVER=ODBC Driver 17 for SQL Server
    
    Opción 2 - Archivo config.py:
    1. Crear archivo config.py
    2. Agregar clase Config con las credenciales
    
    Opción 3 - Azure Key Vault (para producción):
    1. Configurar Key Vault en Azure
    2. Usar Azure SDK para obtener credenciales
    """
    
    # Usar variables de entorno (más seguro)
    SERVER = os.getenv('DB_SERVER', 'localhost\\SQLEXPRESS')  # Cambiar por tu servidor
    DATABASE = os.getenv('DB_DATABASE', 'InventarioJP')
    USERNAME = os.getenv('DB_USERNAME', 'sa')  # Cambiar por tu usuario
    PASSWORD = os.getenv('DB_PASSWORD', '')  # CONFIGURAR: Tu contraseña
    DRIVER = os.getenv('DB_DRIVER', 'ODBC Driver 17 for SQL Server')
    
    @classmethod
    def get_connection_string(cls):
        """Genera la cadena de conexión para SQL Server"""
        return f"""
        DRIVER={{{cls.DRIVER}}};
        SERVER={cls.SERVER};
        DATABASE={cls.DATABASE};
        UID={cls.USERNAME};
        PWD={cls.PASSWORD};
        TrustServerCertificate=yes;
        """

# ===== FUNCIONES DE BASE DE DATOS =====

def get_db_connection():
    """
    Establece conexión con SQL Server
    Returns: Conexión pyodbc o None si falla
    """
    try:
        connection_string = DatabaseConfig.get_connection_string()
        conn = pyodbc.connect(connection_string)
        logger.info("Conexión a SQL Server establecida exitosamente")
        return conn
    except pyodbc.Error as e:
        logger.error(f"Error conectando a SQL Server: {e}")
        return None
    except Exception as e:
        logger.error(f"Error inesperado: {e}")
        return None

def init_database():
    """
    Inicializa la base de datos y crea las tablas necesarias
    """
    conn = get_db_connection()
    if not conn:
        logger.error("No se pudo conectar a la base de datos para inicializar")
        return False
    
    try:
        cursor = conn.cursor()
        
        # Crear tabla de Activos si no existe
        create_activos_table = """
        IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Activos' AND xtype='U')
        CREATE TABLE Activos (
            ID INT IDENTITY(1,1) PRIMARY KEY,
            IDActivo NVARCHAR(50) UNIQUE NOT NULL,
            Descripcion NVARCHAR(255) NOT NULL,
            Categoria NVARCHAR(100) NOT NULL,
            Marca NVARCHAR(100),
            Modelo NVARCHAR(100),
            NumeroSerie NVARCHAR(100),
            Departamento NVARCHAR(100) NOT NULL,
            Responsable NVARCHAR(100) NOT NULL,
            Ubicacion NVARCHAR(150),
            Estado NVARCHAR(50) NOT NULL DEFAULT 'Activo',
            Valor DECIMAL(10,2) NOT NULL DEFAULT 0.00,
            FechaAdquisicion DATE NOT NULL,
            Proveedor NVARCHAR(150),
            Garantia DATE,
            Observaciones NVARCHAR(500),
            FechaCreacion DATETIME DEFAULT GETDATE(),
            FechaModificacion DATETIME DEFAULT GETDATE(),
            UsuarioCreacion NVARCHAR(50) DEFAULT 'Sistema',
            UsuarioModificacion NVARCHAR(50) DEFAULT 'Sistema'
        );
        """
        
        # Crear tabla de Departamentos para lookup
        create_departamentos_table = """
        IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Departamentos' AND xtype='U')
        CREATE TABLE Departamentos (
            ID INT IDENTITY(1,1) PRIMARY KEY,
            Nombre NVARCHAR(100) UNIQUE NOT NULL,
            Descripcion NVARCHAR(255),
            Activo BIT DEFAULT 1,
            FechaCreacion DATETIME DEFAULT GETDATE()
        );
        """
        
        # Crear tabla de Categorías para lookup
        create_categorias_table = """
        IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Categorias' AND xtype='U')
        CREATE TABLE Categorias (
            ID INT IDENTITY(1,1) PRIMARY KEY,
            Nombre NVARCHAR(100) UNIQUE NOT NULL,
            Descripcion NVARCHAR(255),
            Activo BIT DEFAULT 1,
            FechaCreacion DATETIME DEFAULT GETDATE()
        );
        """
        
        # Crear índices para optimizar búsquedas
        create_indexes = """
        IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name='IX_Activos_IDActivo')
        CREATE INDEX IX_Activos_IDActivo ON Activos(IDActivo);
        
        IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name='IX_Activos_Departamento')
        CREATE INDEX IX_Activos_Departamento ON Activos(Departamento);
        
        IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name='IX_Activos_Estado')
        CREATE INDEX IX_Activos_Estado ON Activos(Estado);
        
        IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name='IX_Activos_Categoria')
        CREATE INDEX IX_Activos_Categoria ON Activos(Categoria);
        """
        
        # Ejecutar creación de tablas
        cursor.execute(create_activos_table)
        cursor.execute(create_departamentos_table)
        cursor.execute(create_categorias_table)
        cursor.execute(create_indexes)
        
        # Insertar datos iniciales si las tablas están vacías
        insert_initial_data = """
        -- Insertar departamentos iniciales
        IF NOT EXISTS (SELECT 1 FROM Departamentos)
        BEGIN
            INSERT INTO Departamentos (Nombre, Descripcion) VALUES
            ('Administración', 'Departamento de Administración General'),
            ('Finanzas', 'Departamento de Finanzas y Presupuesto'),
            ('Recursos Humanos', 'Departamento de Recursos Humanos'),
            ('Tecnología', 'Departamento de Tecnología de la Información'),
            ('Operaciones', 'Departamento de Operaciones');
        END
        
        -- Insertar categorías iniciales
        IF NOT EXISTS (SELECT 1 FROM Categorias)
        BEGIN
            INSERT INTO Categorias (Nombre, Descripcion) VALUES
            ('Equipos de Cómputo', 'Computadoras, laptops, tablets, etc.'),
            ('Mobiliario', 'Escritorios, sillas, archivos, etc.'),
            ('Vehículos', 'Automóviles, camiones, motocicletas'),
            ('Equipos de Oficina', 'Impresoras, copiadoras, teléfonos, etc.'),
            ('Equipo Especializado', 'Equipos técnicos específicos');
        END
        """
        
        cursor.execute(insert_initial_data)
        conn.commit()
        
        logger.info("Base de datos inicializada correctamente")
        return True
        
    except pyodbc.Error as e:
        logger.error(f"Error inicializando base de datos: {e}")
        conn.rollback()
        return False
    finally:
        cursor.close()
        conn.close()

# ===== FUNCIONES AUXILIARES =====

def generate_asset_id(categoria):
    """
    Genera un ID único para el activo basado en la categoría
    """
    conn = get_db_connection()
    if not conn:
        return None
    
    try:
        cursor = conn.cursor()
        
        # Obtener prefijo según categoría
        prefijos = {
            'Equipos de Cómputo': 'COMP',
            'Mobiliario': 'MOB',
            'Vehículos': 'VEH',
            'Equipos de Oficina': 'OF',
            'Equipo Especializado': 'ESP'
        }
        
        prefijo = prefijos.get(categoria, 'ACT')
        
        # Obtener el siguiente número secuencial
        cursor.execute("""
            SELECT COUNT(*) + 1 
            FROM Activos 
            WHERE IDActivo LIKE ?
        """, f"{prefijo}-%")
        
        numero = cursor.fetchone()[0]
        nuevo_id = f"{prefijo}-{numero:03d}"
        
        return nuevo_id
        
    except Exception as e:
        logger.error(f"Error generando ID de activo: {e}")
        return None
    finally:
        cursor.close()
        conn.close()

# ===== RUTAS DE LA APLICACIÓN =====

@app.route('/')
def index():
    """Página principal - Formulario de registro"""
    return render_template('index.html')

@app.route('/registros')
def registros():
    """Página de visualización de registros"""
    return render_template('registros.html')

# ===== API ENDPOINTS =====

@app.route('/api/activos', methods=['GET'])
def get_activos():
    """
    Obtiene todos los activos con filtros opcionales
    Query params: departamento, estado, categoria, page, limit
    """
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Error de conexión a base de datos'}), 500
    
    try:
        cursor = conn.cursor()
        
        # Parámetros de filtro
        departamento = request.args.get('departamento')
        estado = request.args.get('estado')
        categoria = request.args.get('categoria')
        page = int(request.args.get('page', 1))
        limit = int(request.args.get('limit', 10))
        search = request.args.get('search', '')
        
        # Construir query con filtros
        where_clauses = []
        params = []
        
        if departamento:
            where_clauses.append("Departamento = ?")
            params.append(departamento)
            
        if estado:
            where_clauses.append("Estado = ?")
            params.append(estado)
            
        if categoria:
            where_clauses.append("Categoria = ?")
            params.append(categoria)
            
        if search:
            where_clauses.append("(IDActivo LIKE ? OR Descripcion LIKE ? OR Responsable LIKE ?)")
            search_param = f"%{search}%"
            params.extend([search_param, search_param, search_param])
        
        where_sql = " WHERE " + " AND ".join(where_clauses) if where_clauses else ""
        
        # Query para contar total de registros
        count_sql = f"SELECT COUNT(*) FROM Activos {where_sql}"
        cursor.execute(count_sql, params)
        total_records = cursor.fetchone()[0]
        
        # Query principal con paginación
        offset = (page - 1) * limit
        main_sql = f"""
        SELECT 
            IDActivo, Descripcion, Categoria, Marca, Modelo, NumeroSerie,
            Departamento, Responsable, Ubicacion, Estado, Valor, 
            FechaAdquisicion, Proveedor, Garantia, Observaciones,
            FechaCreacion, FechaModificacion
        FROM Activos 
        {where_sql}
        ORDER BY FechaCreacion DESC
        OFFSET ? ROWS FETCH NEXT ? ROWS ONLY
        """
        
        params.extend([offset, limit])
        cursor.execute(main_sql, params)
        
        # Convertir resultados a diccionarios
        columns = [column[0] for column in cursor.description]
        activos = []
        
        for row in cursor.fetchall():
            activo = dict(zip(columns, row))
            # Convertir fechas a string para JSON
            if activo['FechaAdquisicion']:
                activo['FechaAdquisicion'] = activo['FechaAdquisicion'].strftime('%Y-%m-%d')
            if activo['Garantia']:
                activo['Garantia'] = activo['Garantia'].strftime('%Y-%m-%d')
            if activo['FechaCreacion']:
                activo['FechaCreacion'] = activo['FechaCreacion'].strftime('%Y-%m-%d %H:%M:%S')
            if activo['FechaModificacion']:
                activo['FechaModificacion'] = activo['FechaModificacion'].strftime('%Y-%m-%d %H:%M:%S')
            
            activos.append(activo)
        
        # Calcular información de paginación
        total_pages = (total_records + limit - 1) // limit
        
        response = {
            'activos': activos,
            'pagination': {
                'current_page': page,
                'total_pages': total_pages,
                'total_records': total_records,
                'limit': limit,
                'has_next': page < total_pages,
                'has_prev': page > 1
            }
        }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Error obteniendo activos: {e}")
        return jsonify({'error': 'Error interno del servidor'}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/activos/<string:id_activo>', methods=['GET'])
def get_activo(id_activo):
    """Obtiene un activo específico por ID"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Error de conexión a base de datos'}), 500
    
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                IDActivo, Descripcion, Categoria, Marca, Modelo, NumeroSerie,
                Departamento, Responsable, Ubicacion, Estado, Valor, 
                FechaAdquisicion, Proveedor, Garantia, Observaciones,
                FechaCreacion, FechaModificacion
            FROM Activos 
            WHERE IDActivo = ?
        """, id_activo)
        
        row = cursor.fetchone()
        if not row:
            return jsonify({'error': 'Activo no encontrado'}), 404
        
        columns = [column[0] for column in cursor.description]
        activo = dict(zip(columns, row))
        
        # Convertir fechas a string para JSON
        if activo['FechaAdquisicion']:
            activo['FechaAdquisicion'] = activo['FechaAdquisicion'].strftime('%Y-%m-%d')
        if activo['Garantia']:
            activo['Garantia'] = activo['Garantia'].strftime('%Y-%m-%d')
        if activo['FechaCreacion']:
            activo['FechaCreacion'] = activo['FechaCreacion'].strftime('%Y-%m-%d %H:%M:%S')
        if activo['FechaModificacion']:
            activo['FechaModificacion'] = activo['FechaModificacion'].strftime('%Y-%m-%d %H:%M:%S')
        
        return jsonify(activo)
        
    except Exception as e:
        logger.error(f"Error obteniendo activo {id_activo}: {e}")
        return jsonify({'error': 'Error interno del servidor'}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/activos', methods=['POST'])
def create_activo():
    """Crea un nuevo activo"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Error de conexión a base de datos'}), 500
    
    try:
        data = request.get_json()
        
        # Validar datos requeridos
        required_fields = ['descripcion', 'categoria', 'departamento', 'responsable', 'valor', 'fechaAdquisicion']
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({'error': f'Campo requerido: {field}'}), 400
        
        # Generar ID único para el activo
        id_activo = generate_asset_id(data['categoria'])
        if not id_activo:
            return jsonify({'error': 'Error generando ID de activo'}), 500
        
        cursor = conn.cursor()
        
        # Insertar nuevo activo
        insert_sql = """
        INSERT INTO Activos (
            IDActivo, Descripcion, Categoria, Marca, Modelo, NumeroSerie,
            Departamento, Responsable, Ubicacion, Estado, Valor, 
            FechaAdquisicion, Proveedor, Garantia, Observaciones,
            UsuarioCreacion
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        
        params = [
            id_activo,
            data['descripcion'],
            data['categoria'],
            data.get('marca', ''),
            data.get('modelo', ''),
            data.get('numeroSerie', ''),
            data['departamento'],
            data['responsable'],
            data.get('ubicacion', ''),
            data.get('estado', 'Activo'),
            float(data['valor']),
            data['fechaAdquisicion'],
            data.get('proveedor', ''),
            data.get('garantia') if data.get('garantia') else None,
            data.get('observaciones', ''),
            'Sistema'  # TODO: Implementar autenticación de usuarios
        ]
        
        cursor.execute(insert_sql, params)
        conn.commit()
        
        logger.info(f"Activo creado exitosamente: {id_activo}")
        
        return jsonify({
            'success': True,
            'message': 'Activo creado exitosamente',
            'id_activo': id_activo
        }), 201
        
    except Exception as e:
        logger.error(f"Error creando activo: {e}")
        conn.rollback()
        return jsonify({'error': 'Error interno del servidor'}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/activos/<string:id_activo>', methods=['PUT'])
def update_activo(id_activo):
    """Actualiza un activo existente"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Error de conexión a base de datos'}), 500
    
    try:
        data = request.get_json()
        cursor = conn.cursor()
        
        # Verificar que el activo existe
        cursor.execute("SELECT 1 FROM Activos WHERE IDActivo = ?", id_activo)
        if not cursor.fetchone():
            return jsonify({'error': 'Activo no encontrado'}), 404
        
        # Construir query de actualización dinámicamente
        update_fields = []
        params = []
        
        updatable_fields = [
            'descripcion', 'categoria', 'marca', 'modelo', 'numeroSerie',
            'departamento', 'responsable', 'ubicacion', 'estado', 'valor',
            'fechaAdquisicion', 'proveedor', 'garantia', 'observaciones'
        ]
        
        for field in updatable_fields:
            if field in data:
                update_fields.append(f"{field.capitalize()} = ?")
                params.append(data[field])
        
        if not update_fields:
            return jsonify({'error': 'No hay campos para actualizar'}), 400
        
        # Agregar campos de auditoría
        update_fields.append("FechaModificacion = GETDATE()")
        update_fields.append("UsuarioModificacion = ?")
        params.append('Sistema')  # TODO: Implementar autenticación de usuarios
        
        # Agregar ID para WHERE clause
        params.append(id_activo)
        
        update_sql = f"""
        UPDATE Activos 
        SET {', '.join(update_fields)}
        WHERE IDActivo = ?
        """
        
        cursor.execute(update_sql, params)
        conn.commit()
        
        logger.info(f"Activo actualizado exitosamente: {id_activo}")
        
        return jsonify({
            'success': True,
            'message': 'Activo actualizado exitosamente'
        })
        
    except Exception as e:
        logger.error(f"Error actualizando activo {id_activo}: {e}")
        conn.rollback()
        return jsonify({'error': 'Error interno del servidor'}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/activos/<string:id_activo>', methods=['DELETE'])
def delete_activo(id_activo):
    """Elimina un activo (soft delete marcando como inactivo)"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Error de conexión a base de datos'}), 500
    
    try:
        cursor = conn.cursor()
        
        # Verificar que el activo existe
        cursor.execute("SELECT 1 FROM Activos WHERE IDActivo = ?", id_activo)
        if not cursor.fetchone():
            return jsonify({'error': 'Activo no encontrado'}), 404
        
        # Soft delete: marcar como "Dado de Baja" en lugar de eliminar
        cursor.execute("""
            UPDATE Activos 
            SET Estado = 'Dado de Baja', 
                FechaModificacion = GETDATE(),
                UsuarioModificacion = ?
            WHERE IDActivo = ?
        """, 'Sistema', id_activo)
        
        conn.commit()
        
        logger.info(f"Activo marcado como dado de baja: {id_activo}")
        
        return jsonify({
            'success': True,
            'message': 'Activo dado de baja exitosamente'
        })
        
    except Exception as e:
        logger.error(f"Error eliminando activo {id_activo}: {e}")
        conn.rollback()
        return jsonify({'error': 'Error interno del servidor'}), 500
    finally:
        cursor.close()
        conn.close()

# ===== ENDPOINTS AUXILIARES =====

@app.route('/api/departamentos', methods=['GET'])
def get_departamentos():
    """Obtiene lista de departamentos activos"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Error de conexión a base de datos'}), 500
    
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT Nombre, Descripcion FROM Departamentos WHERE Activo = 1 ORDER BY Nombre")
        
        departamentos = []
        for row in cursor.fetchall():
            departamentos.append({
                'nombre': row[0],
                'descripcion': row[1]
            })
        
        return jsonify(departamentos)
        
    except Exception as e:
        logger.error(f"Error obteniendo departamentos: {e}")
        return jsonify({'error': 'Error interno del servidor'}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/categorias', methods=['GET'])
def get_categorias():
    """Obtiene lista de categorías activas"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Error de conexión a base de datos'}), 500
    
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT Nombre, Descripcion FROM Categorias WHERE Activo = 1 ORDER BY Nombre")
        
        categorias = []
        for row in cursor.fetchall():
            categorias.append({
                'nombre': row[0],
                'descripcion': row[1]
            })
        
        return jsonify(categorias)
        
    except Exception as e:
        logger.error(f"Error obteniendo categorías: {e}")
        return jsonify({'error': 'Error interno del servidor'}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/estadisticas', methods=['GET'])
def get_estadisticas():
    """Obtiene estadísticas del inventario para reportes"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Error de conexión a base de datos'}), 500
    
    try:
        cursor = conn.cursor()
        
        # Estadísticas por departamento
        cursor.execute("""
            SELECT Departamento, COUNT(*) as Cantidad, SUM(Valor) as ValorTotal
            FROM Activos 
            WHERE Estado != 'Dado de Baja'
            GROUP BY Departamento
            ORDER BY Cantidad DESC
        """)
        
        stats_departamento = []
        for row in cursor.fetchall():
            stats_departamento.append({
                'departamento': row[0],
                'cantidad': row[1],
                'valor_total': float(row[2]) if row[2] else 0
            })
        
        # Estadísticas por estado
        cursor.execute("""
            SELECT Estado, COUNT(*) as Cantidad
            FROM Activos 
            GROUP BY Estado
            ORDER BY Cantidad DESC
        """)
        
        stats_estado = []
        for row in cursor.fetchall():
            stats_estado.append({
                'estado': row[0],
                'cantidad': row[1]
            })
        
        # Estadísticas por categoría
        cursor.execute("""
            SELECT Categoria, COUNT(*) as Cantidad, SUM(Valor) as ValorTotal
            FROM Activos 
            WHERE Estado != 'Dado de Baja'
            GROUP BY Categoria
            ORDER BY ValorTotal DESC
        """)
        
        stats_categoria = []
        for row in cursor.fetchall():
            stats_categoria.append({
                'categoria': row[0],
                'cantidad': row[1],
                'valor_total': float(row[2]) if row[2] else 0
            })
        
        # Total general
        cursor.execute("""
            SELECT 
                COUNT(*) as TotalActivos,
                SUM(Valor) as ValorTotal,
                COUNT(CASE WHEN Estado = 'Activo' THEN 1 END) as ActivosActivos,
                COUNT(CASE WHEN Estado = 'En Mantenimiento' THEN 1 END) as EnMantenimiento
            FROM Activos 
            WHERE Estado != 'Dado de Baja'
        """)
        
        row = cursor.fetchone()
        resumen_general = {
            'total_activos': row[0] if row[0] else 0,
            'valor_total': float(row[1]) if row[1] else 0,
            'activos_activos': row[2] if row[2] else 0,
            'en_mantenimiento': row[3] if row[3] else 0
        }
        
        return jsonify({
            'por_departamento': stats_departamento,
            'por_estado': stats_estado,
            'por_categoria': stats_categoria,
            'resumen_general': resumen_general
        })
        
    except Exception as e:
        logger.error(f"Error obteniendo estadísticas: {e}")
        return jsonify({'error': 'Error interno del servidor'}), 500
    finally:
        cursor.close()
        conn.close()

# ===== RUTA DE SALUD DEL SISTEMA =====

@app.route('/api/health', methods=['GET'])
def health_check():
    """Verifica el estado de la aplicación y conexión a base de datos"""
    try:
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            cursor.fetchone()
            cursor.close()
            conn.close()
            
            return jsonify({
                'status': 'healthy',
                'database': 'connected',
                'timestamp': datetime.now().isoformat()
            })
        else:
            return jsonify({
                'status': 'unhealthy',
                'database': 'disconnected',
                'timestamp': datetime.now().isoformat()
            }), 503
            
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return jsonify({
            'status': 'unhealthy',
            'database': 'error',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 503

# ===== MANEJO DE ERRORES =====

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Recurso no encontrado'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Error interno del servidor'}), 500

# ===== PUNTO DE ENTRADA =====

if __name__ == '__main__':
    # Inicializar base de datos al iniciar la aplicación
    logger.info("Iniciando aplicación...")
    
    if init_database():
        logger.info("Base de datos inicializada correctamente")
    else:
        logger.error("Error inicializando base de datos")
    
    # Configurar para desarrollo o producción
    debug_mode = True  # Forzar debug mode
    port = int(os.getenv('PORT', 5000))
    
    logger.info(f"Iniciando servidor en puerto {port}, debug={debug_mode}")
    app.run(host='0.0.0.0', port=port, debug=debug_mode)