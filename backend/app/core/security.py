"""
Security utilities for encryption and data protection.

Provides encryption/decryption functions for sensitive data like API keys.
"""

import base64
import secrets
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


def get_encryption_key() -> bytes:
    """
    Generate or retrieve the encryption key for data protection.

    In production, this should be stored securely (e.g., environment variable,
    key management service, etc.).
    """
    # Use a key derived from the SECRET_KEY setting
    password = settings.SECRET_KEY.encode()
    salt = b'mycelis_encryption_salt'  # In production, use a random salt stored securely
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
    )
    key = base64.urlsafe_b64encode(kdf.derive(password))
    return key


def encrypt_data(data: str) -> str:
    """
    Encrypt sensitive data like API keys.

    Args:
        data: The plain text data to encrypt

    Returns:
        Base64 encoded encrypted data
    """
    try:
        key = get_encryption_key()
        fernet = Fernet(key)
        encrypted_data = fernet.encrypt(data.encode())
        return base64.urlsafe_b64encode(encrypted_data).decode()
    except Exception as e:
        logger.error(
            "encryption_failed",
            error=str(e),
            error_type=type(e).__name__
        )
        raise


def decrypt_data(encrypted_data: str) -> str:
    """
    Decrypt sensitive data like API keys.

    Args:
        encrypted_data: Base64 encoded encrypted data

    Returns:
        Decrypted plain text data
    """
    try:
        key = get_encryption_key()
        fernet = Fernet(key)
        decoded_data = base64.urlsafe_b64decode(encrypted_data.encode())
        decrypted_data = fernet.decrypt(decoded_data)
        return decrypted_data.decode()
    except Exception as e:
        logger.error(
            "decryption_failed",
            error=str(e),
            error_type=type(e).__name__
        )
        raise


def generate_secure_token(length: int = 32) -> str:
    """
    Generate a secure random token.

    Args:
        length: Length of the token in bytes

    Returns:
        URL-safe base64 encoded token
    """
    token = secrets.token_bytes(length)
    return base64.urlsafe_b64encode(token).decode()