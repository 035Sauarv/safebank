import hashlib
import json
import os
import struct

import cbor2
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from webauthn.helpers import bytes_to_base64url as b64


class FakeDevice:
    """Acts like Windows Hello: keeps a private key and signs challenges."""

    def __init__(self, origin="http://localhost:3000"):
        self.origin = origin
        self.key = ec.generate_private_key(ec.SECP256R1())
        self.id = os.urandom(16)
        self.count = 0

    def _client_data(self, kind, challenge):
        data = {"type": kind, "challenge": challenge, "origin": self.origin}
        return json.dumps(data).encode()

    def _credential(self, response):
        return {
            "id": b64(self.id),
            "rawId": b64(self.id),
            "type": "public-key",
            "response": {name: b64(value) for name, value in response.items()},
        }

    def register(self, options):
        point = self.key.public_key().public_numbers()
        public_key = cbor2.dumps(
            {1: 2, 3: -7, -1: 1, -2: point.x.to_bytes(32, "big"), -3: point.y.to_bytes(32, "big")}
        )
        rp_hash = hashlib.sha256(options["rp"]["id"].encode()).digest()
        key_data = bytes(16) + struct.pack(">H", len(self.id)) + self.id + public_key
        auth_data = rp_hash + bytes([0x45]) + struct.pack(">I", 0) + key_data
        return self._credential(
            {
                "clientDataJSON": self._client_data("webauthn.create", options["challenge"]),
                "attestationObject": cbor2.dumps(
                    {"fmt": "none", "attStmt": {}, "authData": auth_data}
                ),
            }
        )

    def login(self, options):
        self.count += 1
        rp_hash = hashlib.sha256(options["rpId"].encode()).digest()
        auth_data = rp_hash + bytes([0x05]) + struct.pack(">I", self.count)
        client_data = self._client_data("webauthn.get", options["challenge"])
        signed = auth_data + hashlib.sha256(client_data).digest()
        return self._credential(
            {
                "clientDataJSON": client_data,
                "authenticatorData": auth_data,
                "signature": self.key.sign(signed, ec.ECDSA(hashes.SHA256())),
            }
        )
