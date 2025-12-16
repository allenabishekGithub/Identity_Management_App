import bcrypt
import re
from typing import Tuple

class PasswordUtils:
    """Handles password encryption and validation"""
    
    @staticmethod
    def encrypt_password(password: str) -> str:
        """
        Encrypt a plain text password using bcrypt
        Returns the encrypted password in the format used by the properties file
        """
        # Generate salt and hash the password
        salt = bcrypt.gensalt(rounds=12)
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')
    
    @staticmethod
    def validate_password_format(password: str) -> bool:
        """
        Validate if password is either plain text or already bcrypt encoded
        """
        if not password:
            return False
        
        # If it's already bcrypt encoded (starts with $2a$, $2b$, etc.)
        if password.startswith('$2'):
            return True
        
        # If it's plain text, it should have reasonable length
        return 1 <= len(password) <= 100
    
    @staticmethod
    def is_bcrypt_encoded(password: str) -> bool:
        """Check if password is already bcrypt encoded"""
        return password.startswith('$2')
    
    @staticmethod
    def prepare_password_for_storage(password: str) -> str:
        """
        Prepare password for storage - encrypt if plain text, return as-is if already encrypted
        """
        if PasswordUtils.is_bcrypt_encoded(password):
            return password
        else:
            return PasswordUtils.encrypt_password(password)
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """
        Verify a plain text password against a bcrypt hash
        """
        try:
            return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))
        except Exception:
            return False