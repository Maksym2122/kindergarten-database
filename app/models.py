from datetime import datetime
from sqlalchemy import (
    BigInteger,
    Boolean,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship
from app.database import Base


class AgeCategory(Base):
    __tablename__ = "age_categories"

    id = Column(Integer, primary_key=True)
    name = Column(String(60), unique=True, nullable=False)
    min_months = Column(Integer, nullable=False)
    max_months = Column(Integer, nullable=False)
    description = Column(Text)

    groups = relationship("Group", back_populates="age_category")
    meal_rates = relationship("MealRate", back_populates="age_category")


class Group(Base):
    __tablename__ = "groups"

    id = Column(Integer, primary_key=True)
    name = Column(String(80), unique=True, nullable=False)
    age_category_id = Column(Integer, ForeignKey("age_categories.id"), nullable=False)
    capacity = Column(Integer, nullable=False)
    room = Column(String(30))

    age_category = relationship("AgeCategory", back_populates="groups")
    children = relationship("Child", back_populates="group")
    staff_links = relationship("GroupStaff", back_populates="group", cascade="all, delete-orphan")


class Position(Base):
    __tablename__ = "positions"

    id = Column(Integer, primary_key=True)
    title = Column(String(80), unique=True, nullable=False)
    base_salary = Column(Numeric(10, 2), nullable=False)

    staff_members = relationship("Staff", back_populates="position")


class Staff(Base):
    __tablename__ = "staff"

    id = Column(Integer, primary_key=True)
    last_name = Column(String(60), nullable=False)
    first_name = Column(String(60), nullable=False)
    patronymic = Column(String(60))
    position_id = Column(Integer, ForeignKey("positions.id"), nullable=False)
    phone = Column(String(20), nullable=False)
    hire_date = Column(Date, nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)

    position = relationship("Position", back_populates="staff_members")
    group_links = relationship("GroupStaff", back_populates="staff", cascade="all, delete-orphan")
    user_account = relationship("AppUser", back_populates="staff", uselist=False)


class GroupStaff(Base):
    __tablename__ = "group_staff"

    group_id = Column(Integer, ForeignKey("groups.id", ondelete="CASCADE"), primary_key=True)
    staff_id = Column(Integer, ForeignKey("staff.id", ondelete="CASCADE"), primary_key=True)
    role_in_group = Column(String(30), nullable=False)
    assigned_from = Column(Date, nullable=False)

    group = relationship("Group", back_populates="staff_links")
    staff = relationship("Staff", back_populates="group_links")


class Child(Base):
    __tablename__ = "children"

    id = Column(Integer, primary_key=True)
    last_name = Column(String(60), nullable=False)
    first_name = Column(String(60), nullable=False)
    patronymic = Column(String(60))
    birth_date = Column(Date, nullable=False)
    gender = Column(String(1), nullable=False)
    group_id = Column(Integer, ForeignKey("groups.id"))
    enrollment_date = Column(Date, nullable=False)
    leave_date = Column(Date)
    address = Column(String(200))

    group = relationship("Group", back_populates="children")
    parent_links = relationship("ChildParent", back_populates="child", cascade="all, delete-orphan")
    attendance_records = relationship("Attendance", back_populates="child", cascade="all, delete-orphan")
    payments = relationship("Payment", back_populates="child", cascade="all, delete-orphan")


class Parent(Base):
    __tablename__ = "parents"

    id = Column(Integer, primary_key=True)
    last_name = Column(String(60), nullable=False)
    first_name = Column(String(60), nullable=False)
    patronymic = Column(String(60))
    phone = Column(String(20), nullable=False)
    email = Column(String(120))
    workplace = Column(String(160))

    child_links = relationship("ChildParent", back_populates="parent", cascade="all, delete-orphan")


class ChildParent(Base):
    __tablename__ = "child_parents"

    child_id = Column(Integer, ForeignKey("children.id", ondelete="CASCADE"), primary_key=True)
    parent_id = Column(Integer, ForeignKey("parents.id", ondelete="CASCADE"), primary_key=True)
    relation = Column(String(30), nullable=False)

    child = relationship("Child", back_populates="parent_links")
    parent = relationship("Parent", back_populates="child_links")


class Attendance(Base):
    __tablename__ = "attendance"
    __table_args__ = (UniqueConstraint("child_id", "day", name="uq_attendance_child_day"),)

    id = Column(BigInteger, primary_key=True)
    child_id = Column(Integer, ForeignKey("children.id", ondelete="CASCADE"), nullable=False)
    day = Column(Date, nullable=False)
    status = Column(String(12), nullable=False)
    note = Column(Text)

    child = relationship("Child", back_populates="attendance_records")


class MealRate(Base):
    __tablename__ = "meal_rates"
    __table_args__ = (UniqueConstraint("age_category_id", "valid_from", name="uq_meal_rates_cat_date"),)

    id = Column(Integer, primary_key=True)
    age_category_id = Column(Integer, ForeignKey("age_categories.id"), nullable=False)
    daily_rate = Column(Numeric(8, 2), nullable=False)
    valid_from = Column(Date, nullable=False)

    age_category = relationship("AgeCategory", back_populates="meal_rates")


class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True)
    child_id = Column(Integer, ForeignKey("children.id", ondelete="CASCADE"), nullable=False)
    period = Column(Date, nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    paid_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    method = Column(String(20), nullable=False)

    child = relationship("Child", back_populates="payments")


class AppUser(Base):
    __tablename__ = "app_users"

    id = Column(Integer, primary_key=True)
    login = Column(String(50), unique=True, nullable=False)
    password_hash = Column(Text, nullable=False)
    role = Column(String(20), nullable=False)
    staff_id = Column(Integer, ForeignKey("staff.id"))
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    staff = relationship("Staff", back_populates="user_account")
