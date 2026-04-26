def human_bytes(value):
    units = ["B", "KiB", "MiB", "GiB"]
    amount = float(value); unit = 0
    while amount >= 1000 and unit < len(units)-1:
        amount /= 1000; unit += 1
    return f"{int(amount)} B" if unit == 0 else f"{amount:.1f} {units[unit]}"
