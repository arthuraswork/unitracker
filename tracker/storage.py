from datetime import datetime
import psycopg2 
from loguru import logger
import json

class StorageManager:

    @classmethod
    def receive(cls, collector_name: str, data: dict):
        SQL = """--sql 
        INSERT INTO
            unitrack
                (collector_name, dtime, data)
            VALUES 
                (%s, %s, %s) 
        
        """
        try:
            bson_data = json.dumps(data)
            dtime = datetime.now().isoformat()
            with cls.conn.cursor() as cursor:
                cursor.execute(SQL, (collector_name, dtime, bson_data))
                logger.info(f"Inserted!")
        except Exception as e:
            logger.error(f"{e}")

    @classmethod
    def create_schema(cls):
        SQL = """--sql
        CREATE TABLE IF NOT EXISTS unitrack(
            id SERIAL PRIMARY KEY,
            collector_name VARCHAR(64),
            dtime timestamp,
            data jsonb
        )
        """
        try:
            with cls.conn.cursor() as cursor:
                cursor.execute(SQL)
                logger.info(f"Table created!")
        except Exception as e:
            logger.error(f"{e}")

    @classmethod
    def connect(cls, dbname: str, user: str, password: str, host='localhost', port='5432', autocommit=True):
        try:
            cls.conn = psycopg2.connect(dbname=dbname, user=user, password=password, host=host, port=port)
            cls.conn.autocommit = autocommit
            logger.info('Connected!')
        except Exception as e:
            logger.info(e)

    @classmethod
    def select(self, query):
        ...