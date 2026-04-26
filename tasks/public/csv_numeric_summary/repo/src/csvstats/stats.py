from __future__ import annotations


def summarize_numeric(rows: list[dict[str, str]], column: str) -> dict[str, float | int | None]:
    values = [float(row[column]) for row in rows if row.get(column) != ""]
    if not values:
        return {"count": 0, "min": None, "max": None}
    return {"count": len(values), "min": min(values), "max": max(values)}
