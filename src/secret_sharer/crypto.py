import hashlib

from cryptography.fernet import Fernet


def generate_token() -> str:
    return Fernet.generate_key().decode()


def hash_token(token: str) -> bytes:
    return hashlib.sha256(token.encode()).digest()


def encrypt(plaintext: str, token: str) -> bytes:
    return Fernet(token).encrypt(plaintext.encode())


def decrypt(ciphertext: bytes, token: str) -> str:
    return Fernet(token).decrypt(ciphertext).decode()
