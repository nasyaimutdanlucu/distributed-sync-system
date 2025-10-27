import asyncio
import random
import redis

class Raft:
    def __init__(self, nodes, node_id):
        self.nodes = nodes
        self.node_id = node_id
        self.term = 0
        self.voted._for = None
        self.log = []
        self.commit_index = 0
        self.leader = None
        self.redis = redis.Redis(host='redis', port=6379, decode_responses=True)
        
    async def start_election (self):
        self.term += 1
        self.voted_for = self.node_id
        votes = 1
        print(f'[Node {self.node_id}] Memulai election{self.term}')
        
        for node in self.nodes:
            if node != self.node_id:
                votes += random.choice([0,1])
                
        if votes > len(self.nodes) // 2:
            self.leader = self.node_id
            print(f'[Node {self.node_id}] Menjadi Leader {self.term}')
            return True
        else:
            print(f'[Node {self.node_id}] Election gagal, suara hanya didapatkan {votes}')
            return False
    
    async def replicatelog(self, entry):
        self.log.append(entry)
        self.commit_index += 1
        key = f'log:{self.commit_index}'
        self.redis.set(key, str(entry))
        print(f'[Node {self.node_id}] Replikasi log -> {entry}')
        return True