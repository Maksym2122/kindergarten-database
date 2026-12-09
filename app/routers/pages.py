from datetime import date
from fastapi import APIRouter, Depends, Form, Query, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AppUser, Group, GroupStaff
from app.security import create_token, get_current_user, verify_password

router = APIRouter(include_in_schema=False)
templates = Jinja2Templates(directory="app/templates")


def optional_user(request: Request, db: Session) -> AppUser | None:
    try:
        return get_current_user(request=request, bearer_token=None, db=db)
    except Exception:
        return None


def _educator_group_ids(db: Session, user: AppUser) -> list[int]:
    if not user.staff_id:
        return []
    return list(db.scalars(select(GroupStaff.group_id).where(GroupStaff.staff_id == user.staff_id)).all())


@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(request, "login.html", {"error": None})


@router.post("/login", response_class=HTMLResponse)
def login_submit(
    request: Request,
    login: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    user = db.scalar(select(AppUser).where(AppUser.login == login))
    if not user or not verify_password(password, user.password_hash):
        return templates.TemplateResponse(
            request,
            "login.html",
            {"error": "Невірний логін або пароль"},
            status_code=status.HTTP_401_UNAUTHORIZED,
        )
    response = RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)
    response.set_cookie(key="access_token", value=create_token(user), httponly=True, samesite="lax")
    return response


@router.get("/logout")
def logout():
    response = RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    response.delete_cookie("access_token")
    return response


@router.get("/", response_class=HTMLResponse)
def index_page(request: Request, db: Session = Depends(get_db)):
    user = optional_user(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)

    occupancy = db.execute(text("SELECT * FROM v_group_occupancy ORDER BY id")).mappings().all()
    total_children = sum(r["children_count"] for r in occupancy)
    total_free = sum(r["free_places"] for r in occupancy)

    last_day = db.scalar(text("SELECT MAX(day) FROM attendance"))
    present_cnt = 0
    sick_cnt = 0
    if last_day:
        stats = db.execute(
            text(
                """
                SELECT
                    COUNT(*) FILTER (WHERE status = 'присутній') AS present_cnt,
                    COUNT(*) FILTER (WHERE status = 'хворіє') AS sick_cnt
                FROM attendance WHERE day = :d
                """
            ),
            {"d": last_day},
        ).mappings().first()
        if stats:
            present_cnt = stats["present_cnt"]
            sick_cnt = stats["sick_cnt"]

    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "user": user,
            "active_page": "index",
            "occupancy": occupancy,
            "total_children": total_children,
            "groups_count": len(occupancy),
            "last_day": last_day,
            "present_cnt": present_cnt,
            "sick_cnt": sick_cnt,
            "total_free": total_free,
        },
    )


@router.get("/children", response_class=HTMLResponse)
def children_page(
    request: Request,
    group_id: str = Query(default=""),
    search: str = Query(default=""),
    db: Session = Depends(get_db),
):
    user = optional_user(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)

    selected_group = int(group_id) if group_id.isdigit() else None

    if user.role == "вихователь":
        allowed = _educator_group_ids(db, user)
        groups = db.scalars(select(Group).where(Group.id.in_(allowed)).order_by(Group.id)).all()
    else:
        allowed = None
        groups = db.scalars(select(Group).order_by(Group.id)).all()

    sql = "SELECT * FROM v_children_full WHERE leave_date IS NULL"
    params: dict = {}
    if allowed is not None:
        if not allowed:
            sql += " AND 1=0"
        else:
            sql += " AND group_id = ANY(:allowed)"
            params["allowed"] = allowed
    if selected_group is not None:
        sql += " AND group_id = :g"
        params["g"] = selected_group
    if search.strip():
        sql += " AND (last_name ILIKE :s OR first_name ILIKE :s)"
        params["s"] = f"%{search.strip()}%"
    sql += " ORDER BY last_name, first_name"
    children = db.execute(text(sql), params).mappings().all()

    return templates.TemplateResponse(
        request,
        "children.html",
        {
            "user": user,
            "active_page": "children",
            "groups": groups,
            "selected_group": selected_group,
            "search": search,
            "children": children,
        },
    )


@router.get("/attendance", response_class=HTMLResponse)
def attendance_page(
    request: Request,
    group_id: int | None = Query(default=None),
    day: date = Query(default=date(2026, 11, 30)),
    db: Session = Depends(get_db),
):
    user = optional_user(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)

    if user.role == "вихователь":
        allowed = _educator_group_ids(db, user)
        groups = db.scalars(select(Group).where(Group.id.in_(allowed)).order_by(Group.id)).all()
        selected_group = group_id if (group_id in allowed) else (allowed[0] if allowed else 0)
    else:
        groups = db.scalars(select(Group).order_by(Group.id)).all()
        selected_group = group_id if group_id is not None else 1

    rows = db.execute(
        text(
            """
            SELECT
                c.id AS child_id,
                c.last_name || ' ' || c.first_name AS full_name,
                COALESCE(a.status, 'присутній') AS status,
                COALESCE(a.note, '') AS note
            FROM children c
            LEFT JOIN attendance a ON a.child_id = c.id AND a.day = :d
            WHERE c.group_id = :g AND c.leave_date IS NULL
            ORDER BY c.last_name, c.first_name
            """
        ),
        {"g": selected_group, "d": day},
    ).mappings().all()

    return templates.TemplateResponse(
        request,
        "attendance.html",
        {
            "user": user,
            "active_page": "attendance",
            "groups": groups,
            "selected_group": selected_group,
            "selected_day": day,
            "rows": rows,
        },
    )


@router.get("/debts", response_class=HTMLResponse)
def debts_page(
    request: Request,
    period: date = Query(default=date(2026, 11, 1)),
    db: Session = Depends(get_db),
):
    user = optional_user(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    if user.role not in ("адміністратор", "бухгалтер"):
        return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)

    month_start = period.replace(day=1)
    debts = db.execute(text("SELECT * FROM fn_debts(:p)"), {"p": month_start}).mappings().all()
    total_debt = sum(d["debt"] for d in debts)

    return templates.TemplateResponse(
        request,
        "debts.html",
        {
            "user": user,
            "active_page": "debts",
            "period": month_start,
            "debts": debts,
            "total_debt": total_debt,
        },
    )