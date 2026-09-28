"""A minimal obs-websocket (protocol v5) client: the arena drives the broadcast scenes of a local OBS.

Settings in arena.local.json: "obs": {"host": "127.0.0.1", "port": 4455, "password": "..."}.
"""

import base64
import hashlib
import json
import uuid

from websockets.sync.client import connect


class ObsError(RuntimeError):
    pass


class Obs:
    def __init__(self, settings: dict, timeout: float = 10.0, events: int = 0):
        url = f"ws://{settings.get('host', '127.0.0.1')}:{settings.get('port', 4455)}"
        # proxy=None: a proxy from the environment must never carry a local connection.
        self.ws = connect(url, open_timeout=timeout, close_timeout=2, max_size=64 * 2**20, proxy=None)
        self.timeout = timeout
        hello = json.loads(self.ws.recv(timeout=timeout))
        identify = {"rpcVersion": 1, "eventSubscriptions": events}
        auth = hello["d"].get("authentication")
        if auth:
            password = settings.get("password") or ""
            secret = base64.b64encode(hashlib.sha256((password + auth["salt"]).encode()).digest()).decode()
            identify["authentication"] = base64.b64encode(
                hashlib.sha256((secret + auth["challenge"]).encode()).digest()).decode()
        self.ws.send(json.dumps({"op": 1, "d": identify}))
        msg = json.loads(self.ws.recv(timeout=timeout))
        if msg.get("op") != 2:
            raise ObsError(f"OBS refused the connection: {msg}")

    def call(self, request: str, **data) -> dict:
        rid = uuid.uuid4().hex
        self.ws.send(json.dumps({"op": 6, "d": {"requestType": request, "requestId": rid, "requestData": data}}))
        while True:
            msg = json.loads(self.ws.recv(timeout=self.timeout))
            if msg.get("op") == 7 and msg["d"].get("requestId") == rid:
                status = msg["d"]["requestStatus"]
                if not status.get("result"):
                    raise ObsError(f"{request}: {status.get('code')} {status.get('comment', '')}")
                return msg["d"].get("responseData") or {}

    def close(self):
        self.ws.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
