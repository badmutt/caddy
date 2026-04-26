def median(values):
    ordered = sorted(values)
    if not ordered:
        raise ValueError("median requires at least one value")
    return ordered[len(ordered)//2]
