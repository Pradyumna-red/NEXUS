from datetime import datetime
from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    session_id: str | None = None

class Source(BaseModel):
    document_id: str
    title: str
    filename: str
    category: str
    score: float

class TraceEvent(BaseModel):
    event: str
    detail: str

class ChatResponse(BaseModel):
    session_id: str
    answer: str
    intent: str
    blocked: bool = False
    pii_redacted: bool = False
    sources: list[Source] = []
    traces: list[TraceEvent] = []
    ticket_id: str | None = None

class Employee(BaseModel):
    employee_id: str
    name: str
    department: str
    designation: str
    email: str
    employment_status: str

class LeaveBalance(BaseModel):
    employee_id: str
    annual_leave_total: int
    annual_leave_used: int
    annual_leave_remaining: int
    sick_leave_total: int
    sick_leave_used: int
    sick_leave_remaining: int
    casual_leave_total: int
    casual_leave_used: int
    casual_leave_remaining: int

class Ticket(BaseModel):
    ticket_id: str
    employee_id: str
    category: str
    priority: str
    subject: str
    description: str
    status: str
    created_at: datetime

class TicketCreate(BaseModel):
    category: str = Field(pattern="^(HR|IT)$")
    priority: str = Field(default="medium", pattern="^(low|medium|high|urgent)$")
    subject: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=5, max_length=2000)
