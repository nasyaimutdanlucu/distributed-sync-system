from collections import OrderedDict
from src.utils.metrics import Metrics

class CacheNode:
    def __init__(self):
        self.cache = {}
        self.lru = OrderedDict()
        self.metrics = Metrics()
        
    def read(self, key):
        if key in self.cache and self.cache[key]['state'] != 'I':
            self.metrics.increment('cache_hit')
            self._update_lru(key)
            return self.cache[key]['value']
        self.metrics.increment('cache_miss')
        return None
    
    def write(self, key, value):
        self.cache[key] = {'state':'M', 'value':value, 'timestamp': time.time()}
        self._update_lru(key)
        self._propagate_invalid(key)
        
    def _update_lru(self, key):
        if key in self.lru:
            self.lru.movetoend(key)
        else:
            self.lru[key] = None
            if len(self.lru) > 100:
                evicted = self.lru.popitem(last=False)
                del self.cache[evicted[0]]
                
    def _propagate_invalid(self, key):
        pass