from fastapi import HTTPException, status
from typing import Tuple  # Add this import
from models import UserCredentials, UserResponse, UsersListResponse, FileContentsResponse
from file_handler import FileHandler, PropertiesParser
from password_utils import PasswordUtils
import re  # Add this import

class IdentityManager:
    """Main manager class that orchestrates all identity management operations"""
    
    def __init__(self, file_path: str = "~/true-connector/ecc_resources_consumer/users.properties"):
        # Initialize file handler
        self.file_handler = FileHandler(file_path)
        
        # Initialize properties parser
        self.properties_parser = PropertiesParser()
        
        # Initialize password utils
        self.password_utils = PasswordUtils()
        
        # Store file info
        self.file_info = self.file_handler.get_file_info()
        
        print(f"Identity Manager initialized for: {self.file_info['absolute_path']}")
        print(f"File exists: {self.file_info['exists']}")
    
    def validate_credentials(self, credentials: UserCredentials) -> Tuple[bool, str]:
        """Validate user credentials format and return (is_valid, error_message)"""
        if not credentials.username or not credentials.username.strip():
            return False, "Username is required"
        
        if not credentials.password or not credentials.password.strip():
            return False, "Password is required"
        
        # Validate username format (alphanumeric and underscores)
        if not re.match(r'^[a-zA-Z0-9_]+$', credentials.username):
            return False, "Username can only contain letters, numbers, and underscores"
        
        # Validate password format
        if not self.password_utils.validate_password_format(credentials.password):
            return False, "Password must be either plain text (1-100 characters) or bcrypt encoded (starting with $2)"
        
        return True, ""
    
    def update_user(self, credentials: UserCredentials) -> UserResponse:
        """
        Update or add a user and password to the users.properties file
        
        Now accepts both plain text and bcrypt encoded passwords.
        Plain text passwords will be automatically encrypted.
        """
        is_valid, error_message = self.validate_credentials(credentials)
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_message
            )
        
        try:
            # Prepare password for storage (encrypt if plain text)
            password_was_encrypted = False
            if credentials.encrypt_password and not self.password_utils.is_bcrypt_encoded(credentials.password):
                storage_password = self.password_utils.encrypt_password(credentials.password)
                password_was_encrypted = True
            else:
                storage_password = credentials.password
                password_was_encrypted = False
            
            # Read current file
            lines = self.file_handler.read_file()
            
            # Update users list
            lines = self.properties_parser.update_users_list(lines, credentials.username)
            
            # Update user password
            lines = self.properties_parser.update_user_password(lines, credentials.username, storage_password)
            
            # Write back to file
            self.file_handler.write_file(lines)
            
            return UserResponse(
                message="User updated successfully",
                username=credentials.username,
                status="success",
                file_updated=self.file_info['absolute_path'],
                password_encrypted=password_was_encrypted
            )
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Unexpected error: {str(e)}"
            )
    
    def get_users(self) -> UsersListResponse:
        """Get current users from the properties file"""
        lines = self.file_handler.read_file()
        users = self.properties_parser.extract_users(lines)
        
        return UsersListResponse(
            users=users,
            total_users=len(users),
            file_path=self.file_info['absolute_path']
        )
    
    def get_file_contents(self) -> FileContentsResponse:
        """Get the current contents of the users.properties file"""
        try:
            lines = self.file_handler.read_file()
            contents = ''.join(lines)
            
            return FileContentsResponse(
                file_path=self.file_info['absolute_path'],
                contents=contents
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error reading file: {str(e)}"
            )
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify a plain text password against a bcrypt hash"""
        return self.password_utils.verify_password(plain_password, hashed_password)
    
    def get_system_info(self) -> dict:
        """Get system information"""
        return {
            "manager": "Identity Manager",
            "version": "2.0.0",
            "file_info": self.file_info,
            "features": ["auto_password_encryption", "bcrypt_support"],
            "status": "running"
        }
    
    def add_user(self, credentials: UserCredentials) -> UserResponse:
        """Add a new user with encoded password to the users.properties file"""
        return self.update_user(credentials)