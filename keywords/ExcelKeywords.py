import pandas as pd
import logging
from robot.api.deco import keyword
from robot.api import logger

class ExcelKeywords:
    """Keywords personalizados para manejo de archivos Excel en Robot Framework"""

    def __init__(self):
        self.dataframes = {}

    @keyword("Leer Archivo Excel")
    def read_excel_file(self, file_path, alias, sheet_name=None):
        """
        Lee un archivo Excel y lo almacena con un alias para uso posterior

        Args:
            file_path: Ruta al archivo Excel
            alias: Nombre para referenciar el DataFrame
            sheet_name: Nombre de la hoja (opcional)
        """
        try:
            if sheet_name and sheet_name.lower() != 'none':
                df = pd.read_excel(file_path, sheet_name=sheet_name)
                logger.info(f"Archivo Excel leído: {file_path}, Hoja: {sheet_name}")
            else:
                df = pd.read_excel(file_path)
                logger.info(f"Archivo Excel leído: {file_path}")

            self.dataframes[alias] = df
            logger.info(f"DataFrame almacenado con alias '{alias}' - Filas: {len(df)}, Columnas: {len(df.columns)}")
            logger.info(f"Columnas disponibles: {list(df.columns)}")

            return df

        except Exception as e:
            logger.error(f"Error leyendo archivo Excel {file_path}: {str(e)}")
            raise Exception(f"No se pudo leer el archivo Excel: {str(e)}")

    @keyword("Obtener Columnas Del DataFrame")
    def get_dataframe_columns(self, alias):
        """
        Obtiene las columnas de un DataFrame almacenado

        Args:
            alias: Alias del DataFrame

        Returns:
            Lista de nombres de columnas
        """
        if alias not in self.dataframes:
            raise Exception(f"DataFrame con alias '{alias}' no encontrado")

        columns = list(self.dataframes[alias].columns)
        logger.info(f"Columnas del DataFrame '{alias}': {columns}")
        return columns

    @keyword("Verificar Columna Existe")
    def verify_column_exists(self, alias, column_name):
        """
        Verifica si una columna existe en el DataFrame

        Args:
            alias: Alias del DataFrame
            column_name: Nombre de la columna a verificar

        Returns:
            True si existe, False si no
        """
        if alias not in self.dataframes:
            raise Exception(f"DataFrame con alias '{alias}' no encontrado")

        exists = column_name in self.dataframes[alias].columns
        logger.info(f"Columna '{column_name}' en DataFrame '{alias}': {'Existe' if exists else 'No existe'}")

        if not exists:
            available_columns = list(self.dataframes[alias].columns)
            logger.warn(f"Columnas disponibles en '{alias}': {available_columns}")

        return exists

    @keyword("Obtener Información Del DataFrame")
    def get_dataframe_info(self, alias):
        """
        Obtiene información básica del DataFrame

        Args:
            alias: Alias del DataFrame

        Returns:
            Diccionario con información del DataFrame
        """
        if alias not in self.dataframes:
            raise Exception(f"DataFrame con alias '{alias}' no encontrado")

        df = self.dataframes[alias]
        info = {
            'filas': len(df),
            'columnas': len(df.columns),
            'columnas_nombres': list(df.columns),
            'tipos_datos': df.dtypes.to_dict()
        }

        logger.info(f"Información del DataFrame '{alias}':")
        logger.info(f"  - Filas: {info['filas']}")
        logger.info(f"  - Columnas: {info['columnas']}")
        logger.info(f"  - Nombres: {info['columnas_nombres']}")

        return info

    @keyword("Comparar DataFrames")
    def compare_dataframes(self, alias1, alias2, key_column, comparison_columns=None):
        """
        Compara dos DataFrames y encuentra coincidencias

        Args:
            alias1: Alias del primer DataFrame
            alias2: Alias del segundo DataFrame
            key_column: Columna clave para el merge
            comparison_columns: Lista de columnas a comparar (opcional)

        Returns:
            Lista de coincidencias con metadatos
        """
        if alias1 not in self.dataframes:
            raise Exception(f"DataFrame con alias '{alias1}' no encontrado")
        if alias2 not in self.dataframes:
            raise Exception(f"DataFrame con alias '{alias2}' no encontrado")

        df1 = self.dataframes[alias1]
        df2 = self.dataframes[alias2]

        # Verificar que la columna clave existe en ambos DataFrames
        if key_column not in df1.columns:
            raise Exception(f"Columna clave '{key_column}' no encontrada en DataFrame '{alias1}'")
        if key_column not in df2.columns:
            raise Exception(f"Columna clave '{key_column}' no encontrada en DataFrame '{alias2}'")

        # Si no se especifican columnas de comparación, usar todas las comunes
        if comparison_columns is None:
            comparison_columns = list(set(df1.columns) & set(df2.columns))
        else:
            # Convertir string a lista si es necesario
            if isinstance(comparison_columns, str):
                comparison_columns = [col.strip() for col in comparison_columns.split(',')]

        logger.info(f"Comparando DataFrames '{alias1}' vs '{alias2}'")
        logger.info(f"Columna clave: {key_column}")
        logger.info(f"Columnas a comparar: {comparison_columns}")

        # Realizar merge
        merged = pd.merge(df1, df2, on=key_column, how='inner', suffixes=('_df1', '_df2'))
        logger.info(f"Registros con coincidencia en clave: {len(merged)}")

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

        logger.info(f"Análisis completado - {len(matches)} registros procesados")
        return matches

    @keyword("Obtener DataFrame")
    def get_dataframe(self, alias):
        """
        Obtiene un DataFrame almacenado por su alias

        Args:
            alias: Alias del DataFrame

        Returns:
            DataFrame de pandas
        """
        if alias not in self.dataframes:
            raise Exception(f"DataFrame con alias '{alias}' no encontrado")

        return self.dataframes[alias]

    @keyword("Limpiar DataFrames")
    def clear_dataframes(self):
        """Limpia todos los DataFrames almacenados"""
        self.dataframes.clear()
        logger.info("Todos los DataFrames han sido limpiados")