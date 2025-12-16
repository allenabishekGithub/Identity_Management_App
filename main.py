from fastapi import FastAPI
from identity_manager import IdentityManager
from models import UserCredentials, PasswordTestRequest, PasswordTestResponse

# Initialize FastAPI app
app = FastAPI(
    title="User Properties API",
    description="Enhanced API with automatic password encryption using bcrypt",
    version="3.0.0"
)

# Initialize IdentityManager
manager = IdentityManager()

@app.get("/")
async def root():
    """Root endpoint with system information"""
    system_info = manager.get_system_info()
    return {
        "message": "User Properties API Server - With Automatic Password Encryption",
        **system_info
    }

@app.get("/users", response_model=dict)
async def get_users():
    """Get current users from the properties file"""
    return manager.get_users().dict()

@app.get("/file-contents", response_model=dict)
async def get_file_contents():
    """Get the current contents of the users.properties file"""
    return manager.get_file_contents().dict()

@app.post("/update-user", response_model=dict)
async def update_user(credentials: UserCredentials):
    """
    Update or add a user and password to the users.properties file
    
    Now accepts both plain text and bcrypt encoded passwords.
    Plain text passwords will be automatically encrypted using bcrypt.
    """
    return manager.update_user(credentials).dict()

@app.post("/add-user", response_model=dict)
async def add_user(credentials: UserCredentials):
    """
    Add a new user with password to the users.properties file
    
    Password can be:
    - Plain text (will be automatically encrypted)
    - Already bcrypt encoded (starting with $2a$)
    
    Set encrypt_password=false to store plain text (not recommended)
    """
    return manager.add_user(credentials).dict()

@app.post("/verify-password", response_model=PasswordTestResponse)
async def verify_password(request: PasswordTestRequest):
    """
    Verify if a plain text password matches a bcrypt hash
    Useful for testing password verification
    """
    is_valid = manager.verify_password(request.plain_password, request.hashed_password)
    return PasswordTestResponse(
        match=is_valid,
        message="Password matches" if is_valid else "Password does not match"
    )

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "User Properties API with Bcrypt",
        "file_accessible": manager.file_info['exists'],
        "features": ["auto_encryption", "password_verification"]
    }

if __name__ == "__main__":
    import uvicorn
    
    print("Starting Enhanced User Properties API Server...")
    print(f"Target file: {manager.file_info['absolute_path']}")
    print(f"File exists: {manager.file_info['exists']}")
    print("Features: Automatic bcrypt password encryption")
    print("Server running on http://localhost:8000")
    print("API Documentation: http://localhost:8000/docs")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )