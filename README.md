# Sistema de Inventario de Activos - Junta de Planificación de Puerto Rico

## 📋 Descripción
Sistema web para la gestión de inventario de activos de la Junta de Planificación de Puerto Rico, desarrollado con Flask y SQL Server.

## 🏗️ Arquitectura
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Backend**: Python Flask
- **Base de Datos**: SQL Server
- **Conexión DB**: pyodbc

## 📁 Estructura del Proyecto
```
Inventario-JP/
├── app.py                      # Aplicación principal Flask
├── requirements.txt            # Dependencias Python
├── config.py                   # Configuración (crear)
├── .env                        # Variables de entorno (crear)
├── CONFIGURACION_DATABASE.md   # Instrucciones de configuración
├── env.example                 # Ejemplo de variables de entorno
├── templates/                  # Plantillas HTML para Flask
│   ├── index.html              # Formulario de registro
│   └── registros.html          # Vista de registros
├── static/                     # Archivos estáticos para Flask
│   ├── styles.css              # Estilos para index.html
│   ├── registros.css           # Estilos para registros.html
│   ├── script.js               # JavaScript para index.html
│   └── registros.js            # JavaScript para registros.html
└── images/                     # Imágenes del sistema
    ├── JP_V2.png
    ├── JPlogo.png
    └── GobiernoPR.png
```

## 🔧 Configuración del Entorno

### 1. Prerrequisitos
- Python 3.8+
- SQL Server Express o superior
- ODBC Driver 17 for SQL Server

### 2. Instalación de Dependencias
```bash
pip install -r requirements.txt
```

### 3. Configuración de Base de Datos

#### Opción A: Variables de Entorno (Recomendado)
1. Copiar `env.example` como `.env`
2. Completar con las credenciales reales:
```env
DB_SERVER=localhost\SQLEXPRESS
DB_DATABASE=InventarioJP
DB_USERNAME=tu_usuario
DB_PASSWORD=tu_contraseña
DB_DRIVER=ODBC Driver 17 for SQL Server
```

#### Opción B: Archivo config.py
Crear archivo `config.py` con las credenciales:
```python
class Config:
    DB_SERVER = 'localhost\\SQLEXPRESS'
    DB_DATABASE = 'InventarioJP'
    DB_USERNAME = 'tu_usuario'
    DB_PASSWORD = 'tu_contraseña'
    DB_DRIVER = 'ODBC Driver 17 for SQL Server'
    SECRET_KEY = 'tu_clave_secreta'
```

### 4. Configuración de SQL Server
1. Crear base de datos `InventarioJP`
2. Crear usuario para la aplicación:
```sql
CREATE LOGIN [inventario_user] WITH PASSWORD = 'password_seguro123!'
USE InventarioJP
CREATE USER [inventario_user] FOR LOGIN [inventario_user]
ALTER ROLE db_datareader ADD MEMBER [inventario_user]
ALTER ROLE db_datawriter ADD MEMBER [inventario_user]
ALTER ROLE db_ddladmin ADD MEMBER [inventario_user]
```

## 🚀 Ejecución

### Desarrollo
```bash
python app.py
```
La aplicación estará disponible en: http://localhost:5000

### Producción
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

## 📊 API Endpoints

### Activos
- `GET /api/activos` - Listar activos con filtros y paginación
- `GET /api/activos/<id>` - Obtener activo específico
- `POST /api/activos` - Crear nuevo activo
- `PUT /api/activos/<id>` - Actualizar activo
- `DELETE /api/activos/<id>` - Dar de baja activo

### Catálogos
- `GET /api/departamentos` - Listar departamentos
- `GET /api/categorias` - Listar categorías

### Reportes
- `GET /api/estadisticas` - Estadísticas del inventario

### Sistema
- `GET /api/health` - Estado de la aplicación

## 🗃️ Esquema de Base de Datos

### Tabla Activos
```sql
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
```

## 🔐 Seguridad
- ✅ Validación de datos de entrada
- ✅ Parametrized queries (prevención de SQL injection)
- ✅ Logging de operaciones
- ✅ Soft delete en lugar de eliminación física
- ⚠️ Autenticación de usuarios (pendiente implementar)
- ⚠️ Autorización por roles (pendiente implementar)

## 📝 Características Implementadas
- ✅ CRUD completo de activos
- ✅ Filtros y búsqueda avanzada
- ✅ Paginación de resultados
- ✅ Generación automática de IDs
- ✅ Reportes y estadísticas
- ✅ Interfaz responsiva
- ✅ Validación de formularios
- ✅ Logging y manejo de errores

## 🔄 Siguientes Pasos
1. Implementar autenticación de usuarios
2. Agregar roles y permisos
3. Exportación a Excel/PDF
4. Gráficos interactivos (Chart.js)
5. Notificaciones de vencimiento de garantías
6. Historial de cambios (auditoría)
7. Carga masiva de datos (Excel)
8. API REST documentada (Swagger)

## 🛠️ Desarrollo

### Estructura de Archivos para Mover
Para que Flask funcione correctamente, mover los archivos existentes:

1. **HTML**: `index.html` y `registros.html` → `templates/`
2. **CSS y JS**: Archivos de `statics/` → `static/`
3. **Imágenes**: Mantener en `images/` o mover a `static/images/`

### Modificaciones Necesarias en HTML
Actualizar las rutas en los archivos HTML:
- CSS: `href="{{ url_for('static', filename='styles.css') }}"`
- JS: `src="{{ url_for('static', filename='script.js') }}"`
- Imágenes: `src="{{ url_for('static', filename='images/logo.png') }}"`

## 📞 Soporte
Para soporte técnico, contactar al departamento de IT de la Junta de Planificación de Puerto Rico.

## 📄 Licencia
© 2025 Junta de Planificación de Puerto Rico. Todos los derechos reservados.