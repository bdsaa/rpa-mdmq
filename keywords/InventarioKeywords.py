import pandas as pd
import logging
from robot.api.deco import keyword
from robot.api import logger
from datetime import datetime

class InventarioKeywords:
    """Keywords específicos para validación de inventarios de equipos"""

    def __init__(self):
        self.dataframes = {}

    @keyword("Validar Estructura Inventario")
    def validar_estructura_inventario(self, alias):
        """
        Valida que el DataFrame tenga la estructura correcta de inventario

        Args:
            alias: Alias del DataFrame a validar
        """
        if alias not in self.dataframes:
            raise Exception(f"DataFrame con alias '{alias}' no encontrado")

        df = self.dataframes[alias]

        # Columnas obligatorias para inventario
        columnas_obligatorias = [
            'CODIGO', 'EQUIPO', 'TIPO DE EQUIPO', 'MARCA', 'MODELO',
            'NOMBRES Y APELLIDOS COMPLETOS', 'DEPENDENCIA'
        ]

        # Verificar columnas obligatorias
        columnas_faltantes = []
        for col in columnas_obligatorias:
            if col not in df.columns:
                columnas_faltantes.append(col)

        if columnas_faltantes:
            raise Exception(f"Columnas obligatorias faltantes: {columnas_faltantes}")

        # Verificar que CODIGO no tenga duplicados
        duplicados = df[df['CODIGO'].duplicated()]
        if len(duplicados) > 0:
            codigos_duplicados = duplicados['CODIGO'].tolist()
            logger.warn(f"Se encontraron códigos duplicados: {codigos_duplicados}")

        # Verificar que CODIGO no esté vacío
        codigos_vacios = df[df['CODIGO'].isna() | (df['CODIGO'] == '')]
        if len(codigos_vacios) > 0:
            raise Exception(f"Se encontraron {len(codigos_vacios)} registros con CODIGO vacío")

        logger.info(f"✅ Validación de estructura completada para '{alias}'")
        logger.info(f"   - Registros: {len(df)}")
        logger.info(f"   - Columnas obligatorias: OK")
        logger.info(f"   - Códigos únicos: {df['CODIGO'].nunique()}")

        return True

    @keyword("Obtener Estadísticas Inventario")
    def obtener_estadisticas_inventario(self, alias):
        """
        Obtiene estadísticas específicas del inventario

        Args:
            alias: Alias del DataFrame

        Returns:
            Diccionario con estadísticas del inventario
        """
        if alias not in self.dataframes:
            raise Exception(f"DataFrame con alias '{alias}' no encontrado")

        df = self.dataframes[alias]

        estadisticas = {
            'total_equipos': len(df),
            'tipos_equipo': df['TIPO DE EQUIPO'].value_counts().to_dict() if 'TIPO DE EQUIPO' in df.columns else {},
            'marcas': df['MARCA'].value_counts().to_dict() if 'MARCA' in df.columns else {},
            'dependencias': df['DEPENDENCIA'].value_counts().to_dict() if 'DEPENDENCIA' in df.columns else {},
            'usuarios_unicos': df['NOMBRES Y APELLIDOS COMPLETOS'].nunique() if 'NOMBRES Y APELLIDOS COMPLETOS' in df.columns else 0,
            'codigos_unicos': df['CODIGO'].nunique() if 'CODIGO' in df.columns else 0
        }

        logger.info(f"📊 Estadísticas del inventario '{alias}':")
        logger.info(f"   - Total equipos: {estadisticas['total_equipos']}")
        logger.info(f"   - Usuarios únicos: {estadisticas['usuarios_unicos']}")
        logger.info(f"   - Códigos únicos: {estadisticas['codigos_unicos']}")

        if estadisticas['tipos_equipo']:
            logger.info(f"   - Tipos de equipo: {dict(list(estadisticas['tipos_equipo'].items())[:5])}")

        return estadisticas

    @keyword("Comparar Inventarios Equipos")
    def comparar_inventarios_equipos(self, alias1, alias2, key_column='CODIGO'):
        """
        Compara dos inventarios de equipos con validaciones específicas

        Args:
            alias1: Alias del inventario actual
            alias2: Alias del inventario actualizado
            key_column: Columna clave (por defecto CODIGO)

        Returns:
            Diccionario con resultados de comparación detallados
        """
        if alias1 not in self.dataframes:
            raise Exception(f"DataFrame con alias '{alias1}' no encontrado")
        if alias2 not in self.dataframes:
            raise Exception(f"DataFrame con alias '{alias2}' no encontrado")

        df1 = self.dataframes[alias1]
        df2 = self.dataframes[alias2]

        logger.info(f"🔍 Comparando inventarios '{alias1}' vs '{alias2}'")

        # Obtener códigos únicos
        codigos_df1 = set(df1[key_column].dropna())
        codigos_df2 = set(df2[key_column].dropna())

        # Análisis de equipos
        equipos_comunes = codigos_df1 & codigos_df2
        equipos_solo_df1 = codigos_df1 - codigos_df2
        equipos_solo_df2 = codigos_df2 - codigos_df1

        logger.info(f"   - Equipos en común: {len(equipos_comunes)}")
        logger.info(f"   - Solo en {alias1}: {len(equipos_solo_df1)}")
        logger.info(f"   - Solo en {alias2}: {len(equipos_solo_df2)}")

        # Analizar cambios en equipos comunes
        cambios_detectados = []

        for codigo in equipos_comunes:
            equipo_df1 = df1[df1[key_column] == codigo].iloc[0]
            equipo_df2 = df2[df2[key_column] == codigo].iloc[0]

            cambios_equipo = {
                'codigo': codigo,
                'cambios': {},
                'tiene_cambios': False
            }

            # Columnas importantes a comparar
            columnas_comparacion = [
                'EQUIPO', 'TIPO DE EQUIPO', 'MARCA', 'MODELO', 'SERIE',
                'NOMBRES Y APELLIDOS COMPLETOS', 'DEPENDENCIA', 'DEPARTAMENTO /  UNIDAD',
                'CÉDULA', 'OBSERVACIONES'
            ]

            for columna in columnas_comparacion:
                if columna in df1.columns and columna in df2.columns:
                    val1 = str(equipo_df1[columna]).strip() if pd.notna(equipo_df1[columna]) else ""
                    val2 = str(equipo_df2[columna]).strip() if pd.notna(equipo_df2[columna]) else ""

                    if val1 != val2:
                        cambios_equipo['cambios'][columna] = {
                            'anterior': val1,
                            'actual': val2
                        }
                        cambios_equipo['tiene_cambios'] = True

            if cambios_equipo['tiene_cambios']:
                cambios_detectados.append(cambios_equipo)

        logger.info(f"   - Equipos con cambios: {len(cambios_detectados)}")

        # Preparar resultado final
        resultado = {
            'fecha_comparacion': datetime.now(),
            'inventario_anterior': alias1,
            'inventario_actual': alias2,
            'resumen': {
                'equipos_comunes': len(equipos_comunes),
                'equipos_dados_baja': len(equipos_solo_df1),
                'equipos_nuevos': len(equipos_solo_df2),
                'equipos_con_cambios': len(cambios_detectados)
            },
            'equipos_dados_baja': list(equipos_solo_df1),
            'equipos_nuevos': list(equipos_solo_df2),
            'cambios_detectados': cambios_detectados
        }

        # Log de resumen
        logger.info(f"📋 Resumen de comparación:")
        logger.info(f"   - Equipos dados de baja: {resultado['resumen']['equipos_dados_baja']}")
        logger.info(f"   - Equipos nuevos: {resultado['resumen']['equipos_nuevos']}")
        logger.info(f"   - Equipos con cambios: {resultado['resumen']['equipos_con_cambios']}")

        return resultado

    @keyword("Validar Códigos Inventario")
    def validar_codigos_inventario(self, alias, patron_codigo=None):
        """
        Valida que los códigos de inventario cumplan con el patrón esperado

        Args:
            alias: Alias del DataFrame
            patron_codigo: Patrón regex para validar códigos (opcional)

        Returns:
            Resultados de validación
        """
        if alias not in self.dataframes:
            raise Exception(f"DataFrame con alias '{alias}' no encontrado")

        df = self.dataframes[alias]

        if 'CODIGO' not in df.columns:
            raise Exception("Columna 'CODIGO' no encontrada")

        # Validaciones básicas
        codigos_vacios = df[df['CODIGO'].isna() | (df['CODIGO'] == '')]
        codigos_duplicados = df[df['CODIGO'].duplicated()]

        resultados = {
            'total_codigos': len(df),
            'codigos_vacios': len(codigos_vacios),
            'codigos_duplicados': len(codigos_duplicados),
            'codigos_unicos': df['CODIGO'].nunique(),
            'codigos_validos': 0
        }

        # Validación de patrón si se proporciona
        if patron_codigo:
            import re
            patron = re.compile(patron_codigo)
            codigos_validos = df[df['CODIGO'].str.match(patron, na=False)]
            resultados['codigos_validos'] = len(codigos_validos)
            resultados['patron_usado'] = patron_codigo

        logger.info(f"🔍 Validación de códigos para '{alias}':")
        logger.info(f"   - Total códigos: {resultados['total_codigos']}")
        logger.info(f"   - Códigos únicos: {resultados['codigos_unicos']}")
        logger.info(f"   - Códigos vacíos: {resultados['codigos_vacios']}")
        logger.info(f"   - Códigos duplicados: {resultados['codigos_duplicados']}")

        if patron_codigo:
            logger.info(f"   - Códigos válidos (patrón): {resultados['codigos_validos']}")

        return resultados

    @keyword("Registrar DataFrame Inventario")
    def registrar_dataframe_inventario(self, dataframe, alias):
        """
        Registra un DataFrame de inventario para uso con otros keywords

        Args:
            dataframe: DataFrame de pandas
            alias: Alias para referenciar el DataFrame
        """
        self.dataframes[alias] = dataframe
        logger.info(f"DataFrame de inventario registrado con alias '{alias}'")

        # Validar automáticamente
        try:
            self.validar_estructura_inventario(alias)
        except Exception as e:
            logger.warn(f"Advertencia en validación de estructura: {str(e)}")

        return True

    @keyword("Obtener Equipos Por Tipo")
    def obtener_equipos_por_tipo(self, alias, tipo_equipo):
        """
        Obtiene equipos filtrados por tipo

        Args:
            alias: Alias del DataFrame
            tipo_equipo: Tipo de equipo a filtrar

        Returns:
            Lista de códigos de equipos del tipo especificado
        """
        if alias not in self.dataframes:
            raise Exception(f"DataFrame con alias '{alias}' no encontrado")

        df = self.dataframes[alias]

        if 'TIPO DE EQUIPO' not in df.columns:
            raise Exception("Columna 'TIPO DE EQUIPO' no encontrada")

        equipos_filtrados = df[df['TIPO DE EQUIPO'] == tipo_equipo]
        codigos = equipos_filtrados['CODIGO'].tolist() if 'CODIGO' in df.columns else []

        logger.info(f"🔍 Equipos tipo '{tipo_equipo}' en '{alias}': {len(codigos)}")

        return codigos

    @keyword("Limpiar DataFrames Inventario")
    def limpiar_dataframes_inventario(self):
        """Limpia todos los DataFrames de inventario almacenados"""
        self.dataframes.clear()
        logger.info("DataFrames de inventario limpiados")