from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps.auth import get_current_user, require_admin
from app.api.schemas.unit import UnitCreate, UnitResponse
from app.domain.models.unit import Unit
from app.infrastructure.database.database import get_db

router = APIRouter(
    prefix="/units",
    tags=["Units"],
    dependencies=[Depends(get_current_user)],
)


@router.post("/", response_model=UnitResponse, status_code=201)
def create_unit(
    unit_data: UnitCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_admin),
):
    unit = Unit(
        name=unit_data.name,
        address=unit_data.address,
        city=unit_data.city,
    )

    db.add(unit)
    db.commit()
    db.refresh(unit)

    return unit


@router.get("/", response_model=list[UnitResponse])
def list_units(db: Session = Depends(get_db)):
    return db.query(Unit).all()


@router.get("/{unit_id}", response_model=UnitResponse)
def get_unit(
    unit_id: int,
    db: Session = Depends(get_db),
):
    unit = db.query(Unit).filter(Unit.id == unit_id).first()

    if not unit:
        raise HTTPException(
            status_code=404,
            detail="Unidade não encontrada.",
        )

    return unit