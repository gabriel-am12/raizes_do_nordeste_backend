from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps.auth import require_admin
from app.api.schemas.stock import (
    StockMovement,
    StockResponse,
)
from app.domain.models.product import Product
from app.domain.models.stock import Stock
from app.infrastructure.database.database import get_db

router = APIRouter(
    prefix="/stock",
    tags=["Stock"],
    dependencies=[Depends(require_admin)],
)


@router.post("/entry", response_model=StockResponse)
def stock_entry(
    movement: StockMovement,
    db: Session = Depends(get_db),
):
    product = db.query(Product).filter(
        Product.id == movement.product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Produto não encontrado.",
        )

    stock = db.query(Stock).filter(
        Stock.product_id == movement.product_id
    ).first()

    if not stock:
        stock = Stock(
            product_id=movement.product_id,
            quantity=movement.quantity,
        )

        db.add(stock)

    else:
        stock.quantity += movement.quantity

    db.commit()
    db.refresh(stock)

    return stock


@router.post("/output", response_model=StockResponse)
def stock_output(
    movement: StockMovement,
    db: Session = Depends(get_db),
):
    stock = db.query(Stock).filter(
        Stock.product_id == movement.product_id
    ).first()

    if not stock:
        raise HTTPException(
            status_code=404,
            detail="Estoque não encontrado.",
        )

    if stock.quantity < movement.quantity:
        raise HTTPException(
            status_code=400,
            detail="Quantidade insuficiente em estoque.",
        )

    stock.quantity -= movement.quantity

    db.commit()
    db.refresh(stock)

    return stock


@router.get("/", response_model=list[StockResponse])
def list_stock(
    db: Session = Depends(get_db),
):
    return db.query(Stock).all()