from datetime import datetime


def parse_timestamp(text):
    if text.endswith("Z"):
        raise ValueError("trailing Z is not supported")
    return datetime.fromisoformat(text)
