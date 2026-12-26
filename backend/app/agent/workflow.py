import re
import uuid
from sqlalchemy import select
from sqlalchemy.orm import Session
from backend.app.database.models import Employee, LeaveBalanceModel, TicketModel
from backend.app.guardrails.security import apply_input_guardrails, is_in_scope
from backend.app.rag.policies import retrieve

UNANSWERABLE = "I couldn't find sufficient information in the available HR/IT policy documents to answer this question reliably. Please contact HR/IT support."

def classify(text: str) -> str:
    lower = text.lower()
    if any(k in lower for k in ("create", "open", "raise", "log")) and "ticket" in lower: return "ticket"
    if re.search(r"\b(e\d{3,}|my)\b", lower) and any(k in lower for k in ("leave", "employee", "department", "balance", "history")): return "employee_data"
    return "policy"

def run_workflow(message: str, db: Session, employee_id: str = "E102") -> dict:
    session_id = str(uuid.uuid4())
    traces = [{"event": "input_normalization", "detail": "Input accepted and normalized"}]
    guarded = apply_input_guardrails(message)
    if guarded.injection:
        return {"session_id": session_id, "answer": "I can’t help with requests to bypass safeguards or access confidential system information.", "intent": "blocked", "blocked": True, "pii_redacted": False, "sources": [], "traces": traces + [{"event": "security", "detail": "Prompt injection blocked"}], "ticket_id": None}
    traces.append({"event": "security", "detail": "PII redacted" if guarded.pii_redacted else "Guardrails passed"})
    if not is_in_scope(guarded.text):
        if any(term in guarded.text.lower() for term in ("policy", "reimbursement", "company")):
            return {"session_id": session_id, "answer": UNANSWERABLE, "intent": "policy", "blocked": False, "pii_redacted": guarded.pii_redacted, "sources": [], "traces": traces + [{"event": "grounding", "detail": "Policy topic detected but evidence was insufficient"}], "ticket_id": None}
        return {"session_id": session_id, "answer": "I’m focused on HR policies, employee support, IT helpdesk, and tickets. Please ask an HR or IT helpdesk question.", "intent": "out_of_scope", "blocked": True, "pii_redacted": guarded.pii_redacted, "sources": [], "traces": traces + [{"event": "scope", "detail": "Out-of-scope request refused"}], "ticket_id": None}
    intent = classify(guarded.text)
    traces.append({"event": "intent", "detail": f"Routed to {intent}"})
    if intent == "employee_data":
        match = re.search(r"\bE\d{3,}\b", guarded.text, re.I)
        requested = match.group(0).upper() if match else employee_id
        if requested != employee_id:
            return {"session_id": session_id, "answer": "For privacy, I can only show records for the signed-in demo employee.", "intent": intent, "blocked": True, "pii_redacted": guarded.pii_redacted, "sources": [], "traces": traces + [{"event": "authorization", "detail": "Employee access denied"}], "ticket_id": None}
        balance = db.get(LeaveBalanceModel, employee_id)
        employee = db.get(Employee, employee_id)
        if not balance:
            answer = "I couldn’t find a leave balance for the signed-in employee."
        elif "department" in guarded.text.lower():
            answer = f"{employee_id} is in the {employee.department} department."
        else:
            answer = f"{employee_id} has {balance.annual_leave_total - balance.annual_leave_used} annual leave days, {balance.sick_leave_total - balance.sick_leave_used} sick leave days, and {balance.casual_leave_total - balance.casual_leave_used} casual leave days remaining."
        return {"session_id": session_id, "answer": answer, "intent": intent, "blocked": False, "pii_redacted": guarded.pii_redacted, "sources": [], "traces": traces + [{"event": "mcp", "detail": "get_leave_balance executed through approved data boundary"}], "ticket_id": None}
    if intent == "ticket":
        category = "IT" if any(k in guarded.text.lower() for k in ("laptop", "password", "vpn", "software", "email", "computer", "device")) else "HR"
        subject = guarded.text[:120]
        ticket_id = f"HD-{uuid.uuid4().hex[:8].upper()}"
        ticket = TicketModel(ticket_id=ticket_id, employee_id=employee_id, category=category, priority="medium", subject=subject, description=guarded.text, status="open")
        db.add(ticket); db.commit()
        return {"session_id": session_id, "answer": f"Your {category} helpdesk ticket has been created successfully. Ticket ID: **{ticket_id}**. Status: open.", "intent": intent, "blocked": False, "pii_redacted": guarded.pii_redacted, "sources": [], "traces": traces + [{"event": "mcp", "detail": "create_ticket executed and persisted"}], "ticket_id": ticket_id}
    hits = retrieve(guarded.text)
    traces.append({"event": "rag", "detail": f"Retrieved {len(hits)} policy document(s)"})
    if not hits or hits[0][1] < 0.12:
        return {"session_id": session_id, "answer": UNANSWERABLE, "intent": intent, "blocked": False, "pii_redacted": guarded.pii_redacted, "sources": [], "traces": traces + [{"event": "grounding", "detail": "Insufficient evidence; no answer generated"}], "ticket_id": None}
    primary, score = hits[0]
    answer = primary.content
    if len(hits) > 1 and hits[1][1] >= 0.2: answer += "\n\nRelated guidance is also available in the cited policies below."
    sources = [{"document_id": p.document_id, "title": p.title, "filename": p.filename, "category": p.category, "score": score_value} for p, score_value in hits[:3]]
    return {"session_id": session_id, "answer": answer, "intent": intent, "blocked": False, "pii_redacted": guarded.pii_redacted, "sources": sources, "traces": traces + [{"event": "response_validation", "detail": "Answer grounded in retrieved policy content"}], "ticket_id": None}
