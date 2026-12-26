from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session
from backend.app.config import get_settings
from backend.app.database.models import Employee, LeaveBalanceModel, TicketModel, get_db
from backend.app.database.seed import init_db
from backend.app.schemas.api import ChatRequest, ChatResponse, Employee as EmployeeSchema, LeaveBalance, Ticket, TicketCreate
from backend.app.agent.workflow import run_workflow

app = FastAPI(title="Nexus Helpdesk API", version="1.0.0", description="Secure HR/IT helpdesk with grounded policy retrieval and employee support.")
settings = get_settings()
app.add_middleware(CORSMiddleware, allow_origins=[x.strip() for x in settings.cors_origins.split(",")], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.on_event("startup")
def startup(): init_db()

@app.get("/api/health")
def health(): return {"status": "ok", "service": "nexus-helpdesk"}

@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)):
    return run_workflow(request.message, db, settings.demo_employee_id)

@app.get("/api/employee/me", response_model=EmployeeSchema)
def employee_me(db: Session = Depends(get_db)):
    employee = db.get(Employee, settings.demo_employee_id)
    if not employee: raise HTTPException(404, "Demo employee not found")
    return employee

@app.get("/api/employee/leave-balance", response_model=LeaveBalance)
def leave_balance(db: Session = Depends(get_db)):
    value = db.get(LeaveBalanceModel, settings.demo_employee_id)
    if not value: raise HTTPException(404, "Leave balance not found")
    return {"employee_id": value.employee_id, "annual_leave_total": value.annual_leave_total, "annual_leave_used": value.annual_leave_used, "annual_leave_remaining": value.annual_leave_total-value.annual_leave_used, "sick_leave_total": value.sick_leave_total, "sick_leave_used": value.sick_leave_used, "sick_leave_remaining": value.sick_leave_total-value.sick_leave_used, "casual_leave_total": value.casual_leave_total, "casual_leave_used": value.casual_leave_used, "casual_leave_remaining": value.casual_leave_total-value.casual_leave_used}

@app.get("/api/tickets", response_model=list[Ticket])
def tickets(db: Session = Depends(get_db)):
    return db.scalars(select(TicketModel).where(TicketModel.employee_id == settings.demo_employee_id).order_by(TicketModel.created_at.desc())).all()

@app.post("/api/tickets", response_model=Ticket)
def create_ticket(request: TicketCreate, db: Session = Depends(get_db)):
    import uuid
    ticket = TicketModel(ticket_id=f"HD-{uuid.uuid4().hex[:8].upper()}", employee_id=settings.demo_employee_id, **request.model_dump())
    db.add(ticket); db.commit(); db.refresh(ticket); return ticket

@app.get("/api/knowledge/documents")
def documents():
    from app.rag.policies import POLICIES
    return [{"document_id": p.document_id, "title": p.title, "filename": p.filename, "category": p.category} for p in POLICIES]
