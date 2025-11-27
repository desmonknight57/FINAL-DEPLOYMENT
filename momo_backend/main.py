from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from auth import AuthService
from models import UserCreate, UserLogin, OTPRequest
from database import init_db
import uvicorn

# Initialize database
init_db()

# Create FastAPI app
app = FastAPI(
    title="MTN MoMo API",
    description="Backend API for MTN MoMo authentication",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "MTN MoMo API is running"}

@app.post("/auth/register")
async def register(user_data: UserCreate):
    result = AuthService.register_user(user_data)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result

@app.post("/auth/request-otp")
async def request_otp(otp_request: OTPRequest):
    result = AuthService.request_otp(otp_request)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result

@app.post("/auth/login")
async def login(login_data: UserLogin):
    result = AuthService.verify_otp_and_login(login_data)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "MTN MoMo API"}

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True  # Enable auto-reload during development
    )