from tracker.core import UniTracker
from tracker.base_collector import AbstractCollector
from tracker.storage import StorageManager
from typing import Literal
from os import getenv
from dotenv import load_dotenv
import time 
from tracker.logger import log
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

        load_dotenv()
        log.info('ENV loaded!')
        self.stor = StorageManager()
        self.stor.connect(getenv('dbname'), getenv('user'), getenv('password'))
        self.stor.create_schema()

        log.info('DB connected!')
            
        unitrack: UniTracker = UniTracker(self.collectors)
        register_interval = schedule.every(self.interval_value)
        register(register_interval, self.interval).do(unitrack.fetch_all, stor=self.stor)
        log.info(f'{self.name} initialized!')


    def do(self):
        while True:
            schedule.run_pending()
            time.sleep(self.sleep)