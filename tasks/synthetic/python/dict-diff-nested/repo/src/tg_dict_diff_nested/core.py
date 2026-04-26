def dict_diff(before, after):
    diff = {}
    for key in set(before) | set(after):
        if before.get(key) != after.get(key):
            diff[key] = (before.get(key), after.get(key))
    return diff
