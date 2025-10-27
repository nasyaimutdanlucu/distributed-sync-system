import asyncio
import time

class FailureDetector:
    def __init__(self, node_id):
        self.node_id = node_id
        self.lasthearthbeat = {}
        
    async def monitor(self):
        while True:
            await asyncio.sleep(1)