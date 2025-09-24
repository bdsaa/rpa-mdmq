import pandas as pd
import logging
from robot.api.deco import keyword
from robot.api import logger

class DebugKeywords:
    """Keywords específicos para debugging y diagnóstico del RPA"""

    @keyword("Inspeccionar Archivo Excel Detalladamente")
    def inspect_excel_file_detailed(self, file_path, alias):
        """
        Inspecciona un archivo Excel en detalle para debugging

        Args:
            file_path: Ruta al archivo Excel
            alias: Alias para identificar el archivo
        """
        try:
            logger.info(f"🔍 DEBUGGING - Inspeccionando archivo: {file_path}")

            # Leer archivo con diferentes configuraciones
            logger.info("=" * 60)
            logger.info(f"📁 ARCHIVO: {file_path}")
            logger.info(f"🏷️ ALIAS: {alias}")
            logger.info("=" * 60)

            # Intentar leer con configuración por defecto
            try:
                df_default = pd.read_excel(file_path)
                logger.info(f"✅ Lectura por defecto exitosa")
                logger.info(f"   📊 Dimensiones: {df_default.shape} (filas x columnas)")
                logger.info(f"   📝 Columnas encontradas ({len(df_default.columns)}):")

                for i, col in enumerate(df_default.columns):
                    logger.info(f"      {i+1:2d}. '{col}' (tipo: {df_default[col].dtype})")

                # Mostrar primeras filas
                logger.info(f"   📋 Primeras 3 filas:")
                for i, (idx, row) in enumerate(df_default.head(3).iterrows()):
                    logger.info(f"      Fila {i+1}: {dict(row.head(5))}")  # Primeras 5 columnas

            except Exception as e:
                logger.error(f"❌ Error en lectura por defecto: {str(e)}")

            # Intentar leer con header en diferentes filas
            for header_row in [0, 1, 2]:
                try:
                    logger.info(f"\n🔄 Intentando con header en fila {header_row}:")
                    df_header = pd.read_excel(file_path, header=header_row)
                    logger.info(f"   ✅ Exitoso - Dimensiones: {df_header.shape}")
                    logger.info(f"   📝 Columnas: {list(df_header.columns)[:10]}")  # Primeras 10
                except Exception as e:
                    logger.info(f"   ❌ Falló con header={header_row}: {str(e)}")

            # Verificar hojas disponibles
            try:
                xl_file = pd.ExcelFile(file_path)
                logger.info(f"\n📑 Hojas disponibles: {xl_file.sheet_names}")
            except Exception as e:
                logger.info(f"❌ Error leyendo hojas: {str(e)}")

            # Buscar columnas específicas
            search_terms = ['CODIGO', 'codigo', 'Activo fijo', 'activo fijo', 'ACTIVO FIJO']
            logger.info(f"\n🔍 Buscando columnas clave:")

            for term in search_terms:
                found_columns = [col for col in df_default.columns if term.lower() in str(col).lower()]
                if found_columns:
                    logger.info(f"   ✅ '{term}' encontrado en: {found_columns}")
                else:
                    logger.info(f"   ❌ '{term}' NO encontrado")

            logger.info("=" * 60)
            return df_default

        except Exception as e:
            logger.error(f"🚨 ERROR GENERAL en inspección: {str(e)}")
            raise

    @keyword("Comparar Columnas Entre Archivos")
    def compare_columns_between_files(self, df1, df2, alias1, alias2):
        """
        Compara las columnas entre dos DataFrames para debugging

        Args:
            df1: Primer DataFrame
            df2: Segundo DataFrame
            alias1: Alias del primer DataFrame
            alias2: Alias del segundo DataFrame
        """
        try:
            logger.info(f"🔍 COMPARANDO COLUMNAS ENTRE {alias1} Y {alias2}")
            logger.info("=" * 60)

            cols1 = list(df1.columns)
            cols2 = list(df2.columns)

            logger.info(f"📊 {alias1}: {len(cols1)} columnas")
            for i, col in enumerate(cols1):
                logger.info(f"   {i+1:2d}. '{col}'")

            logger.info(f"\n📊 {alias2}: {len(cols2)} columnas")
            for i, col in enumerate(cols2):
                logger.info(f"   {i+1:2d}. '{col}'")

            # Buscar coincidencias
            logger.info(f"\n🔍 ANÁLISIS DE COINCIDENCIAS:")

            # Columnas exactas
            exact_matches = set(cols1) & set(cols2)
            if exact_matches:
                logger.info(f"✅ Coincidencias exactas ({len(exact_matches)}):")
                for match in sorted(exact_matches):
                    logger.info(f"   - '{match}'")
            else:
                logger.info(f"❌ No hay coincidencias exactas")

            # Buscar similitudes
            logger.info(f"\n🔍 SIMILITUDES (case-insensitive):")
            similar_pairs = []
            for col1 in cols1:
                for col2 in cols2:
                    if col1.lower() == col2.lower() and col1 != col2:
                        similar_pairs.append((col1, col2))
                        logger.info(f"   📝 '{col1}' ≈ '{col2}'")

            if not similar_pairs:
                logger.info(f"   ❌ No hay similitudes encontradas")

            # Buscar columnas clave específicas
            logger.info(f"\n🔑 BÚSQUEDA DE COLUMNAS CLAVE:")
            key_terms = ['codigo', 'activo', 'fijo', 'equipo', 'inventario']

            for term in key_terms:
                matches1 = [col for col in cols1 if term.lower() in col.lower()]
                matches2 = [col for col in cols2 if term.lower() in col.lower()]

                if matches1 or matches2:
                    logger.info(f"   🔍 '{term}':")
                    if matches1:
                        logger.info(f"     {alias1}: {matches1}")
                    if matches2:
                        logger.info(f"     {alias2}: {matches2}")

            logger.info("=" * 60)
            return True

        except Exception as e:
            logger.error(f"🚨 ERROR en comparación de columnas: {str(e)}")
            raise

    @keyword("Verificar Configuración Actual")
    def verify_current_configuration(self, key_col1, key_col2, mapping_string):
        """
        Verifica la configuración actual del mapeo

        Args:
            key_col1: Columna clave del archivo 1
            key_col2: Columna clave del archivo 2
            mapping_string: String de mapeo configurado
        """
        try:
            logger.info(f"🔧 VERIFICANDO CONFIGURACIÓN ACTUAL")
            logger.info("=" * 60)
            logger.info(f"🔑 Columna clave archivo 1: '{key_col1}'")
            logger.info(f"🔑 Columna clave archivo 2: '{key_col2}'")
            logger.info(f"🗺️ Mapeo configurado: '{mapping_string}'")

            # Parsear mapeo
            if mapping_string and mapping_string.strip():
                mappings = mapping_string.split(',')
                logger.info(f"📋 Mapeos individuales ({len(mappings)}):")
                for i, mapping in enumerate(mappings):
                    if ':' in mapping:
                        col1, col2 = mapping.strip().split(':', 1)
                        logger.info(f"   {i+1}. '{col1.strip()}' → '{col2.strip()}'")
                    else:
                        logger.info(f"   {i+1}. ⚠️ Mapeo inválido: '{mapping}'")
            else:
                logger.info(f"⚠️ No hay mapeo configurado")

            logger.info("=" * 60)
            return True

        except Exception as e:
            logger.error(f"🚨 ERROR verificando configuración: {str(e)}")
            raise

    @keyword("Log Datos De Muestra")
    def log_sample_data(self, df, alias, num_rows=5):
        """
        Muestra datos de muestra de un DataFrame

        Args:
            df: DataFrame a inspeccionar
            alias: Alias del DataFrame
            num_rows: Número de filas a mostrar
        """
        try:
            logger.info(f"📊 DATOS DE MUESTRA - {alias}")
            logger.info("=" * 60)

            if len(df) == 0:
                logger.info("⚠️ DataFrame vacío")
                return

            # Mostrar información general
            logger.info(f"📈 Filas: {len(df)}, Columnas: {len(df.columns)}")

            # Mostrar datos de muestra
            sample_df = df.head(num_rows)
            logger.info(f"🔍 Primeras {min(num_rows, len(df))} filas:")

            for i, (idx, row) in enumerate(sample_df.iterrows()):
                logger.info(f"\n   📝 Fila {i+1}:")
                for col in df.columns[:8]:  # Primeras 8 columnas
                    value = row[col]
                    if pd.isna(value):
                        value = "NaN"
                    elif isinstance(value, str) and len(str(value)) > 50:
                        value = str(value)[:50] + "..."
                    logger.info(f"      {col}: {value}")
                if len(df.columns) > 8:
                    logger.info(f"      ... y {len(df.columns) - 8} columnas más")

            logger.info("=" * 60)
            return True

        except Exception as e:
            logger.error(f"🚨 ERROR mostrando datos de muestra: {str(e)}")
            raise