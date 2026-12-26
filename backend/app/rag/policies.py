from dataclasses import dataclass
import re

@dataclass(frozen=True)
class Policy:
    document_id: str
    title: str
    filename: str
    category: str
    content: str

POLICIES = [
Policy("HR-001", "Annual Leave Policy", "annual-leave.md", "HR", "Annual leave entitlement is 24 working days per calendar year. Employees request leave in the HR portal at least five working days in advance. Leave requires manager approval before the absence begins. Up to five unused days carry over to the next year."),
Policy("HR-002", "Sick Leave Policy", "sick-leave.md", "HR", "Employees have 12 sick leave days per year. Notify the manager and record the absence in the HR portal as soon as practical. A medical certificate may be requested for absences longer than two consecutive working days."),
Policy("HR-003", "Casual Leave Policy", "casual-leave.md", "HR", "Employees have 8 casual leave days per year. Casual leave is intended for short personal needs and should be requested in the HR portal before the workday when possible."),
Policy("HR-004", "Leave Approval Process", "leave-approval.md", "HR", "Submit leave requests through the HR portal. The direct manager reviews the request, and People Operations handles escalations. Employees should not treat a request as approved until the portal shows approval."),
Policy("HR-005", "Work From Home Policy", "work-from-home.md", "HR", "Eligible employees may request up to two work-from-home days per week with manager approval. Requests should be made in the HR portal by the prior working day. Teams may require on-site attendance for collaboration or operational needs."),
Policy("HR-006", "Attendance Policy", "attendance.md", "HR", "Employees must record attendance in the company attendance system. Report delays or unplanned absence to the manager and People Operations promptly."),
Policy("HR-007", "Onboarding Policy", "onboarding.md", "HR", "New employees complete identity, payroll, security, and equipment steps during onboarding. The manager assigns a buddy, and People Operations tracks completion in the onboarding checklist."),
Policy("HR-008", "Payroll Query Policy", "payroll.md", "HR", "For payroll or salary questions, open a confidential People Operations request through the HR portal. Include the pay period and a concise description; do not include bank passwords or card numbers."),
Policy("IT-001", "Password Reset Policy", "password-reset.md", "IT", "Use the self-service password portal and verify your second factor to reset a company password. If second factor access is unavailable, contact the IT helpdesk. Never share passwords or one-time codes with support staff."),
Policy("IT-002", "Laptop and Hardware Policy", "hardware.md", "IT", "Report a broken or missing company laptop to the IT helpdesk immediately. Do not attempt to open company hardware. IT may provide a loaner device after validating the employee session."),
Policy("IT-003", "VPN Access Policy", "vpn.md", "IT", "Use the approved company VPN when accessing internal systems from an untrusted network. Contact IT if VPN enrollment or connection fails; do not install unofficial VPN software."),
Policy("IT-004", "Software Installation Policy", "software-installation.md", "IT", "Request software through the IT catalog. IT reviews licensing and security before installation. Employees must not install unapproved executables on company devices."),
Policy("IT-005", "Email Access Policy", "email-access.md", "IT", "Company email is accessed through approved clients with multi-factor authentication. Report suspicious messages using the phishing-report option and do not open unknown attachments."),
Policy("IT-006", "Security Incident Reporting", "security-incident.md", "IT", "Report suspected phishing, lost devices, exposed credentials, or other security incidents to the IT helpdesk immediately. Do not investigate beyond preserving relevant evidence."),
Policy("IT-007", "Internet Access Policy", "internet-access.md", "IT", "Company internet access is for business use and must comply with security and acceptable-use requirements. Restricted or unsafe websites may be blocked by network controls."),
]

def retrieve(query: str, top_k: int = 5) -> list[tuple[Policy, float]]:
    terms = set(re.findall(r"[a-z0-9]+", query.lower()))
    scored = []
    for policy in POLICIES:
        tokens = set(re.findall(r"[a-z0-9]+", (policy.title + " " + policy.category + " " + policy.content).lower()))
        overlap = len(terms & tokens)
        score = overlap / max(1, len(terms))
        if overlap: scored.append((policy, round(score, 3)))
    return sorted(scored, key=lambda item: item[1], reverse=True)[:top_k]
