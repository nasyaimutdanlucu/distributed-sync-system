from dotenv import load_dotenv
import os

load_dotenv()
class Config:
    redis_host = os.getenv('rRedis_Host', 'localhost')
    redis_port = int(os.getenv('Redis_Port', 6379))
    node_count = int(os.getenv('Node_Count', 3))
    network_partition_sim = bool(int(os.getenv('Network_Partition_Sim', 0)))
    geo_regions = os.getenv('Geo_Regions', 'us-east').split(',')
    monitoring_enabled = bool(int(os.getenv('Monitoring_Enabled', 1)))