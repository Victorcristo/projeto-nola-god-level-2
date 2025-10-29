from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from fastapi.responses import JSONResponse

router = APIRouter()

# Usuário demo fixo
DEMO_USER = {
    "email": "admin@nola.com",
    "password": "admin123",
    "name": "Admin Demo"
}


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class LoginResponse(BaseModel):
    email: EmailStr
    name: str
    token: str


@router.post("/login", response_model=LoginResponse)
def login(data: LoginRequest):
    # Autenticação simples: compara com usuário demo
    if data.email == DEMO_USER["email"] and data.password == DEMO_USER["password"]:
        # Token fictício para demo
        token = "demo-token-123"
        return LoginResponse(email=DEMO_USER["email"], name=DEMO_USER["name"], token=token)
    raise HTTPException(status_code=401, detail="Credenciais inválidas")
