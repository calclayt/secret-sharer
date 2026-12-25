import pytest
from cryptography.fernet import InvalidToken

from secret_sharer.crypto import decrypt, encrypt, generate_token, hash_token


def test_decrypt_returns_original_text():
    token = generate_token()

    ciphertext = encrypt("pässword 🔑", token)

    assert decrypt(ciphertext, token) == "pässword 🔑"


def test_ciphertext_does_not_contain_plaintext():
    ciphertext = encrypt("my-password", generate_token())

    assert b"my-password" not in ciphertext


def test_wrong_token_cannot_decrypt():
    ciphertext = encrypt("my-password", generate_token())

    with pytest.raises(InvalidToken):
        decrypt(ciphertext, generate_token())


def test_tampered_ciphertext_cannot_decrypt():
    token = generate_token()
    tampered = bytearray(encrypt("my-password", token))
    middle = len(tampered) // 2
    tampered[middle] = ord("A") if tampered[middle] != ord("A") else ord("B")

    with pytest.raises(InvalidToken):
        decrypt(bytes(tampered), token)


def test_tokens_are_unique():
    assert generate_token() != generate_token()


def test_hash_is_repeatable_and_32_bytes():
    token = generate_token()

    assert hash_token(token) == hash_token(token)
    assert len(hash_token(token)) == 32
