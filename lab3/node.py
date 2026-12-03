"""Lab 3: one blockchain node as a small HTTP service (starter).

Run three of them in three terminals:
    python lab3/node.py --port 5001
    python lab3/node.py --port 5002
    python lab3/node.py --port 5003
or let lab3/network.py start them for you.
"""
from __future__ import annotations

import argparse
from typing import Callable

import requests
from flask import Flask, jsonify, request

from blockchain import Blockchain, total_work


def http_fetch_chain(peer: str) -> list[dict]:
    return requests.get(f"{peer}/chain", timeout=5).json()["blocks"]


def create_app(bc: Blockchain, fetch_chain: Callable[[str], list[dict]] = http_fetch_chain) -> Flask:
    app = Flask(__name__)
    peers: set[str] = set()
    app.config["peers"] = peers

    def summary() -> dict:
        return {"length": len(bc.chain), "work": total_work(bc.chain), "head": bc.last_block.hash}

    @app.get("/chain")
    def chain():
        return jsonify({**summary(), "blocks": bc.to_list()})

    @app.post("/transactions")
    def transactions():
        try:
            bc.add_transaction(request.get_json(force=True))
        except (ValueError, KeyError, TypeError) as e:
            return jsonify({"error": str(e)}), 400
        return jsonify({"mempool": len(bc.mempool)}), 201

    @app.post("/mine")
    def mine():
        body = request.get_json(force=True, silent=True) or {}
        block = bc.mine_block(body.get("miner", "unknown-miner"))
        return jsonify({**summary(), "block": block.to_dict()}), 201

    @app.post("/nodes/register")
    def register():
        nodes = (request.get_json(force=True, silent=True) or {}).get("nodes", [])
        peers.update(n.rstrip("/") for n in nodes)
        return jsonify({"peers": sorted(peers)}), 201

    @app.get("/nodes/resolve")
    def resolve():
        """Ask every peer for its chain; adopt the best valid one with more work than ours."""
        replaced = False
        # TODO Step 5: for each peer (sorted), fetch its blocks with fetch_chain(peer),
        # turn them into Block objects with Blockchain.blocks_from_list, and offer them to
        # bc.replace_chain. A peer that is down or sends garbage must be skipped, not crash us.
        return jsonify({**summary(), "replaced": replaced})

    return app


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--port", type=int, default=5001)
    p.add_argument("--bits", type=int, default=16, help="network minimum difficulty in bits")
    args = p.parse_args()
    create_app(Blockchain(min_bits=args.bits)).run(host="127.0.0.1", port=args.port)
