import pymongo
from pymongo import MongoClient
from datetime import datetime
import logging
from robot.api.deco import keyword
from robot.api import logger

class MongoKeywords:
    """Keywords personalizados para manejo de MongoDB en Robot Framework"""

    def __init__(self):
        self.client = None
        self.database = None
        self.collection = None
        self.connection_string = None
        self.db_name = None
        self.collection_name = None

    @keyword("Conectar A MongoDB")
    def connect_to_mongodb(self, connection_string, database_name):
        """
        Establece conexión con MongoDB

        Args:
            connection_string: URI de conexión a MongoDB
            database_name: Nombre de la base de datos
        """
        try:
            self.connection_string = connection_string
            self.db_name = database_name

            self.client = MongoClient(connection_string)
            # Verificar conexión
            self.client.admin.command('ping')

            self.database = self.client[database_name]
            logger.info(f"Conectado exitosamente a MongoDB: {database_name}")
            logger.info(f"URI de conexión: {connection_string}")

            return True

        except Exception as e:
            logger.error(f"Error conectando a MongoDB: {str(e)}")
            raise Exception(f"No se pudo conectar a MongoDB: {str(e)}")

    @keyword("Seleccionar Colección")
    def select_collection(self, collection_name):
        """
        Selecciona una colección para trabajar

        Args:
            collection_name: Nombre de la colección
        """
        if not self.database:
            raise Exception("No hay conexión activa a MongoDB. Conecta primero.")

        self.collection_name = collection_name
        self.collection = self.database[collection_name]
        logger.info(f"Colección seleccionada: {collection_name}")

        return True

    @keyword("Insertar Coincidencias En MongoDB")
    def insert_matches_to_mongodb(self, matches_data, add_timestamp=True):
        """
        Inserta las coincidencias en MongoDB

        Args:
            matches_data: Lista de coincidencias a insertar
            add_timestamp: Añadir timestamp automáticamente

        Returns:
            Número de documentos insertados
        """
        if not self.collection:
            raise Exception("No hay colección seleccionada. Selecciona una colección primero.")

        try:
            # Preparar datos para inserción
            documents_to_insert = []

            for match in matches_data:
                document = dict(match)  # Crear copia

                if add_timestamp:
                    document['fecha_procesamiento'] = datetime.now()

                # Asegurar que todos los valores sean serializables
                document = self._make_serializable(document)
                documents_to_insert.append(document)

            if documents_to_insert:
                result = self.collection.insert_many(documents_to_insert)
                inserted_count = len(result.inserted_ids)
                logger.info(f"Se insertaron {inserted_count} documentos en la colección '{self.collection_name}'")

                # Log de ejemplo del primer documento
                if documents_to_insert:
                    logger.debug(f"Ejemplo de documento insertado: {documents_to_insert[0]}")

                return inserted_count
            else:
                logger.info("No hay coincidencias para insertar")
                return 0

        except Exception as e:
            logger.error(f"Error insertando en MongoDB: {str(e)}")
            raise Exception(f"No se pudo insertar en MongoDB: {str(e)}")

    @keyword("Limpiar Colección")
    def clear_collection(self):
        """Elimina todos los documentos de la colección actual"""
        if not self.collection:
            raise Exception("No hay colección seleccionada")

        try:
            result = self.collection.delete_many({})
            logger.info(f"Se eliminaron {result.deleted_count} documentos de la colección '{self.collection_name}'")
            return result.deleted_count

        except Exception as e:
            logger.error(f"Error limpiando colección: {str(e)}")
            raise Exception(f"No se pudo limpiar la colección: {str(e)}")

    @keyword("Contar Documentos En Colección")
    def count_documents_in_collection(self, filtro=None):
        """
        Cuenta documentos en la colección

        Args:
            filtro: Filtro para contar (opcional)

        Returns:
            Número de documentos
        """
        if not self.collection:
            raise Exception("No hay colección seleccionada")

        try:
            if filtro is None:
                filtro = {}

            count = self.collection.count_documents(filtro)
            logger.info(f"La colección '{self.collection_name}' contiene {count} documentos")
            return count

        except Exception as e:
            logger.error(f"Error contando documentos: {str(e)}")
            raise Exception(f"No se pudo contar documentos: {str(e)}")

    @keyword("Buscar Documentos")
    def find_documents(self, filtro=None, limite=10):
        """
        Busca documentos en la colección

        Args:
            filtro: Filtro de búsqueda (opcional)
            limite: Número máximo de documentos a retornar

        Returns:
            Lista de documentos encontrados
        """
        if not self.collection:
            raise Exception("No hay colección seleccionada")

        try:
            if filtro is None:
                filtro = {}

            cursor = self.collection.find(filtro).limit(limite)
            documents = list(cursor)

            logger.info(f"Encontrados {len(documents)} documentos (límite: {limite})")

            # Convertir ObjectId a string para serialización
            for doc in documents:
                if '_id' in doc:
                    doc['_id'] = str(doc['_id'])

            return documents

        except Exception as e:
            logger.error(f"Error buscando documentos: {str(e)}")
            raise Exception(f"No se pudo buscar documentos: {str(e)}")

    @keyword("Verificar Conexión MongoDB")
    def verify_mongodb_connection(self):
        """
        Verifica que la conexión a MongoDB esté activa

        Returns:
            True si la conexión es válida
        """
        try:
            if not self.client:
                return False

            # Hacer ping para verificar conexión
            self.client.admin.command('ping')
            logger.info("Conexión a MongoDB verificada correctamente")
            return True

        except Exception as e:
            logger.error(f"Error verificando conexión: {str(e)}")
            return False

    @keyword("Cerrar Conexión MongoDB")
    def close_mongodb_connection(self):
        """Cierra la conexión a MongoDB"""
        try:
            if self.client:
                self.client.close()
                logger.info("Conexión a MongoDB cerrada")

            self.client = None
            self.database = None
            self.collection = None

        except Exception as e:
            logger.error(f"Error cerrando conexión: {str(e)}")

    @keyword("Obtener Estadísticas De Colección")
    def get_collection_stats(self):
        """
        Obtiene estadísticas de la colección actual

        Returns:
            Diccionario con estadísticas
        """
        if not self.collection:
            raise Exception("No hay colección seleccionada")

        try:
            stats = self.database.command("collStats", self.collection_name)

            result = {
                'nombre': self.collection_name,
                'documentos': stats.get('count', 0),
                'tamaño_bytes': stats.get('size', 0),
                'tamaño_promedio': stats.get('avgObjSize', 0)
            }

            logger.info(f"Estadísticas de la colección '{self.collection_name}':")
            logger.info(f"  - Documentos: {result['documentos']}")
            logger.info(f"  - Tamaño: {result['tamaño_bytes']} bytes")
            logger.info(f"  - Tamaño promedio: {result['tamaño_promedio']} bytes")

            return result

        except Exception as e:
            logger.error(f"Error obteniendo estadísticas: {str(e)}")
            raise Exception(f"No se pudieron obtener estadísticas: {str(e)}")

    def _make_serializable(self, obj):
        """Convierte objetos a formato serializable para MongoDB"""
        if isinstance(obj, dict):
            return {key: self._make_serializable(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._make_serializable(item) for item in obj]
        elif hasattr(obj, 'isoformat'):  # datetime objects
            return obj
        else:
            return obj