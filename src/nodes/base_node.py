import asyncio
import os
from aiohttp import web
from src.utils.config import Config
from src.communication.message_passing import MessagePassing
from src.communication.failure_detector import FailureDetector
from src.consensus.raft import Raft
from src.nodes.lock_manager import LockManager

class BaseNode:
    def __init__(self):
        self.node_id = int(os.getenv("NODE_ID", 1))
        self.config = Config()
        self.message_passing = MessagePassing(self.node_id)
        self.failure_detector = FailureDetector(self.node_id)
        self.app = web.Application()
        self.app.router.add_post('/message', self.handle_message)
        
        self.peers = [1,2,3]
        self.peers.remove(self.node_id)
        self.raft = Raft(self.node_id, self.peers, self.message_passing, apply_callback=self.apply_committed)
        self.lockmanager = LockManager(self.node_id, self.raft, self.message_passing, self.peers)
        self.app.router.add_post('/message', self.handle_message)
        self.app.router.add_post("/raft/request_vote", self.raft_request_vote)
        self.app.router.add_post("/raft/append_entries", self.raft_append_entries)
        self.app.router.add_post("/lock/acquire", self.handle_lock_acquire)
        self.app.router.add_post("/lock/release", self.handle_lock_release)
        self.app.router.add_get("/lock/status", self.handle_lock_status)

    async def start(self):
        await self.raft.start()
        print(f'Node {self.node_id} sedang berjalan, raft state {self.raft.state}')
        runner = web.AppRunner(self.app)
        await runner.setup()
        site = web.TCPSite(runner, '0.0.0.0', 8080)
        await site.start()
        while True:
            await asyncio.sleep(3600)

    async def handle_message(self, request):
        data = await request.json()
        print(f'[Node {self.node_id}] Penerimaan pesan: {data}')
        return web.json_response({"status": "Pesan telah diterima", "receiver": self.node_id})
            
    def create_app(self):
        app = web.Application()
        app.router.add_post("/message", self.handle_message)
        return app
    
    async def apply_committed(self, command):
        await self.lockmanager.apply(command)

    async def raft_request_vote(self, request):
        payload = await request.json()
        res = await self.raft.handle_request_vote(payload)
        return web.json_response(res)

    async def raft_append_entries(self, request):
        payload = await request.json()
        res = await self.raft.handle_append_entries(payload)
        return web.json_response(res)
    
    async def handle_lock_acquire(self, request):
        payload = await request.json()
        payload.setdefault("owner", self.node_id)
        payload.setdefault("request_id", f"{self.node_id}-{int(time.time()*1000)}")
        if self.raft.state != "leader":
            return web.json_response({"status":"not_leader", "leader": None})
        res = await self.lockmgr.propose_lock({"op":"acquire", "lock_id": payload["lock_id"], "lock_type": payload.get("lock_type","exclusive"), "owner": self.node_id, "req_id": payload["req_id"]})
        return web.json_response(res)

    async def handle_lock_release(self, request):
        payload = await request.json()
        payload.setdefault("owner", self.node_id)
        if self.raft.state != "leader":
            return web.json_response({"status":"not_leader", "leader": None})
        res = await self.lockmanager.propose_lock({"op":"release", "lock_id": payload["lock_id"], "owner": self.node_id, "req_id": payload.get("req_id")})
        return web.json_response(res)

    async def handle_lock_status(self, request):
        lock_id = request.query.get("lock_id")
        return web.json_response(self.lockmanager.status(lock_id))

if __name__ == "__main__":
    node = BaseNode()
    asyncio.run(node.start())