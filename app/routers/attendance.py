from datetime import date
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, text
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Attendance, Child
from app.schemas import AttendanceBatch, AttendanceOut
from app.security import get_current_user, require_roles

router = APIRouter(prefix="/api/attendance", tags=["Відвідуваність"])


@router.get("", response_model=list[AttendanceOut], dependencies=[Depends(get_current_user)])
def list_attendance(
    day: date = Query(description="Дата відвідування"),
    group_id: int | None = Query(default=None, description="Фільтр за групою"),
    db: Session = Depends(get_db),
):
    stmt = select(Attendance).where(Attendance.day == day)
    if group_id is not None:
        stmt = stmt.join(Child, Child.id == Attendance.child_id).where(Child.group_id == group_id)
    return db.scalars(stmt.order_by(Attendance.child_id)).all()


@router.post(
    "",
    response_model=list[AttendanceOut],
    dependencies=[Depends(require_roles("адміністратор", "вихователь"))],
)
def mark_attendance(batch: AttendanceBatch, db: Session = Depends(get_db)):
    if not batch.marks:
        return []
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