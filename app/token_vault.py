from cryptography.fernet import Fernet, InvalidToken
from app.config import get_settings

def _cipher() -> Fernet:
    key = get_settings().meta_access_token_encryption_key
    if not key:
        raise RuntimeError("META_ACCESS_TOKEN_ENCRYPTION_KEY is not configured.")
    try:
        return Fernet(key.encode())
    except Exception as exc:
        raise RuntimeError("META_ACCESS_TOKEN_ENCRYPTION_KEY must be a valid Fernet key.") from exc

def encrypt_token(token: str) -> str:
    if not token:
        raise ValueError("Token cannot be empty.")
    return _cipher().encrypt(token.encode()).decode()

def decrypt_token(ciphertext: str) -> str:
    try:
        return _cipher().decrypt(ciphertext.encode()).decode()
    except InvalidToken as exc:
        raise RuntimeError("Stored Meta token could not be decrypted.") from exc
