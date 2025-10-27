import hashlib
import redis
from kafka import KafkaProducer

class QueueNode:
    def __init__(self, nodes):
        self.nodes = nodes
        self.redis = redis.Redis()
        self.hash_ring = self.build_hash_ring()
        self.producer = KafkaProducer(bootstrap_servers=['localhost:9092']) if self.use_kafka else None

    def build_hash_ring(self):
        ring = {}
        for node in self.nodes:
            for i in range(3):
                key = hashlib.md5(f'{node}-{i}'.encode()).hexdigest()
                ring[key] = node
        return dict(sorted(ring.items()))
    
    def getnode(self, key):
        key_hash = hashlib.md5(key.encode()).hexdigest()
        for h in self.hash_ring:
            if key_hash <= h:
                return self.hash_ring[h]
        return list(self.hash_ring.values())[0]
    
    async def enqueue(self, message):
        node = self.getnode(message['id'])
        self.redis.lpush(f'queue:{node}', str(message))
        if self.producer:
            self.producer.send('queue_topic', value=str(message))
            
    async def dequeue(self, consumer_id):
        message = self.redis.rpop(f"queue:{self.node_id}")
        if message:
            return message
        return None
    
    def recover(self):
        pass