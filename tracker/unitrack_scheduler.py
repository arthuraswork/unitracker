from tracker.core import UniTracker
from tracker.base_collector import AbstractCollector
from tracker.storage import StorageManager
from typing import Literal
from os import getenv
from dotenv import load_dotenv
import time 
from loguru import logger
import schedule

def register(register_interval: schedule.Job, interval: str) -> schedule.Job:
    match interval:
        case 'day':
            return register_interval.day  
        case 'hour':
            return register_interval.hour
        case 'minutes':
            return register_interval.minutes
         

class UnitrackScheduler:


    def __init__(self, collectors: list[AbstractCollector], interval_value: int, interval: Literal['day', 'hour', 'minutes'], sleep: int= 1, name: str = ''):
        if not name:
            self.name = self.__class__.__name__
        else: self.name = name

        self.collectors = collectors
        self.interval_value = interval_value
        self.interval = interval
        self.sleep = sleep
        if not StorageManager.conn:
            load_dotenv()
            logger.info('ENV loaded!')
            StorageManager.connect(getenv('dbname'), getenv('user'), getenv('password'))
            StorageManager.create_schema()
            logger.info('DB connected!')
            
        unitrack: UniTracker = UniTracker(self.collectors)
        register_interval = schedule.every(self.interval_value)
        register(register_interval, self.interval).do(unitrack.fetch_all)
        logger.info(f'{self.name} initialized!')


    def do(self):
        while True:
            schedule.run_pending()
            time.sleep(self.sleep)