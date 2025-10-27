from src.consensus.raft import Raft

class LockManager:
    def __init__(self, nodes, node_id):
        self.raft = Raft(nodes, node_id)
        self.locks = {}
    
    async def acquirelock(self, lockid, type_='exclusive', node_id=None):
        if await self.raft.replicatelog(f'acquire:{lockid}:{type_}:{node_id}'):
            if lockid not in self.locks or self.locks[lockid]['type'] == 'shared':
                self.locks[lockid] = {'type': type_, 'owner': node_id}
                print(f'[Node {node_id}] Lock {lockid} telah berhasil diambil ({type_})')
                return True
            else:
                print(f'[Node {node_id}] Lock {lockid} gagal')
                return False
        
    async def releaselock(self, lockid):
        if lockid in self.locks:
            del self.locks[lockid]
            await self.raft.replicatelog(f'release:{lockid}')
    
    def detect_deadlock(self):
        return False