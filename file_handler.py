import os
import re
from typing import List
from fastapi import HTTPException, status

class FileHandler:
    """Handles all file operations for the users.properties file"""
    
    def __init__(self, file_path: str):
        self.file_path = os.path.expanduser(file_path)
    
    def read_file(self) -> List[str]:
        """Read the entire properties file and return as list of lines"""
        try:
            with open(self.file_path, 'r') as file:
                return file.readlines()
        except FileNotFoundError:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"users.properties file not found at {self.file_path}"
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error reading file: {str(e)}"
            )
    
    def write_file(self, lines: List[str]) -> None:
        """Write the entire properties file"""
        try:
            with open(self.file_path, 'w') as file:
                file.writelines(lines)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error writing file: {str(e)}"
            )
    
    def file_exists(self) -> bool:
        """Check if the file exists"""
        return os.path.exists(self.file_path)
    
    def get_file_info(self) -> dict:
        """Get file information"""
        return {
            "file_path": self.file_path,
            "exists": self.file_exists(),
            "absolute_path": os.path.abspath(self.file_path)
        }


class PropertiesParser:
    """Handles parsing and manipulation of properties file content"""
    
    @staticmethod
    def update_users_list(users_list: List[str], new_user: str) -> List[str]:
        """Update the users.list property with the new user"""
        updated = False
        
        for i, line in enumerate(users_list):
            if line.strip().startswith('users.list='):
                # Extract existing users
                if '=' in line:
                    current_users = line.split('=', 1)[1].strip()
                    if current_users:
                        users = [user.strip() for user in current_users.split(',')]
                        if new_user not in users:
                            users.append(new_user)
                            users_list[i] = f"users.list={','.join(users)}\n"
                    else:
                        users_list[i] = f"users.list={new_user}\n"
                updated = True
                break
        
        if not updated:
            # If users.list doesn't exist, add it after the first comment
            insert_pos = 0
            for i, line in enumerate(users_list):
                if line.strip().startswith('#') and 'users' in line.lower():
                    insert_pos = i + 1
                    break
            users_list.insert(insert_pos, f"users.list={new_user}\n")
        
        return users_list
    
    @staticmethod
    def update_user_password(users_list: List[str], username: str, encoded_password: str) -> List[str]:
        """Update or add user password in the properties file"""
        password_line = f"{username}.password={encoded_password}\n"
        password_pattern = re.compile(rf"^{re.escape(username)}\.password=.*$")
        
        updated = False
        
        for i, line in enumerate(users_list):
            if password_pattern.match(line.strip()):
                # Update existing password
                users_list[i] = password_line
                updated = True
                break
        
        if not updated:
            # Add new password entry
            insert_position = len(users_list)
            for i, line in enumerate(users_list):
                if line.strip().startswith('#') and 'credentials' in line.lower():
                    # Insert after the credentials comment
                    insert_position = i + 1
                    # Look for existing password entries after this comment
                    for j in range(i + 1, len(users_list)):
                        if users_list[j].strip().endswith('.password='):
                            insert_position = j + 1
                        elif users_list[j].strip().startswith('#') or users_list[j].strip().startswith('users.list='):
                            break
                    break
            
            users_list.insert(insert_position, password_line)
        
        return users_list
    
    @staticmethod
    def extract_users(users_list: List[str]) -> List[str]:
        """Extract users from the properties file content"""
        users = []
        
        for line in users_list:
            line = line.strip()
            if line.startswith('users.list=') and not line.startswith('#'):
                user_list = line.split('=', 1)[1]
                users.extend([user.strip() for user in user_list.split(',') if user.strip()])
        
        return users