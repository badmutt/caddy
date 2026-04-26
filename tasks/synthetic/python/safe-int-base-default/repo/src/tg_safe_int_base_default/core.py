def safe_int(value, default=None, base=10):
    try: return int(value)
    except (TypeError, ValueError): return default
