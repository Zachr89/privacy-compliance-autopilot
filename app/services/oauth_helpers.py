from cryptography.fernet import Fernet
from app.config import settings
import base64

# Generate encryption key from secret
def get_cipher():
    # Use first 32 bytes of secret key, base64 encoded
    key = base64.urlsafe_b64encode(settings.secret_key.encode()[:32])
    return Fernet(key)

def encrypt_token(token: str) -> str:
    """Encrypt OAuth tokens before storing in database"""
    cipher = get_cipher()
    return cipher.encrypt(token.encode()).decode()

def decrypt_token(encrypted_token: str) -> str:
    """Decrypt OAuth tokens when retrieving from database"""
    cipher = get_cipher()
    return cipher.decrypt(encrypted_token.encode()).decode()
