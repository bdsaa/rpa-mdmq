# RPA con Robot Framework - Inventario de Equipos

RPA robusto desarrollado con Robot Framework para automatizar la comparación de inventarios de equipos en archivos Excel y enviar análisis detallado a MongoDB.

## 🌟 Características

- ✅ **Robot Framework**: Framework profesional para RPA y testing
- ✅ **Keywords especializados**: Bibliotecas para Excel, MongoDB e Inventarios
- ✅ **Validación de inventarios**: Verificación automática de estructura y códigos
- ✅ **Análisis de cambios**: Detección de equipos nuevos, dados de baja y modificados
- ✅ **Seguimiento de usuarios**: Control de asignaciones y reasignaciones
- ✅ **Reportes detallados**: Informes automáticos con estadísticas completas
- ✅ **Configuración flexible**: Adaptable a diferentes estructuras de inventario

## 📁 Estructura del Proyecto

```
robot_rpa/
├── keywords/
│   ├── ExcelKeywords.py         # Keywords para manejo de Excel
│   ├── MongoKeywords.py         # Keywords para MongoDB
│   └── InventarioKeywords.py    # Keywords específicos para inventarios
├── resources/
│   └── variables.robot          # Variables de configuración
├── tests/
│   └── excel_to_mongo_rpa.robot # Suite principal del RPA
├── data/                        # Archivos Excel de inventario
├── results/                     # Reportes y logs de ejecución
├── requirements.txt             # Dependencias Python
└── crear_inventario_ejemplo.py  # Generador de inventarios de prueba
```

## 🚀 Instalación y Configuración

### 1. Instalar Python
- **Windows**: Desde Microsoft Store o python.org
- **Verificar**: `python --version`

### 2. Instalar dependencias
```bash
cd robot_rpa
pip install -r requirements.txt
```

### 3. Instalar MongoDB
- **Local**: Descargar desde mongodb.com
- **Cloud**: Usar MongoDB Atlas
- **Verificar**: MongoDB ejecutándose en puerto 27017

### 4. Crear inventarios de ejemplo
```bash
python crear_inventario_ejemplo.py
```

## ⚡ Ejecución del RPA

### Ejecución básica
```bash
robot tests/excel_to_mongo_rpa.robot
```

### Ejecución con configuración personalizada
```bash
robot --variable MONGO_URI:mongodb://tu-servidor:27017/ tests/excel_to_mongo_rpa.robot
```

### Ejecución con archivos específicos
```bash
robot --variable EXCEL_FILE_1:mi_matriz1.xlsx --variable EXCEL_FILE_2:mi_matriz2.xlsx tests/excel_to_mongo_rpa.robot
```

## 🔧 Configuración

Edita `resources/variables.robot` para personalizar:

```robot
*** Variables ***
# MongoDB
${MONGO_URI}                mongodb://localhost:27017/
${DATABASE_NAME}            mi_base_datos
${COLLECTION_NAME}          mis_coincidencias

# Archivos Excel
${EXCEL_FILE_1}             ${CURDIR}/../data/archivo1.xlsx
${EXCEL_FILE_2}             ${CURDIR}/../data/archivo2.xlsx

# Comparación
${KEY_COLUMN}               id
${COMPARISON_COLUMNS}       nombre,email,telefono
```

## 📊 Estructura de Datos en MongoDB

```json
{
  "_id": "ObjectId",
  "fecha_procesamiento": "2024-01-15T10:30:00",
  "clave": "123",
  "datos_df1": {
    "nombre": "Juan Pérez",
    "email": "juan@email.com",
    "telefono": "555-1234"
  },
  "datos_df2": {
    "nombre": "Juan Pérez",
    "email": "juan.perez@email.com",
    "telefono": "555-1234"
  },
  "coincidencias": {
    "nombre": true,
    "email": false,
    "telefono": true
  },
  "total_coincidencias": 2,
  "total_diferencias": 1
}
```

## 📈 Reportes y Logs

Robot Framework genera automáticamente:

- **`log.html`**: Log detallado con timestamps
- **`report.html`**: Reporte ejecutivo con estadísticas
- **`output.xml`**: Datos estructurados para integración

### Ejemplo de salida del RPA:
```
==============================================================================
Excel To Mongo Rpa :: RPA para comparar matrices Excel y enviar coincide...
==============================================================================
Procesar Matrices Excel Y Enviar A MongoDB                          | PASS |
------------------------------------------------------------------------------
Excel To Mongo Rpa :: RPA para comparar matrices Excel y enviar ... | PASS |
1 test, 1 passed, 0 failed
==============================================================================
```

## 🛠️ Keywords Disponibles

### ExcelKeywords
- `Leer Archivo Excel`
- `Verificar Columna Existe`
- `Comparar DataFrames`
- `Obtener Información Del DataFrame`

### MongoKeywords
- `Conectar A MongoDB`
- `Seleccionar Colección`
- `Insertar Coincidencias En MongoDB`
- `Verificar Conexión MongoDB`

## 🔍 Casos de Uso

### 1. Comparar listas de empleados
```bash
robot --variable KEY_COLUMN:employee_id --variable COMPARISON_COLUMNS:name,email,department tests/excel_to_mongo_rpa.robot
```

### 2. Validar inventarios
```bash
robot --variable KEY_COLUMN:product_code --variable COMPARISON_COLUMNS:description,price,stock tests/excel_to_mongo_rpa.robot
```

### 3. Auditoría de clientes
```bash
robot --variable KEY_COLUMN:customer_id --variable COMPARISON_COLUMNS:name,address,phone tests/excel_to_mongo_rpa.robot
```

## 🐛 Solución de Problemas

### Error: "Python was not found"
```bash
# Instalar Python y reiniciar terminal
python --version
```

### Error: "MongoDB connection failed"
```bash
# Verificar MongoDB ejecutándose
# Windows:
net start MongoDB

# Verificar puerto
netstat -an | findstr :27017
```

### Error: "File not found"
```bash
# Verificar rutas en variables.robot
# Usar rutas absolutas si es necesario
```

### Error: "Column not found"
```bash
# Verificar nombres de columnas exactos
# Robot Framework es case-sensitive
```

## 🚦 Validaciones del RPA

El RPA incluye validaciones automáticas:

1. ✅ Verificación de archivos Excel
2. ✅ Validación de estructura de datos
3. ✅ Verificación de columnas clave
4. ✅ Conexión a MongoDB
5. ✅ Inserción exitosa de datos
6. ✅ Verificación de resultados

## 🔄 Integración Continua

### Ejecutar en modo silencioso
```bash
robot --loglevel ERROR tests/excel_to_mongo_rpa.robot
```

### Integrar con scripts
```python
import subprocess
result = subprocess.run(['robot', 'tests/excel_to_mongo_rpa.robot'])
if result.returncode == 0:
    print("RPA ejecutado exitosamente")
```

## 📞 Soporte

- **Logs**: Revisar `log.html` para detalles de errores
- **Variables**: Verificar configuración en `variables.robot`
- **Keywords**: Documentación en archivos `.py` de keywords

---

¡El RPA está listo para procesar tus matrices Excel y enviar coincidencias a MongoDB de manera automática y confiable! 🎉