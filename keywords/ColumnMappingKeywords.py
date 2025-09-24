import pandas as pd
import logging
from robot.api.deco import keyword
from robot.api import logger

class ColumnMappingKeywords:
    """Keywords para mapeo flexible de columnas entre diferentes archivos Excel"""

    def __init__(self):
        self.column_mappings = {}

    @keyword("Configurar Mapeo De Columnas")
    def configure_column_mapping(self, mapping_string):
        """
        Configura el mapeo de columnas desde un string formato: "col1_archivo1:col1_archivo2,col2_archivo1:col2_archivo2"

        Args:
            mapping_string: String con mapeos separados por comas
        """
        try:
            self.column_mappings = {}
            if mapping_string and mapping_string.strip():
                mappings = mapping_string.split(',')
                for mapping in mappings:
                    if ':' in mapping:
                        col1, col2 = mapping.strip().split(':', 1)
                        self.column_mappings[col1.strip()] = col2.strip()

            logger.info(f"Mapeo de columnas configurado: {self.column_mappings}")
            return self.column_mappings

        except Exception as e:
            logger.error(f"Error configurando mapeo: {str(e)}")
            raise Exception(f"Error en configuración de mapeo: {str(e)}")

    @keyword("Normalizar DataFrames Con Mapeo")
    def normalize_dataframes_with_mapping(self, df1, df2, alias1="df1", alias2="df2"):
        """
        Normaliza los nombres de columnas de dos DataFrames usando el mapeo configurado

        Args:
            df1: DataFrame del primer archivo
            df2: DataFrame del segundo archivo
            alias1: Alias del primer DataFrame
            alias2: Alias del segundo DataFrame

        Returns:
            Tuple con los DataFrames normalizados
        """
        try:
            # Crear copias para no modificar los originales
            df1_normalized = df1.copy()
            df2_normalized = df2.copy()

            logger.info(f"Normalizando DataFrames '{alias1}' y '{alias2}'")
            logger.info(f"Columnas originales {alias1}: {list(df1.columns)}")
            logger.info(f"Columnas originales {alias2}: {list(df2.columns)}")

            # Aplicar mapeo: renombrar columnas en df2 para que coincidan con df1
            rename_dict = {}
            for col1, col2 in self.column_mappings.items():
                if col1 in df1.columns and col2 in df2.columns:
                    rename_dict[col2] = col1
                    logger.info(f"Mapeando: '{col2}' ({alias2}) → '{col1}' ({alias1})")
                elif col1 not in df1.columns:
                    logger.warn(f"Columna '{col1}' no encontrada en {alias1}")
                elif col2 not in df2.columns:
                    logger.warn(f"Columna '{col2}' no encontrada en {alias2}")

            # Renombrar columnas en df2
            if rename_dict:
                df2_normalized = df2_normalized.rename(columns=rename_dict)
                logger.info(f"Columnas renombradas en {alias2}: {rename_dict}")

            logger.info(f"Columnas finales {alias1}: {list(df1_normalized.columns)}")
            logger.info(f"Columnas finales {alias2}: {list(df2_normalized.columns)}")

            return df1_normalized, df2_normalized

        except Exception as e:
            logger.error(f"Error normalizando DataFrames: {str(e)}")
            raise Exception(f"Error en normalización: {str(e)}")

    @keyword("Encontrar Columnas Clave")
    def find_key_columns(self, df1, df2, key_col1, key_col2):
        """
        Encuentra y valida las columnas clave en ambos DataFrames

        Args:
            df1: Primer DataFrame
            df2: Segundo DataFrame
            key_col1: Nombre de columna clave en df1
            key_col2: Nombre de columna clave en df2

        Returns:
            Tuple con los nombres de columnas clave validados
        """
        try:
            # Verificar que las columnas clave existen
            if key_col1 not in df1.columns:
                available_cols = list(df1.columns)
                raise Exception(f"Columna clave '{key_col1}' no encontrada en archivo 1. Columnas disponibles: {available_cols}")

            if key_col2 not in df2.columns:
                available_cols = list(df2.columns)
                raise Exception(f"Columna clave '{key_col2}' no encontrada en archivo 2. Columnas disponibles: {available_cols}")

            # Verificar que tienen datos
            count1 = df1[key_col1].notna().sum()
            count2 = df2[key_col2].notna().sum()

            logger.info(f"✅ Columna clave '{key_col1}' encontrada en archivo 1: {count1} valores")
            logger.info(f"✅ Columna clave '{key_col2}' encontrada en archivo 2: {count2} valores")

            if count1 == 0:
                raise Exception(f"Columna clave '{key_col1}' en archivo 1 está vacía")
            if count2 == 0:
                raise Exception(f"Columna clave '{key_col2}' en archivo 2 está vacía")

            return key_col1, key_col2

        except Exception as e:
            logger.error(f"Error validando columnas clave: {str(e)}")
            raise

    @keyword("Comparar Con Columnas Diferentes")
    def compare_with_different_columns(self, df1, df2, key_col1, key_col2, comparison_columns=None):
        """
        Compara dos DataFrames que pueden tener nombres de columnas diferentes

        Args:
            df1: Primer DataFrame
            df2: Segundo DataFrame
            key_col1: Columna clave en df1
            key_col2: Columna clave en df2
            comparison_columns: Lista de columnas a comparar (en nombres del df1)

        Returns:
            Lista de coincidencias encontradas
        """
        try:
            logger.info(f"🔍 Comparando DataFrames con columnas clave diferentes")
            logger.info(f"   Clave archivo 1: '{key_col1}'")
            logger.info(f"   Clave archivo 2: '{key_col2}'")

            # Normalizar DataFrames aplicando mapeo
            df1_norm, df2_norm = self.normalize_dataframes_with_mapping(df1, df2)

            # Después de normalizar, usar la columna del df1 como referencia
            key_column = key_col1

            # Verificar que la columna clave existe en ambos DataFrames normalizados
            if key_column not in df1_norm.columns:
                raise Exception(f"Columna clave '{key_column}' no encontrada en DataFrame 1 normalizado")
            if key_column not in df2_norm.columns:
                raise Exception(f"Columna clave '{key_column}' no encontrada en DataFrame 2 normalizado")

            # Si no se especifican columnas de comparación, usar todas las comunes
            if comparison_columns is None:
                comparison_columns = list(set(df1_norm.columns) & set(df2_norm.columns))
            else:
                if isinstance(comparison_columns, str):
                    comparison_columns = [col.strip() for col in comparison_columns.split(',')]

            logger.info(f"   Columnas a comparar: {comparison_columns}")

            # Realizar merge usando la columna clave
            merged = pd.merge(df1_norm, df2_norm, on=key_column, how='inner', suffixes=('_df1', '_df2'))
            logger.info(f"   Registros con coincidencia en clave: {len(merged)}")

            matches = []
            for index, row in merged.iterrows():
                match_data = {
                    'clave': str(row[key_column]),
                    'datos_df1': {},
                    'datos_df2': {},
                    'coincidencias': {},
                    'total_coincidencias': 0,
                    'total_diferencias': 0
                }

                # Procesar cada columna de comparación
                for col in comparison_columns:
                    col_df1 = f"{col}_df1" if f"{col}_df1" in row.index else col
                    col_df2 = f"{col}_df2" if f"{col}_df2" in row.index else col

                    if col_df1 in row.index and col_df2 in row.index:
                        val1 = row[col_df1]
                        val2 = row[col_df2]

                        # Manejar valores NaN
                        if pd.isna(val1) and pd.isna(val2):
                            coincide = True
                        elif pd.isna(val1) or pd.isna(val2):
                            coincide = False
                        else:
                            coincide = str(val1).strip() == str(val2).strip()

                        match_data['datos_df1'][col] = str(val1) if not pd.isna(val1) else ""
                        match_data['datos_df2'][col] = str(val2) if not pd.isna(val2) else ""
                        match_data['coincidencias'][col] = coincide

                        if coincide:
                            match_data['total_coincidencias'] += 1
                        else:
                            match_data['total_diferencias'] += 1

                matches.append(match_data)

            logger.info(f"✅ Comparación completada: {len(matches)} registros procesados")
            return matches

        except Exception as e:
            logger.error(f"Error en comparación: {str(e)}")
            raise

    @keyword("Obtener Mapeo Actual")
    def get_current_mapping(self):
        """Obtiene el mapeo de columnas actual"""
        return self.column_mappings

    @keyword("Limpiar Mapeo")
    def clear_mapping(self):
        """Limpia el mapeo de columnas actual"""
        self.column_mappings = {}
        logger.info("Mapeo de columnas limpiado")