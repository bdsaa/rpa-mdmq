*** Settings ***
Documentation       RPA para comparar inventarios de equipos Excel y enviar análisis a MongoDB
Library             ../keywords/ExcelKeywords.py
Library             ../keywords/MongoKeywords.py
Library             ../keywords/InventarioKeywords.py
Library             ../keywords/ColumnMappingKeywords.py
Library             ../keywords/DebugKeywords.py
Resource            ../resources/variables.robot
Suite Setup         Configurar Entorno RPA
Suite Teardown      Limpiar Entorno RPA

*** Test Cases ***
Procesar Inventarios Excel Y Enviar A MongoDB
    [Documentation]    Proceso principal del RPA: lee inventarios Excel, compara equipos y envía análisis a MongoDB
    [Tags]             rpa    excel    mongodb    inventario    equipos

    # Paso 1: Verificar archivos de inventario
    Verificar Archivos Inventario Existen

    # Paso 2: Leer inventarios Excel con debugging
    Leer Inventarios Excel Con Debug

    # Paso 3: Validar estructura de inventarios
    Validar Estructura De Los Inventarios

    # Paso 4: Configurar mapeo de columnas
    Configurar Mapeo De Columnas Flexible

    # Paso 5: Comparar inventarios de equipos
    ${analisis_inventario}=    Comparar Los Inventarios De Equipos Con Mapeo

    # Paso 5: Conectar a MongoDB y guardar análisis
    Guardar Análisis En MongoDB    ${analisis_inventario}

    # Paso 6: Verificar resultados en MongoDB
    Verificar Análisis En MongoDB

    # Paso 7: Generar reporte de equipos
    Generar Reporte De Equipos    ${analisis_inventario}

*** Keywords ***
Configurar Entorno RPA
    [Documentation]    Configuración inicial del entorno RPA para inventarios
    Log    🚀 Iniciando RPA - Análisis de Inventarios de Equipos    INFO
    Log    Inventario actual: ${EXCEL_FILE_1}    INFO
    Log    Inventario actualizado: ${EXCEL_FILE_2}    INFO
    Log    Base de datos: ${DATABASE_NAME}.${COLLECTION_NAME}    INFO
    Log    Columna clave: ${KEY_COLUMN}    INFO

Limpiar Entorno RPA
    [Documentation]    Limpieza al finalizar el RPA
    Limpiar DataFrames
    Limpiar DataFrames Inventario
    Limpiar Mapeo
    Cerrar Conexión MongoDB
    Log    ✅ RPA de inventarios finalizado correctamente    INFO

Verificar Archivos Inventario Existen
    [Documentation]    Verifica que los archivos de inventario existan
    File Should Exist    ${EXCEL_FILE_1}    msg=Inventario actual no encontrado: ${EXCEL_FILE_1}
    File Should Exist    ${EXCEL_FILE_2}    msg=Inventario actualizado no encontrado: ${EXCEL_FILE_2}
    Log    ✅ Archivos de inventario verificados correctamente    INFO

Leer Inventarios Excel
    [Documentation]    Lee los inventarios Excel y los carga en memoria

    # Leer inventario actual
    Run Keyword If    '${SHEET_NAME_1}' != '${EMPTY}'
    ...    Leer Archivo Excel    ${EXCEL_FILE_1}    ${DF1_ALIAS}    ${SHEET_NAME_1}
    ...    ELSE
    ...    Leer Archivo Excel    ${EXCEL_FILE_1}    ${DF1_ALIAS}

    # Leer inventario actualizado
    Run Keyword If    '${SHEET_NAME_2}' != '${EMPTY}'
    ...    Leer Archivo Excel    ${EXCEL_FILE_2}    ${DF2_ALIAS}    ${SHEET_NAME_2}
    ...    ELSE
    ...    Leer Archivo Excel    ${EXCEL_FILE_2}    ${DF2_ALIAS}

    # Registrar DataFrames en InventarioKeywords
    ${df1}=    Obtener DataFrame    ${DF1_ALIAS}
    ${df2}=    Obtener DataFrame    ${DF2_ALIAS}
    Registrar DataFrame Inventario    ${df1}    ${DF1_ALIAS}
    Registrar DataFrame Inventario    ${df2}    ${DF2_ALIAS}

    Log    ✅ Inventarios Excel cargados en memoria    INFO

