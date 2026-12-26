from datetime import date, datetime
from sqlalchemy import Date, DateTime, ForeignKey, Integer, String, Text, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
from backend.app.config import get_settings

class Base(DeclarativeBase): pass

class Employee(Base):
    __tablename__ = "employees"
    employee_id: Mapped[str] = mapped_column(String(20), primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    department: Mapped[str] = mapped_column(String(80), nullable=False)
    designation: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(200), nullable=False)
    joining_date: Mapped[date] = mapped_column(Date, nullable=False)
    manager_id: Mapped[str | None] = mapped_column(String(20))
    employment_status: Mapped[str] = mapped_column(String(30), default="active")

class LeaveBalanceModel(Base):
    __tablename__ = "leave_balances"
    employee_id: Mapped[str] = mapped_column(ForeignKey("employees.employee_id"), primary_key=True)
    annual_leave_total: Mapped[int] = mapped_column(Integer, default=24)
    annual_leave_used: Mapped[int] = mapped_column(Integer, default=0)
    sick_leave_total: Mapped[int] = mapped_column(Integer, default=12)
    sick_leave_used: Mapped[int] = mapped_column(Integer, default=0)
    casual_leave_total: Mapped[int] = mapped_column(Integer, default=8)
    casual_leave_used: Mapped[int] = mapped_column(Integer, default=0)

class TicketModel(Base):
    __tablename__ = "tickets"
    ticket_id: Mapped[str] = mapped_column(String(30), primary_key=True)
    employee_id: Mapped[str] = mapped_column(ForeignKey("employees.employee_id"), nullable=False)
    category: Mapped[str] = mapped_column(String(20), nullable=False)
    priority: Mapped[str] = mapped_column(String(20), nullable=False)
    subject: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="open")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

engine = create_engine(get_settings().database_url, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

def get_db():
    # Idempotent bootstrap keeps the zero-dependency SQLite demo and fresh containers usable.
    from backend.app.database.seed import init_db
    init_db()
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
