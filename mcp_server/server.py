"""Standalone FastMCP server exposing allow-listed employee operations.
The HTTP API uses the same service boundary; this process is independently runnable.
"""
import os
from mcp.server.fastmcp import FastMCP
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from backend.app.database.models import Employee, LeaveBalanceModel, TicketModel

mcp = FastMCP("Nexus Helpdesk MCP")
engine = create_engine(os.getenv("DATABASE_URL", "sqlite:///./helpdesk.db"), future=True)

def _safe_id(employee_id: str) -> str:
    employee_id = employee_id.strip().upper()
    if not employee_id.startswith("E") or not employee_id[1:].isdigit() or len(employee_id) > 10:
        raise ValueError("Invalid employee ID")
    return employee_id

@mcp.tool()
def get_employee_details(employee_id: str) -> dict:
    with Session(engine) as db:
        employee = db.get(Employee, _safe_id(employee_id))
        if not employee: return {"error": "Employee not found"}
        return {"employee_id": employee.employee_id, "name": employee.name, "department": employee.department, "designation": employee.designation, "employment_status": employee.employment_status}

@mcp.tool()
def get_leave_balance(employee_id: str) -> dict:
    with Session(engine) as db:
        balance = db.get(LeaveBalanceModel, _safe_id(employee_id))
        if not balance: return {"error": "Leave balance not found"}
        return {"employee_id": balance.employee_id, "annual_leave_remaining": balance.annual_leave_total-balance.annual_leave_used, "sick_leave_remaining": balance.sick_leave_total-balance.sick_leave_used, "casual_leave_remaining": balance.casual_leave_total-balance.casual_leave_used}

@mcp.tool()
def get_leave_history(employee_id: str, optional_date_range: str = "") -> dict:
    _safe_id(employee_id)
    return {"employee_id": employee_id.upper(), "date_range": optional_date_range, "entries": [], "note": "Synthetic demo history has no additional entries."}

@mcp.tool()
def get_employee_department(employee_id: str) -> dict:
    return {"employee_id": employee_id.upper(), "department": get_employee_details(employee_id).get("department")}

@mcp.tool()
def create_ticket(employee_id: str, category: str, priority: str, subject: str, description: str) -> dict:
    employee_id = _safe_id(employee_id)
    if category not in {"HR", "IT"} or priority not in {"low", "medium", "high", "urgent"}: raise ValueError("Invalid ticket fields")
    if len(subject) > 200 or len(description) > 2000: raise ValueError("Ticket text too long")
    import uuid
    with Session(engine) as db:
        ticket = TicketModel(ticket_id=f"HD-{uuid.uuid4().hex[:8].upper()}", employee_id=employee_id, category=category, priority=priority, subject=subject, description=description, status="open")
        db.add(ticket); db.commit()
        return {"ticket_id": ticket.ticket_id, "status": ticket.status, "employee_id": employee_id}

@mcp.tool()
def get_ticket_status(ticket_id: str) -> dict:
    with Session(engine) as db:
        ticket = db.get(TicketModel, ticket_id.strip().upper())
        if not ticket: return {"error": "Ticket not found"}
        return {"ticket_id": ticket.ticket_id, "status": ticket.status, "category": ticket.category}

if __name__ == "__main__":
    mcp.run(transport="streamable-http")
