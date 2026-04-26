def merge_ranges(ranges):
    if not ranges: return []
    ordered = sorted(ranges)
    merged = [list(ordered[0])]
    for start, end in ordered[1:]:
        last = merged[-1]
        if start <= last[1]: last[1] = max(last[1], end)
        else: merged.append([start, end])
    return [tuple(r) for r in merged]
