from datetime import date
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Payment
from app.schemas import PaymentCreate, PaymentOut
from app.security import get_current_user, require_roles

router = APIRouter(prefix="/api/payments", tags=["Оплата"])


@router.get("", response_model=list[PaymentOut], dependencies=[Depends(require_roles("адміністратор", "бухгалтер"))])
def list_payments(
    period: date | None = Query(default=None),
    db: Session = Depends(get_db),
):
    stmt = select(Payment)
    if period is not None:
        stmt = stmt.where(Payment.period == period.replace(day=1))
    return db.scalars(stmt.order_by(Payment.id.desc())).all()


@router.get("/fee/{child_id}", dependencies=[Depends(get_current_user)])
def get_monthly_fee(
    child_id: int,
    period: date = Query(description="Розрахунковий місяць"),
    db: Session = Depends(get_db),
):
    month_start = period.replace(day=1)
    fee = db.scalar(
        text("SELECT fn_monthly_fee(:c, :p)"),
        {"c": child_id, "p": month_start},
    )
    return {"child_id": child_id, "period": month_start, "fee": fee}


@router.get(
    "/debts",
    dependencies=[Depends(require_roles("адміністратор", "бухгалтер"))],
)
def get_debts(
    period: date = Query(description="Розрахунковий місяць"),
    db: Session = Depends(get_db),
):
    month_start = period.replace(day=1)
    rows = db.execute(
        text("SELECT * FROM fn_debts(:p)"),
        {"p": month_start},
    ).mappings().all()
    return [dict(r) for r in rows]


@router.post(
    "",
    response_model=PaymentOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("адміністратор", "бухгалтер"))],
)
def create_payment(data: PaymentCreate, db: Session = Depends(get_db)):
    payment = Payment(**data.model_dump())
    db.add(payment)
    db.commit()
    db.refresh(payment)
    return payment