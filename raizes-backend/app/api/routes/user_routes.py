from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.schemas.user import UserCreate, UserResponse
from app.domain.models.user import User
from app.infrastructure.database.database import get_db
from app.application.services.security_service import hash_password

router = APIRouter(
    prefix="/users",
    tags=["Users"],
)


@router.post("/", response_model=UserResponse, status_code=201)
def create_user(user_data: UserCreate, db: Session = Depends(get_db)):
    user_exists = db.query(User).filter(
        User.email == user_data.email
    ).first()

    if user_exists:
        raise HTTPException(
            status_code=409,
            detail="Já existe um usuário com este e-mail."
        )

    user = User(
        name=user_data.name,
        email=user_data.email,
        password=hash_password(user_data.password),
        role=user_data.role,
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user