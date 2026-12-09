from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Child, ChildParent
from app.schemas import ChildCreate, ChildOut, ChildParentLink, ChildUpdate
from app.security import get_current_user, require_roles

router = APIRouter(prefix="/api/children", tags=["Діти"])


@router.get("", response_model=list[ChildOut], dependencies=[Depends(get_current_user)])
def list_children(
    group_id: int | None = Query(default=None, description="Фільтр за ідентифікатором групи"),
    search: str | None = Query(default=None, description="Пошук за прізвищем або ім'ям"),
    db: Session = Depends(get_db),
):
    stmt = select(Child).where(Child.leave_date.is_(None))
    if group_id is not None:
        stmt = stmt.where(Child.group_id == group_id)
    if search:
        pattern = f"%{search.strip()}%"
        stmt = stmt.where(or_(Child.last_name.ilike(pattern), Child.first_name.ilike(pattern)))
    stmt = stmt.order_by(Child.last_name, Child.first_name)
    return db.scalars(stmt).all()


@router.get("/{child_id}", response_model=ChildOut, dependencies=[Depends(get_current_user)])
def get_child(child_id: int, db: Session = Depends(get_db)):
    child = db.get(Child, child_id)
    if not child:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Дитину не знайдено")
    return child


@router.post(
    "",
    response_model=ChildOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("адміністратор"))],
)
def create_child(data: ChildCreate, db: Session = Depends(get_db)):
    child = Child(**data.model_dump())
    db.add(child)
    db.commit()
    db.refresh(child)
    return child


@router.patch(
    "/{child_id}",
    response_model=ChildOut,
    dependencies=[Depends(require_roles("адміністратор"))],
)
def update_child(child_id: int, data: ChildUpdate, db: Session = Depends(get_db)):
    child = db.get(Child, child_id)
    if not child:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Дитину не знайдено")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(child, field, value)
    db.commit()
    db.refresh(child)
    return child


@router.delete(
    "/{child_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles("адміністратор"))],
)
def delete_child(child_id: int, db: Session = Depends(get_db)):
    child = db.get(Child, child_id)
    if not child:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Дитину не знайдено")
    db.delete(child)
    db.commit()


@router.post(
    "/{child_id}/parents",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("адміністратор"))],
)
def link_parent(child_id: int, data: ChildParentLink, db: Session = Depends(get_db)):
    if not db.get(Child, child_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Дитину не знайдено")
    link = ChildParent(child_id=child_id, parent_id=data.parent_id, relation=data.relation)
    db.add(link)
    db.commit()
    return {"child_id": child_id, "parent_id": data.parent_id, "relation": data.relation}