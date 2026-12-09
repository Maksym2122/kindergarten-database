from fastapi import APIRouter, Depends, status
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Group, Parent, Position, Staff
from app.schemas import ParentCreate, ParentOut
from app.security import get_current_user, require_roles

router = APIRouter(prefix="/api", tags=["Групи"])


@router.get("/groups", dependencies=[Depends(get_current_user)])
def list_groups(db: Session = Depends(get_db)):
    groups = db.scalars(select(Group).order_by(Group.id)).all()
    return [
        {
            "id": g.id,
            "name": g.name,
            "age_category_id": g.age_category_id,
            "room": g.room,
            "capacity": g.capacity,
        }
        for g in groups
    ]


@router.get("/groups/occupancy", dependencies=[Depends(get_current_user)])
def groups_occupancy(db: Session = Depends(get_db)):
    rows = db.execute(text("SELECT * FROM v_group_occupancy ORDER BY id")).mappings().all()
    return [dict(r) for r in rows]


@router.get("/parents", response_model=list[ParentOut], dependencies=[Depends(get_current_user)])
def list_parents(db: Session = Depends(get_db)):
    return db.scalars(select(Parent).order_by(Parent.last_name, Parent.first_name)).all()


@router.post(
    "/parents",
    response_model=ParentOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("адміністратор"))],
)
def create_parent(data: ParentCreate, db: Session = Depends(get_db)):
    parent = Parent(**data.model_dump())
    db.add(parent)
    db.commit()
    db.refresh(parent)
    return parent


@router.get(
    "/staff",
    dependencies=[Depends(require_roles("адміністратор", "бухгалтер"))],
)
def list_staff(db: Session = Depends(get_db)):
    stmt = (
        select(Staff, Position.title)
        .join(Position, Staff.position_id == Position.id)
        .order_by(Staff.last_name, Staff.first_name)
    )
    rows = db.execute(stmt).all()
    return [
        {
            "id": s.id,
            "last_name": s.last_name,
            "first_name": s.first_name,
            "patronymic": s.patronymic,
            "position": title,
            "phone": s.phone,
            "email": s.email,
            "hire_date": s.hire_date,
            "is_active": s.is_active,
        }
        for s, title in rows
    ]