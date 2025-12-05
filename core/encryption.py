import os
import base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

class Encryption:
    def __init__(self, key: str):
        if len(key) < 32:
            key = key.ljust(32)
        self.key = key[:32].encode() if isinstance(key, str) else key[:32]
    
    def encrypt_token(self, token: str) -> str:
        aesgcm = AESGCM(self.key)
        nonce = os.urandom(12)
        ciphertext = aesgcm.encrypt(nonce, token.encode(), None)
        return base64.b64encode(nonce + ciphertext).decode()
    
    def decrypt_token(self, cipher: str) -> str:
        aesgcm = AESGCM(self.key)
        data = base64.b64decode(cipher)
        nonce, ciphertext = data[:12], data[12:]
        return aesgcm.decrypt(nonce, ciphertext, None).decode()
