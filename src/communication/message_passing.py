import aiohttp
import asyncio
import logging
from src.utils.config import Config

class MessagePassing:
    def __init__(self, node_id):
        self.node_id = node_id
        self.config = Config()
        self.logger =  logging.getLogger(f'Node - {node_id}')

    async def send(self, target_node, message):
        url = f'http://node{target_node}:8080/message'
        if getattr(self.config, 'Network_Partition_Sim', False):
            await asyncio.sleep(4)   
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json = message) as resp:
                    if resp.status==200:
                        self.logger.info(f'Pengiriman pesan berhasil ke node{target_node}:{message}')
                    else:
                        self.logger.warning(f"Pengiriman gagal ke node{target_node}, status:{resp.status}")
                        
        except aiohttp.ClientError as err:
            self.logger.err(f'Pengiriman gagal ke node{target_node}:{err}')
            
    async def send_rpc(self, target_node, path, payload, timeout=4):
        url = f"http://node{target_node}:8080{path}"
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=payload, timeout=timeout) as resp:
                    data = await resp.json()
                    return resp.status, data
        except Exception as err:
            self.logger.debug((f'RPC ke{url} gagal:{err}'))
            return None, {"error": str(err)}