from datetime import date, datetime
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, Field, field_validator


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    id: int
    login: str
    role: str
    staff_id: int | None

    model_config = {"from_attributes": True}


class ChildCreate(BaseModel):
    last_name: str = Field(min_length=2, max_length=50)
    first_name: str = Field(min_length=2, max_length=50)
    patronymic: str | None = Field(default=None, max_length=50)
    birth_date: date
    gender: Literal["ч", "ж"]
    group_id: int | None = None
    enrollment_date: date = Field(default_factory=date.today)
    address: str | None = Field(default=None, max_length=200)

    @field_validator("birth_date")
    @classmethod
    def check_birth_date(cls, v: date) -> date:
        if v > date.today():
            raise ValueError("Дата народження не може бути в майбутньому")
        return v


class ChildUpdate(BaseModel):
    last_name: str | None = Field(default=None, min_length=2, max_length=50)
    first_name: str | None = Field(default=None, min_length=2, max_length=50)
    patronymic: str | None = None
    group_id: int | None = None
    leave_date: date | None = None
    address: str | None = None


class ChildOut(BaseModel):
    id: int
    last_name: str
    first_name: str
    patronymic: str | None
    birth_date: date
    gender: str
    group_id: int | None
    enrollment_date: date
    leave_date: date | None
    address: str | None

    model_config = {"from_attributes": True}


class ParentCreate(BaseModel):
    last_name: str = Field(min_length=2, max_length=50)
    first_name: str = Field(min_length=2, max_length=50)
    patronymic: str | None = None
    phone: str = Field(min_length=10, max_length=20)
    email: str | None = None
    workplace: str | None = None


class ParentOut(BaseModel):
    id: int
    last_name: str
    first_name: str
    patronymic: str | None
    phone: str
    email: str | None
    workplace: str | None

    model_config = {"from_attributes": True}


class ChildParentLink(BaseModel):
    parent_id: int
    relation: Literal["мати", "батько", "опікун"]


class AttendanceMark(BaseModel):
    child_id: int
    status: Literal["присутній", "хворіє", "відсутній"]
    note: str | None = Field(default=None, max_length=200)


class AttendanceBatch(BaseModel):
    day: date
    marks: list[AttendanceMark]

    @field_validator("marks")
    @classmethod
    def check_unique_children(cls, v: list[AttendanceMark]) -> list[AttendanceMark]:
        ids = [item.child_id for item in v]
        if len(ids) != len(set(ids)):
            raise ValueError("Список відвідуваності містить повторювані child_id")
        return v


class AttendanceOut(BaseModel):
    id: int
    child_id: int
    day: date
    status: str
    note: str | None

    model_config = {"from_attributes": True}


class PaymentCreate(BaseModel):
    child_id: int
    period: date
    amount: Decimal = Field(gt=0)
    method: str = "картка"

    @field_validator("period")
    @classmethod
    def normalize_period(cls, v: date) -> date:
        return v.replace(day=1)


class PaymentOut(BaseModel):
    id: int
    child_id: int
    period: date
    amount: Decimal
    paid_at: datetime
    method: str

    model_config = {"from_attributes": True}