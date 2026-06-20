from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps.auth import get_current_user
from app.api.schemas.order import (
    OrderCreate,
    OrderResponse,
    OrderStatusUpdate,
)
from app.domain.models.order import Order
from app.domain.models.order_item import OrderItem
from app.domain.models.product import Product
from app.domain.models.stock import Stock
from app.domain.models.unit import Unit
from app.domain.models.user import User
from app.infrastructure.database.database import get_db

router = APIRouter(
    prefix="/orders",
    tags=["Orders"],
    dependencies=[Depends(get_current_user)],
)


@router.post("/", response_model=OrderResponse, status_code=201)
def create_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db),
):
    client = db.query(User).filter(
        User.id == order_data.client_id
    ).first()

    if not client:
        raise HTTPException(
            status_code=404,
            detail="Cliente não encontrado.",
        )

    unit = db.query(Unit).filter(
        Unit.id == order_data.unit_id
    ).first()

    if not unit:
        raise HTTPException(
            status_code=404,
            detail="Unidade não encontrada.",
        )

    if order_data.channel not in ["APP", "TOTEM", "BALCAO", "PICKUP", "WEB"]:
        raise HTTPException(
            status_code=422,
            detail="Canal do pedido inválido.",
        )

    if not order_data.items:
        raise HTTPException(
            status_code=422,
            detail="O pedido precisa ter pelo menos um item.",
        )

    total = Decimal("0.00")
    checked_items = []

    for item in order_data.items:
        product = db.query(Product).filter(
            Product.id == item.product_id
        ).first()

        if not product:
            raise HTTPException(
                status_code=404,
                detail=f"Produto {item.product_id} não encontrado.",
            )

        if product.status != "ACTIVE":
            raise HTTPException(
                status_code=409,
                detail=f"Produto {product.name} não está disponível.",
            )

        stock = db.query(Stock).filter(
            Stock.product_id == item.product_id,
            Stock.unit_id == order_data.unit_id,
        ).first()

        if not stock:
            raise HTTPException(
                status_code=409,
                detail=f"Produto {product.name} sem estoque nesta unidade.",
            )

        if stock.quantity < item.quantity:
            raise HTTPException(
                status_code=409,
                detail=f"Estoque insuficiente para {product.name} nesta unidade.",
            )

        total += Decimal(product.price) * item.quantity

        checked_items.append({
            "product": product,
            "stock": stock,
            "quantity": item.quantity,
        })

    order = Order(
        client_id=order_data.client_id,
        unit_id=order_data.unit_id,
        channel=order_data.channel,
        total=total,
    )

    db.add(order)
    db.flush()

    for item in checked_items:
        product = item["product"]
        stock = item["stock"]
        quantity = item["quantity"]

        order_item = OrderItem(
            order_id=order.id,
            product_id=product.id,
            quantity=quantity,
            unit_price=product.price,
        )

        stock.quantity -= quantity

        db.add(order_item)

    db.commit()
    db.refresh(order)

    return order


@router.get("/", response_model=list[OrderResponse])
def list_orders(
    channel: str | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(Order)

    if channel:
        query = query.filter(Order.channel == channel)

    return query.all()

@router.patch("/{order_id}/status", response_model=OrderResponse)
def update_order_status(
    order_id: int,
    status_data: OrderStatusUpdate,
    db: Session = Depends(get_db),
):
    order = db.query(Order).filter(
        Order.id == order_id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Pedido não encontrado.",
        )

    allowed_status = [
        "WAITING_PAYMENT",
        "PAID",
        "IN_PREPARATION",
        "READY",
        "DELIVERED",
        "CANCELED",
        "PAYMENT_REFUSED",
    ]

    if status_data.status not in allowed_status:
        raise HTTPException(
            status_code=422,
            detail="Status do pedido inválido.",
        )

    if order.status == "DELIVERED":
        raise HTTPException(
            status_code=409,
            detail="Pedido entregue não pode ser alterado.",
        )

    if order.status == "CANCELED":
        raise HTTPException(
            status_code=409,
            detail="Pedido cancelado não pode ser alterado.",
        )

    order.status = status_data.status

    db.commit()
    db.refresh(order)

    return order


@router.patch("/{order_id}/cancel", response_model=OrderResponse)
def cancel_order(
    order_id: int,
    db: Session = Depends(get_db),
):
    order = db.query(Order).filter(
        Order.id == order_id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Pedido não encontrado.",
        )

    if order.status in ["DELIVERED", "CANCELED"]:
        raise HTTPException(
            status_code=409,
            detail="Este pedido não pode ser cancelado.",
        )

    order.status = "CANCELED"

    db.commit()
    db.refresh(order)

    return order