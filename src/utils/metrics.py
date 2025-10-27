from prometheus_client import Counter

class Metrics:
    cache_hit = Counter('cachehit', 'countcache hit')
    cache_miss = Counter('cachemiss', 'count cache miss')