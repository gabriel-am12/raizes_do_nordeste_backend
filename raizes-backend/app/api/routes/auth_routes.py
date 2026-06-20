from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.schemas.auth import LoginRequest, TokenResponse
from app.application.services.security_service import (
    create_access_token,
    verify_password,
)
from app.domain.models.user import User
from app.infrastructure.database.database import get_db

router = APIRouter(
    prefix="/auth",
    tags=["Auth"],
)


@router.post("/login", response_model=TokenResponse)
def login(login_data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(
        User.email == login_data.email
    ).first()

    if not user:
        raise HTTPException(
            status_code=401,
            detail="E-mail inválido"
        )

    password_is_valid = verify_password(
        login_data.password,
        user.password,
    )

    if not password_is_valid:
        raise HTTPException(
            status_code=401,
            detail="Senha inválido."
        )

    token = create_access_token({
        "sub": str(user.id),
        "role": user.role,
    })

    return {
        "access_token": token,
        "token_type": "bearer",
    }