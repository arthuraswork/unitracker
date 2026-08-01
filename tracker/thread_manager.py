from tracker.unitrack_scheduler import UnitrackScheduler
from dataclasses import dataclass
from concurrent.futures import ThreadPoolExecutor
from tracker.logger import log
from datetime import datetime
import time


@dataclass
class ThreadManager:
    schedulers: list[UnitrackScheduler]

    def run(self):
        start_time = datetime.now()
        max_workers = len(self.schedulers)
        log.info(f"Starting {max_workers} schedulers!")
        with ThreadPoolExecutor(max_workers=max_workers) as exec:
            for sch in self.schedulers:
                exec.submit(sch.do())
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                log.info(f"Stopping! Waiting for threads... uptime={(datetime.now()-start_time)}")
                return
            except Exception as e:
                log.error(f"Exception on treads: {e}")