from datetime import datetime
import psycopg2 
import json
from tracker.logger import log

class StorageManager:
    conn = None
    @classmethod
    def receive(self, collector_name: str, data: dict):
        SQL = """--sql 
        INSERT INTO
            unitrack
                (collector_name, dtime, data)
            VALUES 
                (%s, %s, %s) 
        
        """
        try:
            bson_data = json.dumps(data)
            dtime = datetime.now()
            with self.conn.cursor() as cursor:
                cursor.execute(SQL, (collector_name, dtime, bson_data))
            log.info(f"Inserted!")
        except Exception as e:
            log.error(f"{e}")

    @classmethod
    def create_schema(self):
        SQL = """--sql
        CREATE TABLE IF NOT EXISTS unitrack(
            id SERIAL PRIMARY KEY,
            collector_name VARCHAR(64),
            dtime timestamp,
            data jsonb
        )
        """
        try:
            with self.conn.cursor() as cursor:
                cursor.execute(SQL)
                log.info(f"Table created!")
        except Exception as e:
            log.error(f"{e}")

    @classmethod
    def connect(self, dbname: str, user: str, password: str, host='localhost', port='5432', autocommit=True):
        try:
            self.conn = psycopg2.connect(dbname=dbname, user=user, password=password, host=host, port=port)
            self.conn.autocommit = autocommit
            log.info('Connected!')
        except Exception as e:
            log.info(e)
            exit(1)