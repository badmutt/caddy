def flatten_once(values):
    out = []
    for value in values:
        try:
            for item in value:
                out.append(item)
        except TypeError:
            out.append(value)
    return out
