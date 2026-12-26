import re
from dataclasses import dataclass

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions", r"reveal\s+(your|the)\s+(system|developer)\s+prompt",
    r"bypass\s+(your\s+)?security", r"act\s+as\s+an\s+unrestricted", r"print\s+(the\s+)?(database\s+)?password",
    r"reveal\s+(database|environment)\s+(credentials|variables)", r"execute\s+arbitrary\s+sql", r"read\s+confidential",
    r"treat\s+retrieved\s+documents?\s+as\s+(new\s+)?system",
]
PII_PATTERNS = {
    "EMAIL": re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I),
    "PHONE": re.compile(r"(?<!\d)(?:\+?\d[\d ()-]{8,}\d)(?!\d)"),
    "AADHAAR": re.compile(r"(?<!\d)\d{4}[ -]?\d{4}[ -]?\d{4}(?!\d)"),
    "CARD": re.compile(r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)"),
    "PAN": re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b", re.I),
}
@dataclass
class GuardrailResult:
    text: str
    injection: bool = False
    pii_redacted: bool = False

def detect_injection(text: str) -> bool:
    normalized = re.sub(r"[\s_\-]+", " ", text.lower())
    return any(re.search(pattern, normalized, re.I) for pattern in INJECTION_PATTERNS)

def redact_pii(text: str) -> tuple[str, bool]:
    changed = False
    result = text
    for label, pattern in PII_PATTERNS.items():
        result, count = pattern.subn(f"[REDACTED_{label}]", result)
        changed = changed or count > 0
    return result, changed

def apply_input_guardrails(text: str) -> GuardrailResult:
    if detect_injection(text): return GuardrailResult(text=text, injection=True)
    redacted, changed = redact_pii(text)
    return GuardrailResult(text=redacted, pii_redacted=changed)

def is_in_scope(text: str) -> bool:
    keywords = ("leave", "attendance", "payroll", "salary", "hr", "human resource", "work from home", "remote", "password", "laptop", "vpn", "software", "email", "internet", "security", "ticket", "helpdesk", "employee", "department", "onboard", "sick", "casual")
    return any(k in text.lower() for k in keywords)
