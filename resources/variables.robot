*** Variables ***
# Configuración de MongoDB
${MONGO_URI}                mongodb://localhost:27017/
${DATABASE_NAME}            mi_inventario
${COLLECTION_NAME}          analisis_equipos

# Configuración de archivos Excel
${EXCEL_FILE_1}             ${CURDIR}/../data/inventario_actual.xlsx
${EXCEL_FILE_2}             ${CURDIR}/../data/inventario_actualizado.xlsx
${SHEET_NAME_1}             ${EMPTY}
${SHEET_NAME_2}             ${EMPTY}

# Configuración de comparación para inventario de equipos
${KEY_COLUMN_1}             Activo fijo
${KEY_COLUMN_2}             CODIGO
${COMPARISON_COLUMNS}       Denominación del activo fijo,Marca,Modelo,Número de serie,Nombre del custodio

# Mapeo de columnas entre archivos (archivo1:archivo2)
${COLUMN_MAPPING}           Activo fijo:CODIGO,Denominación del activo fijo:EQUIPO,Marca:MARCA,Modelo:MODELO,Número de serie:SERIE,Nombre del custodio:NOMBRES Y APELLIDOS COMPLETOS

# Columnas importantes para validación específica
${CODIGO_COLUMN}            CODIGO
${EQUIPO_COLUMN}            EQUIPO
${USUARIO_COLUMN}           NOMBRES Y APELLIDOS COMPLETOS
${DEPENDENCIA_COLUMN}       DEPENDENCIA
${CEDULA_COLUMN}            CÉDULA

# Alias para DataFrames
${DF1_ALIAS}                inventario_actual
${DF2_ALIAS}                inventario_actualizado

# Configuración de resultados
${RESULTS_DIR}              ${CURDIR}/../results
${LOG_LEVEL}                INFO

# Configuración de timeouts
${DEFAULT_TIMEOUT}          30s
${MONGO_TIMEOUT}           10s

# Configuración de entorno
${ENVIRONMENT}              development

# Columnas completas disponibles (para referencia)
${ALL_COLUMNS}              CODIGO,EQUIPO,TIPO DE EQUIPO,OTRO TIPO DE EQUIPO,MARCA,MODELO,SERIE,PROCESADOR,RAM,TAMAÑO DEL DISCO DURO,SISTEMA OPERATIVO,OFIMATICA,FECHA DE COMPRA,PROVEEDOR,VIGENCIA TECNOLOGICA SI/NO,CÉDULA,NOMBRES Y APELLIDOS COMPLETOS,DEPENDENCIA,DEPARTAMENTO /  UNIDAD,OBSERVACIONES,CAMBIO IMPRESORA,REMITIDO MEDIANTE:,REMITIDO POR:,FECHA: