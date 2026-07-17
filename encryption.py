import base64
import hashlib
import os
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from django.conf import settings

class AESCipher:
    def __init__(self):
        self.key = hashlib.sha256(settings.ENCRYPTION_KEY.encode()).digest()

    def encrypt(self, data):
        if data is None:
            return None
        iv = os.urandom(16)
        cipher = AES.new(self.key, AES.MODE_CBC, iv)
        encrypted = cipher.encrypt(pad(str(data).encode(), AES.block_size))
        return base64.b64encode(iv + encrypted).decode()

    def decrypt(self, encrypted_data):
        if encrypted_data is None:
            return None
        try:
            raw = base64.b64decode(encrypted_data)
            iv = raw[:16]
            encrypted = raw[16:]
            cipher = AES.new(self.key, AES.MODE_CBC, iv)
            decrypted = unpad(cipher.decrypt(encrypted), AES.block_size)
            return decrypted.decode()
        except Exception:
            return None

aes_cipher = AESCipher()