Leer Inventarios Excel Con Debug
    [Documentation]    Lee los inventarios Excel con logging detallado para debugging

    Log    🔍 MODO DEBUG - Leyendo inventarios con logging detallado    INFO

    # Inspeccionar archivo 1 detalladamente
    Log    📁 Inspeccionando inventario actual...    INFO
    ${df1_debug}=    Inspeccionar Archivo Excel Detalladamente    ${EXCEL_FILE_1}    ${DF1_ALIAS}
    Leer Archivo Excel    ${EXCEL_FILE_1}    ${DF1_ALIAS}
    Log Datos De Muestra    ${df1_debug}    ${DF1_ALIAS}

    # Inspeccionar archivo 2 detalladamente
    Log    📁 Inspeccionando inventario actualizado...    INFO
    ${df2_debug}=    Inspeccionar Archivo Excel Detalladamente    ${EXCEL_FILE_2}    ${DF2_ALIAS}
    Leer Archivo Excel    ${EXCEL_FILE_2}    ${DF2_ALIAS}
    Log Datos De Muestra    ${df2_debug}    ${DF2_ALIAS}

    # Comparar columnas entre archivos
    Log    🔍 Comparando columnas entre archivos...    INFO
    Comparar Columnas Entre Archivos    ${df1_debug}    ${df2_debug}    ${DF1_ALIAS}    ${DF2_ALIAS}

    # Registrar DataFrames en InventarioKeywords
    ${df1}=    Obtener DataFrame    ${DF1_ALIAS}
    ${df2}=    Obtener DataFrame    ${DF2_ALIAS}
    Registrar DataFrame Inventario    ${df1}    ${DF1_ALIAS}
    Registrar DataFrame Inventario    ${df2}    ${DF2_ALIAS}

    Log    ✅ DEBUG - Inventarios Excel cargados y analizados    INFO

Validar Estructura De Los DataFrames
    [Documentation]    Valida que los DataFrames tengan la estructura correcta

    # Obtener información de ambos DataFrames
    ${info_df1}=    Obtener Información Del DataFrame    ${DF1_ALIAS}
    ${info_df2}=    Obtener Información Del DataFrame    ${DF2_ALIAS}

    # Verificar que ambos DataFrames tengan datos
    Should Be True    ${info_df1}[filas] > 0    msg=DataFrame ${DF1_ALIAS} está vacío
    Should Be True    ${info_df2}[filas] > 0    msg=DataFrame ${DF2_ALIAS} está vacío

    # Verificar que la columna clave existe en ambos DataFrames
    ${columna_existe_df1}=    Verificar Columna Existe    ${DF1_ALIAS}    ${KEY_COLUMN}
    ${columna_existe_df2}=    Verificar Columna Existe    ${DF2_ALIAS}    ${KEY_COLUMN}

    Should Be True    ${columna_existe_df1}    msg=Columna clave '${KEY_COLUMN}' no encontrada en ${DF1_ALIAS}
    Should Be True    ${columna_existe_df2}    msg=Columna clave '${KEY_COLUMN}' no encontrada en ${DF2_ALIAS}

    Log    ✅ Estructura de DataFrames validada    INFO
    Log    Matriz 1: ${info_df1}[filas] filas, ${info_df1}[columnas] columnas    INFO
    Log    Matriz 2: ${info_df2}[filas] filas, ${info_df2}[columnas] columnas    INFO

Comparar Las Matrices Excel
    [Documentation]    Compara las matrices y retorna las coincidencias

    Log    Iniciando comparación de matrices...    INFO
    Log    Columna clave: ${KEY_COLUMN}    INFO
    Log    Columnas a comparar: ${COMPARISON_COLUMNS}    INFO

    ${coincidencias}=    Comparar DataFrames    ${DF1_ALIAS}    ${DF2_ALIAS}    ${KEY_COLUMN}    ${COMPARISON_COLUMNS}

    ${total_coincidencias}=    Get Length    ${coincidencias}
    Log    ✅ Comparación completada: ${total_coincidencias} coincidencias encontradas    INFO

    # Mostrar estadísticas de la primera coincidencia si existe
    Run Keyword If    ${total_coincidencias} > 0    Log Ejemplo De Coincidencia    ${coincidencias}[0]

    [Return]    ${coincidencias}

