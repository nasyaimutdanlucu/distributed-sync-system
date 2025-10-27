from aiohttp import web
from src.nodes.base_node import BaseNode

if __name__ == "__main__":
    node = BaseNode(node_id=1)
    app = node.create_app()
    web.run_app(app, host="0.0.0.0", port=8080)