from datetime import date
from sqlalchemy import select
from sqlalchemy.orm import Session
from backend.app.database.models import Base, Employee, LeaveBalanceModel, engine

EMPLOYEES = [
    ("E102", "Aarav Mehta", "Engineering", "Senior Software Engineer", "aarav.mehta@example.test"),
    ("E103", "Mira Shah", "People Operations", "HR Partner", "mira.shah@example.test"),
    ("E104", "Dev Patel", "IT", "IT Support Specialist", "dev.patel@example.test"),
    ("E105", "Isha Rao", "Finance", "Financial Analyst", "isha.rao@example.test"),
    ("E106", "Rohan Das", "Sales", "Account Executive", "rohan.das@example.test"),
    ("E107", "Nisha Kumar", "Marketing", "Content Strategist", "nisha.kumar@example.test"),
    ("E108", "Kabir Singh", "Operations", "Operations Manager", "kabir.singh@example.test"),
    ("E109", "Tara Bose", "Engineering", "QA Engineer", "tara.bose@example.test"),
    ("E110", "Yash Gupta", "Security", "Security Analyst", "yash.gupta@example.test"),
    ("E111", "Anaya Iyer", "Legal", "Legal Counsel", "anaya.iyer@example.test"),
]

def init_db():
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        for eid, name, dept, title, email in EMPLOYEES:
            if db.get(Employee, eid) is None:
                db.add(Employee(employee_id=eid, name=name, department=dept, designation=title, email=email, joining_date=date(2022, 1, 10), employment_status="active"))
                db.add(LeaveBalanceModel(employee_id=eid, annual_leave_total=24, annual_leave_used=7 if eid == "E102" else 4, sick_leave_total=12, sick_leave_used=2, casual_leave_total=8, casual_leave_used=1))
        db.commit()