Log Ejemplo De Coincidencia
    [Documentation]    Muestra un ejemplo de coincidencia para verificación
    [Arguments]    ${primera_coincidencia}

    Log    Ejemplo de coincidencia procesada:    INFO
    Log    - Clave: ${primera_coincidencia}[clave]    INFO
    Log    - Total coincidencias en campos: ${primera_coincidencia}[total_coincidencias]    INFO
    Log    - Total diferencias en campos: ${primera_coincidencia}[total_diferencias]    INFO

Guardar Coincidencias En MongoDB
    [Documentation]    Conecta a MongoDB y guarda las coincidencias
    [Arguments]    ${coincidencias}

    # Conectar a MongoDB
    Log    Conectando a MongoDB: ${MONGO_URI}    INFO
    Conectar A MongoDB    ${MONGO_URI}    ${DATABASE_NAME}

    # Verificar conexión
    ${conexion_ok}=    Verificar Conexión MongoDB
    Should Be True    ${conexion_ok}    msg=No se pudo establecer conexión con MongoDB

    # Seleccionar colección
    Seleccionar Colección    ${COLLECTION_NAME}

    # Insertar coincidencias
    ${documentos_insertados}=    Insertar Coincidencias En MongoDB    ${coincidencias}

    Log    ✅ Datos guardados en MongoDB: ${documentos_insertados} documentos insertados    INFO

    [Return]    ${documentos_insertados}

Verificar Resultados En MongoDB
    [Documentation]    Verifica que los datos se guardaron correctamente en MongoDB

    # Contar documentos en la colección
    ${total_documentos}=    Contar Documentos En Colección
    Should Be True    ${total_documentos} > 0    msg=No se encontraron documentos en la colección

    # Obtener estadísticas de la colección
    ${stats}=    Obtener Estadísticas De Colección

    # Buscar algunos documentos de ejemplo
    ${documentos_ejemplo}=    Buscar Documentos    limite=3

    Log    ✅ Verificación completada    INFO
    Log    Total de documentos en colección: ${total_documentos}    INFO
    Log    Tamaño de la colección: ${stats}[tamaño_bytes] bytes    INFO

    # Mostrar ejemplo de documento guardado
    Run Keyword If    len(${documentos_ejemplo}) > 0    Log Documento Ejemplo    ${documentos_ejemplo}[0]

Configurar Mapeo De Columnas Flexible
    [Documentation]    Configura el mapeo entre columnas con nombres diferentes

    Log    🔗 Configurando mapeo de columnas    INFO

    # Verificar configuración actual
    Verificar Configuración Actual    ${KEY_COLUMN_1}    ${KEY_COLUMN_2}    ${COLUMN_MAPPING}

    # Configurar mapeo desde variables
    Configurar Mapeo De Columnas    ${COLUMN_MAPPING}

    # Obtener DataFrames para validar columnas
    ${df1}=    Obtener DataFrame    ${DF1_ALIAS}
    ${df2}=    Obtener DataFrame    ${DF2_ALIAS}

    # Validar que las columnas clave existen
    ${key1_valid}    ${key2_valid}=    Encontrar Columnas Clave    ${df1}    ${df2}    ${KEY_COLUMN_1}    ${KEY_COLUMN_2}

    Log    ✅ Mapeo de columnas configurado correctamente    INFO

Comparar Los Inventarios De Equipos Con Mapeo
    [Documentation]    Compara inventarios usando mapeo flexible de columnas

    Log    🔍 Iniciando comparación con mapeo flexible    INFO

    # Obtener DataFrames
    ${df1}=    Obtener DataFrame    ${DF1_ALIAS}
    ${df2}=    Obtener DataFrame    ${DF2_ALIAS}

    # Comparar usando columnas con nombres diferentes
    ${coincidencias}=    Comparar Con Columnas Diferentes    ${df1}    ${df2}    ${KEY_COLUMN_1}    ${KEY_COLUMN_2}    ${COMPARISON_COLUMNS}

    ${total_coincidencias}=    Get Length    ${coincidencias}
    Log    ✅ Comparación con mapeo completada: ${total_coincidencias} coincidencias    INFO

    [Return]    ${coincidencias}

Log Documento Ejemplo
    [Documentation]    Muestra un ejemplo de documento guardado en MongoDB
    [Arguments]    ${documento}

    Log    Ejemplo de documento en MongoDB:    INFO
    Log    - ID: ${documento}[_id]    INFO
    Log    - Clave: ${documento}[clave]    INFO
    Log    - Fecha procesamiento: ${documento}[fecha_procesamiento]    INFO
    Log    - Coincidencias totales: ${documento}[total_coincidencias]    INFO