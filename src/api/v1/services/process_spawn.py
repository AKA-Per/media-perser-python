import multiprocessing
import time
import os
from typing import Callable, List, Dict, Any


def worker_queue(task_queue: multiprocessing.Queue, result_queue: multiprocessing.Queue, task_func: Callable):
    for args, kwargs in iter(task_queue.get, None):
        try:
            result = task_func(*args, **kwargs)
            result_queue.put(result)
            
        except Exception as e:
            result_queue.put({"error": str(e), "args": args, "kwargs": kwargs})
    print(f"PID ({os.getpid()}) Exiting.")

class ProcessQueue:
    def __init__(self, worker_func: Callable, num_of_process: int = 4):
       self.task_queue = multiprocessing.Queue()
       self.result_queue = multiprocessing.Queue()
       self.workers = []
       self.worker_func = worker_func
       self.num_of_process = num_of_process
       
       for _ in range(self.num_of_process):
           p = multiprocessing.Process(
               target=worker_queue,
               args=(self.task_queue, self.result_queue, self.worker_func)
           )
           p.start()
           self.workers.append(p)
    
        
    def put_task(self, *args, **kwargs):
        self.task_queue.put((args, kwargs))
        
    def get_result(self, block=True, timeout = None):
        try:
            return self.result_queue.get(block=block, timeout=timeout)
        except Exception as e:
            return None
        
    
    def stop(self):
        for _ in self.workes:
            self.task_queue.put(None) # Flag to notify the worker queue to stop
            
        for p in self.workers:
            p.join()
            

      
    
        
    