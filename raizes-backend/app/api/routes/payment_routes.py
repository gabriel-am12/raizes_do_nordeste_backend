from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps.auth import get_current_user
from app.api.schemas.payment import PaymentResponse
from app.domain.models.order import Order
from app.domain.models.payment import Payment
from app.infrastructure.database.database import get_db

router = APIRouter(
    prefix="/payments",
    tags=["Payments"],
    dependencies=[Depends(get_current_user)],
)


@router.post("/{order_id}", response_model=PaymentResponse, status_code=201)
def pay_order(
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

    if order.status != "WAITING_PAYMENT":
        raise HTTPException(
            status_code=409,
            detail="Este pedido não está aguardando pagamento.",
        )

    payment_status = "APPROVED"

    if order.total > 100:
        payment_status = "REFUSED"

    payment = Payment(
        order_id=order.id,
        amount=order.total,
        status=payment_status,
    )

    if payment_status == "APPROVED":
        order.status = "PAID"
    else:
        order.status = "PAYMENT_REFUSED"

    db.add(payment)
    db.commit()
    db.refresh(payment)

    return payment