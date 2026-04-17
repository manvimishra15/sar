from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter()
users = {}


class AuthRequest(BaseModel):
    email: str
    password: str


@router.post("/signup")
def signup(data: AuthRequest):
    if data.email in users:
        raise HTTPException(status_code=400, detail="User already exists")

    users[data.email] = data.password
    return {"message": "User created successfully"}


@router.post("/login")
def login(data: AuthRequest):
    if users.get(data.email) != data.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    return {
        "token": "dummy-token",
        "email": data.email
    }
