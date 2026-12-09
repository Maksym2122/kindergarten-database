from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, text
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AppUser, Attendance, Child, GroupStaff
from app.schemas import AttendanceBatch, AttendanceOut
from app.security import get_current_user, require_roles

router = APIRouter(prefix="/api/attendance", tags=["Відвідуваність"])


def _educator_group_ids(db: Session, user: AppUser) -> list[int]:
    if not user.staff_id:
        return []
    return list(db.scalars(select(GroupStaff.group_id).where(GroupStaff.staff_id == user.staff_id)).all())


@router.get("", response_model=list[AttendanceOut])
def list_attendance(
    day: date = Query(description="Дата відвідування"),
    group_id: int | None = Query(default=None, description="Фільтр за групою"),
    db: Session = Depends(get_db),
    current_user: AppUser = Depends(get_current_user),
):
    stmt = select(Attendance).where(Attendance.day == day)
    if current_user.role == "вихователь":
        allowed = _educator_group_ids(db, current_user)
        stmt = stmt.join(Child, Child.id == Attendance.child_id).where(Child.group_id.in_(allowed))
        if group_id is not None:
            stmt = stmt.where(Child.group_id == group_id)
    elif group_id is not None:
        stmt = stmt.join(Child, Child.id == Attendance.child_id).where(Child.group_id == group_id)
    return db.scalars(stmt.order_by(Attendance.child_id)).all()


@router.post(
    "",
    response_model=list[AttendanceOut],
)
def mark_attendance(
    batch: AttendanceBatch,
    db: Session = Depends(get_db),
    current_user: AppUser = Depends(require_roles("адміністратор", "вихователь")),
):
    if not batch.marks:
        return []
    if current_user.role == "вихователь":
        allowed = set(_educator_group_ids(db, current_user))
        child_ids = [m.child_id for m in batch.marks]
        foreign_child = db.scalar(
            select(Child.id).where(Child.id.in_(child_ids), ~Child.group_id.in_(allowed))
        )
        if foreign_child is not None:
            raise HTTPException(
                status.HTTP_403_FORBIDDEN,
                "Вихователь може відмічати відвідуваність лише вихованців своєї групи",
            )
    rows = [
        {"child_id": m.child_id, "day": batch.day, "status": m.status, "note": m.note}
        for m in batch.marks
    ]
    stmt = insert(Attendance).values(rows)
    stmt = stmt.on_conflict_do_update(
        index_elements=["child_id", "day"],
        set_={"status": stmt.excluded.status, "note": stmt.excluded.note},
    ).returning(Attendance)
    result = db.scalars(stmt).all()
    db.commit()
    return result


@router.get("/summary", dependencies=[Depends(get_current_user)])
def attendance_summary(
    period: date = Query(description="Місяць звіту (будь-який день місяця)"),
    child_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
):
    month_start = period.replace(day=1)
    if child_id is not None:
        rows = db.execute(
            text("SELECT * FROM v_monthly_attendance WHERE period = :p AND child_id = :c"),
            {"p": month_start, "c": child_id},
        ).mappings().all()
    else:
        rows = db.execute(
            text("SELECT * FROM v_monthly_attendance WHERE period = :p ORDER BY child_id"),
            {"p": month_start},
        ).mappings().all()
    return [dict(r) for r in rows]