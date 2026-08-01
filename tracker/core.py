from dataclasses import dataclass
from tracker.base_collector import AbstractCollector
from loguru import logger
from tracker.storage import StorageManager
from enum import Enum

class Steps(str, Enum):
    BASE_STEP = 'BaseStep'
    COLLECTING_DATA = 'CollectingData'
    STORAGE_PUTTING = 'StoragePutting'
    SUCCESS_COLLECTION = 'SuccessCollection'



@dataclass
class UniTracker:
    collectors: list[AbstractCollector]

    def fetch_all(self):
        step = Steps.BASE_STEP
        for collector in self.collectors:
            step = Steps.COLLECTING_DATA
            try:
                result = collector.collect()
                step = Steps.STORAGE_PUTTING
                StorageManager.receive(collector.name, result)
                step = Steps.SUCCESS_COLLECTION
                logger.info(f"{collector.name}:{step.value}:*")
                
            except Exception as e:
                logger.error(f"{collector.name}:{step.value}:{e.__class__.__name__}")

