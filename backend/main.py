from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
import psutil
import docker
import os
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel

# Security Configs
SECRET_KEY = "d6a3228afe30cccfbed35c2910d5fa7833826289bf2daeadfbdbbe32a90eed76"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 1 day

# Default Admin (In a real app, use a DB)
# For now, we use environment variables or defaults
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
# Password 'skyguard2025' hashed for the example
ADMIN_PASSWORD_HASH = os.getenv("ADMIN_PASSWORD_HASH", "b2")

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

app = FastAPI(title="SkyGuard API")
client = docker.from_env()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class Token(BaseModel):
    access_token: str
    token_type: str

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

@app.post("/token", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    if form_data.username != ADMIN_USERNAME or not verify_password(form_data.password, ADMIN_PASSWORD_HASH):
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    access_token = create_access_token(data={"sub": form_data.username})
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/stats")
async def get_stats(token: str = Depends(oauth2_scheme)):
    return {
        "cpu": psutil.cpu_percent(),
        "memory": psutil.virtual_memory().percent,
        "disk": psutil.disk_usage('/').percent,
        "uptime": datetime.fromtimestamp(psutil.boot_time()).isoformat()
    }

@app.get("/containers")
async def list_containers(token: str = Depends(oauth2_scheme)):
    containers = client.containers.list(all=True)
    return [{
        "id": c.id[:12],
        "name": c.name,
        "status": c.status,
        "image": c.image.tags[0] if c.image.tags else "unknown",
        "ports": c.ports
    } for c in containers]

@app.post("/containers/{name}/action")
async def container_action(name: str, action: str, token: str = Depends(oauth2_scheme)):
    try:
        container = client.containers.get(name)
        if action == "start": container.start()
        elif action == "stop": container.stop()
        elif action == "restart": container.restart()
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
