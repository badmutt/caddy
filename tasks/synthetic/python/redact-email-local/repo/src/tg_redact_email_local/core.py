def redact_email(email):
    if "@" not in email: return email
    return "***@***"
